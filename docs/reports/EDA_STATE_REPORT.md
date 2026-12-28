# EDA State Tool — Market State Report

**Run timestamp (UTC):** 2026-12-28T08:46:23.230251+00:00  
**Purpose:** descriptive, point-in-time market context for the reasoning layer.  
**Boundary:** this report is not a forecast, trading signal, generator input or probability contract.

## Data coverage and freshness

| series | source_rows | valid_closes | invalid_dates_dropped | invalid_closes_dropped | date_start | date_end | freshness_age_calendar_days | freshness_status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7336 | 7336 | 0 | 0 | 1997-09-22 | 2026-12-26 | 2 | current |
| mcftr | 2541 | 2541 | 0 | 0 | 2016-11-18 | 2026-12-25 | 3 | current |
| gold_rub | 3117 | 3117 | 0 | 0 | 2013-10-21 | 2026-12-25 | 3 | current |
| cny_rub | 3447 | 3447 | 0 | 0 | 2013-04-15 | 2026-12-25 | 3 | current |
| rgbi | 6011 | 6011 | 0 | 0 | 2002-12-30 | 2026-12-26 | 2 | current |
| rgb_itr | 6006 | 6006 | 0 | 0 | 2002-12-30 | 2026-12-26 | 2 | current |

Source histories remain independent. Returns are calculated between consecutive available source observations; no common-start truncation or interpolation is performed.

## Current market state

| series | latest_observation | observations | last_1_step_return | return_5s | return_5s_past_pct | return_5s_reference_n | return_20s | return_20s_past_pct | return_20s_reference_n | return_60s | return_60s_past_pct | return_60s_reference_n | return_240s | return_240s_past_pct | return_240s_reference_n | rv_20_ann | rv_20_past_pct | rv_20_reference_n | rv_60_ann | rv_60_past_pct | rv_60_reference_n | rv_240_ann | rv_240_past_pct | rv_240_reference_n | rv20_to_rv60_ratio | state_support |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 2026-12-26 | 7335 | 0.00100 | 0.03663 | 84.25648 | 7330 | -0.02901 | 26.87628 | 7315 | -0.11227 | 14.44674 | 7275 | -0.23098 | 10.35941 | 7095 | 0.15167 | 25.37252 | 7315 | 0.16944 | 28.94845 | 7275 | 0.21623 | 34.70049 | 7095 | 0.89514 | usable |
| mcftr | 2026-12-25 | 2540 | 0.01055 | 0.01303 | 64.65483 | 2535 | -0.04983 | 14.28571 | 2520 | -0.00553 | 31.25000 | 2480 | -0.13117 | 13.56522 | 2300 | 0.19600 | 69.32540 | 2520 | 0.20761 | 66.00806 | 2480 | 0.22221 | 61.21739 | 2300 | 0.94405 | usable |
| gold_rub | 2026-12-25 | 3116 | 0.00245 | -0.02290 | 16.29701 | 3111 | -0.00187 | 41.02067 | 3096 | -0.15174 | 5.43194 | 3056 | -0.19249 | 6.39777 | 2876 | 0.18286 | 54.90956 | 3096 | 0.26928 | 79.12304 | 3056 | 0.30720 | 80.31989 | 2876 | 0.67909 | usable |
| cny_rub | 2026-12-25 | 3446 | -0.00192 | -0.01234 | 22.55158 | 3441 | -0.00566 | 41.50613 | 3426 | -0.01379 | 38.36385 | 3386 | 0.09427 | 62.25827 | 3206 | 0.06767 | 8.75657 | 3426 | 0.10513 | 21.05729 | 3386 | 0.14423 | 46.00749 | 3206 | 0.64369 | usable |
| rgbi | 2026-12-26 | 6010 | 0.00128 | 0.02228 | 97.38551 | 6005 | -0.00626 | 29.19866 | 5990 | -0.01849 | 25.27731 | 5950 | -0.08169 | 14.31542 | 5770 | 0.06533 | 80.08347 | 5990 | 0.04311 | 54.25210 | 5950 | 0.05404 | 58.87348 | 5770 | 1.51523 | usable |
| rgb_itr | 2026-12-26 | 6005 | 0.00228 | 0.02422 | 97.51667 | 6000 | 0.00124 | 31.99666 | 5985 | 0.00425 | 28.37679 | 5945 | 0.00386 | 17.55421 | 5765 | 0.06528 | 80.76859 | 5985 | 0.04360 | 56.70311 | 5945 | 0.05321 | 59.86123 | 5765 | 1.49746 | usable |

Returns are cumulative log returns over the stated number of source observations. RV is annualized sample standard deviation over the stated rolling window. Past percentiles compare the latest rolling value only with strictly earlier rolling observations. They are descriptive ranks, not probabilities of future outcomes.

## Historical distribution context

| series | n | mean | median | std | skew | excess_kurtosis | q01 | q05 | q25 | q50 | q75 | q95 | q99 | left_es05 | right_es95 | left_tail_n | right_tail_n |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7335 | 0.00042 | 0.00089 | 0.02335 | -0.56358 | 30.47975 | -0.06969 | -0.03194 | -0.00778 | 0.00089 | 0.00984 | 0.02991 | 0.06043 | -0.05702 | 0.05221 | 367 | 367 |
| mcftr | 2540 | 0.00032 | 0.00095 | 0.01587 | -6.38526 | 177.05106 | -0.03821 | -0.01968 | -0.00543 | 0.00095 | 0.00702 | 0.01929 | 0.03368 | -0.03540 | 0.02986 | 127 | 127 |
| gold_rub | 3116 | 0.00063 | 0.00029 | 0.01557 | 1.06402 | 13.98525 | -0.04228 | -0.02175 | -0.00626 | 0.00029 | 0.00759 | 0.02252 | 0.04295 | -0.03485 | 0.03801 | 156 | 156 |
| cny_rub | 3446 | 0.00026 | 0.00011 | 0.01308 | 1.96017 | 41.55383 | -0.03248 | -0.01625 | -0.00478 | 0.00011 | 0.00493 | 0.01712 | 0.03547 | -0.02818 | 0.03072 | 173 | 173 |
| rgbi | 6010 | 0.00002 | 0.00000 | 0.00552 | -3.88024 | 154.16001 | -0.01297 | -0.00511 | -0.00108 | 0.00000 | 0.00112 | 0.00526 | 0.01230 | -0.01160 | 0.01161 | 301 | 301 |
| rgb_itr | 6005 | 0.00034 | 0.00035 | 0.00541 | -3.75598 | 152.51514 | -0.01217 | -0.00472 | -0.00074 | 0.00035 | 0.00144 | 0.00553 | 0.01274 | -0.01104 | 0.01174 | 301 | 301 |

Distribution statistics use each series' available historical sample. They describe the sample and must not be copied into forecast probabilities without a separate, explicit reasoning step. Tail estimates can be unstable when extreme-event support is small.

## Current cross-series dependence

| series_a | series_b | current_window_observations | current_corr | full_overlap_corr_descriptive | full_overlap_n | support_status |
| --- | --- | --- | --- | --- | --- | --- |
| imoex | mcftr | 60 | 0.77508 | 0.98955 | 2540 | usable |
| imoex | gold_rub | 60 | 0.12319 | -0.13119 | 3099 | usable |
| imoex | cny_rub | 60 | 0.02187 | -0.26040 | 3428 | usable |
| imoex | rgbi | 60 | 0.55872 | 0.26776 | 5958 | usable |
| imoex | rgb_itr | 60 | 0.54429 | 0.26264 | 5953 | usable |
| mcftr | gold_rub | 60 | 0.04397 | -0.12885 | 2465 | usable |
| mcftr | cny_rub | 60 | -0.13945 | -0.27792 | 2539 | usable |
| mcftr | rgbi | 60 | 0.33195 | 0.61058 | 2540 | usable |
| mcftr | rgb_itr | 60 | 0.31955 | 0.61089 | 2540 | usable |
| gold_rub | cny_rub | 60 | 0.48644 | 0.54042 | 3116 | usable |
| gold_rub | rgbi | 60 | -0.04099 | -0.23030 | 3101 | usable |
| gold_rub | rgb_itr | 60 | -0.05189 | -0.22979 | 3101 | usable |
| cny_rub | rgbi | 60 | -0.04051 | -0.33298 | 3430 | usable |
| cny_rub | rgb_itr | 60 | -0.04736 | -0.33523 | 3430 | usable |
| rgbi | rgb_itr | 60 | 0.99326 | 0.98079 | 6000 | usable |

Current correlation uses the latest 60 pairwise common observations. Full-overlap correlation is included only as retrospective context. Pairwise overlap is calculated separately for each pair; no global common calendar is imposed.

## Evidence quality and interpretation limits

- Minimum prior observations for percentile display: 60.
- Minimum pairwise observations for current correlation: 40.
- A metric below its support threshold is blank or marked limited, not replaced with a guessed value.
- No statistical-significance gate is imposed on every metric. Support, sample size and interpretation limits are shown instead.
- The report does not infer a future regime transition, conditional tail probability or causal relationship.
- The report reads the existing dataset only. It does not refresh, rewrite, clean or rebuild source data.
- This report is an information source for reasoning. The generator receives only the Probability Input JSON authored after reasoning.
