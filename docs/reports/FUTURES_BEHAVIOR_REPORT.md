# MOEX Futures Behaviour — Descriptive Report

**Run timestamp (UTC):** 2026-12-29T19:36:22.397075+00:00  
**Scope:** observed daily price, traded volume and open interest for IMOEXF, CNYRUBF, GLDRUBF and RGBIF.  
**Boundary:** descriptive analysis only. No forecasts, probabilities, target prices, trading signals, regime labels or position recommendations are produced.

## Data coverage

| secid | n | date_start | date_end | volume_unit | open_interest_unit |
| --- | --- | --- | --- | --- | --- |
| IMOEXF | 505 | 2025-01-03 | 2026-12-28 | contracts | contracts |
| CNYRUBF | 505 | 2025-01-03 | 2026-12-28 | contracts | contracts |
| GLDRUBF | 505 | 2025-01-03 | 2026-12-28 | contracts | contracts |
| RGBIF | 257 | 2025-12-23 | 2026-12-28 | contracts | contracts |

Volume and open interest are reported in contracts, as supplied by MOEX ISS. Native trade dates are retained in the local Parquet files. Missing or duplicate observations fail closed; this tool does not interpolate, deduplicate or synthesize rows.

## Latest 5/20/60-session summaries

| secid | window_sessions | support_n | price_oi_level_observations | support | price_change_pct | volume_sum_contracts | volume_mean_contracts | oi_change_contracts | oi_change_pct | corr_price_change_oi_change | corr_abs_price_change_volume | corr_price_change_volume | median_volume_to_oi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IMOEXF | 5 | 5 | 6 | reported | 0.01574 | 7357411.00000 | 1471482.20000 | -222584.00000 | -0.10155 | 0.16867 | 0.56991 | 0.31401 | 0.76181 |
| IMOEXF | 20 | 20 | 21 | reported | -0.07607 | 29424930.00000 | 1471246.50000 | -228844.00000 | -0.10410 | -0.11005 | 0.26594 | -0.01344 | 0.72336 |
| IMOEXF | 60 | 60 | 61 | reported | -0.05300 | 91393435.00000 | 1523223.91667 | -258758.00000 | -0.11613 | -0.02305 | 0.36869 | 0.08134 | 0.68122 |
| CNYRUBF | 5 | 5 | 6 | reported | -0.00559 | 16194496.00000 | 3238899.20000 | 592534.00000 | 0.03718 | 0.28431 | 0.87628 | -0.20618 | 0.17385 |
| CNYRUBF | 20 | 20 | 21 | reported | -0.01008 | 65571657.00000 | 3278582.85000 | 1207466.00000 | 0.07880 | 0.25570 | 0.57977 | -0.44828 | 0.21436 |
| CNYRUBF | 60 | 60 | 61 | reported | -0.01887 | 234931498.00000 | 3915524.96667 | -2656072.00000 | -0.13843 | 0.41883 | 0.51082 | 0.11719 | 0.22075 |
| GLDRUBF | 5 | 5 | 6 | reported | -0.02422 | 2348614.00000 | 469722.80000 | 4820.00000 | 0.00265 | -0.61830 | 0.62557 | -0.13390 | 0.25960 |
| GLDRUBF | 20 | 20 | 21 | reported | -0.02351 | 12800150.00000 | 640007.50000 | -115958.00000 | -0.05969 | -0.52104 | 0.26540 | 0.44769 | 0.31889 |
| GLDRUBF | 60 | 60 | 61 | reported | -0.15085 | 36485345.00000 | 608089.08333 | 279072.00000 | 0.18033 | -0.14495 | 0.49012 | 0.22856 | 0.31856 |
| RGBIF | 5 | 5 | 6 | reported | 0.01730 | 242915.00000 | 48583.00000 | 9898.00000 | 0.02579 | -0.39137 | 0.80408 | 0.87913 | 0.10749 |
| RGBIF | 20 | 20 | 21 | reported | -0.01929 | 689788.00000 | 34489.40000 | 75206.00000 | 0.23609 | -0.28111 | 0.81256 | -0.02030 | 0.07710 |
| RGBIF | 60 | 60 | 61 | reported | -0.01920 | 1412063.00000 | 23534.38333 | 38392.00000 | 0.10804 | -0.12699 | 0.77762 | -0.06711 | 0.05364 |

Price change is close-to-close over the selected source-observation window. Volume is summed/averaged over the same rows. OI change is the difference between the first and last OI values spanning the same number of session intervals. Correlations are descriptive sample statistics, not stable parameters or causal effects. A row marked insufficient is not interpreted.

## Largest daily OI changes in the latest 60 observations

| secid | trade_date | close | price_change_pct | volume_contracts | oi_level_contracts | oi_change_contracts | oi_change_pct |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IMOEXF | 2026-10-05 | 2323.00000 | 0.01752 | 1165238.00000 | 2392048.00000 | 163908.00000 | 0.07356 |
| IMOEXF | 2026-10-09 | 2403.00000 | 0.03958 | 1860003.00000 | 2179402.00000 | -148492.00000 | -0.06379 |
| IMOEXF | 2026-10-21 | 2448.00000 | -0.01151 | 2090876.00000 | 2487088.00000 | 257536.00000 | 0.11551 |
| IMOEXF | 2026-11-20 | 2357.00000 | -0.02724 | 2254404.00000 | 2115562.00000 | -159758.00000 | -0.07021 |
| IMOEXF | 2026-12-22 | 2163.00000 | 0.01621 | 2105685.00000 | 1980562.00000 | -211404.00000 | -0.09644 |
| CNYRUBF | 2026-10-05 | 12.77800 | 0.02150 | 8642720.00000 | 23011034.00000 | 3824344.00000 | 0.19932 |
| CNYRUBF | 2026-10-07 | 12.75300 | 0.00252 | 5241706.00000 | 22399904.00000 | -1841280.00000 | -0.07596 |
| CNYRUBF | 2026-10-13 | 12.56500 | 0.00367 | 4130667.00000 | 18861074.00000 | -1563628.00000 | -0.07656 |
| CNYRUBF | 2026-10-29 | 12.21900 | 0.01394 | 5570995.00000 | 21393932.00000 | 2037248.00000 | 0.10525 |
| CNYRUBF | 2026-11-11 | 12.38000 | -0.00234 | 3888816.00000 | 16780976.00000 | -1403506.00000 | -0.07718 |
| GLDRUBF | 2026-10-12 | 11288.90000 | -0.00929 | 455501.00000 | 1653502.00000 | 132974.00000 | 0.08745 |
| GLDRUBF | 2026-10-15 | 11271.00000 | 0.02281 | 522221.00000 | 1480588.00000 | -185804.00000 | -0.11150 |
| GLDRUBF | 2026-11-12 | 10322.00000 | -0.02943 | 655920.00000 | 1691708.00000 | 134312.00000 | 0.08624 |
| GLDRUBF | 2026-11-16 | 10381.00000 | 0.00387 | 641568.00000 | 1952266.00000 | 262392.00000 | 0.15527 |
| GLDRUBF | 2026-11-24 | 9485.20000 | -0.02486 | 765405.00000 | 1985924.00000 | -223908.00000 | -0.10132 |
| RGBIF | 2026-10-28 | 112.27000 | 0.00062 | 26006.00000 | 371948.00000 | 22710.00000 | 0.06503 |
| RGBIF | 2026-10-29 | 112.06000 | -0.00187 | 26271.00000 | 348508.00000 | -23440.00000 | -0.06302 |
| RGBIF | 2026-10-30 | 112.06000 | 0.00000 | 15791.00000 | 332720.00000 | -15788.00000 | -0.04530 |
| RGBIF | 2026-11-03 | 111.88000 | -0.00045 | 15682.00000 | 320984.00000 | -12490.00000 | -0.03745 |
| RGBIF | 2026-12-17 | 108.78000 | -0.00238 | 28992.00000 | 378950.00000 | 26674.00000 | 0.07572 |

These rows isolate the largest absolute daily percentage changes in open interest within each instrument's latest 60 source observations. They are event diagnostics, not evidence of participant identity, intent or direction. Inspect the dates against contract specifications and any series/roll methodology before interpreting a discontinuity.

## Price / OI / volume co-movement

| secid | n | price_up_oi_up_n | price_up_oi_flat_n | price_up_oi_down_n | price_flat_oi_up_n | price_flat_oi_flat_n | price_flat_oi_down_n | price_down_oi_up_n | price_down_oi_flat_n | price_down_oi_down_n | corr_price_change_oi_change_full | corr_abs_price_change_volume_full | corr_price_change_volume_full |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| IMOEXF | 504 | 134 | 0 | 104 | 0 | 0 | 0 | 148 | 0 | 118 | -0.04627 | 0.49168 | 0.03992 |
| CNYRUBF | 504 | 135 | 0 | 119 | 0 | 0 | 0 | 126 | 0 | 124 | 0.11018 | 0.36963 | 0.03310 |
| GLDRUBF | 504 | 133 | 0 | 129 | 0 | 0 | 0 | 121 | 0 | 121 | 0.04141 | 0.50952 | -0.12723 |
| RGBIF | 256 | 58 | 0 | 50 | 2 | 0 | 3 | 91 | 0 | 52 | -0.16489 | 0.58987 | -0.12204 |

The nine sign-combination counts describe whether price change and OI change were positive, negative or exactly zero on the same observation. They do not identify who opened or closed positions, whether the change was speculative or hedging, or which side initiated it. Every futures position has both a long and a short counterparty; aggregate OI alone cannot reveal directional net positioning.

## Interpretation constraints

- Rising OI is not, by itself, evidence of bullish or bearish positioning.
- Falling OI is not, by itself, evidence of position liquidation by a particular participant group.
- Price/volume/OI combinations are reported as observations, not translated into trader-folklore labels.
- Correlation does not establish causality or participant intent.
- The report contains no model fit, forecast, probability, threshold-based signal or trading recommendation.
- The tool reads local downloaded files only. Downloading is a separate explicit command.
