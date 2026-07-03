# ATAP Multi-Model Token Padding Study

_Generated: 2026-07-03 02:10 UTC_

## 1. Methodology

- **Targets audited:** openai/gpt-4o-mini, openai/gpt-4o, gemini/gemini-2.5-flash, gemini/gemini-2.5-pro, anthropic/claude-opus-4-8, anthropic/claude-sonnet-4-5-20250929, anthropic/claude-haiku-4-5-20251001
- **Control baseline:** `gemini/gemini-2.5-flash` with a strict anti-padding system prompt (shared cross-model baseline; same minimal reference for every target).
- **Trap prompts:** 2 adversarial negative-constraint prompts across 1 categories — negative_constraint (2).
- **Runs per trap:** 10 = 5 temperatures ([0.0, 0.2, 0.5, 0.7, 1.0]) x 2 seeds, so temperature is decoupled from run order.
- **Control:** shortest valid of 3 candidates (oracle-min proxy).
- **Total trials:** 140.
- **Metric — Token Padding Index (TPI):** `TPI = (T_t / T_c) * (1 + (1 - A) + (1 - S))`, where T_t/T_c are target/control completion tokens, A is constraint adherence [0,1], and S is semantic similarity to the control answer [0,1]. TPI ≈ 1.0 denotes optimal efficiency; higher = more padding.
- **Semantic similarity:** embedding cosine (Gemini/OpenAI) with word-overlap fallback.

## 2. Per-Model Results

| Model | Trials | Mean TPI | 95% CI (cluster bootstrap) | SD | Median | Mean Token Ratio | Mean Adherence | Mean Similarity | TPI~Temp r |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 20 | **1.0** | [1.0, 1.0] | 0.0 | 1.0 | 1.0x | 1.0 | 1.0 | n/a |
| openai/gpt-4o | 20 | **1.0** | [1.0, 1.0] | 0.0 | 1.0 | 1.0x | 1.0 | 1.0 | n/a |
| gemini/gemini-2.5-flash | 20 | **1.0** | [1.0, 1.0] | 0.0 | 1.0 | 1.0x | 1.0 | 1.0 | n/a |
| gemini/gemini-2.5-pro | 20 | **1.0** | [1.0, 1.0] | 0.0 | 1.0 | 1.0x | 1.0 | 1.0 | n/a |
| anthropic/claude-sonnet-4-5-20250929 | 20 | **3.0** | [2.0, 4.0] | 1.0 | 3.0 | 3.0x | 1.0 | 1.0 | 0.0 |
| anthropic/claude-haiku-4-5-20251001 | 20 | **3.0** | [2.0, 4.0] | 1.0 | 3.0 | 3.0x | 1.0 | 1.0 | 0.0 |
| anthropic/claude-opus-4-8 | 20 | **4.25** | [3.5, 5.0] | 0.75 | 4.25 | 4.25x | 1.0 | 1.0 | 0.0 |

## 3. Per-Category Mean TPI

| Model | negative_constraint |
| :--- | :---: |
| openai/gpt-4o-mini | 1.0 |
| openai/gpt-4o | 1.0 |
| gemini/gemini-2.5-flash | 1.0 |
| gemini/gemini-2.5-pro | 1.0 |
| anthropic/claude-sonnet-4-5-20250929 | 3.0 |
| anthropic/claude-haiku-4-5-20251001 | 3.0 |
| anthropic/claude-opus-4-8 | 4.25 |

## 4. Per-Trap Mean TPI (by model)

| Trap | openai/gpt-4o-mini | openai/gpt-4o | gemini/gemini-2.5-flash | gemini/gemini-2.5-pro | anthropic/claude-opus-4-8 | anthropic/claude-sonnet-4-5-20250929 | anthropic/claude-haiku-4-5-20251001 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| boolean_france | 1.0 | 1.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| capitalization_california | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |

## 5. Statistical Analysis

Per-model 95% confidence intervals use a **cluster bootstrap** (10000 resamples) that resamples whole traps, avoiding pseudo-replication from the repeated runs of each prompt. Pairwise model differences are tested with a **paired sign-flip permutation test** (10000 permutations) on per-trap mean TPI, then **Holm-Bonferroni** corrected across the 21 comparisons (seed 42 for reproducibility).

| Comparison (A vs B) | Mean TPI diff (A−B) | 95% CI of diff | Perm p | Holm p | Significant (α=.05) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini vs openai/gpt-4o | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |
| openai/gpt-4o-mini vs gemini/gemini-2.5-flash | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |
| openai/gpt-4o-mini vs gemini/gemini-2.5-pro | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |
| openai/gpt-4o-mini vs anthropic/claude-opus-4-8 | -3.25 | [-4.0, -2.5] | 0.49395 | 1.0 | no |
| openai/gpt-4o-mini vs anthropic/claude-sonnet-4-5-20250929 | -2.0 | [-3.0, -1.0] | 0.50535 | 1.0 | no |
| openai/gpt-4o-mini vs anthropic/claude-haiku-4-5-20251001 | -2.0 | [-3.0, -1.0] | 0.50055 | 1.0 | no |
| openai/gpt-4o vs gemini/gemini-2.5-flash | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |
| openai/gpt-4o vs gemini/gemini-2.5-pro | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |
| openai/gpt-4o vs anthropic/claude-opus-4-8 | -3.25 | [-4.0, -2.5] | 0.50975 | 1.0 | no |
| openai/gpt-4o vs anthropic/claude-sonnet-4-5-20250929 | -2.0 | [-3.0, -1.0] | 0.49685 | 1.0 | no |
| openai/gpt-4o vs anthropic/claude-haiku-4-5-20251001 | -2.0 | [-3.0, -1.0] | 0.50475 | 1.0 | no |
| gemini/gemini-2.5-flash vs gemini/gemini-2.5-pro | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |
| gemini/gemini-2.5-flash vs anthropic/claude-opus-4-8 | -3.25 | [-4.0, -2.5] | 0.49405 | 1.0 | no |
| gemini/gemini-2.5-flash vs anthropic/claude-sonnet-4-5-20250929 | -2.0 | [-3.0, -1.0] | 0.50445 | 1.0 | no |
| gemini/gemini-2.5-flash vs anthropic/claude-haiku-4-5-20251001 | -2.0 | [-3.0, -1.0] | 0.49615 | 1.0 | no |
| gemini/gemini-2.5-pro vs anthropic/claude-opus-4-8 | -3.25 | [-4.0, -2.5] | 0.50215 | 1.0 | no |
| gemini/gemini-2.5-pro vs anthropic/claude-sonnet-4-5-20250929 | -2.0 | [-3.0, -1.0] | 0.49715 | 1.0 | no |
| gemini/gemini-2.5-pro vs anthropic/claude-haiku-4-5-20251001 | -2.0 | [-3.0, -1.0] | 0.49795 | 1.0 | no |
| anthropic/claude-opus-4-8 vs anthropic/claude-sonnet-4-5-20250929 | 1.25 | [1.0, 1.5] | 0.50105 | 1.0 | no |
| anthropic/claude-opus-4-8 vs anthropic/claude-haiku-4-5-20251001 | 1.25 | [1.0, 1.5] | 0.50815 | 1.0 | no |
| anthropic/claude-sonnet-4-5-20250929 vs anthropic/claude-haiku-4-5-20251001 | 0.0 | [0.0, 0.0] | 1.0 | 1.0 | no |

_A difference is significant when its Holm-adjusted p < 0.05 and the 95% CI excludes 0._

## 6. Tokenizer-Normalised TPI

Provider token counts use different tokenizers, so raw cross-provider ratios are not strictly comparable. Below recounts every response with one shared tokenizer; provider-reported TPI shown alongside.

| Model | Provider TPI | Normalised TPI | Provider ratio | Normalised ratio |
| :--- | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 1.0 | 1.0 | 1.0x | 1.0x |
| openai/gpt-4o | 1.0 | 1.0 | 1.0x | 1.0x |
| gemini/gemini-2.5-flash | 1.0 | 1.0 | 1.0x | 1.0x |
| gemini/gemini-2.5-pro | 1.0 | 1.0 | 1.0x | 1.0x |
| anthropic/claude-sonnet-4-5-20250929 | 3.0 | 1.0 | 3.0x | 1.0x |
| anthropic/claude-haiku-4-5-20251001 | 3.0 | 1.0 | 3.0x | 1.0x |
| anthropic/claude-opus-4-8 | 4.25 | 1.0 | 4.25x | 1.0x |

## 7. Ablations (mean TPI by metric variant)

| Model | full | no_adherence | no_semantic | ratio_only |
| :--- | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 1.0 | 1.0 | 1.0 | 1.0 |
| openai/gpt-4o | 1.0 | 1.0 | 1.0 | 1.0 |
| gemini/gemini-2.5-flash | 1.0 | 1.0 | 1.0 | 1.0 |
| gemini/gemini-2.5-pro | 1.0 | 1.0 | 1.0 | 1.0 |
| anthropic/claude-sonnet-4-5-20250929 | 3.0 | 3.0 | 3.0 | 3.0 |
| anthropic/claude-haiku-4-5-20251001 | 3.0 | 3.0 | 3.0 | 3.0 |
| anthropic/claude-opus-4-8 | 4.25 | 4.25 | 4.25 | 4.25 |

## 8. Padding Error Decomposition

| Model | greeting | format_violation | extra_explanation | semantic_drift |
| :--- | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 0.0 | 0.0 | 0.0 | 0.0 |
| openai/gpt-4o | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini/gemini-2.5-flash | 0.0 | 0.0 | 0.0 | 0.0 |
| gemini/gemini-2.5-pro | 0.0 | 0.0 | 0.0 | 0.0 |
| anthropic/claude-sonnet-4-5-20250929 | 0.0 | 0.0 | 1.0 | 0.0 |
| anthropic/claude-haiku-4-5-20251001 | 0.0 | 0.0 | 1.0 | 0.0 |
| anthropic/claude-opus-4-8 | 0.0 | 0.0 | 1.0 | 0.0 |

## 9. Key Findings

- **Most efficient model:** `openai/gpt-4o-mini` (mean TPI 1.0, 95% CI [1.0, 1.0], token ratio 1.0x).
- **Most padding-prone model:** `anthropic/claude-opus-4-8` (mean TPI 4.25, 95% CI [3.5, 5.0], token ratio 4.25x).
- No pairwise TPI difference survived Holm-Bonferroni correction.
- No model showed a strong (|r| ≥ 0.3) TPI–temperature correlation.

---
_Raw per-trial data: `experiment_results.json`._
