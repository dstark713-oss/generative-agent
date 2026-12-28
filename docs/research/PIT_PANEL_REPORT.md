# PIT Panel: Point-in-Time Predictors and Forward Targets

**Status:** deterministic research panel construction. Not a fitted model, forecast, trading signal or generator input.

## Row clock and information boundary

Each predictor row represents one native source-observation timestamp for one series. No global date intersection, interpolation or calendar resampling is performed. A predictor may use information available at or before that timestamp only.

## Predictor definitions

- Trailing RV: square root of the mean squared one-step log returns in the last N available observations, including the row timestamp.
- Non-overlapping RV: the same RMS measure on fixed, non-overlapping blocks anchored at the first return; value is populated only at a complete block end.
- EWMA variance: fixed decay with half-life in observations; no parameter fitting. Values are withheld for the first 5 half-lives.
- All feature windows count source observations, not calendar days. Elapsed calendar gaps remain explicit metadata.
- Trailing RV windows: [5, 20, 60, 240].
- Fixed non-overlapping diagnostic blocks: [5, 20].
- EWMA variance half-lives: [5, 20, 60, 120].

## Forward target definitions

- For horizon h, forward return is the sum of log returns r[t+1] through r[t+h].
- Forward RV is the square root of the mean squared returns over exactly those same h future observations.
- Target end timestamp and elapsed calendar days are stored. Incomplete future windows are omitted, never padded.
- Predictor and target data are written to separate files. The panel does not impose a common calendar across series.
- Forward horizons: [1, 5, 20, 60, 120, 240] subsequent source observations.

## Coverage and warm-up

| series | source_observations | predictor_rows | first_observation_timestamp | last_observation_timestamp | median_elapsed_calendar_days | p95_elapsed_calendar_days | max_elapsed_calendar_days | rv_5_valid_n | rv_5_missing_share | rv_5_first_eligible_timestamp | rv_20_valid_n | rv_20_missing_share | rv_20_first_eligible_timestamp | rv_60_valid_n | rv_60_missing_share | rv_60_first_eligible_timestamp | rv_240_valid_n | rv_240_missing_share | rv_240_first_eligible_timestamp | nonoverlap_rv_5_valid_n | nonoverlap_rv_5_missing_share | nonoverlap_rv_5_first_eligible_timestamp | nonoverlap_rv_20_valid_n | nonoverlap_rv_20_missing_share | nonoverlap_rv_20_first_eligible_timestamp | ewma_variance_hl_5_valid_n | ewma_variance_hl_5_missing_share | ewma_variance_hl_5_first_eligible_timestamp | ewma_variance_hl_20_valid_n | ewma_variance_hl_20_missing_share | ewma_variance_hl_20_first_eligible_timestamp | ewma_variance_hl_60_valid_n | ewma_variance_hl_60_missing_share | ewma_variance_hl_60_first_eligible_timestamp | ewma_variance_hl_120_valid_n | ewma_variance_hl_120_missing_share | ewma_variance_hl_120_first_eligible_timestamp | target_1_valid_n | target_1_coverage | target_5_valid_n | target_5_coverage | target_20_valid_n | target_20_coverage | target_60_valid_n | target_60_coverage | target_120_valid_n | target_120_coverage | target_240_valid_n | target_240_coverage | all_candidate_features_valid_n | all_candidate_features_first_eligible_timestamp |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7335 | 7335 | 1997-09-23 00:00:00 | 2026-12-26 00:00:00 | 1.0000 | 3.0000 | 27.0000 | 7331 | 0.0005 | 1997-09-29 00:00:00 | 7316 | 0.0026 | 1997-10-20 00:00:00 | 7276 | 0.0080 | 1997-12-17 00:00:00 | 7096 | 0.0326 | 1998-09-09 00:00:00 | 1467 | 0.8000 | 1997-09-29 00:00:00 | 366 | 0.9501 | 1997-10-20 00:00:00 | 7311 | 0.0033 | 1997-10-27 00:00:00 | 7236 | 0.0135 | 1998-02-18 00:00:00 | 7036 | 0.0408 | 1998-12-03 00:00:00 | 6736 | 0.0817 | 2000-02-17 00:00:00 | 7334 | 0.9999 | 7330 | 0.9993 | 7315 | 0.9973 | 7275 | 0.9918 | 7215 | 0.9836 | 7095 | 0.9673 | 6736 | 2000-02-17 00:00:00 |
| mcftr | 2540 | 2540 | 2016-11-21 00:00:00 | 2026-12-25 00:00:00 | 1.0000 | 3.0000 | 28.0000 | 2536 | 0.0016 | 2016-11-25 00:00:00 | 2521 | 0.0075 | 2016-12-16 00:00:00 | 2481 | 0.0232 | 2017-02-13 00:00:00 | 2301 | 0.0941 | 2017-10-31 00:00:00 | 508 | 0.8000 | 2016-11-25 00:00:00 | 127 | 0.9500 | 2016-12-16 00:00:00 | 2516 | 0.0094 | 2016-12-23 00:00:00 | 2441 | 0.0390 | 2017-04-12 00:00:00 | 2241 | 0.1177 | 2018-01-29 00:00:00 | 1941 | 0.2358 | 2019-04-04 00:00:00 | 2539 | 0.9996 | 2535 | 0.9980 | 2520 | 0.9921 | 2480 | 0.9764 | 2420 | 0.9528 | 2300 | 0.9055 | 1941 | 2019-04-04 00:00:00 |
| gold_rub | 3116 | 3116 | 2013-10-23 00:00:00 | 2026-12-25 00:00:00 | 1.0000 | 3.0000 | 26.0000 | 3112 | 0.0013 | 2013-12-05 00:00:00 | 3097 | 0.0061 | 2014-01-21 00:00:00 | 3057 | 0.0189 | 2014-04-01 00:00:00 | 2877 | 0.0767 | 2015-02-02 00:00:00 | 623 | 0.8001 | 2013-12-05 00:00:00 | 155 | 0.9503 | 2014-01-21 00:00:00 | 3092 | 0.0077 | 2014-02-06 00:00:00 | 3017 | 0.0318 | 2014-06-06 00:00:00 | 2817 | 0.0960 | 2015-05-14 00:00:00 | 2517 | 0.1922 | 2016-09-28 00:00:00 | 3115 | 0.9997 | 3111 | 0.9984 | 3096 | 0.9936 | 3056 | 0.9807 | 2996 | 0.9615 | 2876 | 0.9230 | 2517 | 2016-09-28 00:00:00 |
| cny_rub | 3446 | 3446 | 2013-04-16 00:00:00 | 2026-12-25 00:00:00 | 1.0000 | 3.0000 | 10.0000 | 3442 | 0.0012 | 2013-04-24 00:00:00 | 3427 | 0.0055 | 2013-05-29 00:00:00 | 3387 | 0.0171 | 2013-07-29 00:00:00 | 3207 | 0.0694 | 2014-04-21 00:00:00 | 689 | 0.8001 | 2013-04-24 00:00:00 | 172 | 0.9501 | 2013-05-29 00:00:00 | 3422 | 0.0070 | 2013-06-06 00:00:00 | 3347 | 0.0287 | 2013-09-24 00:00:00 | 3147 | 0.0868 | 2014-07-18 00:00:00 | 2847 | 0.1738 | 2015-09-28 00:00:00 | 3445 | 0.9997 | 3441 | 0.9985 | 3426 | 0.9942 | 3386 | 0.9826 | 3326 | 0.9652 | 3206 | 0.9304 | 2847 | 2015-09-28 00:00:00 |
| rgbi | 6010 | 6010 | 2003-01-04 00:00:00 | 2026-12-26 00:00:00 | 1.0000 | 3.0000 | 24.0000 | 6006 | 0.0007 | 2003-01-10 00:00:00 | 5991 | 0.0032 | 2003-01-31 00:00:00 | 5951 | 0.0098 | 2003-04-01 00:00:00 | 5771 | 0.0398 | 2003-12-17 00:00:00 | 1202 | 0.8000 | 2003-01-10 00:00:00 | 300 | 0.9501 | 2003-01-31 00:00:00 | 5986 | 0.0040 | 2003-02-07 00:00:00 | 5911 | 0.0165 | 2003-05-30 00:00:00 | 5711 | 0.0498 | 2004-03-18 00:00:00 | 5411 | 0.0997 | 2005-06-06 00:00:00 | 6009 | 0.9998 | 6005 | 0.9992 | 5990 | 0.9967 | 5950 | 0.9900 | 5890 | 0.9800 | 5770 | 0.9601 | 5411 | 2005-06-06 00:00:00 |
| rgb_itr | 6005 | 6005 | 2003-01-04 00:00:00 | 2026-12-26 00:00:00 | 1.0000 | 3.0000 | 24.0000 | 6001 | 0.0007 | 2003-01-10 00:00:00 | 5986 | 0.0032 | 2003-01-31 00:00:00 | 5946 | 0.0098 | 2003-04-01 00:00:00 | 5766 | 0.0398 | 2003-12-17 00:00:00 | 1201 | 0.8000 | 2003-01-10 00:00:00 | 300 | 0.9500 | 2003-01-31 00:00:00 | 5981 | 0.0040 | 2003-02-07 00:00:00 | 5906 | 0.0165 | 2003-05-30 00:00:00 | 5706 | 0.0498 | 2004-03-18 00:00:00 | 5406 | 0.0998 | 2005-06-06 00:00:00 | 6004 | 0.9998 | 6000 | 0.9992 | 5985 | 0.9967 | 5945 | 0.9900 | 5885 | 0.9800 | 5765 | 0.9600 | 5406 | 2005-06-06 00:00:00 |

Feature-specific valid counts, missing shares and first eligible timestamps expose warm-up loss. Target coverage is measured against each series' predictor-row count. Calendar-gap summaries describe the actual source clock; they do not convert observation horizons into calendar-day horizons.

## Interpretation boundary

- These columns are candidate measurements, not validated predictors. Their usefulness and conditional information content remain to be tested.
- This panel is research evidence for the reasoning layer. It is not a new input contract for the Joint Future Generator.
- H0 versus H1 scale-versus-shape identification is a subsequent experiment and is not performed by this builder.
- The runner reads existing local Parquet files only. It does not refresh, rewrite or repair market data.
