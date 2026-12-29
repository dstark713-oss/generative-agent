# EDA State Tool — Market State Report

**Run timestamp (UTC):** 2026-12-29T18:04:32.457148+00:00  
**Purpose:** descriptive, point-in-time market context for the reasoning layer.  
**Boundary:** this report is not a forecast, trading signal, generator input or probability contract.

## Data coverage and freshness

| series | source_rows | valid_closes | invalid_dates_dropped | invalid_closes_dropped | date_start | date_end | freshness_age_calendar_days | freshness_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7339 | 7339 | 0 | 0 | 1997-09-22 | 2026-12-29 | 0 | current |
| mcftr | 2542 | 2542 | 0 | 0 | 2016-11-18 | 2026-12-28 | 1 | current |
| gold_rub | 3119 | 3119 | 0 | 0 | 2013-10-21 | 2026-12-29 | 0 | current |
| cny_rub | 3449 | 3449 | 0 | 0 | 2013-04-15 | 2026-12-29 | 0 | current |
| rgbi | 6014 | 6014 | 0 | 0 | 2002-12-30 | 2026-12-29 | 0 | current |
| rgb_itr | 6009 | 6009 | 0 | 0 | 2002-12-30 | 2026-12-29 | 0 | current |

Source histories remain independent. Returns are calculated between consecutive available source observations; no common-start truncation or interpolation is performed.

## Current market state

| series | latest_observation | observations | last_1_step_return | return_5s | return_5s_past_pct | return_5s_reference_n | return_20s | return_20s_past_pct | return_20s_reference_n | return_60s | return_60s_past_pct | return_60s_reference_n | return_240s | return_240s_past_pct | return_240s_reference_n | rv_20_ann | rv_20_past_pct | rv_20_reference_n | rv_60_ann | rv_60_past_pct | rv_60_reference_n | rv_240_ann | rv_240_past_pct | rv_240_reference_n | rv20_to_rv60_ratio | state_support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 2026-12-29 | 7338 | 0.00087 | -0.00732 | 35.22433 | 7333 | -0.03428 | 24.78819 | 7318 | -0.15467 | 10.07145 | 7278 | -0.25370 | 9.59425 | 7098 | 0.16786 | 32.71386 | 7318 | 0.17082 | 29.26628 | 7278 | 0.21731 | 35.58749 | 7098 | 0.98269 | usable |
| mcftr | 2026-12-28 | 2541 | -0.01744 | 0.01466 | 67.70505 | 2536 | -0.05647 | 12.53471 | 2521 | -0.02181 | 27.77106 | 2481 | -0.14417 | 12.77705 | 2301 | 0.20108 | 70.28957 | 2521 | 0.21063 | 66.70697 | 2481 | 0.22285 | 61.40808 | 2301 | 0.95467 | usable |
| gold_rub | 2026-12-29 | 3118 | -0.00016 | -0.00522 | 37.23097 | 3113 | -0.02191 | 27.53389 | 3098 | -0.18633 | 4.18574 | 3058 | -0.23096 | 3.68311 | 2878 | 0.18587 | 56.13299 | 3098 | 0.26458 | 78.54807 | 3058 | 0.30702 | 80.22933 | 2878 | 0.70251 | usable |
| cny_rub | 2026-12-29 | 3448 | 0.00240 | 0.00571 | 61.28376 | 3443 | -0.00822 | 38.59393 | 3428 | -0.03706 | 24.08501 | 3388 | 0.11499 | 69.45137 | 3208 | 0.06487 | 7.38040 | 3428 | 0.09508 | 16.35183 | 3388 | 0.14304 | 44.85661 | 3208 | 0.68224 | usable |
| rgbi | 2026-12-29 | 6013 | 0.00556 | 0.00556 | 82.30692 | 6008 | 0.00255 | 58.28467 | 5993 | -0.02338 | 21.65295 | 5953 | -0.08806 | 13.00883 | 5773 | 0.06849 | 81.67863 | 5993 | 0.04487 | 57.75239 | 5953 | 0.05396 | 58.58306 | 5773 | 1.52645 | usable |
| rgb_itr | 2026-12-29 | 6008 | 0.00578 | 0.00718 | 82.49209 | 6003 | 0.00953 | 60.87174 | 5988 | -0.00189 | 23.75588 | 5948 | -0.00288 | 15.44730 | 5768 | 0.06849 | 82.18103 | 5988 | 0.04534 | 59.85205 | 5948 | 0.05317 | 59.72607 | 5768 | 1.51064 | usable |

Returns are cumulative log returns over the stated number of source observations. RV is annualized sample standard deviation over the stated rolling window. Past percentiles compare the latest rolling value only with strictly earlier rolling observations. They are descriptive ranks, not probabilities of future outcomes.

## Historical distribution context

| series | n | mean | median | std | skew | excess_kurtosis | q01 | q05 | q25 | q50 | q75 | q95 | q99 | left_es05 | right_es95 | left_tail_n | right_tail_n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7338 | 0.00042 | 0.00089 | 0.02335 | -0.56333 | 30.48384 | -0.06968 | -0.03194 | -0.00778 | 0.00089 | 0.00984 | 0.02991 | 0.06042 | -0.05702 | 0.05221 | 367 | 367 |
| mcftr | 2541 | 0.00032 | 0.00095 | 0.01587 | -6.38102 | 176.93364 | -0.03821 | -0.01968 | -0.00543 | 0.00095 | 0.00702 | 0.01929 | 0.03368 | -0.03528 | 0.02978 | 128 | 128 |
| gold_rub | 3118 | 0.00062 | 0.00028 | 0.01557 | 1.06450 | 13.98630 | -0.04228 | -0.02175 | -0.00626 | 0.00028 | 0.00758 | 0.02251 | 0.04294 | -0.03485 | 0.03801 | 156 | 156 |
| cny_rub | 3448 | 0.00026 | 0.00012 | 0.01308 | 1.96050 | 41.57821 | -0.03248 | -0.01624 | -0.00477 | 0.00012 | 0.00493 | 0.01712 | 0.03545 | -0.02818 | 0.03072 | 173 | 173 |
| rgbi | 6013 | 0.00002 | 0.00000 | 0.00552 | -3.87939 | 154.13907 | -0.01297 | -0.00512 | -0.00108 | 0.00000 | 0.00112 | 0.00528 | 0.01230 | -0.01160 | 0.01161 | 301 | 301 |
| rgb_itr | 6008 | 0.00034 | 0.00035 | 0.00541 | -3.75503 | 152.48795 | -0.01217 | -0.00473 | -0.00074 | 0.00035 | 0.00144 | 0.00553 | 0.01274 | -0.01104 | 0.01174 | 301 | 301 |

Distribution statistics use each series' available historical sample. They describe the sample and must not be copied into forecast probabilities without a separate, explicit reasoning step. Tail estimates can be unstable when extreme-event support is small.

## Current cross-series dependence

| series_a | series_b | current_window_observations | current_corr | full_overlap_corr_descriptive | full_overlap_n | support_status |
| --- | --- | --- | --- | --- | --- | --- |
| imoex | mcftr | 60 | 0.78265 | 0.98953 | 2541 | usable |
| imoex | gold_rub | 60 | 0.11449 | -0.13058 | 3101 | usable |
| imoex | cny_rub | 60 | -0.05384 | -0.26035 | 3430 | usable |
| imoex | rgbi | 60 | 0.55484 | 0.26789 | 5961 | usable |
| imoex | rgb_itr | 60 | 0.54068 | 0.26278 | 5956 | usable |
| mcftr | gold_rub | 60 | 0.05953 | -0.12824 | 2466 | usable |
| mcftr | cny_rub | 60 | -0.14287 | -0.27790 | 2540 | usable |
| mcftr | rgbi | 60 | 0.35499 | 0.61075 | 2541 | usable |
| mcftr | rgb_itr | 60 | 0.34420 | 0.61108 | 2541 | usable |
| gold_rub | cny_rub | 60 | 0.45171 | 0.54029 | 3118 | usable |
| gold_rub | rgbi | 60 | -0.01630 | -0.22988 | 3103 | usable |
| gold_rub | rgb_itr | 60 | -0.02280 | -0.22934 | 3103 | usable |
| cny_rub | rgbi | 60 | -0.03837 | -0.33286 | 3432 | usable |
| cny_rub | rgb_itr | 60 | -0.04095 | -0.33509 | 3432 | usable |
| rgbi | rgb_itr | 60 | 0.99402 | 0.98080 | 6003 | usable |

Current correlation uses the latest 60 pairwise common observations. Full-overlap correlation is included only as retrospective context. Pairwise overlap is calculated separately for each pair; no global common calendar is imposed.

## Evidence quality and interpretation limits

- Minimum prior observations for percentile display: 60.
- Minimum pairwise observations for current correlation: 40.
- A metric below its support threshold is blank or marked limited, not replaced with a guessed value.
- No statistical-significance gate is imposed on every metric. Support, sample size and interpretation limits are shown instead.
- The report does not infer a future regime transition, conditional tail probability or causal relationship.
- The report reads the existing dataset only. It does not refresh, rewrite, clean or rebuild source data.
- This report is an information source for reasoning. The generator receives only the Probability Input JSON authored after reasoning.
