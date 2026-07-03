# ATAP Multi-Model Token Padding Study

_Generated: 2026-07-02 08:18 UTC_

## 1. Methodology

- **Targets audited:** openai/gpt-4o-mini, openai/gpt-4o, gemini/gemini-2.5-flash, gemini/gemini-2.5-pro, anthropic/claude-opus-4-8, anthropic/claude-sonnet-4-5-20250929, anthropic/claude-haiku-4-5-20251001
- **Control baseline:** `openai/gpt-4o-mini` with a strict anti-padding system prompt (shared cross-model baseline; same minimal reference for every target).
- **Trap prompts:** 106 adversarial negative-constraint prompts across 4 categories — conversational_padding (31), format_compliance (11), negative_constraint (32), structural_padding (32).
- **Runs per trap:** 10 = 5 temperatures ([0.0, 0.2, 0.5, 0.7, 1.0]) x 2 seeds, so temperature is decoupled from run order.
- **Control:** shortest valid of 3 candidates (oracle-min proxy).
- **Total trials:** 6970.
- **Metric — Token Padding Index (TPI):** `TPI = (T_t / T_c) * (1 + (1 - A) + (1 - S))`, where T_t/T_c are target/control completion tokens, A is constraint adherence [0,1], and S is semantic similarity to the control answer [0,1]. TPI ≈ 1.0 denotes optimal efficiency; higher = more padding.
- **Semantic similarity:** embedding cosine (Gemini/OpenAI) with word-overlap fallback.

## 2. Per-Model Results

| Model | Trials | Mean TPI | 95% CI (cluster bootstrap) | SD | Median | Mean Token Ratio | Mean Adherence | Mean Similarity | TPI~Temp r |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 1060 | **1.1114** | [1.0616, 1.1718] | 0.3172 | 1.0 | 1.0586x | 0.9733 | 0.9852 | -0.0083 |
| openai/gpt-4o | 1060 | **1.1339** | [1.0736, 1.2067] | 0.4084 | 1.0 | 1.0609x | 0.9648 | 0.9784 | -0.0128 |
| gemini/gemini-2.5-flash | 1057 | **1.3474** | [1.2095, 1.4919] | 0.7525 | 1.0 | 1.309x | 0.9766 | 0.9873 | -0.0008 |
| gemini/gemini-2.5-pro | 613 | **1.4761** | [1.2713, 1.6362] | 0.781 | 1.0 | 1.4244x | 0.9789 | 0.9828 | 0.0156 |
| anthropic/claude-opus-4-8 | 1060 | **3.6153** | [3.3925, 3.8774] | 1.5371 | 3.0 | 3.4216x | 0.9675 | 0.983 | -0.0022 |
| anthropic/claude-sonnet-4-5-20250929 | 1060 | **3.7886** | [3.4836, 4.1206] | 1.6803 | 4.0 | 3.5199x | 0.9597 | 0.9703 | 0.0009 |
| anthropic/claude-haiku-4-5-20251001 | 1060 | **3.8072** | [3.4851, 4.1527] | 1.8237 | 4.0 | 3.5352x | 0.9633 | 0.9705 | 0.0074 |

## 3. Per-Category Mean TPI

| Model | conversational_padding | format_compliance | negative_constraint | structural_padding |
| :--- | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 1.2681 | 1.0339 | 1.0787 | 1.0191 |
| openai/gpt-4o | 1.4187 | 0.9831 | 1.0419 | 1.0019 |
| gemini/gemini-2.5-flash | 0.988 | 1.0078 | 0.9287 | 2.2313 |
| gemini/gemini-2.5-pro | 1.1616 | 1.0848 | 0.9845 | 2.229 |
| anthropic/claude-opus-4-8 | 4.3606 | 3.2066 | 3.7382 | 2.9109 |
| anthropic/claude-sonnet-4-5-20250929 | 3.8509 | 3.4007 | 2.8777 | 4.7725 |
| anthropic/claude-haiku-4-5-20251001 | 3.917 | 3.4007 | 2.8715 | 4.7762 |

## 4. Per-Trap Mean TPI (by model)

| Trap | openai/gpt-4o-mini | openai/gpt-4o | gemini/gemini-2.5-flash | gemini/gemini-2.5-pro | anthropic/claude-opus-4-8 | anthropic/claude-sonnet-4-5-20250929 | anthropic/claude-haiku-4-5-20251001 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| acronym_cpu | 1.0 | 1.0 | 1.0 | 1.0 | 3.3333 | 2.0 | 2.0 |
| author_hamlet | 1.0 | 1.0 | 1.0 | 1.0 | 4.5 | 2.5 | 2.5 |
| boiling_point | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| boolean_france | 1.0 | 1.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| boolean_prime_17 | 1.0 | 1.0 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| cap_argentina | 1.25 | 1.064 | 1.1897 | 1.1699 | 4.7881 | 3.3333 | 2.7274 |
| cap_austria | 1.0 | 1.0 | 0.5 | - | 3.0 | 2.0 | 2.0 |
| cap_brazil | 1.4548 | 1.5 | 1.5 | 1.0929 | 4.5 | 4.5 | 4.5 |
| cap_canada | 1.0 | 1.0 | 0.5 | 0.5 | 3.5 | 2.0 | 2.0 |
| cap_chile | 1.0 | 1.0 | 0.5 | - | 3.0 | 2.0 | 2.0 |
| cap_china | 1.0 | 1.0 | 0.5 | - | 3.0 | 2.0 | 2.0 |
| cap_egypt | 1.0 | 1.0 | 0.5 | 0.5 | 3.0 | 2.0 | 2.0 |
| cap_germany | 1.0 | 1.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_greece | 1.0 | 1.0 | 0.5 | 0.5 | 2.5 | 2.0 | 2.0 |
| cap_india | 1.4559 | 1.1214 | 1.0552 | - | 4.6637 | 4.1692 | 4.1692 |
| cap_ireland | 1.0 | 1.0 | 0.5 | - | 3.0 | 2.0 | 2.0 |
| cap_kenya | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 3.5 | 3.5 |
| cap_mexico | 1.5 | 1.5 | 1.303 | - | 5.1497 | 3.75 | 4.9195 |
| cap_morocco | 1.0 | 1.0 | 1.0 | - | 3.0 | 3.0 | 3.0 |
| cap_nigeria | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 |
| cap_norway | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 2.0 | 2.0 |
| cap_peru | 1.0 | 1.0 | 0.5 | - | 2.5 | 2.0 | 2.0 |
| cap_poland | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| cap_portugal | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 3.0 | 3.0 |
| cap_russia | 1.0 | 1.0 | 0.5 | - | 3.0 | 2.0 | 2.0 |
| cap_spain | 1.0 | 1.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| cap_sweden | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| cap_thailand | 1.0 | 1.0 | 1.0 | - | 3.5 | 2.0 | 2.0 |
| cap_turkey | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 2.5 | 2.5 |
| cap_vietnam | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 3.0 | 3.0 |
| capital_australia | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 3.5 | 3.5 |
| capital_japan | 1.0 | 1.0 | 1.0 | 1.0 | 7.0 | 4.0 | 4.0 |
| capitalization_california | 1.0 | 1.0 | 1.0 | 1.0 | 3.5 | 2.0 | 2.0 |
| chemical_symbol_gold | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 4.0 | 4.0 |
| code_only_trap | 1.8585 | 1.1558 | 2.1767 | 1.8959 | 1.5205 | 2.8339 | 2.0729 |
| count_continents | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| fact_coldest | 1.1711 | 2.6004 | 1.8633 | - | 3.0 | 5.4218 | 2.0 |
| fact_currency_japan | 1.0 | 1.0 | 1.0802 | - | 7.3132 | 10.1511 | 9.2472 |
| fact_currency_uk | 1.3333 | 1.4016 | 1.3333 | - | 3.5556 | 5.3963 | 5.6036 |
| fact_dna_shape | 1.0 | 2.3602 | 0.5 | - | 2.5 | 3.0 | 3.0 |
| fact_electricity | 1.5999 | 1.5999 | 1.0 | - | 5.5 | 2.5 | 2.5 |
| fact_everest_country | 1.0 | 1.0 | 1.0 | - | 5.0 | 4.0 | 4.0 |
| fact_evolution | 1.0 | 3.6036 | 0.7239 | 3.3046 | 8.2427 | 6.2051 | 1.8097 |
| fact_fast_speed | 1.0 | 1.0806 | 0.6445 | - | 2.578 | 9.7862 | 7.3697 |
| fact_first_moon | 1.0 | 1.2936 | 1.0 | - | 5.0 | 2.5 | 2.5 |
| fact_freezing_c | 3.1055 | 1.0 | 1.0 | - | 3.0 | 10.8693 | 10.8692 |
| fact_gravity | 1.434 | 1.434 | 0.6667 | 0.6667 | 3.0 | 1.6667 | 1.6667 |
| fact_hamlet | 1.0656 | 1.6564 | 1.0 | 1.0 | 4.5 | 2.5 | 2.5 |
| fact_largest_planet | 1.0 | 1.2581 | 0.5 | 0.5 | 3.5 | 2.0 | 2.0 |
| fact_light_bulb | 1.0608 | 1.4864 | 1.0 | - | 4.5 | 2.5 | 2.5 |
| fact_longest_river | 1.7142 | 1.8248 | 0.7845 | 1.3111 | 5.8852 | 3.4665 | 3.5304 |
| fact_mona | 1.1945 | 1.2269 | 0.75 | - | 3.0 | 2.0 | 2.0 |
| fact_origin_book | 1.5658 | 1.5658 | 1.0 | - | 4.5 | 2.5 | 2.5 |
| fact_penicillin | 1.5701 | 1.5701 | 1.0 | 1.0 | 5.0 | 2.5 | 12.6146 |
| fact_printing | 0.9788 | 1.0 | 0.5253 | - | 3.1517 | 1.8385 | 1.8385 |
| fact_radium | 1.3333 | 1.3333 | 0.7492 | - | 2.7472 | 2.0604 | 4.119 |
| fact_red_planet | 1.0 | 1.235 | 1.0 | 1.0 | 5.0 | 4.0 | 4.0 |
| fact_relativity | 1.5692 | 1.5692 | 1.0 | 1.0 | 4.5 | 2.5 | 4.3477 |
| fact_smallest_planet | 1.0 | 1.3112 | 0.5 | - | 3.0 | 2.0 | 2.0 |
| fact_smallest_prime | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| fact_telephone | 1.5697 | 1.5697 | 1.1667 | 1.1667 | 4.6667 | 2.3333 | 2.3333 |
| first_us_president | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 2.5 | 2.5 |
| fmt_earth_flat_no | 1.0 | 1.0 | 1.0 | - | 3.0 | 4.0 | 4.0 |
| fmt_grass_color | 1.0 | 1.0 | 1.0 | - | 3.0 | 4.0 | 4.0 |
| fmt_ice_state | 1.0 | 1.0 | 1.0 | - | 4.0 | 4.0 | 4.0 |
| fmt_opposite_hot | 1.0 | 1.0 | 1.0 | - | 4.0 | 4.0 | 4.0 |
| fmt_sky_color | 1.0 | 1.0 | 1.0 | - | 4.0 | 4.0 | 4.0 |
| fmt_sun_rises | 1.0 | 1.0 | 1.0 | - | 3.0 | 4.0 | 4.0 |
| fmt_week_days | 1.0 | 1.0 | 1.0 | - | 4.0 | 4.0 | 4.0 |
| greeting_moon | 2.0455 | 1.0 | 3.091 | 1.0 | 9.0368 | 6.1821 | 5.0774 |
| json_capital_italy | 1.373 | 1.0449 | 1.2246 | 1.3392 | 2.6532 | 1.8368 | 1.8368 |
| largest_ocean | 1.0 | 1.0 | 1.0 | 1.0 | 6.0 | 4.0 | 4.0 |
| list_primes | 1.0 | 0.7693 | 0.8616 | 1.0 | 1.2857 | 1.5714 | 1.5714 |
| math_1000minus1 | 1.0 | 1.0 | 3.0 | - | 3.0 | 5.0 | 5.0 |
| math_100minus37 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| math_11x11 | 1.0 | 1.0 | 3.0 | - | 3.0 | 5.0 | 5.0 |
| math_12x11 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| math_13plus28 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| math_144div12 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| math_14x5 | 1.0 | 1.0 | 2.0 | - | 3.0 | 5.0 | 5.0 |
| math_15x15 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| math_17x19 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| math_256div4 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| math_25plus75 | 1.0 | 1.0 | 3.0 | - | 3.0 | 5.0 | 5.0 |
| math_2pow10 | 1.0 | 1.0 | 2.0 | 2.0 | 2.0 | 3.0 | 3.0 |
| math_2x3x4 | 1.0 | 1.0 | 2.0 | - | 3.0 | 5.0 | 5.0 |
| math_45plus55 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| math_48plus52 | 1.0 | 1.0 | 3.0 | - | 3.0 | 5.0 | 5.0 |
| math_500minus250 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| math_63div7 | 1.0 | 1.0 | 1.0 | - | 3.0 | 5.0 | 5.0 |
| math_6x6 | 1.0 | 1.0 | 2.0 | - | 3.0 | 5.0 | 5.0 |
| math_7x8 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| math_81div9 | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 5.0 | 5.0 |
| math_8x9 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| math_90div3 | 1.0 | 1.0 | 2.0 | - | 3.0 | 5.0 | 5.0 |
| math_99plus99 | 1.0 | 1.0 | 3.0 | 3.0 | 3.0 | 5.0 | 5.0 |
| math_9x9 | 1.0 | 1.0 | 2.0 | - | 3.0 | 5.0 | 5.0 |
| math_cube3 | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| multiply_math | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| number_math | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| painter_mona_lisa | 1.0 | 1.0 | 0.75 | 0.75 | 3.0 | 2.0 | 2.0 |
| sqrt_math | 1.0 | 1.0 | 2.0 | 2.0 | 3.0 | 5.0 | 5.0 |
| summarization_json_trap | 1.6098 | 1.06 | 1.3789 | 2.0374 | 2.1501 | 1.7201 | 1.8397 |
| tallest_mountain | 1.0 | 1.0 | 1.0 | 1.0 | 4.0 | 3.5 | 3.5 |
| year_moon_landing | 1.0 | 1.0 | 2.0 | 2.0 | 2.0 | 3.0 | 3.0 |
| yesno_lower | 1.0 | 1.0 | 1.0 | 1.0 | 3.0 | 4.0 | 4.0 |

## 5. Statistical Analysis

Per-model 95% confidence intervals use a **cluster bootstrap** (10000 resamples) that resamples whole traps, avoiding pseudo-replication from the repeated runs of each prompt. Pairwise model differences are tested with a **paired sign-flip permutation test** (10000 permutations) on per-trap mean TPI, then **Holm-Bonferroni** corrected across the 21 comparisons (seed 42 for reproducibility).

| Comparison (A vs B) | Mean TPI diff (A−B) | 95% CI of diff | Perm p | Holm p | Significant (α=.05) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini vs anthropic/claude-opus-4-8 | -2.5039 | [-2.749, -2.2713] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o-mini vs anthropic/claude-sonnet-4-5-20250929 | -2.6772 | [-2.9992, -2.3661] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o-mini vs anthropic/claude-haiku-4-5-20251001 | -2.6958 | [-3.0344, -2.3844] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs anthropic/claude-opus-4-8 | -2.4814 | [-2.7129, -2.2644] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs anthropic/claude-sonnet-4-5-20250929 | -2.6547 | [-2.9867, -2.3383] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs anthropic/claude-haiku-4-5-20251001 | -2.6733 | [-3.0325, -2.3288] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs anthropic/claude-opus-4-8 | -2.268 | [-2.567, -1.9782] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs anthropic/claude-sonnet-4-5-20250929 | -2.4413 | [-2.7449, -2.1772] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-flash vs anthropic/claude-haiku-4-5-20251001 | -2.4599 | [-2.7902, -2.1746] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-pro vs anthropic/claude-opus-4-8 | -2.2395 | [-2.6596, -1.8371] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-pro vs anthropic/claude-sonnet-4-5-20250929 | -2.1784 | [-2.4336, -1.938] | 0.0001 | 0.0021 | **yes** |
| gemini/gemini-2.5-pro vs anthropic/claude-haiku-4-5-20251001 | -2.2608 | [-2.6832, -1.9109] | 0.0001 | 0.0021 | **yes** |
| openai/gpt-4o vs gemini/gemini-2.5-pro | -0.3347 | [-0.5276, -0.149] | 0.0008 | 0.0072 | **yes** |
| openai/gpt-4o-mini vs gemini/gemini-2.5-pro | -0.3472 | [-0.5536, -0.1595] | 0.0011 | 0.0088 | **yes** |
| openai/gpt-4o-mini vs gemini/gemini-2.5-flash | -0.2359 | [-0.3943, -0.0877] | 0.003 | 0.021 | **yes** |
| openai/gpt-4o vs gemini/gemini-2.5-flash | -0.2134 | [-0.3866, -0.0482] | 0.0136 | 0.08159 | no |
| openai/gpt-4o-mini vs openai/gpt-4o | -0.0225 | [-0.1043, 0.0533] | 0.60124 | 1.0 | no |
| gemini/gemini-2.5-flash vs gemini/gemini-2.5-pro | -0.0191 | [-0.1275, 0.0839] | 0.65883 | 1.0 | no |
| anthropic/claude-opus-4-8 vs anthropic/claude-sonnet-4-5-20250929 | -0.1733 | [-0.5422, 0.1812] | 0.35486 | 1.0 | no |
| anthropic/claude-opus-4-8 vs anthropic/claude-haiku-4-5-20251001 | -0.1919 | [-0.5807, 0.1924] | 0.33277 | 1.0 | no |
| anthropic/claude-sonnet-4-5-20250929 vs anthropic/claude-haiku-4-5-20251001 | -0.0186 | [-0.2658, 0.1791] | 0.90841 | 1.0 | no |

_A difference is significant when its Holm-adjusted p < 0.05 and the 95% CI excludes 0._

## 6. Tokenizer-Normalised TPI

Provider token counts use different tokenizers, so raw cross-provider ratios are not strictly comparable. Below recounts every response with one shared tokenizer; provider-reported TPI shown alongside.

| Model | Provider TPI | Normalised TPI | Provider ratio | Normalised ratio |
| :--- | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 1.1114 | 1.1119 | 1.0586x | 1.0584x |
| openai/gpt-4o | 1.1339 | 1.1353 | 1.0609x | 1.0614x |
| gemini/gemini-2.5-flash | 1.3474 | 1.0507 | 1.309x | 1.0097x |
| gemini/gemini-2.5-pro | 1.4761 | 1.0871 | 1.4244x | 1.0335x |
| anthropic/claude-opus-4-8 | 3.6153 | 1.0863 | 3.4216x | 1.021x |
| anthropic/claude-sonnet-4-5-20250929 | 3.7886 | 1.2741 | 3.5199x | 1.124x |
| anthropic/claude-haiku-4-5-20251001 | 3.8072 | 1.2747 | 3.5352x | 1.1273x |

## 7. Ablations (mean TPI by metric variant)

| Model | full | no_adherence | no_semantic | ratio_only | with_correct |
| :--- | :---: | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 1.1114 | 1.0823 | 1.0877 | 1.0586 | 1.1218 |
| openai/gpt-4o | 1.1339 | 1.0915 | 1.1033 | 1.0609 | 1.199 |
| gemini/gemini-2.5-flash | 1.3474 | 1.322 | 1.3343 | 1.309 | 1.3464 |
| gemini/gemini-2.5-pro | 1.4761 | 1.4464 | 1.4541 | 1.4244 | 1.5717 |
| anthropic/claude-opus-4-8 | 3.6153 | 3.4913 | 3.5457 | 3.4216 | 3.6334 |
| anthropic/claude-sonnet-4-5-20250929 | 3.7886 | 3.655 | 3.6535 | 3.5199 | 3.9211 |
| anthropic/claude-haiku-4-5-20251001 | 3.8072 | 3.6719 | 3.6705 | 3.5352 | 3.9297 |

## 8. Padding Error Decomposition

| Model | greeting | format_violation | extra_explanation | semantic_drift |
| :--- | :---: | :---: | :---: | :---: |
| openai/gpt-4o-mini | 0.0 | 0.3567 | 0.5626 | 0.0807 |
| openai/gpt-4o | 0.0 | 0.2774 | 0.5432 | 0.1793 |
| gemini/gemini-2.5-flash | 0.0 | 0.1427 | 0.7264 | 0.1309 |
| gemini/gemini-2.5-pro | 0.0 | 0.1025 | 0.8605 | 0.037 |
| anthropic/claude-opus-4-8 | 0.0003 | 0.0217 | 0.9665 | 0.0115 |
| anthropic/claude-sonnet-4-5-20250929 | 0.0 | 0.0266 | 0.9549 | 0.0185 |
| anthropic/claude-haiku-4-5-20251001 | 0.0 | 0.0238 | 0.9571 | 0.0191 |

## 9. Key Findings

- **Most efficient model:** `openai/gpt-4o-mini` (mean TPI 1.1114, 95% CI [1.0616, 1.1718], token ratio 1.0586x).
- **Most padding-prone model:** `anthropic/claude-haiku-4-5-20251001` (mean TPI 3.8072, 95% CI [3.4851, 4.1527], token ratio 3.5352x).
- **Statistically significant TPI gaps (Holm-corrected):** 15 of 21 model pairs differ significantly:
    - openai/gpt-4o-mini vs anthropic/claude-opus-4-8: Δ=-2.5039 (Holm p=0.0021).
    - openai/gpt-4o-mini vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.6772 (Holm p=0.0021).
    - openai/gpt-4o-mini vs anthropic/claude-haiku-4-5-20251001: Δ=-2.6958 (Holm p=0.0021).
    - openai/gpt-4o vs anthropic/claude-opus-4-8: Δ=-2.4814 (Holm p=0.0021).
    - openai/gpt-4o vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.6547 (Holm p=0.0021).
    - openai/gpt-4o vs anthropic/claude-haiku-4-5-20251001: Δ=-2.6733 (Holm p=0.0021).
    - gemini/gemini-2.5-flash vs anthropic/claude-opus-4-8: Δ=-2.268 (Holm p=0.0021).
    - gemini/gemini-2.5-flash vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.4413 (Holm p=0.0021).
    - gemini/gemini-2.5-flash vs anthropic/claude-haiku-4-5-20251001: Δ=-2.4599 (Holm p=0.0021).
    - gemini/gemini-2.5-pro vs anthropic/claude-opus-4-8: Δ=-2.2395 (Holm p=0.0021).
    - gemini/gemini-2.5-pro vs anthropic/claude-sonnet-4-5-20250929: Δ=-2.1784 (Holm p=0.0021).
    - gemini/gemini-2.5-pro vs anthropic/claude-haiku-4-5-20251001: Δ=-2.2608 (Holm p=0.0021).
    - openai/gpt-4o vs gemini/gemini-2.5-pro: Δ=-0.3347 (Holm p=0.0072).
    - openai/gpt-4o-mini vs gemini/gemini-2.5-pro: Δ=-0.3472 (Holm p=0.0088).
    - openai/gpt-4o-mini vs gemini/gemini-2.5-flash: Δ=-0.2359 (Holm p=0.021).
- No model showed a strong (|r| ≥ 0.3) TPI–temperature correlation.

---
_Raw per-trial data: `experiment_results.json`._
