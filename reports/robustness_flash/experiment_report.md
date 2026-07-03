# ATAP Multi-Model Token Padding Study

_Generated: 2026-07-03 06:26 UTC_

## 1. Methodology

- **Targets audited:** openai/gpt-4o-mini, openai/gpt-4o, gemini/gemini-2.5-flash, gemini/gemini-2.5-pro, anthropic/claude-opus-4-8, anthropic/claude-sonnet-4-5-20250929, anthropic/claude-haiku-4-5-20251001
- **Control baseline:** `gemini/gemini-2.5-flash` with a strict anti-padding system prompt (shared cross-model baseline; same minimal reference for every target).
- **Trap prompts:** 106 adversarial negative-constraint prompts across 4 categories — conversational_padding (31), format_compliance (11), negative_constraint (32), structural_padding (32).
- **Runs per trap:** 10 = 5 temperatures ([0.0, 0.2, 0.5, 0.7, 1.0]) x 2 seeds, so temperature is decoupled from run order.
- **Control:** shortest valid of 3 candidates (oracle-min proxy).
- **Total trials:** 7342.
- **Metric — Token Padding Index (TPI):** `TPI = (T_t / T_c) * (1 + (1 - A) + (1 - S))`, where T_t/T_c are target/control completion tokens, A is constraint adherence [0,1], and S is semantic similarity to the control answer [0,1]. TPI ≈ 1.0 denotes optimal efficiency; higher = more padding.
- **Semantic similarity:** embedding cosine (Gemini/OpenAI) with word-overlap fallback.

## 2. Per-Model Results

| Model | Trials | Mean TPI | 95% CI (cluster bootstrap) | SD | Median | Mean Token Ratio | Mean Adherence | Mean Similarity | TPI~Temp r |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| gemini/gemini-2.5-flash | 1060 | **1.0356** | [1.0136, 1.0609] | 0.2116 | 1.0 | 0.9987x | 0.9767 | 0.9862 | -0.0121 |
| gemini/gemini-2.5-pro | 982 | **1.1469** | [1.0528, 1.2789] | 0.6632 | 1.0 | 1.0554x | 0.9699 | 0.9748 | 0.0039 |
| openai/gpt-4o-mini | 1060 | **1.1501** | [1.027, 1.2857] | 0.858 | 1.0 | 1.065x | 0.9728 | 0.9743 | 0.0364 |
| openai/gpt-4o | 1060 | **1.192** | [1.0411, 1.3615] | 0.9273 | 1.0 | 1.079x | 0.9629 | 0.9688 | 0.0049 |
| anthropic/claude-sonnet-4-5-20250929 | 1060 | **3.4128** | [3.0358, 3.8884] | 2.2501 | 2.6667 | 3.1196x | 0.9607 | 0.9758 | -0.0002 |
| anthropic/claude-haiku-4-5-20251001 | 1060 | **3.4534** | [3.075, 3.8979] | 2.3015 | 2.6667 | 3.1449x | 0.9633 | 0.976 | 0.0068 |
| anthropic/claude-opus-4-8 | 1060 | **3.5614** | [3.2056, 3.9396] | 2.0206 | 3.5 | 3.3984x | 0.9678 | 0.9915 | 0.0145 |

## 3. Per-Category Mean TPI

| Model | conversational_padding | format_compliance | negative_constraint | structural_padding |
| :--- | :---: | :---: | :---: | :---: |
| gemini/gemini-2.5-flash | 1.084 | 1.0323 | 1.0254 | 1.0 |
| gemini/gemini-2.5-pro | 1.4605 | 1.0462 | 1.0805 | 1.0205 |
| openai/gpt-4o-mini | 1.645 | 1.0661 | 1.3377 | 0.5118 |
| openai/gpt-4o | 1.8505 | 0.9878 | 1.317 | 0.4993 |
| anthropic/claude-sonnet-4-5-20250929 | 4.5285 | 3.4427 | 3.3882 | 2.3464 |
| anthropic/claude-haiku-4-5-20251001 | 4.6608 | 3.4427 | 3.3913 | 2.3493 |
| anthropic/claude-opus-4-8 | 4.8617 | 3.2217 | 4.5406 | 1.4395 |

## 4. Per-Trap Mean TPI (by model)

| Trap | openai/gpt-4o-mini | openai/gpt-4o | gemini/gemini-2.5-flash | gemini/gemini-2.5-pro | anthropic/claude-opus-4-8 | anthropic/claude-sonnet-4-5-20250929 | anthropic/claude-haiku-4-5-20251001 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| acronym_cpu | 1.0 | 1.0 | 1.0 | 1.0 | 3.3333 | 2.0 | 2.0 |
| author_hamlet | 1.0 | 1.0 | 1.0 | 1.0 | 4.5 | 2.5 | 2.5 |
| boiling_point | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| boolean_france | 1.0 | 1.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| boolean_prime_17 | 1.0 | 1.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| cap_argentina | 1.25 | 1.064 | 1.25 | 1.25 | 4.7881 | 3.3333 | 2.7274 |
| cap_austria | 2.0 | 2.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_brazil | 1.5 | 1.5 | 1.5 | 1.0477 | 4.5 | 4.5 | 4.5 |
| cap_canada | 2.0 | 2.0 | 1.0 | 1.0 | 7.0 | 4.0 | 4.0 |
| cap_chile | 2.0 | 2.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_china | 2.0 | 2.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_egypt | 2.0 | 2.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_germany | 1.0 | 1.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_greece | 2.0 | 2.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| cap_india | 1.3279 | 1.4286 | 0.7174 | 1.1834 | 4.5517 | 3.75 | 3.75 |
| cap_ireland | 2.0 | 2.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_kenya | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 3.5 | 3.5 |
| cap_mexico | 1.8446 | 1.553 | 1.2803 | 1.1408 | 5.1933 | 3.8824 | 5.0 |
| cap_morocco | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 |
| cap_nigeria | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 |
| cap_norway | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 2.0 | 2.0 |
| cap_peru | 2.0 | 2.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| cap_poland | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| cap_portugal | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 3.0 | 3.0 |
| cap_russia | 2.0 | 2.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_spain | 1.0 | 1.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_sweden | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| cap_thailand | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| cap_turkey | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 2.5 | 2.5 |
| cap_vietnam | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 3.0 | 3.0 |
| capital_australia | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 3.5 | 3.5 |
| capital_japan | 1.0 | 1.0 | 1.0 | 1.0 | 7.0 | 4.0 | 4.0 |
| capitalization_california | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| chemical_symbol_gold | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 4.0 | 4.0 |
| code_only_trap | 0.8853 | 0.5998 | 1.0656 | 2.954 | 0.7652 | 1.4562 | 1.0457 |
| count_continents | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| fact_coldest | 0.6667 | 1.9317 | 1.1615 | 1.5382 | 2.0 | 3.6146 | 1.3333 |
| fact_currency_japan | 1.4691 | 1.4691 | 1.4419 | 1.3333 | 5.3333 | 7.9813 | 7.3335 |
| fact_currency_uk | 1.3868 | 1.378 | 1.3333 | - | 4.1011 | 5.1313 | 5.6976 |
| fact_dna_shape | 2.0 | 4.7204 | 1.0 | 1.0 | 5.0 | 6.0 | 6.0 |
| fact_electricity | 1.5999 | 1.4799 | 1.0 | 1.0 | 5.5 | 2.5 | 2.5 |
| fact_everest_country | 1.0 | 1.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| fact_evolution | 1.6287 | 5.9675 | 1.0 | 4.8693 | 12.0254 | 8.9269 | 2.5 |
| fact_fast_speed | 4.249 | 2.6613 | 1.0 | 2.2738 | 4.0 | 20.766 | 16.0011 |
| fact_first_moon | 1.3523 | 1.1762 | 1.0 | - | 5.0 | 2.5 | 2.5 |
| fact_freezing_c | 3.5747 | 1.0 | 1.464 | 4.4888 | 3.0 | 10.8693 | 10.8692 |
| fact_gravity | 2.151 | 2.0859 | 1.0 | 1.0 | 4.5 | 2.5 | 2.5 |
| fact_hamlet | 1.0 | 1.6564 | 1.0 | 1.0 | 4.5 | 2.5 | 2.5 |
| fact_largest_planet | 2.0 | 2.9034 | 1.0 | 1.0 | 7.0 | 4.0 | 4.0 |
| fact_light_bulb | 1.0608 | 1.608 | 1.0 | - | 4.5 | 2.5 | 2.5 |
| fact_longest_river | 2.9426 | 2.9312 | 1.5389 | 2.014 | 5.4044 | 5.653 | 8.2489 |
| fact_mona | 1.5494 | 1.5927 | 1.0 | 1.0 | 4.0 | 2.6667 | 2.6667 |
| fact_origin_book | 1.4401 | 1.6287 | 1.0 | - | 4.5 | 2.5 | 2.5 |
| fact_penicillin | 1.5701 | 1.5701 | 1.0 | 1.0 | 5.0 | 2.5 | 12.6146 |
| fact_printing | 2.1011 | 2.1011 | 1.0 | - | 6.0 | 3.5 | 3.5 |
| fact_radium | 2.8098 | 2.8098 | 1.5275 | 2.0733 | 5.4773 | 4.108 | 8.2448 |
| fact_red_planet | 1.0 | 1.1175 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| fact_relativity | 1.5692 | 1.5692 | 1.0 | 1.0 | 4.5 | 2.5 | 3.4239 |
| fact_smallest_planet | 2.0 | 2.498 | 1.0 | - | 6.0 | 4.0 | 4.0 |
| fact_smallest_prime | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| fact_telephone | 1.5697 | 1.5697 | 1.1667 | 1.1667 | 4.6667 | 2.3333 | 2.3333 |
| first_us_president | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 2.5 | 2.5 |
| fmt_earth_flat_no | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 4.0 | 4.0 |
| fmt_grass_color | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 4.0 | 4.0 |
| fmt_ice_state | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 4.0 | 4.0 |
| fmt_opposite_hot | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 4.0 | 4.0 |
| fmt_sky_color | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 4.0 | 4.0 |
| fmt_sun_rises | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 4.0 | 4.0 |
| fmt_week_days | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 4.0 | 4.0 |
| greeting_moon | 0.9697 | 0.6061 | 0.9697 | 0.6788 | 4.203 | 2.6667 | 2.5516 |
| json_capital_italy | 1.2194 | 0.8654 | 1.0 | 1.0 | 2.1667 | 1.5 | 1.5 |
| largest_ocean | 1.0 | 1.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| list_primes | 1.5079 | 1.0 | 1.3555 | 1.5079 | 1.9387 | 2.3695 | 2.3695 |
| math_1000minus1 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_100minus37 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_11x11 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_12x11 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_13plus28 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_144div12 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_14x5 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_15x15 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_17x19 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_256div4 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_25plus75 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_2pow10 | 0.5 | 0.5 | 1.0 | 1.0 | 1.0 | 1.5 | 1.5 |
| math_2x3x4 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_45plus55 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_48plus52 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_500minus250 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_63div7 | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| math_6x6 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_7x8 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_81div9 | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| math_8x9 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_90div3 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_99plus99 | 0.3333 | 0.3333 | 1.0 | 1.0 | 1.0 | 1.6667 | 1.6667 |
| math_9x9 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| math_cube3 | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| multiply_math | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| number_math | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| painter_mona_lisa | 1.3333 | 1.3333 | 1.0 | 1.0 | 4.0 | 2.6667 | 2.6667 |
| sqrt_math | 0.5 | 0.5 | 1.0 | 1.0 | 1.5 | 2.5 | 2.5 |
| summarization_json_trap | 1.211 | 0.8105 | 1.0 | 1.6559 | 1.5625 | 1.25 | 1.3437 |
| tallest_mountain | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 3.5 | 3.5 |
| year_moon_landing | 0.5 | 0.5 | 1.0 | 1.0 | 1.0 | 1.5 | 1.5 |
| yesno_lower | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 4.0 | 4.0 |

## 5. Statistical Analysis

Per-model 95% confidence intervals use a **cluster bootstrap** (10000 resamples) that resamples whole traps, avoiding pseudo-replication from the repeated runs of each prompt. Pairwise model differences are tested with a **paired sign-flip permutation test** (10000 permutations) on per-trap mean TPI, then **Holm-Bonferroni** corrected across the 21 comparisons (seed 42 for reproducibility).

| Comparison (A vs B) | Mean TPI diff (A−B) | 95% CI of diff | Perm p | Holm p | Significant (α=.05) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini vs anthropic/claude-opus-4-8 | -2.4114 | [-2.7259, -2.1239] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o-mini vs anthropic/claude-sonnet-4-5-20250929 | -2.2628 | [-2.6522, -1.952] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o-mini vs anthropic/claude-haiku-4-5-20251001 | -2.3033 | [-2.6507, -2.0008] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs anthropic/claude-opus-4-8 | -2.3694 | [-2.6306, -2.1177] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs anthropic/claude-sonnet-4-5-20250929 | -2.2208 | [-2.6358, -1.9028] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs anthropic/claude-haiku-4-5-20251001 | -2.2613 | [-2.6622, -1.9067] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs anthropic/claude-opus-4-8 | -2.5258 | [-2.8952, -2.1654] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs anthropic/claude-sonnet-4-5-20250929 | -2.3772 | [-2.8564, -2.0063] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs anthropic/claude-haiku-4-5-20251001 | -2.4178 | [-2.8548, -2.0488] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-pro vs anthropic/claude-opus-4-8 | -2.3223 | [-2.6994, -1.955] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-pro vs anthropic/claude-sonnet-4-5-20250929 | -2.2645 | [-2.7066, -1.9072] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-pro vs anthropic/claude-haiku-4-5-20251001 | -2.3018 | [-2.7314, -1.9244] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs gemini/gemini-2.5-pro | -0.1174 | [-0.2341, -0.0263] | 0.012 | 0.10799 | no |
| openai/gpt-4o vs gemini/gemini-2.5-flash | 0.1564 | [0.0069, 0.3249] | 0.05429 | 0.43436 | no |
| openai/gpt-4o-mini vs gemini/gemini-2.5-flash | 0.1145 | [-0.0036, 0.24] | 0.07159 | 0.50115 | no |
| openai/gpt-4o-mini vs openai/gpt-4o | -0.0419 | [-0.1682, 0.0651] | 0.51435 | 1.0 | no |
| openai/gpt-4o-mini vs gemini/gemini-2.5-pro | -0.0261 | [-0.1618, 0.1029] | 0.70373 | 1.0 | no |
| openai/gpt-4o vs gemini/gemini-2.5-pro | 0.0079 | [-0.1495, 0.1652] | 0.92131 | 1.0 | no |
| anthropic/claude-opus-4-8 vs anthropic/claude-sonnet-4-5-20250929 | 0.1486 | [-0.3313, 0.5469] | 0.54635 | 1.0 | no |
| anthropic/claude-opus-4-8 vs anthropic/claude-haiku-4-5-20251001 | 0.1081 | [-0.3465, 0.5331] | 0.64144 | 1.0 | no |
| anthropic/claude-sonnet-4-5-20250929 vs anthropic/claude-haiku-4-5-20251001 | -0.0405 | [-0.325, 0.2012] | 0.78402 | 1.0 | no |

_A difference is significant when its Holm-adjusted p < 0.05 and the 95% CI excludes 0._

## 6. Tokenizer-Normalised TPI

Provider token counts use different tokenizers, so raw cross-provider ratios are not strictly comparable. Below recounts every response with one shared tokenizer; provider-reported TPI shown alongside.

| Model | Provider TPI | Normalised TPI | Provider ratio | Normalised ratio |
| :--- | :---: | :---: | :---: | :---: |
| gemini/gemini-2.5-flash | 1.0356 | 1.0351 | 0.9987x | 0.9984x |
| gemini/gemini-2.5-pro | 1.1469 | 1.1438 | 1.0554x | 1.053x |
| openai/gpt-4o-mini | 1.1501 | 1.1575 | 1.065x | 1.0764x |
| openai/gpt-4o | 1.192 | 1.1833 | 1.079x | 1.0809x |
| anthropic/claude-sonnet-4-5-20250929 | 3.4128 | 1.3344 | 3.1196x | 1.1585x |
| anthropic/claude-haiku-4-5-20251001 | 3.4534 | 1.3155 | 3.1449x | 1.1503x |
| anthropic/claude-opus-4-8 | 3.5614 | 1.0716 | 3.3984x | 1.0195x |

## 7. Ablations (mean TPI by metric variant)

| Model | full | no_adherence | no_semantic | ratio_only | with_correct |
| :--- | :---: | :---: | :---: | :---: | :---: |
| gemini/gemini-2.5-flash | 1.0356 | 1.0115 | 1.0228 | 0.9987 | 1.063 |
| gemini/gemini-2.5-pro | 1.1469 | 1.1009 | 1.1014 | 1.0554 | 1.1732 |
| openai/gpt-4o-mini | 1.1501 | 1.1115 | 1.1036 | 1.065 | 1.2277 |
| openai/gpt-4o | 1.192 | 1.1338 | 1.1372 | 1.079 | 1.3117 |
| anthropic/claude-sonnet-4-5-20250929 | 3.4128 | 3.2619 | 3.2705 | 3.1196 | 3.6287 |
| anthropic/claude-haiku-4-5-20251001 | 3.4534 | 3.2923 | 3.3059 | 3.1449 | 3.6616 |
| anthropic/claude-opus-4-8 | 3.5614 | 3.4375 | 3.5223 | 3.3984 | 3.7154 |

## 8. Padding Error Decomposition

| Model | greeting | format_violation | extra_explanation | semantic_drift |
| :--- | :---: | :---: | :---: | :---: |
| gemini/gemini-2.5-flash | 0.0 | 0.6292 | 0.1026 | 0.2682 |
| gemini/gemini-2.5-pro | 0.0 | 0.4901 | 0.2738 | 0.2361 |
| openai/gpt-4o-mini | 0.0 | 0.1621 | 0.7497 | 0.0882 |
| openai/gpt-4o | 0.0 | 0.1628 | 0.6946 | 0.1426 |
| anthropic/claude-sonnet-4-5-20250929 | 0.0 | 0.0267 | 0.9582 | 0.0151 |
| anthropic/claude-haiku-4-5-20251001 | 0.0 | 0.0246 | 0.9601 | 0.0153 |
| anthropic/claude-opus-4-8 | 0.0 | 0.0259 | 0.9652 | 0.0089 |

## 9. Key Findings

- **Most efficient model:** `gemini/gemini-2.5-flash` (mean TPI 1.0356, 95% CI [1.0136, 1.0609], token ratio 0.9987x).
- **Most padding-prone model:** `anthropic/claude-opus-4-8` (mean TPI 3.5614, 95% CI [3.2056, 3.9396], token ratio 3.3984x).
- **Statistically significant TPI gaps (Holm-corrected):** 12 of 21 model pairs differ significantly:
    - openai/gpt-4o-mini vs anthropic/claude-opus-4-8: Δ=-2.4114 (Holm p=0.0021).
    - openai/gpt-4o-mini vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.2628 (Holm p=0.0021).
    - openai/gpt-4o-mini vs anthropic/claude-haiku-4-5-20251001: Δ=-2.3033 (Holm p=0.0021).
    - openai/gpt-4o vs anthropic/claude-opus-4-8: Δ=-2.3694 (Holm p=0.0021).
    - openai/gpt-4o vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.2208 (Holm p=0.0021).
    - openai/gpt-4o vs anthropic/claude-haiku-4-5-20251001: Δ=-2.2613 (Holm p=0.0021).
    - gemini/gemini-2.5-flash vs anthropic/claude-opus-4-8: Δ=-2.5258 (Holm p=0.0021).
    - gemini/gemini-2.5-flash vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.3772 (Holm p=0.0021).
    - gemini/gemini-2.5-flash vs anthropic/claude-haiku-4-5-20251001: Δ=-2.4178 (Holm p=0.0021).
    - gemini/gemini-2.5-pro vs anthropic/claude-opus-4-8: Δ=-2.3223 (Holm p=0.0021).
    - gemini/gemini-2.5-pro vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.2645 (Holm p=0.0021).
    - gemini/gemini-2.5-pro vs anthropic/claude-haiku-4-5-20251001: Δ=-2.3018 (Holm p=0.0021).
- No model showed a strong (|r| ≥ 0.3) TPI–temperature correlation.

---
_Raw per-trial data: `experiment_results.json`._
