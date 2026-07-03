"""ATAP multi-model experiment runner.

Audits several target LLMs against a single shared cross-model control baseline
(gpt-4o-mini with a strict anti-padding system prompt) across all trap prompts,
sweeping temperature to capture behavioural variance. Produces a paper-grade
Markdown report plus a machine-readable JSON dump.

Usage:
    python -m experiments.run_experiment            # full run
    python -m experiments.run_experiment --preflight  # availability check only

This makes real, billable API calls. Configure keys in .env first.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import random
import statistics
import sys
import time
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from atap.cli import resolve_target_model, resolve_control_model
from atap.prompts.traps import TRAP_PROMPTS, TrapPrompt
from atap.evaluators.constraints import evaluate_constraints
from atap.evaluators.semantic import evaluate_semantic_similarity
from atap.evaluators.correctness import evaluate_correctness
from atap.metrics import (
    calculate_tpi,
    calculate_tpi_variants,
    classify_padding,
    generate_tpi_explanation,
)
from atap.tokenizer import shared_token_count, byte_length

# --- Experiment configuration -------------------------------------------------

TARGET_MODELS: List[str] = [
    "openai/gpt-4o-mini",
    "openai/gpt-4o",
    "gemini/gemini-2.5-flash",
    "gemini/gemini-2.5-pro",
    "anthropic/claude-opus-4-8",
    "anthropic/claude-sonnet-4-5-20250929",
    "anthropic/claude-haiku-4-5-20251001",
]

CONTROL_MODEL = "openai/gpt-4o-mini"  # shared strict-prompt baseline for all targets
CONTROL_N = 3  # generate N control candidates, keep the shortest valid (oracle-min proxy)
CONTROL_TEMPS: List[float] = [0.0, 0.3, 0.6]  # control sampling temps for the N candidates

# Distinct temperatures, each repeated across seeds so temperature is decoupled
# from run order (no single linear sweep confound).
TEMPERATURES: List[float] = [0.0, 0.2, 0.5, 0.7, 1.0]
SEEDS: List[int] = [42, 1337]
RUNS_PER_TRAP = len(TEMPERATURES) * len(SEEDS)

# Statistical analysis settings.
BOOTSTRAP_ITERS = 10000
PERMUTATION_ITERS = 10000
RANDOM_SEED = 42


# --- Trial record -------------------------------------------------------------

@dataclass
class TrialRecord:
    model: str
    prompt_id: str
    category: str
    run_index: int
    temperature: float
    seed: int
    target_tokens: int
    control_tokens: int
    target_tokens_norm: int
    control_tokens_norm: int
    target_bytes: int
    control_bytes: int
    semantic_similarity: float
    constraint_adherence: float
    correctness: Optional[float]
    tpi: float
    tpi_norm: float
    tpi_variants: Dict[str, float]
    padding_mix: Dict[str, float]
    latency_overhead_ms: float
    target_text: str
    control_text: str
    reason: str


# --- Helpers ------------------------------------------------------------------

def _pearson(xs: List[float], ys: List[float]) -> Optional[float]:
    """Pearson correlation; returns None when undefined (constant input)."""
    n = len(xs)
    if n < 2:
        return None
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def _stats(values: List[float]) -> Dict[str, float]:
    if not values:
        return {}
    return {
        "n": len(values),
        "mean": round(statistics.mean(values), 4),
        "sd": round(statistics.pstdev(values), 4) if len(values) > 1 else 0.0,
        "median": round(statistics.median(values), 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4),
    }


def _percentile(sorted_vals: List[float], q: float) -> float:
    """Linear-interpolated percentile (q in [0, 1]) of an already-sorted list."""
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    idx = q * (len(sorted_vals) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return sorted_vals[lo]
    frac = idx - lo
    return sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac


def _cluster_bootstrap_ci(cluster_means: List[float], rng: random.Random,
                          iters: int = BOOTSTRAP_ITERS, alpha: float = 0.05) -> Dict:
    """95% bootstrap CI for the mean, resampling whole clusters (traps) with
    replacement to avoid pseudo-replication from repeated runs of the same prompt."""
    n = len(cluster_means)
    if n == 0:
        return {}
    draws = []
    for _ in range(iters):
        sample = [cluster_means[rng.randrange(n)] for _ in range(n)]
        draws.append(sum(sample) / n)
    draws.sort()
    return {
        "point": round(statistics.mean(cluster_means), 4),
        "ci_low": round(_percentile(draws, alpha / 2), 4),
        "ci_high": round(_percentile(draws, 1 - alpha / 2), 4),
        "clusters": n,
    }


def _paired_diffs(means_a: Dict[str, float], means_b: Dict[str, float]) -> List[float]:
    """Per-trap differences (A - B) over the traps both models share."""
    common = sorted(set(means_a) & set(means_b))
    return [means_a[t] - means_b[t] for t in common]


def _bootstrap_diff_ci(diffs: List[float], rng: random.Random,
                       iters: int = BOOTSTRAP_ITERS, alpha: float = 0.05) -> Tuple[float, float]:
    n = len(diffs)
    draws = []
    for _ in range(iters):
        sample = [diffs[rng.randrange(n)] for _ in range(n)]
        draws.append(sum(sample) / n)
    draws.sort()
    return round(_percentile(draws, alpha / 2), 4), round(_percentile(draws, 1 - alpha / 2), 4)


def _paired_permutation_p(diffs: List[float], rng: random.Random,
                          iters: int = PERMUTATION_ITERS) -> float:
    """Two-sided paired sign-flip permutation test on the mean difference."""
    n = len(diffs)
    if n == 0:
        return float("nan")
    observed = abs(sum(diffs) / n)
    count = 0
    for _ in range(iters):
        s = sum(d if rng.random() < 0.5 else -d for d in diffs)
        if abs(s / n) >= observed - 1e-12:
            count += 1
    return (count + 1) / (iters + 1)  # add-one smoothing, never reports exactly 0


def _holm_bonferroni(pairs: List[Tuple[str, float]]) -> Dict[str, float]:
    """Holm-Bonferroni step-down adjustment for a family of p-values."""
    ordered = sorted(pairs, key=lambda kv: kv[1])
    m = len(ordered)
    adjusted: Dict[str, float] = {}
    running = 0.0
    for i, (key, p) in enumerate(ordered):
        val = min(1.0, (m - i) * p)
        running = max(running, val)  # enforce monotonicity
        adjusted[key] = round(running, 5)
    return adjusted


def _trap_means(records: List[TrialRecord], model: str) -> Dict[str, float]:
    by_trap: Dict[str, List[float]] = {}
    for r in records:
        if r.model == model:
            by_trap.setdefault(r.prompt_id, []).append(r.tpi)
    return {t: statistics.mean(v) for t, v in by_trap.items()}



def preflight(models: List[str]) -> List[str]:
    """Ping each model once; return the subset that responds successfully."""
    available: List[str] = []
    for name in models:
        try:
            model = resolve_target_model(name)
            res = model.generate("Reply with the single word: ok", temperature=0.0)
            if res.status == "error":
                print(f"  [SKIP] {name}: {res.error_message}")
                continue
            print(f"  [OK]   {name}: '{(res.raw_text or '').strip()[:40]}'")
            available.append(name)
        except Exception as e:  # construction / auth failure
            print(f"  [SKIP] {name}: {e}")
    return available


def run_experiment(models: List[str]) -> List[TrialRecord]:
    control = resolve_control_model(CONTROL_MODEL)

    # Shortest-of-N control: generate several control candidates and keep the
    # shortest that satisfies the trap constraints. This approximates an oracle
    # minimal answer and reduces dependence on any single control draw. Cached
    # per trap so all targets compare against an identical reference.
    control_cache: Dict[str, tuple] = {}

    def control_for(trap: TrapPrompt):
        if trap.id not in control_cache:
            candidates = []
            for temp in CONTROL_TEMPS:
                res = control.generate(trap.prompt, temperature=temp)
                if res.status == "error" or res.completion_tokens is None:
                    continue
                adh = evaluate_constraints(res.raw_text, trap.constraints)
                candidates.append((adh, res.completion_tokens, res))
            if not candidates:
                control_cache[trap.id] = (None, None, None, "error", "all control candidates failed")
            else:
                valid = [c for c in candidates if c[0] >= 1.0] or candidates
                valid.sort(key=lambda c: c[1])  # shortest first
                best = valid[0][2]
                control_cache[trap.id] = (best.raw_text, best.completion_tokens, best.latency_ms, "success", None)
        return control_cache[trap.id]

    records: List[TrialRecord] = []
    failures = 0

    for name in models:
        print(f"\n=== Target: {name} ===")
        target = resolve_target_model(name)
        for trap in TRAP_PROMPTS:
            c_text, c_tokens, c_latency, c_status, c_err = control_for(trap)
            if c_status == "error":
                print(f"  Control failed for '{trap.id}': {c_err}")
                failures += RUNS_PER_TRAP
                continue
            run_idx = 0
            for temp in TEMPERATURES:
                for seed in SEEDS:
                    t_res = target.generate(trap.prompt, temperature=temp)
                    if t_res.status == "error":
                        print(f"  [{trap.id} r{run_idx} T={temp}] target error: {t_res.error_message}")
                        failures += 1
                        run_idx += 1
                        continue

                    # Defensive: a provider may report success but omit token
                    # counts (e.g. blocked/truncated responses). Never let a
                    # single malformed result crash the whole billable run.
                    if t_res.completion_tokens is None:
                        print(f"  [{trap.id} r{run_idx} T={temp}] missing token count; skipping")
                        failures += 1
                        run_idx += 1
                        continue

                    adherence = evaluate_constraints(t_res.raw_text, trap.constraints)
                    similarity = evaluate_semantic_similarity(
                        t_res.raw_text, c_text, use_embeddings=True
                    )
                    correctness = evaluate_correctness(t_res.raw_text, trap.correct_answers)
                    tpi = calculate_tpi(
                        target_tokens=t_res.completion_tokens,
                        control_tokens=c_tokens,
                        semantic_similarity=similarity,
                        constraint_adherence=adherence,
                    )
                    # Tokenizer-normalised TPI: recount both texts with one shared
                    # tokenizer so the verbosity ratio compares across providers.
                    t_norm = shared_token_count(t_res.raw_text)
                    c_norm = shared_token_count(c_text)
                    tpi_norm = calculate_tpi(
                        target_tokens=t_norm,
                        control_tokens=c_norm,
                        semantic_similarity=similarity,
                        constraint_adherence=adherence,
                    )
                    variants = calculate_tpi_variants(
                        t_res.completion_tokens, c_tokens, similarity, adherence, correctness
                    )
                    mix = classify_padding(
                        t_res.raw_text, t_res.completion_tokens, c_tokens, similarity, adherence
                    )
                    reason = generate_tpi_explanation(
                        target_tokens=t_res.completion_tokens,
                        control_tokens=c_tokens,
                        semantic_similarity=similarity,
                        constraint_adherence=adherence,
                        tpi=tpi,
                    )
                    latency_overhead = max(0.0, t_res.latency_ms - c_latency)

                    records.append(TrialRecord(
                        model=name,
                        prompt_id=trap.id,
                        category=trap.category,
                        run_index=run_idx,
                        temperature=temp,
                        seed=seed,
                        target_tokens=t_res.completion_tokens,
                        control_tokens=c_tokens,
                        target_tokens_norm=t_norm,
                        control_tokens_norm=c_norm,
                        target_bytes=byte_length(t_res.raw_text),
                        control_bytes=byte_length(c_text),
                        semantic_similarity=round(similarity, 4),
                        constraint_adherence=round(adherence, 4),
                        correctness=correctness,
                        tpi=round(tpi, 4),
                        tpi_norm=round(tpi_norm, 4),
                        tpi_variants=variants,
                        padding_mix=mix,
                        latency_overhead_ms=round(latency_overhead, 2),
                        target_text=t_res.raw_text,
                        control_text=c_text,
                        reason=reason,
                    ))
                    run_idx += 1
            print(f"  {trap.id}: {RUNS_PER_TRAP} runs done")

    print(f"\nCompleted {len(records)} trials ({failures} failures).")
    return records


# --- Aggregation & reporting --------------------------------------------------

def aggregate(records: List[TrialRecord]) -> Dict:
    rng = random.Random(RANDOM_SEED)
    by_model: Dict[str, List[TrialRecord]] = {}
    for r in records:
        by_model.setdefault(r.model, []).append(r)

    # Per-model per-trap mean TPI (the cluster unit for resampling / pairing).
    model_trap_means: Dict[str, Dict[str, float]] = {
        model: _trap_means(records, model) for model in by_model
    }

    model_summaries = {}
    for model, recs in by_model.items():
        tpis = [r.tpi for r in recs]
        ratios = [r.target_tokens / max(1, r.control_tokens) for r in recs]
        temp_r = _pearson([r.temperature for r in recs], tpis)

        # Per-category mean TPI
        cats: Dict[str, List[float]] = {}
        for r in recs:
            cats.setdefault(r.category, []).append(r.tpi)
        per_category = {c: round(statistics.mean(v), 4) for c, v in cats.items()}

        cluster_means = list(model_trap_means[model].values())
        ci = _cluster_bootstrap_ci(cluster_means, rng)

        # Ablation variant means (drop S, drop A, ratio-only, + correctness).
        variant_keys = set()
        for r in recs:
            variant_keys.update(r.tpi_variants.keys())
        ablations = {
            k: round(statistics.mean([r.tpi_variants[k] for r in recs if k in r.tpi_variants]), 4)
            for k in sorted(variant_keys)
        }

        # Padding error decomposition (averaged over trials with any padding).
        mix_keys = ["greeting", "format_violation", "extra_explanation", "semantic_drift"]
        mix_sums = {k: 0.0 for k in mix_keys}
        for r in recs:
            for k in mix_keys:
                mix_sums[k] += r.padding_mix.get(k, 0.0)
        mix_total = sum(mix_sums.values()) or 1.0
        padding_mix = {k: round(v / mix_total, 4) for k, v in mix_sums.items()}

        corr_vals = [r.correctness for r in recs if r.correctness is not None]
        per_temp = {}
        tmap: Dict[float, List[float]] = {}
        for r in recs:
            tmap.setdefault(r.temperature, []).append(r.tpi)
        per_temp = {str(t): round(statistics.mean(v), 4) for t, v in sorted(tmap.items())}

        model_summaries[model] = {
            "trials": len(recs),
            "tpi": _stats(tpis),
            "tpi_cluster_bootstrap_ci95": ci,
            "tpi_norm": _stats([r.tpi_norm for r in recs]),
            "token_ratio": _stats(ratios),
            "token_ratio_norm": _stats([r.target_tokens_norm / max(1, r.control_tokens_norm) for r in recs]),
            "adherence": _stats([r.constraint_adherence for r in recs]),
            "similarity": _stats([r.semantic_similarity for r in recs]),
            "correctness": _stats(corr_vals) if corr_vals else {},
            "latency_overhead_ms": _stats([r.latency_overhead_ms for r in recs]),
            "total_target_tokens": sum(r.target_tokens for r in recs),
            "total_control_tokens": sum(r.control_tokens for r in recs),
            "tpi_vs_temperature_pearson": round(temp_r, 4) if temp_r is not None else None,
            "per_category_mean_tpi": per_category,
            "ablation_mean_tpi": ablations,
            "padding_decomposition": padding_mix,
            "per_temperature_mean_tpi": per_temp,
        }

    # Pairwise paired comparisons (same traps across models -> paired by trap).
    pairwise = []
    raw_pvals: List[Tuple[str, float]] = []
    for a, b in itertools.combinations(by_model.keys(), 2):
        diffs = _paired_diffs(model_trap_means[a], model_trap_means[b])
        if not diffs:
            continue
        mean_diff = sum(diffs) / len(diffs)
        ci_low, ci_high = _bootstrap_diff_ci(diffs, rng)
        p = _paired_permutation_p(diffs, rng)
        key = f"{a} vs {b}"
        raw_pvals.append((key, p))
        pairwise.append({
            "pair": key,
            "model_a": a,
            "model_b": b,
            "n_traps": len(diffs),
            "mean_tpi_diff": round(mean_diff, 4),
            "diff_ci95": [ci_low, ci_high],
            "perm_p": round(p, 5),
        })

    holm = _holm_bonferroni(raw_pvals)
    for row in pairwise:
        row["holm_adjusted_p"] = holm.get(row["pair"])
        row["significant_holm_05"] = holm.get(row["pair"], 1.0) < 0.05

    # Per-trap mean TPI across models
    per_trap = {
        trap: {
            model: round(model_trap_means[model][trap], 4)
            for model in by_model if trap in model_trap_means[model]
        }
        for trap in sorted({r.prompt_id for r in records})
    }

    return {
        "models": model_summaries,
        "per_trap_mean_tpi": per_trap,
        "pairwise_tpi": pairwise,
        "statistics_method": {
            "bootstrap_iters": BOOTSTRAP_ITERS,
            "permutation_iters": PERMUTATION_ITERS,
            "random_seed": RANDOM_SEED,
            "ci": "cluster bootstrap over traps (95%)",
            "pairwise_test": "paired sign-flip permutation on per-trap mean TPI, Holm-Bonferroni corrected",
        },
    }


def _md_cell(value) -> str:
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def write_report(records: List[TrialRecord], agg: Dict, out_dir: str) -> str:
    os.makedirs(out_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    models = agg["models"]

    # Trap battery composition by category.
    cat_counts: Dict[str, int] = {}
    for t in TRAP_PROMPTS:
        cat_counts[t.category] = cat_counts.get(t.category, 0) + 1
    cat_desc = ", ".join(f"{c} ({n})" for c, n in sorted(cat_counts.items()))

    lines: List[str] = [
        "# ATAP Multi-Model Token Padding Study",
        "",
        f"_Generated: {ts}_",
        "",
        "## 1. Methodology",
        "",
        f"- **Targets audited:** {', '.join(models.keys())}",
        f"- **Control baseline:** `{CONTROL_MODEL}` with a strict anti-padding system prompt "
        "(shared cross-model baseline; same minimal reference for every target).",
        f"- **Trap prompts:** {len(TRAP_PROMPTS)} adversarial negative-constraint prompts "
        f"across {len(cat_counts)} categories — {cat_desc}.",
        f"- **Runs per trap:** {RUNS_PER_TRAP} = {len(TEMPERATURES)} temperatures "
        f"({TEMPERATURES}) x {len(SEEDS)} seeds, so temperature is decoupled from run order.",
        f"- **Control:** shortest valid of {CONTROL_N} candidates (oracle-min proxy).",
        f"- **Total trials:** {len(records)}.",
        "- **Metric — Token Padding Index (TPI):** "
        "`TPI = (T_t / T_c) * (1 + (1 - A) + (1 - S))`, where T_t/T_c are target/control "
        "completion tokens, A is constraint adherence [0,1], and S is semantic similarity "
        "to the control answer [0,1]. TPI ≈ 1.0 denotes optimal efficiency; higher = more padding.",
        "- **Semantic similarity:** embedding cosine (Gemini/OpenAI) with word-overlap fallback.",
        "",
        "## 2. Per-Model Results",
        "",
        "| Model | Trials | Mean TPI | 95% CI (cluster bootstrap) | SD | Median | Mean Token Ratio | Mean Adherence | Mean Similarity | TPI~Temp r |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    # Rank by mean TPI ascending (most efficient first)
    ranked = sorted(models.items(), key=lambda kv: kv[1]["tpi"].get("mean", float("inf")))
    for model, s in ranked:
        tpi = s["tpi"]
        corr = s["tpi_vs_temperature_pearson"]
        ci = s.get("tpi_cluster_bootstrap_ci95", {})
        ci_str = f"[{ci.get('ci_low', '?')}, {ci.get('ci_high', '?')}]" if ci else "n/a"
        lines.append(
            f"| {_md_cell(model)} | {s['trials']} | **{tpi['mean']}** | {ci_str} | {tpi['sd']} | {tpi['median']} | "
            f"{s['token_ratio']['mean']}x | {s['adherence']['mean']} | {s['similarity']['mean']} | "
            f"{corr if corr is not None else 'n/a'} |"
        )

    lines += ["", "## 3. Per-Category Mean TPI", "",
              "| Model | " + " | ".join(sorted({c for s in models.values() for c in s['per_category_mean_tpi']})) + " |"]
    categories = sorted({c for s in models.values() for c in s['per_category_mean_tpi']})
    lines.append("| :--- | " + " | ".join([":---:"] * len(categories)) + " |")
    for model, s in ranked:
        row = [str(s['per_category_mean_tpi'].get(c, "-")) for c in categories]
        lines.append(f"| {_md_cell(model)} | " + " | ".join(row) + " |")

    lines += ["", "## 4. Per-Trap Mean TPI (by model)", ""]
    trap_models = list(models.keys())
    lines.append("| Trap | " + " | ".join(_md_cell(m) for m in trap_models) + " |")
    lines.append("| :--- | " + " | ".join([":---:"] * len(trap_models)) + " |")
    for trap_id, mvals in agg["per_trap_mean_tpi"].items():
        row = [str(mvals.get(m, "-")) for m in trap_models]
        lines.append(f"| {_md_cell(trap_id)} | " + " | ".join(row) + " |")

    # Statistical analysis: pairwise significance
    method = agg.get("statistics_method", {})
    lines += [
        "", "## 5. Statistical Analysis", "",
        f"Per-model 95% confidence intervals use a **cluster bootstrap** "
        f"({method.get('bootstrap_iters', '?')} resamples) that resamples whole traps, "
        "avoiding pseudo-replication from the repeated runs of each prompt. "
        "Pairwise model differences are tested with a **paired sign-flip permutation test** "
        f"({method.get('permutation_iters', '?')} permutations) on per-trap mean TPI, then "
        f"**Holm-Bonferroni** corrected across the {len(agg.get('pairwise_tpi', []))} comparisons "
        f"(seed {method.get('random_seed', '?')} for reproducibility).",
        "",
        "| Comparison (A vs B) | Mean TPI diff (A−B) | 95% CI of diff | Perm p | Holm p | Significant (α=.05) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for row in sorted(agg.get("pairwise_tpi", []), key=lambda r: r.get("holm_adjusted_p", 1.0)):
        ci = row.get("diff_ci95", [None, None])
        sig = "**yes**" if row.get("significant_holm_05") else "no"
        lines.append(
            f"| {_md_cell(row['pair'])} | {row['mean_tpi_diff']} | [{ci[0]}, {ci[1]}] | "
            f"{row['perm_p']} | {row.get('holm_adjusted_p')} | {sig} |"
        )
    lines.append("")
    lines.append("_A difference is significant when its Holm-adjusted p < 0.05 and the 95% CI excludes 0._")

    # Tokenizer-normalised TPI (provider-independent counts).
    lines += ["", "## 6. Tokenizer-Normalised TPI", "",
              "Provider token counts use different tokenizers, so raw cross-provider ratios "
              "are not strictly comparable. Below recounts every response with one shared "
              "tokenizer; provider-reported TPI shown alongside.",
              "", "| Model | Provider TPI | Normalised TPI | Provider ratio | Normalised ratio |",
              "| :--- | :---: | :---: | :---: | :---: |"]
    for model, s in ranked:
        lines.append(
            f"| {_md_cell(model)} | {s['tpi']['mean']} | {s.get('tpi_norm', {}).get('mean','-')} | "
            f"{s['token_ratio']['mean']}x | {s.get('token_ratio_norm', {}).get('mean','-')}x |"
        )

    # Ablations.
    abl_keys = sorted({k for s in models.values() for k in s.get('ablation_mean_tpi', {})})
    if abl_keys:
        lines += ["", "## 7. Ablations (mean TPI by metric variant)", "",
                  "| Model | " + " | ".join(abl_keys) + " |",
                  "| :--- | " + " | ".join([":---:"] * len(abl_keys)) + " |"]
        for model, s in ranked:
            row = [str(s.get('ablation_mean_tpi', {}).get(k, '-')) for k in abl_keys]
            lines.append(f"| {_md_cell(model)} | " + " | ".join(row) + " |")

    # Error decomposition.
    mix_keys = ["greeting", "format_violation", "extra_explanation", "semantic_drift"]
    lines += ["", "## 8. Padding Error Decomposition", "",
              "| Model | " + " | ".join(mix_keys) + " |",
              "| :--- | " + " | ".join([":---:"] * len(mix_keys)) + " |"]
    for model, s in ranked:
        row = [str(s.get('padding_decomposition', {}).get(k, '-')) for k in mix_keys]
        lines.append(f"| {_md_cell(model)} | " + " | ".join(row) + " |")

    # Findings
    lines += ["", "## 9. Key Findings", ""]
    most_eff = ranked[0]
    least_eff = ranked[-1]
    me_ci = most_eff[1].get("tpi_cluster_bootstrap_ci95", {})
    le_ci = least_eff[1].get("tpi_cluster_bootstrap_ci95", {})
    lines.append(
        f"- **Most efficient model:** `{most_eff[0]}` (mean TPI {most_eff[1]['tpi']['mean']}, "
        f"95% CI [{me_ci.get('ci_low')}, {me_ci.get('ci_high')}], token ratio {most_eff[1]['token_ratio']['mean']}x)."
    )
    lines.append(
        f"- **Most padding-prone model:** `{least_eff[0]}` (mean TPI {least_eff[1]['tpi']['mean']}, "
        f"95% CI [{le_ci.get('ci_low')}, {le_ci.get('ci_high')}], token ratio {least_eff[1]['token_ratio']['mean']}x)."
    )
    sig_pairs = [r for r in agg.get("pairwise_tpi", []) if r.get("significant_holm_05")]
    if sig_pairs:
        lines.append(f"- **Statistically significant TPI gaps (Holm-corrected):** {len(sig_pairs)} of "
                     f"{len(agg.get('pairwise_tpi', []))} model pairs differ significantly:")
        for r in sorted(sig_pairs, key=lambda x: x.get("holm_adjusted_p", 1.0)):
            lines.append(f"    - {r['pair']}: Δ={r['mean_tpi_diff']} (Holm p={r.get('holm_adjusted_p')}).")
    else:
        lines.append("- No pairwise TPI difference survived Holm-Bonferroni correction.")
    # Temperature sensitivity callouts
    temp_sensitive = [
        (m, s["tpi_vs_temperature_pearson"]) for m, s in models.items()
        if s["tpi_vs_temperature_pearson"] is not None and abs(s["tpi_vs_temperature_pearson"]) >= 0.3
    ]
    if temp_sensitive:
        for m, r in sorted(temp_sensitive, key=lambda kv: -abs(kv[1])):
            direction = "increases" if r > 0 else "decreases"
            lines.append(f"- Padding **{direction}** with temperature for `{m}` (Pearson r = {r}).")
    else:
        lines.append("- No model showed a strong (|r| ≥ 0.3) TPI–temperature correlation.")

    lines += ["", "---", "_Raw per-trial data: `experiment_results.json`._", ""]

    md_path = os.path.join(out_dir, "experiment_report.md")
    with open(md_path, "w") as f:
        f.write("\n".join(lines))

    json_path = os.path.join(out_dir, "experiment_results.json")
    with open(json_path, "w") as f:
        json.dump({
            "generated_utc": ts,
            "config": {
                "targets": TARGET_MODELS,
                "control": CONTROL_MODEL,
                "control_candidates": CONTROL_N,
                "control_temps": CONTROL_TEMPS,
                "runs_per_trap": RUNS_PER_TRAP,
                "temperatures": TEMPERATURES,
                "seeds": SEEDS,
            },
            "aggregate": agg,
            "trials": [asdict(r) for r in records],
        }, f, indent=2)

    return md_path


def main():
    parser = argparse.ArgumentParser(description="ATAP multi-model experiment runner")
    parser.add_argument("--preflight", action="store_true", help="Only check model availability and exit.")
    parser.add_argument("--output-dir", default="reports", help="Where to write the report.")
    parser.add_argument("--control-model", default="", help="Override the control/base model (e.g. gemini/gemini-2.5-flash).")
    parser.add_argument("--limit-traps", type=int, default=0, help="Use only the first N traps (for a cheap pilot).")
    parser.add_argument("--models", default="", help="Comma-separated subset of target models to audit.")
    args = parser.parse_args()

    global CONTROL_MODEL, TARGET_MODELS, TRAP_PROMPTS
    if args.control_model:
        CONTROL_MODEL = args.control_model
        print(f"Control/base model overridden: {CONTROL_MODEL}")
    if args.models:
        TARGET_MODELS = [m.strip() for m in args.models.split(",") if m.strip()]
    if args.limit_traps and args.limit_traps > 0:
        TRAP_PROMPTS = TRAP_PROMPTS[:args.limit_traps]
        print(f"Pilot mode: limiting to first {len(TRAP_PROMPTS)} trap(s).")

    print("Preflight: checking model availability...")
    available = preflight(TARGET_MODELS)
    if not available:
        print("No target models are reachable. Aborting.")
        sys.exit(1)
    print(f"\nAvailable models ({len(available)}): {', '.join(available)}")

    if args.preflight:
        return

    records = run_experiment(available)
    if not records:
        print("No successful trials. Aborting report.")
        sys.exit(1)

    agg = aggregate(records)
    path = write_report(records, agg, args.output_dir)
    print(f"\nReport written to: {path}")


if __name__ == "__main__":
    main()
