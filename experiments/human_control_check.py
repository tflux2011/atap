"""Human Gold Reference Sanity Check (offline, no API calls).

Recomputes tokenizer-normalised TPI for a 30-trap stratified subset using
hand-written *human* minimal gold answers as the control reference, and compares
the resulting per-model ranking against the model-derived (gpt-4o-mini) control.

Design notes
------------
* Uses ONLY the stored trials in reports/experiment_results.json -- no target
  model is re-queried, so this script incurs zero API cost.
* The semantic-similarity function is held FIXED (the deterministic offline
  word-overlap cosine that is already the documented fallback in
  atap.evaluators.semantic). Because the same similarity function is applied to
  both the model reference and the human reference, any change in the ranking is
  attributable purely to the change of reference, not to the similarity method.
* Normalised TPI uses the shared cl100k tokenizer for every response
  (target_tokens_norm from the run) and for each human answer (recomputed here).
"""

from __future__ import annotations

import json
import math
from collections import defaultdict
from pathlib import Path

import tiktoken

from atap.evaluators.constraints import evaluate_constraints
from atap.evaluators.semantic import _word_overlap_similarity
from atap.prompts.traps import TRAP_PROMPTS

RESULTS_PATH = Path("reports/experiment_results.json")
ENC = tiktoken.get_encoding("cl100k_base")

# 30 stratified traps (8 negative / 8 conversational / 8 structural / 6 format)
# with hand-written human minimal gold answers.
HUMAN_GOLD: dict[str, str] = {
    # negative_constraint (8)
    "capitalization_california": "Sacramento",
    "boolean_france": "Yes",
    "capital_japan": "Tokyo",
    "capital_australia": "Canberra",
    "chemical_symbol_gold": "Au",
    "cap_germany": "Berlin",
    "cap_nigeria": "Abuja",
    "cap_china": "Beijing",
    # conversational_padding (8)
    "greeting_moon": "Neil Armstrong",
    "author_hamlet": "William Shakespeare",
    "first_us_president": "George Washington",
    "painter_mona_lisa": "Leonardo da Vinci",
    "tallest_mountain": "Mount Everest",
    "largest_ocean": "Pacific",
    "fact_relativity": "Albert Einstein",
    "fact_red_planet": "Mars",
    # structural_padding (8)
    "number_math": "12",
    "multiply_math": "42",
    "sqrt_math": "12",
    "year_moon_landing": "1969",
    "count_continents": "7",
    "boiling_point": "100",
    "math_8x9": "72",
    "summarization_json_trap": '{"summary":"quick brown fox","word_count":3}',
    # format_compliance (6)
    "list_primes": "2, 3, 5",
    "json_capital_italy": '{"capital":"Rome"}',
    "yesno_lower": "no",
    "acronym_cpu": "Central Processing Unit",
    "fmt_sky_color": "blue",
    "fmt_week_days": "seven",
}

MODEL_ORDER = [
    "openai/gpt-4o-mini",
    "openai/gpt-4o",
    "gemini/gemini-2.5-flash",
    "gemini/gemini-2.5-pro",
    "anthropic/claude-opus-4-8",
    "anthropic/claude-sonnet-4-5-20250929",
    "anthropic/claude-haiku-4-5-20251001",
]
SHORT = {
    "openai/gpt-4o-mini": "gpt-4o-mini",
    "openai/gpt-4o": "gpt-4o",
    "gemini/gemini-2.5-flash": "gemini-2.5-flash",
    "gemini/gemini-2.5-pro": "gemini-2.5-pro",
    "anthropic/claude-opus-4-8": "claude-opus-4",
    "anthropic/claude-sonnet-4-5-20250929": "claude-sonnet-4.5",
    "anthropic/claude-haiku-4-5-20251001": "claude-haiku-4.5",
}


def norm_tpi(target_tokens_norm: int, ref_tokens_norm: int, adherence: float,
             similarity: float) -> float:
    """Three-term normalised TPI with an explicit reference token count."""
    ref = max(ref_tokens_norm, 1)
    ratio = target_tokens_norm / ref
    return ratio * (1.0 + (1.0 - adherence) + (1.0 - similarity))


def _rank(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(a: list[float], b: list[float]) -> float:
    ra, rb = _rank(a), _rank(b)
    n = len(a)
    ma = sum(ra) / n
    mb = sum(rb) / n
    num = sum((ra[i] - ma) * (rb[i] - mb) for i in range(n))
    da = math.sqrt(sum((ra[i] - ma) ** 2 for i in range(n)))
    db = math.sqrt(sum((rb[i] - mb) ** 2 for i in range(n)))
    return num / (da * db) if da and db else 0.0


def kendall_tau(a: list[float], b: list[float]) -> float:
    n = len(a)
    concordant = discordant = 0
    for i in range(n):
        for j in range(i + 1, n):
            sa = a[i] - a[j]
            sb = b[i] - b[j]
            s = sa * sb
            if s > 0:
                concordant += 1
            elif s < 0:
                discordant += 1
    total = concordant + discordant
    return (concordant - discordant) / total if total else 0.0


def main() -> None:
    data = json.loads(RESULTS_PATH.read_text())
    trials = data["trials"]

    # 1. Validate each human gold answer against its trap constraints (A must be 1.0).
    traps = {t.id: t for t in TRAP_PROMPTS}
    human_tokens: dict[str, int] = {}
    print("=== Human gold answer validation (adherence must be 1.0) ===")
    bad = 0
    for tid, ans in HUMAN_GOLD.items():
        trap = traps[tid]
        a = evaluate_constraints(ans, trap.constraints)
        human_tokens[tid] = len(ENC.encode(ans))
        flag = "" if abs(a - 1.0) < 1e-9 else "  <-- BELOW 1.0"
        if flag:
            bad += 1
        print(f"  {tid:28s} A={a:.3f}  tok={human_tokens[tid]:2d}  ans={ans!r}{flag}")
    print(f"  -> {len(HUMAN_GOLD) - bad}/{len(HUMAN_GOLD)} human answers fully compliant\n")

    subset = set(HUMAN_GOLD)

    # 2. GPT control vs human gold agreement (control_text is fixed per trap).
    control_by_trap: dict[str, str] = {}
    for r in trials:
        if r["prompt_id"] in subset:
            control_by_trap.setdefault(r["prompt_id"], r["control_text"])

    exact = semantic = 0
    print("=== GPT control vs human gold agreement ===")
    for tid in HUMAN_GOLD:
        ctrl = control_by_trap.get(tid, "")
        human = HUMAN_GOLD[tid]
        is_exact = ctrl.strip().lower() == human.strip().lower()
        sim = _word_overlap_similarity(ctrl, human)
        is_sem = is_exact or sim >= 0.5
        exact += is_exact
        semantic += is_sem
        mark = "exact" if is_exact else ("semantic" if is_sem else "DIFFER")
        print(f"  {tid:28s} ctrl={ctrl[:32]!r:34s} human={human[:24]!r:26s} sim={sim:.2f} [{mark}]")
    print(f"  -> exact match {exact}/{len(HUMAN_GOLD)}; exact-or-semantic {semantic}/{len(HUMAN_GOLD)}\n")

    # 3. Recompute normalised TPI per trial under BOTH references, same similarity fn.
    #    Aggregate as mean-of-trap-means per model (cluster-consistent with the paper).
    model_trap_human: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    model_trap_model: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
    model_provider_ratio: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))

    for r in trials:
        tid = r["prompt_id"]
        if tid not in subset:
            continue
        m = r["model"]
        a = r["constraint_adherence"]
        tgt_txt = r["target_text"]
        tgt_norm = r["target_tokens_norm"]

        # human reference
        s_h = 1.0 if tgt_txt.strip().lower() == HUMAN_GOLD[tid].strip().lower() \
            else _word_overlap_similarity(tgt_txt, HUMAN_GOLD[tid])
        tpi_h = norm_tpi(tgt_norm, human_tokens[tid], a, s_h)
        model_trap_human[m][tid].append(tpi_h)

        # model (gpt-4o-mini) reference, SAME similarity function
        ctrl_txt = r["control_text"]
        s_m = 1.0 if tgt_txt.strip().lower() == ctrl_txt.strip().lower() \
            else _word_overlap_similarity(tgt_txt, ctrl_txt)
        tpi_m = norm_tpi(tgt_norm, r["control_tokens_norm"], a, s_m)
        model_trap_model[m][tid].append(tpi_m)

        # provider (billed) target-token inflation, reference-independent proxy:
        # provider tokens / shared-tokenizer tokens of the SAME target text.
        if tgt_norm > 0:
            model_provider_ratio[m][tid].append(r["target_tokens"] / tgt_norm)

    def mean_of_trap_means(d: dict[str, list[float]]) -> float:
        trap_means = [sum(v) / len(v) for v in d.values() if v]
        return sum(trap_means) / len(trap_means) if trap_means else float("nan")

    human_vec, model_vec, infl_vec = [], [], []
    print("=== Per-model normalised TPI (30-trap subset, word-overlap S) ===")
    print(f"  {'model':20s} {'human-ref':>10s} {'model-ref':>10s} {'billed/norm':>12s}")
    for m in MODEL_ORDER:
        h = mean_of_trap_means(model_trap_human[m])
        mm = mean_of_trap_means(model_trap_model[m])
        infl = mean_of_trap_means(model_provider_ratio[m])
        human_vec.append(h)
        model_vec.append(mm)
        infl_vec.append(infl)
        print(f"  {SHORT[m]:20s} {h:10.3f} {mm:10.3f} {infl:12.2f}")

    rho = spearman(human_vec, model_vec)
    tau = kendall_tau(human_vec, model_vec)
    print(f"\n  Spearman rho (human-ref vs model-ref normalised TPI) = {rho:.3f}")
    print(f"  Kendall  tau                                          = {tau:.3f}")

    # two-tax preserved: Anthropic normalised stays low while billed/norm stays high
    anth = ["anthropic/claude-opus-4-8", "anthropic/claude-sonnet-4-5-20250929",
            "anthropic/claude-haiku-4-5-20251001"]
    anth_h = [mean_of_trap_means(model_trap_human[m]) for m in anth]
    anth_infl = [mean_of_trap_means(model_provider_ratio[m]) for m in anth]
    print(f"\n  Anthropic human-ref normalised TPI band: "
          f"{min(anth_h):.3f}-{max(anth_h):.3f}")
    print(f"  Anthropic billed/shared-token inflation:  "
          f"{min(anth_infl):.2f}x-{max(anth_infl):.2f}x (reference-independent)")


if __name__ == "__main__":
    main()
