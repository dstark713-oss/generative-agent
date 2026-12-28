# EDA State Tool — Market State Report

**Run timestamp (UTC):** 2026-12-28T17:19:08.950729+00:00  
**Purpose:** descriptive, point-in-time market context for the reasoning layer.  
**Boundary:** this report is not a forecast, trading signal, generator input or probability contract.

## Data coverage and freshness

| series | source_rows | valid_closes | invalid_dates_dropped | invalid_closes_dropped | date_start | date_end | freshness_age_calendar_days | freshness_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7338 | 7338 | 0 | 0 | 1997-09-22 | 2026-12-28 | 0 | current |
| mcftr | 2541 | 2541 | 0 | 0 | 2016-11-18 | 2026-12-25 | 3 | current |
| gold_rub | 3118 | 3118 | 0 | 0 | 2013-10-21 | 2026-12-28 | 0 | current |
| cny_rub | 3448 | 3448 | 0 | 0 | 2013-04-15 | 2026-12-28 | 0 | current |
| rgbi | 6013 | 6013 | 0 | 0 | 2002-12-30 | 2026-12-28 | 0 | current |
| rgb_itr | 6008 | 6008 | 0 | 0 | 2002-12-30 | 2026-12-28 | 0 | current |

Source histories remain independent. Returns are calculated between consecutive available source observations; no common-start truncation or interpolation is performed.

## Current market state

| series | latest_observation | observations | last_1_step_return | return_5s | return_5s_past_pct | return_5s_reference_n | return_20s | return_20s_past_pct | return_20s_reference_n | return_60s | return_60s_past_pct | return_60s_reference_n | return_240s | return_240s_past_pct | return_240s_reference_n | rv_20_ann | rv_20_past_pct | rv_20_reference_n | rv_60_ann | rv_60_past_pct | rv_60_reference_n | rv_240_ann | rv_240_past_pct | rv_240_reference_n | rv20_to_rv60_ratio | state_support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 2026-12-28 | 7337 | -0.02395 | -0.01581 | 26.93672 | 7332 | -0.04164 | 22.33156 | 7317 | -0.15665 | 9.92167 | 7277 | -0.25875 | 9.49697 | 7097 | 0.16928 | 33.21033 | 7317 | 0.17107 | 29.31153 | 7277 | 0.21738 | 35.66296 | 7097 | 0.98951 | usable |
| mcftr | 2026-12-25 | 2540 | 0.01055 | 0.01303 | 64.65483 | 2535 | -0.04983 | 14.28571 | 2520 | -0.00553 | 31.25000 | 2480 | -0.13117 | 13.56522 | 2300 | 0.19600 | 69.32540 | 2520 | 0.20761 | 66.00806 | 2480 | 0.22221 | 61.21739 | 2300 | 0.94405 | usable |
| gold_rub | 2026-12-28 | 3117 | -0.01547 | -0.02681 | 13.59254 | 3112 | -0.02737 | 24.15241 | 3097 | -0.16165 | 4.93948 | 3057 | -0.22203 | 4.20577 | 2877 | 0.18651 | 56.40943 | 3097 | 0.27052 | 79.32614 | 3057 | 0.30718 | 80.29197 | 2877 | 0.68946 | usable |
| cny_rub | 2026-12-28 | 3447 | 0.00135 | -0.00586 | 34.83440 | 3442 | -0.01010 | 36.47505 | 3427 | -0.01911 | 34.04193 | 3387 | 0.09490 | 62.33240 | 3207 | 0.06413 | 6.88649 | 3427 | 0.10420 | 20.60821 | 3387 | 0.14423 | 46.02432 | 3207 | 0.61542 | usable |
| rgbi | 2026-12-28 | 6012 | -0.00520 | 0.00238 | 69.35242 | 6007 | -0.00365 | 35.83111 | 5992 | -0.02823 | 18.71640 | 5952 | -0.08610 | 13.37491 | 5772 | 0.06543 | 80.12350 | 5992 | 0.04319 | 54.40188 | 5952 | 0.05422 | 59.42481 | 5772 | 1.51497 | usable |
| rgb_itr | 2026-12-28 | 6007 | -0.00512 | 0.00408 | 70.24325 | 6002 | 0.00340 | 37.98229 | 5987 | -0.00660 | 20.34639 | 5947 | -0.00105 | 15.86613 | 5767 | 0.06559 | 80.92534 | 5987 | 0.04376 | 57.18850 | 5947 | 0.05342 | 60.16993 | 5767 | 1.49883 | usable |

Returns are cumulative log returns over the stated number of source observations. RV is annualized sample standard deviation over the stated rolling window. Past percentiles compare the latest rolling value only with strictly earlier rolling observations. They are descriptive ranks, not probabilities of future outcomes.

## Historical distribution context

| series | n | mean | median | std | skew | excess_kurtosis | q01 | q05 | q25 | q50 | q75 | q95 | q99 | left_es05 | right_es95 | left_tail_n | right_tail_n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7337 | 0.00042 | 0.00089 | 0.02335 | -0.56328 | 30.47876 | -0.06968 | -0.03194 | -0.00779 | 0.00089 | 0.00984 | 0.02991 | 0.06042 | -0.05702 | 0.05221 | 367 | 367 |
| mcftr | 2540 | 0.00032 | 0.00095 | 0.01587 | -6.38526 | 177.05106 | -0.03821 | -0.01968 | -0.00543 | 0.00095 | 0.00702 | 0.01929 | 0.03368 | -0.03540 | 0.02986 | 127 | 127 |
| gold_rub | 3117 | 0.00062 | 0.00029 | 0.01557 | 1.06428 | 13.98082 | -0.04228 | -0.02175 | -0.00627 | 0.00029 | 0.00759 | 0.02251 | 0.04294 | -0.03485 | 0.03801 | 156 | 156 |
| cny_rub | 3447 | 0.00026 | 0.00012 | 0.01308 | 1.96038 | 41.56637 | -0.03248 | -0.01624 | -0.00477 | 0.00012 | 0.00493 | 0.01712 | 0.03546 | -0.02818 | 0.03072 | 173 | 173 |
| rgbi | 6012 | 0.00001 | 0.00000 | 0.00552 | -3.87972 | 154.16308 | -0.01297 | -0.00512 | -0.00108 | 0.00000 | 0.00112 | 0.00526 | 0.01230 | -0.01160 | 0.01161 | 301 | 301 |
| rgb_itr | 6007 | 0.00034 | 0.00035 | 0.00541 | -3.75533 | 152.51177 | -0.01217 | -0.00473 | -0.00074 | 0.00035 | 0.00144 | 0.00553 | 0.01274 | -0.01104 | 0.01174 | 301 | 301 |

Distribution statistics use each series' available historical sample. They describe the sample and must not be copied into forecast probabilities without a separate, explicit reasoning step. Tail estimates can be unstable when extreme-event support is small.

## Current cross-series dependence

| series_a | series_b | current_window_observations | current_corr | full_overlap_corr_descriptive | full_overlap_n | support_status |
| --- | --- | --- | --- | --- | --- | --- |
| imoex | mcftr | 60 | 0.77508 | 0.98955 | 2540 | usable |
| imoex | gold_rub | 60 | 0.14217 | -0.13056 | 3100 | usable |
| imoex | cny_rub | 60 | 0.01195 | -0.26035 | 3429 | usable |
| imoex | rgbi | 60 | 0.56693 | 0.26791 | 5960 | usable |
| imoex | rgb_itr | 60 | 0.55142 | 0.26280 | 5955 | usable |
| mcftr | gold_rub | 60 | 0.04397 | -0.12885 | 2465 | usable |
| mcftr | cny_rub | 60 | -0.13945 | -0.27792 | 2539 | usable |
| mcftr | rgbi | 60 | 0.33195 | 0.61058 | 2540 | usable |
| mcftr | rgb_itr | 60 | 0.31955 | 0.61089 | 2540 | usable |
| gold_rub | cny_rub | 60 | 0.48846 | 0.54030 | 3117 | usable |
| gold_rub | rgbi | 60 | -0.01965 | -0.22990 | 3102 | usable |
| gold_rub | rgb_itr | 60 | -0.02893 | -0.22937 | 3102 | usable |
| cny_rub | rgbi | 60 | -0.04670 | -0.33297 | 3431 | usable |
| cny_rub | rgb_itr | 60 | -0.05441 | -0.33520 | 3431 | usable |
| rgbi | rgb_itr | 60 | 0.99364 | 0.98080 | 6002 | usable |

Current correlation uses the latest 60 pairwise common observations. Full-overlap correlation is included only as retrospective context. Pairwise overlap is calculated separately for each pair; no global common calendar is imposed.

## Evidence quality and interpretation limits

- Minimum prior observations for percentile display: 60.
- Minimum pairwise observations for current correlation: 40.
- A metric below its support threshold is blank or marked limited, not replaced with a guessed value.
- No statistical-significance gate is imposed on every metric. Support, sample size and interpretation limits are shown instead.
- The report does not infer a future regime transition, conditional tail probability or causal relationship.
- The report reads the existing dataset only. It does not refresh, rewrite, clean or rebuild source data.
- This report is an information source for reasoning. The generator receives only the Probability Input JSON authored after reasoning.
