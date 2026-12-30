# Generator WF Test 1 — MBB + Quantile Bridge vs Plain MBB

**Run timestamp UTC:** 2026-12-29T23:36:14.061035+00:00  
**Purpose:** real historical point-in-time statistical forecast comparison.  
**Pairing:** identical raw MBB paths at every origin; candidate two is the same path cube transformed by the current quantile bridge.  
**Data:** existing local Parquet files, read-only.

## Frozen run configuration

| n_paths | block_length | seed_policy | base_seed | origin_step | minimum_matured_archive_windows | horizons | bootstrap_replicates | bootstrap_primary_block_origins | chunk_size | memory_budget_mb | series | data_config | config_sha256 | research_module_sha256 | generator_engine_sha256 | cli_sha256 | dataset_hashes | forecast_origins | development_origins | purged_origins | sealed_origins |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20000 | 5 | base_seed + origin_index * 1000003 modulo 2^32-1 | 20261229 | 5 | 756 | [5, 20, 60, 120, 240] | 1000 | {'5': 4, '20': 4, '60': 12, '120': 24, '240': 48} | 256 | 1024 | ['mcftr', 'rgb_itr', 'cny_rub', 'gold_rub'] | config\research\eda.yaml | 16b8392101940223cdaa968ab6222a9dbd74b7ef631aa6882e8e7ffeb887fc5e | c260fe5cd818432b3c370103d7c0a2c2d3fc294e6c91e05ebb1c3606f6c936da | 550a4231d88c519ebff4e15b746fbd164dc6b9a6e76fe1825f79bafc529c66d4 | a99da24984c20bfe6ae3a3161740340c34123c80ced919965670fc0a77f74ff1 | {'data\\interim\\mcftr_candles.parquet': 'ccad6e1ad96c10e8fa3a88527b26471cf7c2ee2e29b3ae8736b4c1967a0859aa', 'data\\interim\\rgb_itr_candles.parquet': 'ed1491cf01c077f570e35725a45d6fa9032cf11180942fe92d987aed35181ba1', 'data\\interim\\cny_rub_candles.parquet': '54f22bd807f9c50559f5ac821b3f9c60f43989893ef3121246e5bfb13068c436', 'data\\interim\\gold_rub_candles.parquet': '03dcb8fc22d98009e2b25c0758f99b52c89dc9b132a04984a8b56ae942833f1a'} | 247 | 149 | 48 | 50 |

## Actual market data

- Common return observations: **2,466**.
- Common source-clock range: **2016-11-21 to 2026-12-28**.
- Calendar gaps between common observations: median 1.00d, p95 3.00d, max 28.00d.
- Joint panel: MCFTR, RGBITR, CNY/RUB and RUB gold. Prices are intersected first, then close-to-close log returns are calculated on the common clock.
- IMOEX and RGBI price-index variants are excluded; their total-return counterparts are used.

| series | native_valid_price_observations | common_price_observations | native_rows_not_on_common_clock | common_return_observations | common_start | common_end |
| --- | --- | --- | --- | --- | --- | --- |
| mcftr | 2542 | 2467 | 75 | 2466 | 2016-11-18 | 2026-12-28 |
| rgb_itr | 6009 | 2467 | 3542 | 2466 | 2016-11-18 | 2026-12-28 |
| cny_rub | 3449 | 2467 | 982 | 2466 | 2016-11-18 | 2026-12-28 |
| gold_rub | 3119 | 2467 | 652 | 2466 | 2016-11-18 | 2026-12-28 |

### Input file SHA-256

- data\interim\mcftr_candles.parquet: ccad6e1ad96c10e8fa3a88527b26471cf7c2ee2e29b3ae8736b4c1967a0859aa
- data\interim\rgb_itr_candles.parquet: ed1491cf01c077f570e35725a45d6fa9032cf11180942fe92d987aed35181ba1
- data\interim\cny_rub_candles.parquet: 54f22bd807f9c50559f5ac821b3f9c60f43989893ef3121246e5bfb13068c436
- data\interim\gold_rub_candles.parquet: 03dcb8fc22d98009e2b25c0758f99b52c89dc9b132a04984a8b56ae942833f1a

## Walk-forward chronology

- Eligible origins: 247; development: 149; purged: 48; sealed: 50.
- Origins every 5 common observations. Sealed period is the latest 20% of eligible origins.
- Purge: at least 240 common observations between development and sealed periods.
- At origin t, bootstrap history ends at t. All bridge quantile archives contain only windows ending on/before t. Realized target is t+1 through t+h.

| split | origins | first_origin | last_origin | first_target_end | last_target_end |
| --- | --- | --- | --- | --- | --- |
| development | 149 | 2021-02-17 | 2024-02-13 | 2022-01-26 | 2025-01-23 |
| purged | 48 | 2024-02-20 | 2025-01-23 | 2025-01-30 | 2025-12-30 |
| sealed | 50 | 2025-01-30 | 2026-01-19 | 2026-01-12 | 2026-12-25 |

## Primary sealed-period results

Primary score is marginal CRPS standardized by trailing training-sample volatility. Positive bridge skill and positive plain-minus-bridge indicate bridge improvement. Inference is paired moving-block bootstrap over origins; Holm correction covers the eight primary series × horizon tests.

| series | horizon | origins | plain_crps_raw | bridge_crps_raw | bridge_skill_raw_pct | plain_crps_standardized | bridge_crps_standardized | bridge_skill_pct | plain_minus_bridge | block_length_origins | ci95_low | ci95_high | ci95_2x_low | ci95_2x_high | p_value | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mcftr | 5 | 50 | 0.019732 | 0.019823 | -0.45841 | 1.1953 | 1.2007 | -0.45734 | -0.0054664 | 4 | -0.011257 | 0.00051163 | -0.0098292 | 0.00037169 | 0.067932 | 0.40759 |
| rgb_itr | 5 | 50 | 0.0076068 | 0.0076695 | -0.8245 | 1.4651 | 1.4772 | -0.8237 | -0.012068 | 4 | -0.022194 | -0.0027492 | -0.023436 | -0.0013016 | 0.011988 | 0.095904 |
| cny_rub | 5 | 50 | 0.011533 | 0.011547 | -0.12513 | 0.94083 | 0.94196 | -0.12064 | -0.001135 | 4 | -0.006427 | 0.0051697 | -0.0052368 | 0.0053594 | 0.76424 | 1 |
| gold_rub | 5 | 50 | 0.014678 | 0.014731 | -0.35647 | 1.1523 | 1.1564 | -0.35823 | -0.0041277 | 4 | -0.010435 | 0.0037076 | -0.0099328 | 0.0043869 | 0.32468 | 1 |
| mcftr | 20 | 50 | 0.032192 | 0.032377 | -0.5729 | 1.9504 | 1.9615 | -0.56932 | -0.011104 | 4 | -0.075902 | 0.036552 | -0.078518 | 0.038874 | 0.69031 | 1 |
| rgb_itr | 20 | 50 | 0.017624 | 0.017911 | -1.6295 | 3.3932 | 3.4484 | -1.6277 | -0.05523 | 4 | -0.10611 | -0.0024443 | -0.087821 | 0.0030221 | 0.036963 | 0.25874 |
| cny_rub | 20 | 50 | 0.019125 | 0.018976 | 0.7782 | 1.5592 | 1.5466 | 0.80687 | 0.012581 | 4 | -0.029638 | 0.064071 | -0.021919 | 0.072351 | 0.66633 | 1 |
| gold_rub | 20 | 50 | 0.030147 | 0.030002 | 0.48174 | 2.3671 | 2.3557 | 0.48098 | 0.011385 | 4 | -0.0016697 | 0.03758 | 0.00053622 | 0.038079 | 0.37163 | 1 |

## Development results

| series | horizon | origins | plain_crps_standardized | bridge_crps_standardized | bridge_skill_pct | plain_minus_bridge |
| --- | --- | --- | --- | --- | --- | --- |
| mcftr | 5 | 149 | 1.3663 | 1.3734 | -0.51818 | -0.0070801 |
| rgb_itr | 5 | 149 | 1.6735 | 1.6882 | -0.87985 | -0.014724 |
| cny_rub | 5 | 149 | 1.7075 | 1.7254 | -1.0456 | -0.017854 |
| gold_rub | 5 | 149 | 1.4491 | 1.4582 | -0.63019 | -0.0091321 |
| mcftr | 20 | 149 | 2.8692 | 2.9008 | -1.1038 | -0.031671 |
| rgb_itr | 20 | 149 | 3.9068 | 3.928 | -0.54355 | -0.021235 |
| cny_rub | 20 | 149 | 3.2212 | 3.2836 | -1.9383 | -0.062438 |
| gold_rub | 20 | 149 | 3.1546 | 3.1773 | -0.71814 | -0.022655 |
| mcftr | 60 | 149 | 6.181 | 6.3209 | -2.2625 | -0.13985 |
| rgb_itr | 60 | 149 | 7.4494 | 7.3425 | 1.4342 | 0.10684 |
| cny_rub | 60 | 149 | 6.4965 | 6.637 | -2.1633 | -0.14054 |
| gold_rub | 60 | 149 | 6.6412 | 6.6708 | -0.44602 | -0.029621 |
| mcftr | 120 | 149 | 11.747 | 12.523 | -6.6046 | -0.77587 |
| rgb_itr | 120 | 149 | 11.227 | 11.091 | 1.2044 | 0.13522 |
| cny_rub | 120 | 149 | 10.602 | 11.238 | -6.0065 | -0.63679 |
| gold_rub | 120 | 149 | 10.58 | 10.967 | -3.6601 | -0.38722 |
| mcftr | 240 | 149 | 21.563 | 23.105 | -7.1544 | -1.5427 |
| rgb_itr | 240 | 149 | 16.998 | 16.476 | 3.07 | 0.52185 |
| cny_rub | 240 | 149 | 14.908 | 15.808 | -6.0397 | -0.9004 |
| gold_rub | 240 | 149 | 15.395 | 16.387 | -6.4395 | -0.9914 |

## Joint distribution guardrails

Energy Score uses standardized four-series cumulative returns; its ensemble pair term is estimated with eight random pairings. Variogram Score uses all six asset pairs with power 0.5. Lower is better.

### Sealed

| horizon | metric | origins | plain | bridge | bridge_skill_pct | plain_minus_bridge | block_length_origins | ci95_low | ci95_high | p_value |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | energy_score | 50 | 2.7575 | 2.7802 | -0.8233 | -0.022702 | 4 | -0.03594 | -0.0086485 | 0.004995 |
| 5 | variogram_score | 50 | 0.33972 | 0.36012 | -6.0049 | -0.0204 | 4 | -0.039743 | 0.002042 | 0.05994 |
| 20 | energy_score | 50 | 5.4768 | 5.5325 | -1.0179 | -0.055749 | 4 | -0.11808 | 0.017309 | 0.12488 |
| 20 | variogram_score | 50 | 0.77766 | 0.83147 | -6.9194 | -0.05381 | 4 | -0.10297 | 0.0053801 | 0.061938 |

### Development

| horizon | metric | origins | plain | bridge | bridge_skill_pct | plain_minus_bridge |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | energy_score | 149 | 3.6195 | 3.6512 | -0.87481 | -0.031664 |
| 5 | variogram_score | 149 | 0.76618 | 0.7892 | -3.0043 | -0.023019 |
| 20 | energy_score | 149 | 7.6989 | 7.7821 | -1.0811 | -0.083231 |
| 20 | variogram_score | 149 | 1.3986 | 1.4793 | -5.7646 | -0.080626 |
| 60 | energy_score | 149 | 15.552 | 15.671 | -0.76854 | -0.11952 |
| 60 | variogram_score | 149 | 2.4639 | 2.5322 | -2.7695 | -0.068239 |
| 120 | energy_score | 149 | 25.807 | 26.637 | -3.2166 | -0.8301 |
| 120 | variogram_score | 149 | 3.0991 | 3.2015 | -3.3019 | -0.10233 |
| 240 | energy_score | 149 | 39.555 | 40.438 | -2.232 | -0.88285 |
| 240 | variogram_score | 149 | 2.6678 | 2.7481 | -3.0117 | -0.080347 |

## Calibration and tail diagnostics — sealed

q05/q95 coverage is realized frequency outside forecast quantiles. PIT is a randomized finite-ensemble rank. Archive-tail Brier scores the event that the future return is below the point-in-time historical archive q05.

| horizon | series | candidate | origins | q05_coverage | q95_coverage | q05_loss_standardized | q50_loss_standardized | q95_loss_standardized | q05_exception_count | q95_exception_count | q05_exception_clusters | q95_exception_clusters | q05_kupiec_pof | q95_kupiec_pof | pit_mean | pit_std | archive_tail_brier | median_archive_n | median_archive_ess | minimum_archive_ess |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | cny_rub | mbb_quantile_bridge | 50 | 0.06 | 0.04 | 0.20836 | 0.62893 | 0.18704 | 3 | 2 | 3 | 2 | None | None | 0.44156 | 0.29637 | 0.057427 | 2098.5 | 419.18 | 395.9 |
| 5 | cny_rub | plain_mbb | 50 | 0.06 | 0.04 | 0.20596 | 0.62855 | 0.18813 | 3 | 2 | 3 | 2 | None | None | 0.44167 | 0.29141 | 0.056397 | 2098.5 | 419.18 | 395.9 |
| 5 | gold_rub | mbb_quantile_bridge | 50 | 0.02 | 0.06 | 0.2422 | 0.79367 | 0.25648 | 1 | 3 | 1 | 3 | None | None | 0.54343 | 0.29478 | 0.019788 | 2098.5 | 405.51 | 377.61 |
| 5 | gold_rub | plain_mbb | 50 | 0.02 | 0.06 | 0.24294 | 0.79415 | 0.25754 | 1 | 3 | 1 | 3 | None | None | 0.54255 | 0.29257 | 0.020584 | 2098.5 | 405.51 | 377.61 |
| 5 | mcftr | mbb_quantile_bridge | 50 | 0.12 | 0.08 | 0.21263 | 0.85012 | 0.21243 | 6 | 4 | 6 | 4 | None | None | 0.46401 | 0.35268 | 0.1146 | 2098.5 | 411.15 | 387.08 |
| 5 | mcftr | plain_mbb | 50 | 0.1 | 0.1 | 0.21682 | 0.84873 | 0.21233 | 5 | 5 | 5 | 5 | None | None | 0.46801 | 0.34251 | 0.11061 | 2098.5 | 411.15 | 387.08 |
| 5 | rgb_itr | mbb_quantile_bridge | 50 | 0.06 | 0.16 | 0.25306 | 0.98488 | 0.30517 | 3 | 8 | 3 | 8 | None | None | 0.5907 | 0.36533 | 0.05757 | 2098.5 | 415.36 | 396.21 |
| 5 | rgb_itr | plain_mbb | 50 | 0.06 | 0.18 | 0.2507 | 0.98507 | 0.30717 | 3 | 9 | 3 | 9 | None | None | 0.58733 | 0.35742 | 0.056436 | 2098.5 | 415.36 | 396.21 |
| 20 | cny_rub | mbb_quantile_bridge | 50 | 0.04 | 0 | 0.30501 | 1.0769 | 0.35139 | 2 | 0 | 1 | 0 | None | None | 0.38977 | 0.25654 | 0.038594 | 2083.5 | 91.793 | 88.676 |
| 20 | cny_rub | plain_mbb | 50 | 0.02 | 0 | 0.31205 | 1.0779 | 0.38484 | 1 | 0 | 1 | 0 | None | None | 0.4088 | 0.23029 | 0.039028 | 2083.5 | 91.793 | 88.676 |
| 20 | gold_rub | mbb_quantile_bridge | 50 | 0 | 0.08 | 0.36666 | 1.6714 | 0.49013 | 0 | 4 | 0 | 2 | None | None | 0.56055 | 0.29294 | 0.0006404 | 2083.5 | 89.334 | 83.572 |
| 20 | gold_rub | plain_mbb | 50 | 0 | 0.12 | 0.42314 | 1.6667 | 0.52021 | 0 | 6 | 0 | 2 | None | None | 0.56333 | 0.28046 | 0.0057778 | 2083.5 | 89.334 | 83.572 |
| 20 | mcftr | mbb_quantile_bridge | 50 | 0.06 | 0.02 | 0.37372 | 1.3631 | 0.30769 | 3 | 1 | 1 | 1 | None | None | 0.42637 | 0.29402 | 0.057488 | 2083.5 | 108.34 | 102.46 |
| 20 | mcftr | plain_mbb | 50 | 0.06 | 0 | 0.35742 | 1.35 | 0.33462 | 3 | 0 | 1 | 0 | None | None | 0.43462 | 0.27509 | 0.05609 | 2083.5 | 108.34 | 102.46 |
| 20 | rgb_itr | mbb_quantile_bridge | 50 | 0.06 | 0.2 | 0.52007 | 2.3182 | 0.62011 | 3 | 10 | 1 | 2 | None | None | 0.644 | 0.34312 | 0.057618 | 2083.5 | 112.16 | 106.51 |
| 20 | rgb_itr | plain_mbb | 50 | 0.06 | 0.22 | 0.52225 | 2.3183 | 0.60589 | 3 | 11 | 1 | 2 | None | None | 0.63327 | 0.3331 | 0.056637 | 2083.5 | 112.16 | 106.51 |

## Generated path diagnostics — sealed

Lag-1/5/20 signed-return ACF, lag-1/5 absolute-return ACF, lag-1 squared-return ACF, maximum drawdown, and cross-asset Pearson/Spearman correlations are structural diagnostics, not predictive scores.

| series | candidate | origins | mean_lag1_return_acf | mean_lag5_return_acf | mean_lag20_return_acf | mean_lag1_absolute_return_acf | mean_lag5_absolute_return_acf | mean_lag1_squared_return_acf | mean_max_drawdown_q05 | mean_max_drawdown_q50 | mean_max_drawdown_q95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cny_rub | mbb_quantile_bridge | 50 | -0.099234 | -0.003143 | -0.0014506 | 0.35393 | 0.00097399 | 0.28711 | -0.33498 | -0.16088 | -0.078383 |
| cny_rub | plain_mbb | 50 | -0.093124 | 0.00014623 | -6.4967e-05 | 0.35133 | 5.6512e-05 | 0.27995 | -0.36366 | -0.17362 | -0.081523 |
| gold_rub | mbb_quantile_bridge | 50 | -0.009392 | -0.0014057 | -0.00022684 | 0.21065 | 0.00024913 | 0.18017 | -0.33452 | -0.15662 | -0.078727 |
| gold_rub | plain_mbb | 50 | -0.0060431 | 0.00013802 | 2.571e-05 | 0.21056 | 4.3072e-05 | 0.17744 | -0.34065 | -0.16317 | -0.081336 |
| mcftr | mbb_quantile_bridge | 50 | -0.075554 | -0.0017657 | 6.5843e-05 | 0.24451 | 0.0022309 | 0.16091 | -0.62231 | -0.18123 | -0.086757 |
| mcftr | plain_mbb | 50 | -0.071059 | 8.9396e-05 | -4.2806e-06 | 0.23951 | 6.1182e-05 | 0.15495 | -0.58801 | -0.19406 | -0.088603 |
| rgb_itr | mbb_quantile_bridge | 50 | 0.11746 | -0.0064526 | -0.0034416 | 0.31541 | 0.0054707 | 0.078972 | -0.1923 | -0.05944 | -0.02586 |
| rgb_itr | plain_mbb | 50 | 0.1269 | 4.1661e-05 | 5.2826e-05 | 0.31423 | -3.4264e-05 | 0.075624 | -0.20538 | -0.053393 | -0.023431 |

| horizon | series_a | series_b | candidate | origins | mean_pearson | mean_spearman |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | cny_rub | gold_rub | mbb_quantile_bridge | 50 | 0.6869 | 0.66701 |
| 20 | cny_rub | gold_rub | plain_mbb | 50 | 0.72609 | 0.66854 |
| 20 | mcftr | cny_rub | mbb_quantile_bridge | 50 | -0.18149 | -0.16265 |
| 20 | mcftr | cny_rub | plain_mbb | 50 | -0.30324 | -0.16497 |
| 20 | mcftr | gold_rub | mbb_quantile_bridge | 50 | -0.1238 | -0.10663 |
| 20 | mcftr | gold_rub | plain_mbb | 50 | -0.19902 | -0.10869 |
| 20 | mcftr | rgb_itr | mbb_quantile_bridge | 50 | 0.44399 | 0.4058 |
| 20 | mcftr | rgb_itr | plain_mbb | 50 | 0.62931 | 0.40874 |
| 20 | rgb_itr | cny_rub | mbb_quantile_bridge | 50 | -0.28768 | -0.27773 |
| 20 | rgb_itr | cny_rub | plain_mbb | 50 | -0.40744 | -0.28011 |
| 20 | rgb_itr | gold_rub | mbb_quantile_bridge | 50 | -0.18569 | -0.18204 |
| 20 | rgb_itr | gold_rub | plain_mbb | 50 | -0.26286 | -0.18389 |
| 240 | cny_rub | gold_rub | mbb_quantile_bridge | 50 | 0.71116 | 0.70426 |
| 240 | cny_rub | gold_rub | plain_mbb | 50 | 0.72638 | 0.70548 |
| 240 | mcftr | cny_rub | mbb_quantile_bridge | 50 | -0.28056 | -0.25657 |
| 240 | mcftr | cny_rub | plain_mbb | 50 | -0.30147 | -0.25785 |
| 240 | mcftr | gold_rub | mbb_quantile_bridge | 50 | -0.1851 | -0.17143 |
| 240 | mcftr | gold_rub | plain_mbb | 50 | -0.19807 | -0.17236 |
| 240 | mcftr | rgb_itr | mbb_quantile_bridge | 50 | 0.57157 | 0.56504 |
| 240 | mcftr | rgb_itr | plain_mbb | 50 | 0.62934 | 0.56643 |
| 240 | rgb_itr | cny_rub | mbb_quantile_bridge | 50 | -0.36871 | -0.36022 |
| 240 | rgb_itr | cny_rub | plain_mbb | 50 | -0.40671 | -0.36152 |
| 240 | rgb_itr | gold_rub | mbb_quantile_bridge | 50 | -0.23681 | -0.23263 |
| 240 | rgb_itr | gold_rub | plain_mbb | 50 | -0.26312 | -0.23364 |

## Historical quantile archive support

Bridge targets use overlapping historical cumulative-return windows ending no later than each origin. Raw archive count overstates independent support. archive_ess is an initial-positive-sequence effective sample-size estimate truncated at the overlap horizon. Long-horizon bridge targets are exploratory when ESS is low.

| horizon | series | candidate | origins | median_archive_n | median_archive_ess | minimum_archive_ess |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | cny_rub | mbb_quantile_bridge | 50 | 2098.5 | 419.18 | 395.9 |
| 5 | cny_rub | plain_mbb | 50 | 2098.5 | 419.18 | 395.9 |
| 5 | gold_rub | mbb_quantile_bridge | 50 | 2098.5 | 405.51 | 377.61 |
| 5 | gold_rub | plain_mbb | 50 | 2098.5 | 405.51 | 377.61 |
| 5 | mcftr | mbb_quantile_bridge | 50 | 2098.5 | 411.15 | 387.08 |
| 5 | mcftr | plain_mbb | 50 | 2098.5 | 411.15 | 387.08 |
| 5 | rgb_itr | mbb_quantile_bridge | 50 | 2098.5 | 415.36 | 396.21 |
| 5 | rgb_itr | plain_mbb | 50 | 2098.5 | 415.36 | 396.21 |
| 20 | cny_rub | mbb_quantile_bridge | 50 | 2083.5 | 91.793 | 88.676 |
| 20 | cny_rub | plain_mbb | 50 | 2083.5 | 91.793 | 88.676 |
| 20 | gold_rub | mbb_quantile_bridge | 50 | 2083.5 | 89.334 | 83.572 |
| 20 | gold_rub | plain_mbb | 50 | 2083.5 | 89.334 | 83.572 |
| 20 | mcftr | mbb_quantile_bridge | 50 | 2083.5 | 108.34 | 102.46 |
| 20 | mcftr | plain_mbb | 50 | 2083.5 | 108.34 | 102.46 |
| 20 | rgb_itr | mbb_quantile_bridge | 50 | 2083.5 | 112.16 | 106.51 |
| 20 | rgb_itr | plain_mbb | 50 | 2083.5 | 112.16 | 106.51 |
| 60 | cny_rub | mbb_quantile_bridge | 50 | 2043.5 | 36.899 | 35.798 |
| 60 | cny_rub | plain_mbb | 50 | 2043.5 | 36.899 | 35.798 |
| 60 | gold_rub | mbb_quantile_bridge | 50 | 2043.5 | 36.028 | 33.799 |
| 60 | gold_rub | plain_mbb | 50 | 2043.5 | 36.028 | 33.799 |
| 60 | mcftr | mbb_quantile_bridge | 50 | 2043.5 | 29.235 | 25.813 |
| 60 | mcftr | plain_mbb | 50 | 2043.5 | 29.235 | 25.813 |
| 60 | rgb_itr | mbb_quantile_bridge | 50 | 2043.5 | 34.493 | 33.764 |
| 60 | rgb_itr | plain_mbb | 50 | 2043.5 | 34.493 | 33.764 |
| 120 | cny_rub | mbb_quantile_bridge | 50 | 1983.5 | 19.443 | 17.363 |
| 120 | cny_rub | plain_mbb | 50 | 1983.5 | 19.443 | 17.363 |
| 120 | gold_rub | mbb_quantile_bridge | 50 | 1983.5 | 17.528 | 16.099 |
| 120 | gold_rub | plain_mbb | 50 | 1983.5 | 17.528 | 16.099 |
| 120 | mcftr | mbb_quantile_bridge | 50 | 1983.5 | 14.911 | 13.46 |
| 120 | mcftr | plain_mbb | 50 | 1983.5 | 14.911 | 13.46 |
| 120 | rgb_itr | mbb_quantile_bridge | 50 | 1983.5 | 16.742 | 15.772 |
| 120 | rgb_itr | plain_mbb | 50 | 1983.5 | 16.742 | 15.772 |
| 240 | cny_rub | mbb_quantile_bridge | 50 | 1863.5 | 12.365 | 11.328 |
| 240 | cny_rub | plain_mbb | 50 | 1863.5 | 12.365 | 11.328 |
| 240 | gold_rub | mbb_quantile_bridge | 50 | 1863.5 | 9.6517 | 9.1834 |
| 240 | gold_rub | plain_mbb | 50 | 1863.5 | 9.6517 | 9.1834 |
| 240 | mcftr | mbb_quantile_bridge | 50 | 1863.5 | 9.8717 | 9.3578 |
| 240 | mcftr | plain_mbb | 50 | 1863.5 | 9.8717 | 9.3578 |
| 240 | rgb_itr | mbb_quantile_bridge | 50 | 1863.5 | 8.8665 | 7.1266 |
| 240 | rgb_itr | plain_mbb | 50 | 1863.5 | 8.8665 | 7.1266 |

## Interpretation boundary

- This is a forecast test on future realized market returns, not a code-correctness test.
- Identical raw paths isolate the incremental effect of applying the current quantile bridge.
- Primary inference is limited to 5/20-session horizons. 60/120/240 are secondary or exploratory; effective archive support and sealed-origin count may be inadequate.
- Bootstrap intervals quantify variation across forecast origins, not all uncertainty in estimating historical archive quantiles.
- CRPS and joint proper scores take priority; calibration, tails and path diagnostics are guardrails.
- No conditional features, Probability Input JSON, scenario allocation, FHS or LLM-generated input is involved.
- No automatic GO/DEAD verdict is assigned from one metric. The decision must combine skill, uncertainty, calibration, joint scores, path distortions and effective support.

## Local artifacts

- Per-origin scores, joint scores, path diagnostics and origin manifest are written under data/processed/generator_wf_test1/ and must remain local-only.
- This Markdown report is the research artifact intended for docs/research/ and subsequent review.
