# Exploratory Data Analysis: Market Reference Series

> Generated 2026-12-26T19:43:39.815441+00:00. Historical description only, not a forecast or trading signal.

## 1. Scope

EDA reads the already downloaded local Parquet candles. It does not call MOEX, rerun Data Audit, repair source data, or mutate source files. A complete run requires every enabled series in the configured research universe.

Series: imoex, mcftr, gold_rub, cny_rub, rgbi, rgb_itr. Horizons: [5, 20, 60, 240] trading observations.

## 2. Data coverage

| series | observations | first_date | last_date |
| --- | --- | --- | --- |
| imoex | 7336 | 1997-09-22 | 2026-12-26 |
| mcftr | 2541 | 2016-11-18 | 2026-12-25 |
| gold_rub | 3117 | 2013-10-21 | 2026-12-25 |
| cny_rub | 3447 | 2013-04-15 | 2026-12-25 |
| rgbi | 6011 | 2002-12-30 | 2026-12-26 |
| rgb_itr | 6006 | 2002-12-30 | 2026-12-26 |

Univariate metrics retain each series' own observed timestamps. Cross-market metrics use exact timestamp intersections. No forward fill, calendar interpolation, or synthetic observations are introduced.

## 3. Univariate distributions, momentum and trendiness

Daily close-to-close log return is ln(P[t]/P[t-1]). Moments and quantiles are empirical. Momentum is the sum of the last h log returns. Volatility-adjusted momentum divides this sum by the sample standard deviation over that window times sqrt(h); it is descriptive, not a forecast Sharpe ratio.

Trendiness includes the efficiency ratio abs(net log-price move)/sum(abs(daily log-price moves)), OLS slope and R-squared on log price, and directional consistency. Sign persistence and longest positive/negative streaks describe observed return sequences.

### Return distributions

| series | n_returns | date_start | date_end | mean_daily | median_daily | std_daily | skew | excess_kurtosis | positive_share | negative_share | q01 | q05 | q25 | q50 | q75 | q95 | q99 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7335 | 1997-09-23 | 2026-12-26 | 0.00042185 | 0.00089467 | 0.023351 | -0.56347 | 30.458 | 0.52938 | 0.46858 | -0.069686 | -0.031938 | -0.00778 | 0.00089467 | 0.0098411 | 0.029909 | 0.060434 |
| mcftr | 2540 | 2016-11-21 | 2026-12-25 | 0.00032311 | 0.00095105 | 0.015867 | -6.3815 | 176.7 | 0.5437 | 0.4563 | -0.03821 | -0.019684 | -0.0054329 | 0.00095105 | 0.007023 | 0.019291 | 0.033682 |
| gold_rub | 3116 | 2013-10-23 | 2026-12-25 | 0.00062957 | 0.00029222 | 0.015572 | 1.0635 | 13.961 | 0.50834 | 0.48363 | -0.042279 | -0.021751 | -0.0062557 | 0.00029222 | 0.0075912 | 0.022521 | 0.042953 |
| cny_rub | 3446 | 2013-04-16 | 2026-12-25 | 0.00025643 | 0.00011218 | 0.013084 | 1.9593 | 41.492 | 0.5058 | 0.48955 | -0.032477 | -0.016247 | -0.0047756 | 0.00011218 | 0.0049282 | 0.017121 | 0.035468 |
| rgbi | 6010 | 2003-01-04 | 2026-12-26 | 1.5616e-05 | 0 | 0.0055176 | -3.8793 | 154.03 | 0.49418 | 0.47471 | -0.012972 | -0.0051123 | -0.0010809 | 0 | 0.0011235 | 0.0052622 | 0.0123 |
| rgb_itr | 6005 | 2003-01-04 | 2026-12-26 | 0.0003413 | 0.00034758 | 0.0054133 | -3.755 | 152.39 | 0.59017 | 0.39617 | -0.012173 | -0.0047242 | -0.00074361 | 0.00034758 | 0.0014435 | 0.0055284 | 0.012741 |

### Momentum

| series | momentum_5d | momentum_vol_adj_5d | momentum_20d | momentum_vol_adj_20d | momentum_60d | momentum_vol_adj_60d | momentum_240d | momentum_vol_adj_240d | momentum_acceleration_5d | momentum_acceleration_20d | momentum_acceleration_60d | momentum_acceleration_240d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 0.036628 | 1.6483 | -0.029007 | -0.67887 | -0.11227 | -1.3579 | -0.23098 | -1.0946 | 0.082591 | 0.07251 | -0.1827 | -0.095516 |
| mcftr | 0.013032 | 0.41943 | -0.04983 | -0.90245 | -0.0055268 | -0.054557 | -0.13117 | -0.60489 | 0.024378 | 0.0019823 | -0.085855 | -0.13642 |
| gold_rub | -0.022898 | -0.83024 | -0.0018721 | -0.036339 | -0.15174 | -1.1548 | -0.19249 | -0.64207 | -0.01565 | 0.088476 | -0.2518 | -0.45907 |
| cny_rub | -0.012338 | -1.1038 | -0.0056602 | -0.29691 | -0.013789 | -0.2688 | 0.094269 | 0.66974 | -0.013468 | -0.014879 | -0.11216 | 0.26693 |
| rgbi | 0.022278 | 3.1282 | -0.0062622 | -0.34027 | -0.018491 | -0.87899 | -0.081694 | -1.549 | 0.03972 | 0.0074852 | -0.0013016 | -0.18037 |
| rgb_itr | 0.024222 | 3.6579 | 0.0012372 | 0.067271 | 0.0042465 | 0.19962 | 0.0038585 | 0.074309 | 0.039387 | 0.0075747 | 0.0014616 | -0.19602 |

### Trendiness and directional persistence

| series | trend_er_5d | trend_slope_5d | trend_r2_5d | trend_directional_consistency_5d | trend_er_20d | trend_slope_20d | trend_r2_20d | trend_directional_consistency_20d | trend_er_60d | trend_slope_60d | trend_r2_60d | trend_directional_consistency_60d | trend_er_240d | trend_slope_240d | trend_r2_240d | trend_directional_consistency_240d | acf_1 | acf_5 | sign_persistence | positive_longest_streak | negative_longest_streak |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 0.72444 | 0.0066618 | 0.80828 | 0.8 | 0.2019 | -0.0019205 | 0.58369 | 0.5 | 0.22268 | -0.0028833 | 0.89907 | 0.5 | 0.095048 | -0.00088268 | 0.42781 | 0.49583 | 0.064875 | -0.027553 | 0.51595 | 13 | 14 |
| mcftr | 0.22526 | 0.0041296 | 0.46234 | 0.6 | 0.23003 | -0.0024534 | 0.62338 | 0.6 | 0.0083534 | -0.0012317 | 0.27318 | 0.45 | 0.052006 | -0.00065193 | 0.33293 | 0.49167 | -0.074083 | -0.009817 | 0.52501 | 11 | 14 |
| gold_rub | 0.48194 | -0.0045068 | 0.39277 | 0.6 | 0.010492 | -0.0012121 | 0.14137 | 0.5 | 0.18435 | -0.002946 | 0.76766 | 0.6 | 0.053908 | -0.00076762 | 0.33796 | 0.54167 | -0.00040872 | -0.0071502 | 0.49759 | 12 | 10 |
| cny_rub | 0.60412 | -0.0021 | 0.55779 | 0.8 | 0.088978 | -0.00047517 | 0.29381 | 0.4 | 0.044269 | -0.00020926 | 0.082478 | 0.46667 | 0.055858 | 0.00063535 | 0.53592 | 0.54167 | 0.0021893 | 0.035 | 0.49753 | 12 | 11 |
| rgbi | 1 | 0.0042567 | 0.90716 | 1 | 0.10545 | -0.00063111 | 0.32 | 0.55 | 0.16342 | -0.00061295 | 0.86149 | 0.53333 | 0.15125 | -0.00038232 | 0.80891 | 0.5 | -0.030966 | 0.070257 | 0.53886 | 15 | 15 |
| rgb_itr | 1 | 0.0046092 | 0.93002 | 1 | 0.020529 | -0.00026015 | 0.075811 | 0.45 | 0.036404 | -0.00024542 | 0.50883 | 0.55 | 0.0070842 | -2.8487e-05 | 0.02359 | 0.5625 | -0.027298 | 0.073811 | 0.57295 | 18 | 15 |

## 4. Volatility dynamics and high-volatility episodes

Realized volatility is rolling sample standard deviation of daily log returns, annualized by sqrt(252). Persistence uses lag-1 autocorrelation of absolute and squared daily returns, plus lag-1 autocorrelation of non-overlapping realized-volatility blocks. This avoids mechanical inflation from adjacent rolling windows sharing observations. Volatility-of-volatility, latest-window log-volatility slope and its change versus the preceding window provide complementary measures.

High-volatility thresholds are expanding historical quantiles of prior observations, shifted by one observation. This is an expanding-memory threshold, not a finite rolling lookback. Today's value cannot influence its own threshold. The first eligible threshold requires at least max(60, window) realized-volatility observations. Episodes are descriptive, not a regime classifier.

| series | window | n | rv_latest_annualized | rv_median_annualized | rv_p90_annualized | volatility_of_volatility | log_rv_slope_latest_window | abs_return_acf_1 | squared_return_acf_1 | nonoverlap_rv_n | nonoverlap_rv_acf_1 | log_rv_slope_acceleration | longest_rising_vol_streak | longest_falling_vol_streak |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 20 | 7326 | 0.15167 | 0.21703 | 0.51431 | 0.23421 | -0.022273 | 0.37729 | 0.26564 | 367 | 0.70341 | -0.043305 | 13 | 13 |
| imoex | 60 | 7306 | 0.16944 | 0.2387 | 0.56036 | 0.22054 | -0.0041657 | 0.37729 | 0.26564 | 122 | 0.61646 | 0.00029767 | 15 | 18 |
| imoex | 240 | 7216 | 0.21623 | 0.25387 | 0.58195 | 0.19648 | 0.00043461 | 0.37729 | 0.26564 | 31 | 0.62566 | 0.00089356 | 30 | 35 |
| mcftr | 20 | 2531 | 0.196 | 0.15309 | 0.31424 | 0.16462 | -0.0056972 | 0.29904 | 0.19347 | 127 | 0.55646 | -0.0085443 | 13 | 11 |
| mcftr | 60 | 2511 | 0.20761 | 0.15379 | 0.31507 | 0.15049 | -0.0067722 | 0.29904 | 0.19347 | 42 | 0.23599 | -0.011832 | 16 | 21 |
| mcftr | 240 | 2421 | 0.22221 | 0.17466 | 0.29882 | 0.12181 | 0.00025625 | 0.29904 | 0.19347 | 11 | -0.18989 | 0.00021867 | 28 | 19 |
| gold_rub | 20 | 3107 | 0.18286 | 0.17324 | 0.34246 | 0.12794 | -0.031581 | 0.2764 | 0.27972 | 156 | 0.41453 | -0.049164 | 17 | 10 |
| gold_rub | 60 | 3087 | 0.26928 | 0.18003 | 0.32954 | 0.1141 | 0.0039261 | 0.2764 | 0.27972 | 52 | 0.39449 | 0.0093645 | 10 | 10 |
| gold_rub | 240 | 2997 | 0.3072 | 0.19483 | 0.36805 | 0.09062 | 0.001364 | 0.2764 | 0.27972 | 13 | -0.12594 | 0.0012384 | 17 | 18 |
| cny_rub | 20 | 3437 | 0.067669 | 0.12575 | 0.26241 | 0.13254 | -0.026136 | 0.39809 | 0.30157 | 172 | 0.53252 | -0.027755 | 12 | 16 |
| cny_rub | 60 | 3417 | 0.10513 | 0.13247 | 0.26255 | 0.12236 | -0.003838 | 0.39809 | 0.30157 | 57 | 0.42245 | -0.00075335 | 17 | 16 |
| cny_rub | 240 | 3327 | 0.14423 | 0.14685 | 0.36941 | 0.1025 | 0.0002848 | 0.39809 | 0.30157 | 14 | 0.019907 | 0.0011294 | 28 | 19 |
| rgbi | 20 | 6001 | 0.065327 | 0.033907 | 0.091688 | 0.070013 | 0.044102 | 0.39913 | 0.12663 | 301 | 0.56487 | 0.033967 | 12 | 16 |
| rgbi | 60 | 5981 | 0.043113 | 0.040145 | 0.10108 | 0.065897 | -0.001978 | 0.39913 | 0.12663 | 100 | 0.45308 | 0.010624 | 25 | 21 |
| rgbi | 240 | 5891 | 0.054043 | 0.049413 | 0.15568 | 0.05748 | -0.00038026 | 0.39913 | 0.12663 | 25 | -0.039283 | 0.0015805 | 18 | 26 |
| rgb_itr | 20 | 5996 | 0.065284 | 0.033974 | 0.089625 | 0.068475 | 0.04347 | 0.39424 | 0.12496 | 300 | 0.5534 | 0.039562 | 16 | 16 |
| rgb_itr | 60 | 5976 | 0.043597 | 0.039505 | 0.099814 | 0.064424 | -0.0017751 | 0.39424 | 0.12496 | 100 | 0.46857 | 0.010442 | 25 | 25 |
| rgb_itr | 240 | 5886 | 0.053208 | 0.048429 | 0.15185 | 0.056214 | -0.00033547 | 0.39424 | 0.12496 | 25 | -0.037854 | 0.0016322 | 33 | 26 |

### High-volatility episodes

| series | window | threshold_quantile | threshold_method | eligible_days | high_vol_share | episode_count | mean_episode_days | max_episode_days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 20 | 0.8 | expanding_past_only_shift_1 | 7266 | 0.057528 | 26 | 16.077 | 78 |
| imoex | 20 | 0.9 | expanding_past_only_shift_1 | 7266 | 0.021332 | 6 | 25.833 | 68 |
| imoex | 20 | 0.95 | expanding_past_only_shift_1 | 7266 | 0.013487 | 3 | 32.667 | 49 |
| imoex | 60 | 0.8 | expanding_past_only_shift_1 | 7246 | 0.052443 | 8 | 47.5 | 118 |
| imoex | 60 | 0.9 | expanding_past_only_shift_1 | 7246 | 0.031052 | 3 | 75 | 89 |
| imoex | 60 | 0.95 | expanding_past_only_shift_1 | 7246 | 0.026359 | 5 | 38.2 | 60 |
| imoex | 240 | 0.8 | expanding_past_only_shift_1 | 6976 | 0.075258 | 3 | 175 | 240 |
| imoex | 240 | 0.9 | expanding_past_only_shift_1 | 6976 | 0.018922 | 3 | 44 | 87 |
| imoex | 240 | 0.95 | expanding_past_only_shift_1 | 6976 | 0.0054472 | 3 | 12.667 | 34 |
| mcftr | 20 | 0.8 | expanding_past_only_shift_1 | 2471 | 0.33064 | 46 | 17.761 | 174 |
| mcftr | 20 | 0.9 | expanding_past_only_shift_1 | 2471 | 0.16512 | 26 | 15.692 | 77 |
| mcftr | 20 | 0.95 | expanding_past_only_shift_1 | 2471 | 0.066775 | 13 | 12.692 | 52 |
| mcftr | 60 | 0.8 | expanding_past_only_shift_1 | 2451 | 0.34353 | 23 | 36.609 | 249 |
| mcftr | 60 | 0.9 | expanding_past_only_shift_1 | 2451 | 0.1326 | 9 | 36.111 | 105 |
| mcftr | 60 | 0.95 | expanding_past_only_shift_1 | 2451 | 0.074663 | 7 | 26.143 | 83 |
| mcftr | 240 | 0.8 | expanding_past_only_shift_1 | 2181 | 0.38514 | 7 | 120 | 270 |
| mcftr | 240 | 0.9 | expanding_past_only_shift_1 | 2181 | 0.29757 | 8 | 81.125 | 238 |
| mcftr | 240 | 0.95 | expanding_past_only_shift_1 | 2181 | 0.26823 | 6 | 97.5 | 232 |
| gold_rub | 20 | 0.8 | expanding_past_only_shift_1 | 3047 | 0.16672 | 21 | 24.19 | 86 |
| gold_rub | 20 | 0.9 | expanding_past_only_shift_1 | 3047 | 0.094191 | 14 | 20.5 | 78 |
| gold_rub | 20 | 0.95 | expanding_past_only_shift_1 | 3047 | 0.042337 | 7 | 18.429 | 39 |
| gold_rub | 60 | 0.8 | expanding_past_only_shift_1 | 3027 | 0.15395 | 6 | 77.667 | 152 |
| gold_rub | 60 | 0.9 | expanding_past_only_shift_1 | 3027 | 0.074001 | 5 | 44.8 | 109 |
| gold_rub | 60 | 0.95 | expanding_past_only_shift_1 | 3027 | 0.040634 | 3 | 41 | 65 |
| gold_rub | 240 | 0.8 | expanding_past_only_shift_1 | 2757 | 0.13239 | 4 | 91.25 | 242 |
| gold_rub | 240 | 0.9 | expanding_past_only_shift_1 | 2757 | 0.11679 | 4 | 80.5 | 237 |
| gold_rub | 240 | 0.95 | expanding_past_only_shift_1 | 2757 | 0.10736 | 5 | 59.2 | 222 |
| cny_rub | 20 | 0.8 | expanding_past_only_shift_1 | 3377 | 0.20462 | 32 | 21.594 | 133 |
| cny_rub | 20 | 0.9 | expanding_past_only_shift_1 | 3377 | 0.10423 | 20 | 17.6 | 82 |
| cny_rub | 20 | 0.95 | expanding_past_only_shift_1 | 3377 | 0.068404 | 16 | 14.438 | 60 |
| cny_rub | 60 | 0.8 | expanding_past_only_shift_1 | 3357 | 0.18171 | 13 | 46.923 | 161 |
| cny_rub | 60 | 0.9 | expanding_past_only_shift_1 | 3357 | 0.10992 | 6 | 61.5 | 146 |
| cny_rub | 60 | 0.95 | expanding_past_only_shift_1 | 3357 | 0.071492 | 11 | 21.818 | 89 |
| cny_rub | 240 | 0.8 | expanding_past_only_shift_1 | 3087 | 0.17622 | 2 | 272 | 283 |
| cny_rub | 240 | 0.9 | expanding_past_only_shift_1 | 3087 | 0.16456 | 2 | 254 | 270 |
| cny_rub | 240 | 0.95 | expanding_past_only_shift_1 | 3087 | 0.1542 | 2 | 238 | 253 |
| rgbi | 20 | 0.8 | expanding_past_only_shift_1 | 5941 | 0.22993 | 48 | 28.458 | 203 |
| rgbi | 20 | 0.9 | expanding_past_only_shift_1 | 5941 | 0.099478 | 29 | 20.379 | 190 |
| rgbi | 20 | 0.95 | expanding_past_only_shift_1 | 5941 | 0.04309 | 10 | 25.6 | 83 |
| rgbi | 60 | 0.8 | expanding_past_only_shift_1 | 5921 | 0.22598 | 23 | 58.174 | 228 |
| rgbi | 60 | 0.9 | expanding_past_only_shift_1 | 5921 | 0.098801 | 9 | 65 | 199 |
| rgbi | 60 | 0.95 | expanding_past_only_shift_1 | 5921 | 0.045938 | 5 | 54.4 | 167 |
| rgbi | 240 | 0.8 | expanding_past_only_shift_1 | 5651 | 0.23766 | 6 | 223.83 | 368 |
| rgbi | 240 | 0.9 | expanding_past_only_shift_1 | 5651 | 0.091134 | 2 | 257.5 | 275 |
| rgbi | 240 | 0.95 | expanding_past_only_shift_1 | 5651 | 0.06459 | 3 | 121.67 | 237 |
| rgb_itr | 20 | 0.8 | expanding_past_only_shift_1 | 5936 | 0.23181 | 50 | 27.52 | 203 |
| rgb_itr | 20 | 0.9 | expanding_past_only_shift_1 | 5936 | 0.09754 | 29 | 19.966 | 190 |
| rgb_itr | 20 | 0.95 | expanding_past_only_shift_1 | 5936 | 0.043127 | 11 | 23.273 | 83 |
| rgb_itr | 60 | 0.8 | expanding_past_only_shift_1 | 5916 | 0.22498 | 29 | 45.897 | 228 |
| rgb_itr | 60 | 0.9 | expanding_past_only_shift_1 | 5916 | 0.098039 | 11 | 52.727 | 197 |
| rgb_itr | 60 | 0.95 | expanding_past_only_shift_1 | 5916 | 0.046146 | 5 | 54.6 | 167 |
| rgb_itr | 240 | 0.8 | expanding_past_only_shift_1 | 5646 | 0.23822 | 6 | 224.17 | 368 |
| rgb_itr | 240 | 0.9 | expanding_past_only_shift_1 | 5646 | 0.091215 | 2 | 257.5 | 275 |
| rgb_itr | 240 | 0.95 | expanding_past_only_shift_1 | 5646 | 0.051541 | 4 | 72.75 | 237 |

## 5. Relative strength

Pairwise relative strength is the difference between aligned log returns, equivalent to the log change in relative wealth. Positive values favour asset A. Price-return and total-return versions of the same index family are excluded from cross-market ranking: IMOEX/MCFTR and RGBI/RGBITR. Their differences are methodology comparisons, not independent markets.

| asset_a | asset_b | n_common | date_start | date_end | rs_mean_daily | rs_vol_daily | rs_positive_share | rs_persistence | rs_volatility_20d | rs_reversal_20d | rs_5d | rs_acceleration_5d | rs_20d | rs_acceleration_20d | rs_60d | rs_acceleration_60d | rs_240d | rs_acceleration_240d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | gold_rub | 3099 | 2013-10-23 | 2026-12-25 | -0.00054347 | 0.022544 | 0.50468 | 0.4929 | 0.016535 | 1 | 0.035839 | 0.04755 | -0.068513 | -0.10167 | 0.099466 | 0.16104 | -0.050576 | 0.29292 |
| imoex | cny_rub | 3428 | 2013-04-16 | 2026-12-25 | -5.7156e-05 | 0.021748 | 0.51459 | 0.50832 | 0.012018 | 0 | 0.025279 | 0.045368 | -0.064725 | 0.0016898 | -0.038484 | 0.0214 | -0.33733 | -0.43309 |
| imoex | rgbi | 5958 | 2003-01-04 | 2026-12-26 | 0.00034144 | 0.017883 | 0.52132 | 0.49522 | 0.0068354 | 0 | 0.01435 | 0.042871 | -0.022745 | 0.065025 | -0.093779 | -0.19868 | -0.13999 | 0.061247 |
| imoex | rgb_itr | 5953 | 2003-01-04 | 2026-12-26 | 2.7311e-05 | 0.01791 | 0.51218 | 0.49278 | 0.0068953 | 0 | 0.012406 | 0.043205 | -0.030244 | 0.064936 | -0.11652 | -0.20074 | -0.22577 | 0.07597 |
| mcftr | gold_rub | 2465 | 2016-11-21 | 2026-12-25 | -0.00021693 | 0.021995 | 0.50629 | 0.48701 | 0.017518 | 1 | 0.03593 | 0.040028 | -0.047957 | -0.086494 | 0.14621 | 0.16594 | 0.061314 | 0.32265 |
| mcftr | cny_rub | 2539 | 2016-11-21 | 2026-12-25 | 0.00027084 | 0.021797 | 0.53328 | 0.51143 | 0.013877 | 0 | 0.025369 | 0.037846 | -0.044169 | 0.016862 | 0.008262 | 0.026301 | -0.22544 | -0.40336 |
| mcftr | rgbi | 2540 | 2016-11-21 | 2026-12-25 | 0.00040487 | 0.013401 | 0.53898 | 0.52186 | 0.010511 | 0 | 0.0012026 | -0.0018308 | -0.032267 | 0.0056985 | 0.025294 | -0.082787 | -0.033376 | 0.087914 |
| mcftr | rgb_itr | 2540 | 2016-11-21 | 2026-12-25 | 8.6304e-05 | 0.01344 | 0.52874 | 0.51792 | 0.010599 | 0 | -1.3947e-05 | -0.0012621 | -0.039287 | 0.0038523 | 0.0066753 | -0.081893 | -0.11645 | 0.10375 |
| gold_rub | cny_rub | 3116 | 2013-10-23 | 2026-12-25 | 0.00035765 | 0.014035 | 0.52407 | 0.4549 | 0.011338 | 1 | -0.010561 | -0.0021821 | 0.0037881 | 0.10336 | -0.13795 | -0.13964 | -0.28676 | -0.726 |
| gold_rub | rgbi | 3101 | 2013-10-23 | 2026-12-25 | 0.00065787 | 0.016769 | 0.52112 | 0.52387 | 0.0127 | 1 | -0.034727 | -0.041859 | 0.015691 | 0.092192 | -0.12092 | -0.24873 | -0.094691 | -0.23473 |
| gold_rub | rgb_itr | 3101 | 2013-10-23 | 2026-12-25 | 0.00033903 | 0.016688 | 0.50532 | 0.52452 | 0.012646 | 1 | -0.035944 | -0.04129 | 0.0086709 | 0.090346 | -0.13954 | -0.24783 | -0.17776 | -0.2189 |
| cny_rub | rgbi | 3430 | 2013-04-16 | 2026-12-25 | 0.00026624 | 0.014996 | 0.50262 | 0.5296 | 0.0060868 | 0 | -0.024167 | -0.039676 | 0.011903 | -0.011163 | 0.017032 | -0.10909 | 0.19207 | 0.49127 |
| cny_rub | rgb_itr | 3430 | 2013-04-16 | 2026-12-25 | -5.0977e-05 | 0.014917 | 0.4895 | 0.53135 | 0.0060269 | 0 | -0.025383 | -0.039108 | 0.0048827 | -0.013009 | -0.0015867 | -0.10819 | 0.109 | 0.5071 |

## 6. Cross-market dependencies

Pearson and Spearman correlations use exact common dates. Downside correlation is calculated in both directions: conditioning on A being at or below its own 20th percentile and then on B being at or below its own 20th percentile. Both directional values are retained, alongside their mean. Joint-negative share counts simultaneous negative returns; joint-bottom-decile share counts observations where both series are in their own bottom deciles. These are sample summaries, not formal asymptotic tail-dependence coefficients.

Lead-lag convention: positive lag compares A at t with B at t+lag. It does not establish causality or tradable predictability. The maximum absolute lag is accompanied by a circular-shift randomization p-value based on the maximum statistic over the full lag grid. Circular shifts preserve each marginal series' serial ordering except at the wrap boundary. This is a screening test, not a causal test; the p-value is conditional on the circular-shift null.

### Pairwise dependence

| asset_a | asset_b | n_common | pearson | spearman | downside_corr_a_tail | downside_corr_b_tail | downside_corr_mean | joint_negative_share | joint_bottom_decile_share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | mcftr | 2540 | 0.98955 | 0.98407 | 0.98553 | 0.99895 | 0.99224 | 0.45512 | 0.096063 |
| imoex | gold_rub | 3099 | -0.13119 | -0.094215 | -0.17504 | -0.013142 | -0.094092 | 0.21233 | 0.014198 |
| imoex | cny_rub | 3428 | -0.2604 | -0.14006 | -0.39744 | -0.15056 | -0.274 | 0.20945 | 0.011669 |
| imoex | rgbi | 5958 | 0.26776 | 0.23248 | 0.44502 | 0.32659 | 0.38581 | 0.26234 | 0.02803 |
| imoex | rgb_itr | 5953 | 0.26264 | 0.2367 | 0.41782 | 0.32609 | 0.37195 | 0.22745 | 0.028221 |
| mcftr | gold_rub | 2465 | -0.12885 | -0.068565 | -0.22744 | -0.038252 | -0.13285 | 0.20771 | 0.014199 |
| mcftr | cny_rub | 2539 | -0.27792 | -0.097558 | -0.49665 | -0.13542 | -0.31604 | 0.21111 | 0.013391 |
| mcftr | rgbi | 2540 | 0.61058 | 0.27848 | 0.82085 | 0.76828 | 0.79456 | 0.26969 | 0.035039 |
| mcftr | rgb_itr | 2540 | 0.61089 | 0.28278 | 0.82014 | 0.77299 | 0.79657 | 0.24213 | 0.034646 |
| gold_rub | cny_rub | 3116 | 0.54042 | 0.49032 | 0.35616 | 0.30201 | 0.32908 | 0.32253 | 0.039153 |
| gold_rub | rgbi | 3101 | -0.2303 | -0.17986 | -0.17507 | -0.23066 | -0.20287 | 0.21251 | 0.0087069 |
| gold_rub | rgb_itr | 3101 | -0.22979 | -0.17681 | -0.17853 | -0.23113 | -0.20483 | 0.18607 | 0.0083844 |
| cny_rub | rgbi | 3430 | -0.33298 | -0.23341 | -0.19286 | -0.45537 | -0.32412 | 0.19942 | 0.010496 |
| cny_rub | rgb_itr | 3430 | -0.33523 | -0.2343 | -0.1983 | -0.46742 | -0.33286 | 0.16939 | 0.010787 |
| rgbi | rgb_itr | 6000 | 0.98079 | 0.98561 | 0.99775 | 0.99816 | 0.99795 | 0.39567 | 0.0955 |

### Maximum absolute lead-lag correlations (exploratory)

| asset_a | asset_b | max_abs_lag | correlation_at_max_abs_lag | max_stat_circular_shift_pvalue | null_repetitions | n_common |
| --- | --- | --- | --- | --- | --- | --- |
| imoex | mcftr | 0 | 0.98955 | 0.005 | 199 | 2540 |
| imoex | gold_rub | 0 | -0.13119 | 0.005 | 199 | 3099 |
| imoex | cny_rub | 0 | -0.2604 | 0.005 | 199 | 3428 |
| imoex | rgbi | 0 | 0.26776 | 0.005 | 199 | 5958 |
| imoex | rgb_itr | 0 | 0.26264 | 0.005 | 199 | 5953 |
| mcftr | gold_rub | 0 | -0.12885 | 0.005 | 199 | 2465 |
| mcftr | cny_rub | 0 | -0.27792 | 0.005 | 199 | 2539 |
| mcftr | rgbi | 0 | 0.61058 | 0.005 | 199 | 2540 |
| mcftr | rgb_itr | 0 | 0.61089 | 0.005 | 199 | 2540 |
| gold_rub | cny_rub | 0 | 0.54042 | 0.005 | 199 | 3116 |
| gold_rub | rgbi | 0 | -0.2303 | 0.005 | 199 | 3101 |
| gold_rub | rgb_itr | 0 | -0.22979 | 0.005 | 199 | 3101 |
| cny_rub | rgbi | 0 | -0.33298 | 0.005 | 199 | 3430 |
| cny_rub | rgb_itr | 0 | -0.33523 | 0.005 | 199 | 3430 |
| rgbi | rgb_itr | 0 | 0.98079 | 0.005 | 199 | 6000 |

## 7. High-volatility regime dependence

For each pair, the stress subset is defined when either series is flagged high-volatility by its own expanding, past-only 90th-percentile 20-observation realized-volatility threshold. Correlation, joint-negative frequency and relative-strength mean are compared between stress and non-stress observations. These conditional samples can be small and the comparison is descriptive, not causal.

| asset_a | asset_b | n_common | high_vol_either_days | normal_days | corr_high_vol_either | corr_normal | corr_difference | joint_negative_high_vol | joint_negative_normal | rs_mean_high_vol | rs_mean_normal |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | mcftr | 2540 | 408 | 2132 | 0.99477 | 0.97951 | 0.015266 | 0.46814 | 0.45263 | -0.00044083 | -0.00029648 |
| imoex | gold_rub | 3099 | 271 | 2828 | -0.13584 | -0.12889 | -0.0069555 | 0.25092 | 0.20863 | -0.00045191 | -0.00055224 |
| imoex | cny_rub | 3428 | 335 | 3093 | -0.3467 | -0.18452 | -0.16218 | 0.23582 | 0.2066 | 0.00042715 | -0.00010961 |
| imoex | rgbi | 5958 | 593 | 5365 | 0.29103 | 0.27198 | 0.01905 | 0.26981 | 0.26151 | -0.00088649 | 0.00047717 |
| imoex | rgb_itr | 5953 | 581 | 5372 | 0.28273 | 0.27037 | 0.012364 | 0.24613 | 0.22543 | -0.0012241 | 0.00016265 |
| mcftr | gold_rub | 2465 | 490 | 1975 | -0.18909 | -0.056772 | -0.13232 | 0.22857 | 0.20253 | -0.0016021 | 0.00012673 |
| mcftr | cny_rub | 2539 | 468 | 2071 | -0.406 | -0.064934 | -0.34107 | 0.21581 | 0.21004 | -0.00082866 | 0.0005193 |
| mcftr | rgbi | 2540 | 482 | 2058 | 0.72821 | 0.30884 | 0.41936 | 0.3029 | 0.2619 | -0.001251 | 0.00079269 |
| mcftr | rgb_itr | 2540 | 474 | 2066 | 0.7319 | 0.3087 | 0.4232 | 0.27426 | 0.23475 | -0.0016103 | 0.00047555 |
| gold_rub | cny_rub | 3116 | 398 | 2718 | 0.57312 | 0.51097 | 0.062144 | 0.37688 | 0.31457 | 0.00097039 | 0.00026792 |
| gold_rub | rgbi | 3101 | 471 | 2630 | -0.26663 | -0.21056 | -0.056067 | 0.20594 | 0.21369 | -0.00012599 | 0.00079825 |
| gold_rub | rgb_itr | 3101 | 460 | 2641 | -0.26941 | -0.20412 | -0.065286 | 0.19348 | 0.18478 | -0.0006236 | 0.0005067 |
| cny_rub | rgbi | 3430 | 541 | 2889 | -0.38402 | -0.24321 | -0.14081 | 0.21072 | 0.1973 | -0.00046552 | 0.00040327 |
| cny_rub | rgb_itr | 3430 | 532 | 2898 | -0.39113 | -0.23684 | -0.1543 | 0.18045 | 0.16736 | -0.00078379 | 8.3549e-05 |
| rgbi | rgb_itr | 6000 | 592 | 5408 | 0.97743 | 0.99228 | -0.014847 | 0.41047 | 0.39405 | -0.00023041 | -0.00032385 |

## 8. Structural stability and candidate change points

Rolling mean/volatility ranges and a standardized cumulative-sum statistic screen parameter instability. PELT is applied to returns (mean changes) and absolute returns (volatility-level changes), with a minimum segment length and a BIC-like variance-scaled penalty. Returned dates are candidate statistical change points, not economic regime boundaries. They require penalty/minimum-segment sensitivity, dependence-aware inference and economic validation.

| series | window | n | rolling_mean_latest | rolling_vol_latest | rolling_mean_range | rolling_vol_range | cusum_mean_screen | pelt_return_mean_breaks | pelt_abs_return_breaks |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 240 | 7335 | -0.00096241 | 0.013621 | 0.014597 | 0.056225 | 0.95566 | 1998-10-07; 1999-07-07 | 1998-02-11; 1998-05-12; 1998-08-05; 1998-10-28; 2001-01-12; 2008-09-05; 2008-12-01; 2009-11-11; 2022-01-12; 2022-05-05 |
| mcftr | 240 | 2540 | -0.00054656 | 0.013998 | 0.0056324 | 0.029629 | 0.80507 |  | 2020-02-26; 2020-05-25; 2022-01-12; 2022-05-06; 2022-10-26; 2024-05-24 |
| gold_rub | 240 | 3116 | -0.00080204 | 0.019352 | 0.0056148 | 0.020967 | 0.68184 |  | 2014-10-30; 2015-02-09; 2016-08-16; 2022-02-18; 2022-05-30; 2025-12-29 |
| cny_rub | 240 | 3446 | 0.00039279 | 0.0090857 | 0.005853 | 0.026407 | 1.1342 | 2021-12-09; 2022-03-04; 2022-06-28 | 2014-11-24; 2015-02-20; 2016-03-22; 2022-02-18; 2022-08-02 |
| rgbi | 240 | 6010 | -0.00034039 | 0.0034044 | 0.0029378 | 0.01633 | 0.90609 |  | 2008-08-29; 2008-12-02; 2009-06-02; 2014-11-25; 2015-02-24; 2022-01-10; 2022-04-26 |
| rgb_itr | 240 | 6005 | 1.6077e-05 | 0.0033518 | 0.0029735 | 0.016067 | 0.83816 |  | 2008-08-29; 2008-12-02; 2009-06-02; 2014-11-25; 2015-02-24; 2022-01-10; 2022-04-26 |

## 9. Extreme daily returns for source-candle review

The table lists the largest absolute daily close-to-close log returns for each series, with previous and current closes for manual comparison against source candles. These are review candidates, not automatically classified as errors or genuine market events.

| series | tail | rank_within_selected | date | previous_close | close | log_return | simple_return_pct | source_candle_review |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | negative | 1 | 2022-02-24 | 3084.7 | 2058.1 | -0.40467 | -33.281 | pending |
| imoex | negative | 2 | 1997-10-28 | 99.65 | 78.91 | -0.23336 | -20.813 | pending |
| imoex | negative | 3 | 2008-10-06 | 924.55 | 752 | -0.20657 | -18.663 | pending |
| imoex | negative | 4 | 2008-09-16 | 1067.5 | 881.17 | -0.19178 | -17.451 | pending |
| imoex | negative | 5 | 1998-08-11 | 28.66 | 23.7 | -0.19003 | -17.306 | pending |
| imoex | negative | 6 | 1998-09-08 | 40.76 | 34.03 | -0.18046 | -16.511 | pending |
| imoex | negative | 7 | 1998-10-02 | 23.39 | 19.64 | -0.17474 | -16.032 | pending |
| imoex | negative | 8 | 1998-08-13 | 24.8 | 20.89 | -0.17157 | -15.766 | pending |
| imoex | negative | 9 | 2008-10-08 | 744.76 | 637.87 | -0.15493 | -14.352 | pending |
| imoex | negative | 10 | 2008-10-24 | 598.87 | 513.62 | -0.15356 | -14.235 | pending |
| imoex | positive | 11 | 1998-09-04 | 26.49 | 30.96 | 0.15593 | 16.874 | pending |
| imoex | positive | 12 | 2008-11-24 | 516.93 | 604.87 | 0.15711 | 17.012 | pending |
| imoex | positive | 13 | 1998-06-03 | 42.97 | 50.58 | 0.16305 | 17.71 | pending |
| imoex | positive | 14 | 2008-10-30 | 608.88 | 727.39 | 0.17784 | 19.464 | pending |
| imoex | positive | 15 | 1998-07-14 | 37.55 | 44.88 | 0.17832 | 19.521 | pending |
| imoex | positive | 16 | 2022-02-25 | 2058.1 | 2470.5 | 0.18262 | 20.036 | pending |
| imoex | positive | 17 | 1997-10-29 | 78.91 | 94.73 | 0.18272 | 20.048 | pending |
| imoex | positive | 18 | 2008-09-19 | 853.93 | 1099 | 0.25226 | 28.693 | pending |
| imoex | positive | 19 | 1998-10-20 | 23.46 | 30.72 | 0.26962 | 30.946 | pending |
| imoex | positive | 20 | 1998-09-07 | 30.96 | 40.76 | 0.27501 | 31.654 | pending |
| mcftr | negative | 1 | 2022-02-24 | 5936.4 | 3960.8 | -0.40467 | -33.281 | pending |
| mcftr | negative | 2 | 2022-02-21 | 6530.3 | 5844.3 | -0.11097 | -10.504 | pending |
| mcftr | negative | 3 | 2022-09-20 | 4746.8 | 4327.1 | -0.092558 | -8.8403 | pending |
| mcftr | negative | 4 | 2018-04-09 | 3401.9 | 3118 | -0.08713 | -8.3442 | pending |
| mcftr | negative | 5 | 2020-03-12 | 4251.8 | 3899.6 | -0.086461 | -8.2828 | pending |
| mcftr | negative | 6 | 2020-03-10 | 4638.3 | 4262.1 | -0.084585 | -8.1107 | pending |
| mcftr | negative | 7 | 2022-09-26 | 4081.4 | 3775.8 | -0.077848 | -7.4895 | pending |
| mcftr | negative | 8 | 2022-06-30 | 4591.6 | 4256.3 | -0.075833 | -7.3029 | pending |
| mcftr | negative | 9 | 2022-01-18 | 6850.9 | 6405.6 | -0.067204 | -6.4996 | pending |
| mcftr | negative | 10 | 2022-01-24 | 6618.6 | 6226.1 | -0.061138 | -5.9307 | pending |
| mcftr | positive | 11 | 2025-10-17 | 6889.2 | 7188.7 | 0.042552 | 4.3471 | pending |
| mcftr | positive | 12 | 2022-04-27 | 4461.8 | 4665.4 | 0.044632 | 4.5643 | pending |
| mcftr | positive | 13 | 2026-07-20 | 5421.9 | 5702.6 | 0.050485 | 5.1781 | pending |
| mcftr | positive | 14 | 2025-02-13 | 7498.8 | 7948.3 | 0.058207 | 5.9935 | pending |
| mcftr | positive | 15 | 2022-04-26 | 4207.3 | 4461.8 | 0.058729 | 6.0488 | pending |
| mcftr | positive | 16 | 2020-03-24 | 3847.6 | 4125.3 | 0.069684 | 7.217 | pending |
| mcftr | positive | 17 | 2022-03-31 | 4836.2 | 5202.8 | 0.073062 | 7.5797 | pending |
| mcftr | positive | 18 | 2020-03-19 | 3603.3 | 3881.4 | 0.074349 | 7.7183 | pending |
| mcftr | positive | 19 | 2024-12-20 | 5960.3 | 6508.8 | 0.08803 | 9.2021 | pending |
| mcftr | positive | 20 | 2022-02-25 | 3960.8 | 4754.3 | 0.18262 | 20.036 | pending |
| gold_rub | negative | 1 | 2022-05-04 | 4250 | 3885 | -0.089796 | -8.5882 | pending |
| gold_rub | negative | 2 | 2022-03-01 | 6000 | 5500.1 | -0.086993 | -8.3317 | pending |
| gold_rub | negative | 3 | 2014-12-22 | 2302 | 2130 | -0.077656 | -7.4718 | pending |
| gold_rub | negative | 4 | 2014-12-17 | 2510 | 2333 | -0.073128 | -7.0518 | pending |
| gold_rub | negative | 5 | 2015-02-03 | 2825 | 2626.4 | -0.072894 | -7.0301 | pending |
| gold_rub | negative | 6 | 2020-08-11 | 4818 | 4510 | -0.066062 | -6.3927 | pending |
| gold_rub | negative | 7 | 2026-02-02 | 12260 | 11490 | -0.064865 | -6.2806 | pending |
| gold_rub | negative | 8 | 2020-11-09 | 4858 | 4553.5 | -0.064731 | -6.268 | pending |
| gold_rub | negative | 9 | 2022-03-29 | 5600 | 5250 | -0.064539 | -6.25 | pending |
| gold_rub | negative | 10 | 2026-03-23 | 12248 | 11500 | -0.063016 | -6.1071 | pending |
| gold_rub | positive | 11 | 2022-02-24 | 4964 | 5330 | 0.071139 | 7.3731 | pending |
| gold_rub | positive | 12 | 2014-12-15 | 2271.3 | 2450 | 0.075736 | 7.8677 | pending |
| gold_rub | positive | 13 | 2016-02-11 | 2996 | 3234 | 0.076442 | 7.9439 | pending |
| gold_rub | positive | 14 | 2014-12-29 | 1985 | 2145 | 0.077521 | 8.0605 | pending |
| gold_rub | positive | 15 | 2016-01-11 | 2483 | 2690.1 | 0.080111 | 8.3407 | pending |
| gold_rub | positive | 16 | 2022-03-03 | 6251 | 7056.4 | 0.12119 | 12.884 | pending |
| gold_rub | positive | 17 | 2022-03-02 | 5500.1 | 6251 | 0.12798 | 13.652 | pending |
| gold_rub | positive | 18 | 2022-03-09 | 6872 | 7900 | 0.13941 | 14.959 | pending |
| gold_rub | positive | 19 | 2015-01-12 | 2155.4 | 2478.9 | 0.13984 | 15.009 | pending |
| gold_rub | positive | 20 | 2022-02-28 | 5075.5 | 6000 | 0.16733 | 18.215 | pending |
| cny_rub | negative | 1 | 2014-12-18 | 10.9 | 9.6 | -0.127 | -11.927 | pending |
| cny_rub | negative | 2 | 2022-02-25 | 15.337 | 13.607 | -0.1197 | -11.281 | pending |
| cny_rub | negative | 3 | 2022-03-29 | 14.81 | 13.69 | -0.078644 | -7.5631 | pending |
| cny_rub | negative | 4 | 2022-05-04 | 10.86 | 10.041 | -0.07842 | -7.5424 | pending |
| cny_rub | negative | 5 | 2022-03-17 | 17.85 | 16.516 | -0.077674 | -7.4734 | pending |
| cny_rub | negative | 6 | 2022-05-12 | 10.06 | 9.336 | -0.074689 | -7.1968 | pending |
| cny_rub | negative | 7 | 2014-12-22 | 9.44 | 8.8 | -0.070204 | -6.7797 | pending |
| cny_rub | negative | 8 | 2022-03-11 | 20.132 | 18.92 | -0.062081 | -6.0193 | pending |
| cny_rub | negative | 9 | 2016-01-22 | 12.593 | 11.846 | -0.061151 | -5.9319 | pending |
| cny_rub | negative | 10 | 2022-03-10 | 21.4 | 20.132 | -0.061086 | -5.9257 | pending |
| cny_rub | positive | 11 | 2022-03-09 | 20.02 | 21.4 | 0.066654 | 6.8926 | pending |
| cny_rub | positive | 12 | 2020-03-18 | 10.732 | 11.53 | 0.071722 | 7.4357 | pending |
| cny_rub | positive | 13 | 2022-07-05 | 8.675 | 9.3999 | 0.080254 | 8.3562 | pending |
| cny_rub | positive | 14 | 2022-03-03 | 17.52 | 19 | 0.081096 | 8.4475 | pending |
| cny_rub | positive | 15 | 2022-05-25 | 8.632 | 9.4007 | 0.085308 | 8.9052 | pending |
| cny_rub | positive | 16 | 2022-07-01 | 7.9901 | 8.7511 | 0.090976 | 9.5243 | pending |
| cny_rub | positive | 17 | 2014-12-16 | 9.77 | 10.75 | 0.095589 | 10.031 | pending |
| cny_rub | positive | 18 | 2014-12-30 | 9.2501 | 10.917 | 0.16566 | 18.017 | pending |
| cny_rub | positive | 19 | 2022-02-24 | 12.822 | 15.337 | 0.17909 | 19.612 | pending |
| cny_rub | positive | 20 | 2022-02-28 | 13.607 | 16.501 | 0.19283 | 21.268 | pending |
| rgbi | negative | 1 | 2022-02-24 | 121.46 | 104.3 | -0.15231 | -14.128 | pending |
| rgbi | negative | 2 | 2014-12-16 | 107.43 | 97.86 | -0.093302 | -8.9081 | pending |
| rgbi | negative | 3 | 2009-02-09 | 100.52 | 92.97 | -0.07808 | -7.5109 | pending |
| rgbi | negative | 4 | 2009-05-05 | 114.23 | 106.13 | -0.073549 | -7.091 | pending |
| rgbi | negative | 5 | 2009-04-01 | 112.18 | 105.19 | -0.064336 | -6.2311 | pending |
| rgbi | negative | 6 | 2022-03-21 | 108.45 | 102.45 | -0.056914 | -5.5325 | pending |
| rgbi | negative | 7 | 2008-09-18 | 103.45 | 98.42 | -0.049844 | -4.8623 | pending |
| rgbi | negative | 8 | 2008-10-17 | 101.28 | 97.34 | -0.039679 | -3.8902 | pending |
| rgbi | negative | 9 | 2008-09-16 | 105.54 | 101.63 | -0.037751 | -3.7048 | pending |
| rgbi | negative | 10 | 2008-12-15 | 103.3 | 99.68 | -0.035672 | -3.5044 | pending |
| rgbi | positive | 11 | 2009-02-24 | 97.82 | 101.7 | 0.038898 | 3.9665 | pending |
| rgbi | positive | 12 | 2022-02-25 | 104.3 | 108.45 | 0.039018 | 3.9789 | pending |
| rgbi | positive | 13 | 2008-11-20 | 100.97 | 105.14 | 0.040469 | 4.1299 | pending |
| rgbi | positive | 14 | 2022-03-30 | 109.44 | 114.26 | 0.0431 | 4.4042 | pending |
| rgbi | positive | 15 | 2022-03-22 | 102.45 | 107.51 | 0.048209 | 4.939 | pending |
| rgbi | positive | 16 | 2014-12-17 | 97.86 | 102.75 | 0.048761 | 4.9969 | pending |
| rgbi | positive | 17 | 2009-04-30 | 107.32 | 114.16 | 0.061786 | 6.3735 | pending |
| rgbi | positive | 18 | 2008-10-28 | 98.31 | 105.05 | 0.066311 | 6.8559 | pending |
| rgbi | positive | 19 | 2009-05-29 | 106.82 | 114.75 | 0.071611 | 7.4237 | pending |
| rgbi | positive | 20 | 2009-03-03 | 99.93 | 108 | 0.077661 | 8.0757 | pending |
| rgb_itr | negative | 1 | 2022-02-24 | 534.8 | 461.02 | -0.14845 | -13.796 | pending |
| rgb_itr | negative | 2 | 2014-12-16 | 282.25 | 257.8 | -0.090609 | -8.6625 | pending |
| rgb_itr | negative | 3 | 2009-02-09 | 168.93 | 156.56 | -0.076045 | -7.3226 | pending |
| rgb_itr | negative | 4 | 2009-05-05 | 195.41 | 181.81 | -0.072138 | -6.9597 | pending |
| rgb_itr | negative | 5 | 2009-04-01 | 190.49 | 178.8 | -0.063332 | -6.1368 | pending |
| rgb_itr | negative | 6 | 2022-03-21 | 479.03 | 455.2 | -0.051026 | -4.9746 | pending |
| rgb_itr | negative | 7 | 2008-09-18 | 169.43 | 161.27 | -0.04936 | -4.8161 | pending |
| rgb_itr | negative | 8 | 2008-10-17 | 166.97 | 160.59 | -0.03896 | -3.821 | pending |
| rgb_itr | negative | 9 | 2008-09-16 | 172.75 | 166.43 | -0.037271 | -3.6585 | pending |
| rgb_itr | negative | 10 | 2008-12-15 | 172.5 | 166.67 | -0.034381 | -3.3797 | pending |
| rgb_itr | positive | 11 | 2022-02-25 | 461.02 | 479.03 | 0.038322 | 3.9066 | pending |
| rgb_itr | positive | 12 | 2009-02-24 | 165.04 | 171.63 | 0.039153 | 3.993 | pending |
| rgb_itr | positive | 13 | 2008-11-20 | 167.75 | 174.64 | 0.040252 | 4.1073 | pending |
| rgb_itr | positive | 14 | 2022-03-30 | 486.38 | 507.42 | 0.042349 | 4.3258 | pending |
| rgb_itr | positive | 15 | 2022-03-22 | 455.2 | 477.14 | 0.047073 | 4.8199 | pending |
| rgb_itr | positive | 16 | 2014-12-17 | 257.8 | 270.39 | 0.047681 | 4.8836 | pending |
| rgb_itr | positive | 17 | 2009-04-30 | 183.56 | 195.12 | 0.061073 | 6.2977 | pending |
| rgb_itr | positive | 18 | 2008-10-28 | 162.54 | 173.58 | 0.065714 | 6.7922 | pending |
| rgb_itr | positive | 19 | 2009-05-29 | 183.97 | 197.4 | 0.070459 | 7.3001 | pending |
| rgb_itr | positive | 20 | 2009-03-02 | 168.74 | 182.46 | 0.078172 | 8.1309 | pending |

## 10. Interpretation constraints

- This is not a repeat of Data Audit. Load-time checks reject missing columns, duplicate timestamps, and non-positive closes.
- IMOEX/MCFTR and RGBI/RGBITR are related index constructions, not independent markets.
- GLDRUB_TOM combines gold and RUB effects; it is not pure gold.
- Gold/CNY volume data are unavailable; index volumes are not comparable with traded-security volume. No volume indicators are calculated.
- MCFTR/RGBITR are treated as close-only. No intraday range estimator is inferred from repeated OHLC fields.
- Weekend/irregular timestamps are preserved; no exchange calendar is imposed.
- Correlation and lead-lag are descriptive, not causal.
- Rolling windows overlap, reducing effective sample size. Tail estimates can be noisy.
- Lead-lag p-values use a circular-shift max-statistic screen; dependence-aware confidence intervals for all correlations remain a separate validation layer.
- Extreme returns require manual validation against source candles and methodology notes before interpretation.
- Historical EDA does not define future scenario probabilities. Those belong to the separate LLM scenario and forecast-contract layer.

## 11. Research gaps

1. Add an authoritative session calendar before interpreting gaps or cross-market timing.
2. Decompose RUB gold into global gold and FX contributions using independent series.
3. Evaluate dependence stability with block bootstrap and rolling-window sensitivity.
4. Test candidate structural breaks with explicitly specified procedures and corrected inference.
5. Keep price-return/total-return comparisons separate from cross-asset RS rankings.
6. Use EDA as empirical context and calibration evidence, not as a substitute for forward scenario reasoning.

## 12. Reproducibility

Run from the repository root:

    python scripts/research/run_eda.py

The command regenerates this report, a local Parquet feature panel, and CSV tables under data/processed/eda/. Local data outputs are git-ignored and are not committed.
