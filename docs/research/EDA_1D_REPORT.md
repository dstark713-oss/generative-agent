# EDA_1D: One-Step Return Distribution and Dependence

**Status:** descriptive one-step historical analysis. Not a forecast, PIT feature panel, volatility model or walk-forward experiment.

## Scope and return definition

Returns are close-to-close log changes between consecutive valid source observations. A step is one source observation, not necessarily one calendar day. Calendar gaps are reported and are not normalized away. All results are retrospective descriptions.
No predictor/target panel, volatility states, fitted model, EWMA, forecast horizon or future-return conditioning is constructed here.

## Input coverage

| series | source_rows | valid_closes | invalid_dates_dropped | invalid_closes_dropped | date_start | date_end |
| --- | --- | --- | --- | --- | --- | --- |
| imoex | 7336 | 7336 | 0 | 0 | 1997-09-22 | 2026-12-26 |
| mcftr | 2541 | 2541 | 0 | 0 | 2016-11-18 | 2026-12-25 |
| gold_rub | 3117 | 3117 | 0 | 0 | 2013-10-21 | 2026-12-25 |
| cny_rub | 3447 | 3447 | 0 | 0 | 2013-04-15 | 2026-12-25 |
| rgbi | 6011 | 6011 | 0 | 0 | 2002-12-30 | 2026-12-26 |
| rgb_itr | 6006 | 6006 | 0 | 0 | 2002-12-30 | 2026-12-26 |

## One-step return distributions

| series | n | date_start | date_end | mean | median | std | skew | excess_kurtosis | positive_share | negative_share | q01 | q05 | q50 | q95 | q99 | left_es05 | right_es95 | median_elapsed_calendar_days | intervals_over_3_calendar_days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7335 | 1997-09-23 | 2026-12-26 | 0.0004 | 0.0009 | 0.0234 | -0.5636 | 30.4798 | 0.5294 | 0.4686 | -0.0697 | -0.0319 | 0.0009 | 0.0299 | 0.0604 | -0.0570 | 0.0522 | 1.0000 | 168 |
| mcftr | 2540 | 2016-11-21 | 2026-12-25 | 0.0003 | 0.0010 | 0.0159 | -6.3853 | 177.0511 | 0.5437 | 0.4563 | -0.0382 | -0.0197 | 0.0010 | 0.0193 | 0.0337 | -0.0354 | 0.0299 | 1.0000 | 41 |
| gold_rub | 3116 | 2013-10-23 | 2026-12-25 | 0.0006 | 0.0003 | 0.0156 | 1.0640 | 13.9853 | 0.5083 | 0.4836 | -0.0423 | -0.0218 | 0.0003 | 0.0225 | 0.0430 | -0.0349 | 0.0380 | 1.0000 | 117 |
| cny_rub | 3446 | 2013-04-16 | 2026-12-25 | 0.0003 | 0.0001 | 0.0131 | 1.9602 | 41.5538 | 0.5058 | 0.4896 | -0.0325 | -0.0162 | 0.0001 | 0.0171 | 0.0355 | -0.0282 | 0.0307 | 1.0000 | 64 |
| rgbi | 6010 | 2003-01-04 | 2026-12-26 | 0.0000 | 0.0000 | 0.0055 | -3.8802 | 154.1600 | 0.4942 | 0.4747 | -0.0130 | -0.0051 | 0.0000 | 0.0053 | 0.0123 | -0.0116 | 0.0116 | 1.0000 | 140 |
| rgb_itr | 6005 | 2003-01-04 | 2026-12-26 | 0.0003 | 0.0003 | 0.0054 | -3.7560 | 152.5151 | 0.5902 | 0.3962 | -0.0122 | -0.0047 | 0.0003 | 0.0055 | 0.0127 | -0.0110 | 0.0117 | 1.0000 | 143 |

Quantiles and expected shortfall are sample estimates. Left/right ES are mean returns in the empirical 5% tails using each series' own full-sample thresholds. No outliers are deleted or winsorized.

## Serial dependence and volatility clustering

| series | n | sign_persistence | return_acf_1 | sign_acf_1 | abs_return_acf_1 | squared_return_acf_1 | return_acf_2 | sign_acf_2 | abs_return_acf_2 | squared_return_acf_2 | return_acf_5 | sign_acf_5 | abs_return_acf_5 | squared_return_acf_5 | return_acf_10 | sign_acf_10 | abs_return_acf_10 | squared_return_acf_10 | return_acf_20 | sign_acf_20 | abs_return_acf_20 | squared_return_acf_20 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 7335 | 0.5160 | 0.0649 | 0.0313 | 0.3773 | 0.2656 | 0.0025 | -0.0436 | 0.3424 | 0.1741 | -0.0276 | 0.0053 | 0.2786 | 0.0840 | 0.0133 | 0.0025 | 0.2683 | 0.0836 | -0.0449 | 0.0216 | 0.2617 | 0.1107 |
| mcftr | 2540 | 0.5250 | -0.0741 | 0.0428 | 0.2990 | 0.1935 | 0.0630 | -0.0410 | 0.2266 | 0.0731 | -0.0098 | 0.0612 | 0.1650 | 0.0190 | -0.0122 | 0.0075 | 0.1187 | 0.0056 | -0.0052 | 0.0131 | 0.1315 | 0.0073 |
| gold_rub | 3116 | 0.4976 | -0.0004 | 0.0107 | 0.2764 | 0.2797 | 0.0722 | 0.0318 | 0.3526 | 0.4545 | -0.0072 | 0.0068 | 0.2596 | 0.3021 | 0.0091 | 0.0344 | 0.1868 | 0.0996 | 0.0167 | 0.0496 | 0.1156 | 0.0348 |
| cny_rub | 3446 | 0.4975 | 0.0022 | 0.0041 | 0.3981 | 0.3016 | 0.0768 | 0.0441 | 0.4046 | 0.4070 | 0.0350 | 0.0140 | 0.2863 | 0.1471 | 0.0145 | 0.0149 | 0.2296 | 0.1150 | 0.0383 | 0.0139 | 0.1649 | 0.0634 |
| rgbi | 6010 | 0.5389 | -0.0310 | 0.1385 | 0.3991 | 0.1266 | 0.0946 | 0.0486 | 0.3649 | 0.1655 | 0.0703 | 0.0206 | 0.2161 | 0.0279 | 0.0009 | -0.0005 | 0.1823 | 0.0275 | 0.0413 | 0.0365 | 0.1543 | 0.0164 |
| rgb_itr | 6005 | 0.5730 | -0.0273 | 0.1403 | 0.3942 | 0.1250 | 0.0880 | 0.0517 | 0.3585 | 0.1537 | 0.0738 | 0.0442 | 0.2163 | 0.0286 | 0.0006 | 0.0291 | 0.1803 | 0.0278 | 0.0428 | 0.0371 | 0.1540 | 0.0171 |

Signed-return and magnitude dependence are reported separately. Positive autocorrelation in absolute or squared returns is descriptive evidence of volatility clustering, not a volatility forecast model.

### Fixed non-overlapping blocks

| series | block_observations | n_blocks | block_rms_mean | block_rms_median | block_rms_p90 | block_rms_acf_1 | block_rms_acf_2 | block_alignment | discarded_trailing_observations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 5 | 1467 | 0.0170 | 0.0125 | 0.0326 | 0.6093 | 0.5328 | anchored_at_first_return_observation | 0 |
| imoex | 20 | 366 | 0.0181 | 0.0139 | 0.0328 | 0.7208 | 0.5767 | anchored_at_first_return_observation | 15 |
| mcftr | 5 | 508 | 0.0113 | 0.0092 | 0.0189 | 0.4954 | 0.2845 | anchored_at_first_return_observation | 0 |
| mcftr | 20 | 127 | 0.0121 | 0.0098 | 0.0200 | 0.3739 | 0.1785 | anchored_at_first_return_observation | 0 |
| gold_rub | 5 | 623 | 0.0125 | 0.0100 | 0.0212 | 0.5582 | 0.4166 | anchored_at_first_return_observation | 1 |
| gold_rub | 20 | 155 | 0.0133 | 0.0108 | 0.0213 | 0.5220 | 0.3167 | anchored_at_first_return_observation | 16 |
| cny_rub | 5 | 689 | 0.0093 | 0.0069 | 0.0171 | 0.5788 | 0.4745 | anchored_at_first_return_observation | 1 |
| cny_rub | 20 | 172 | 0.0100 | 0.0079 | 0.0163 | 0.5143 | 0.4167 | anchored_at_first_return_observation | 6 |
| rgbi | 5 | 1202 | 0.0030 | 0.0018 | 0.0058 | 0.5158 | 0.4129 | anchored_at_first_return_observation | 0 |
| rgbi | 20 | 300 | 0.0034 | 0.0022 | 0.0058 | 0.5974 | 0.3857 | anchored_at_first_return_observation | 10 |
| rgb_itr | 5 | 1201 | 0.0030 | 0.0018 | 0.0058 | 0.5154 | 0.4112 | anchored_at_first_return_observation | 0 |
| rgb_itr | 20 | 300 | 0.0034 | 0.0023 | 0.0057 | 0.5893 | 0.3924 | anchored_at_first_return_observation | 5 |

Block RMS is the square root of mean squared one-step return in fixed non-overlapping blocks anchored at the first return. It is not rolling. Long block sizes can have limited support; non-overlap does not guarantee independence.

## Temporal stability

| series | period | n | support_status | mean | median | std | skew | excess_kurtosis | q05 | q50 | q95 | full_sample_q05_crossing_share | full_sample_q95_crossing_share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imoex | 1997-2002 | 1318 | reported | 0.0009 | 0.0016 | 0.0375 | 0.2446 | 8.5808 | -0.0555 | 0.0016 | 0.0545 | 0.1244 | 0.1305 |
| imoex | 2003-2007 | 1229 | reported | 0.0014 | 0.0024 | 0.0195 | -0.5792 | 3.7332 | -0.0317 | 0.0024 | 0.0299 | 0.0504 | 0.0496 |
| imoex | 2008-2013 | 1500 | reported | -0.0002 | 0.0000 | 0.0248 | -0.0015 | 19.3248 | -0.0362 | 0.0000 | 0.0318 | 0.0593 | 0.0573 |
| imoex | 2014-2019 | 1510 | reported | 0.0005 | 0.0004 | 0.0109 | -0.9759 | 11.4280 | -0.0163 | 0.0004 | 0.0174 | 0.0046 | 0.0073 |
| imoex | 2020-2021 | 505 | reported | 0.0004 | 0.0015 | 0.0137 | -0.8490 | 9.0917 | -0.0191 | 0.0015 | 0.0177 | 0.0257 | 0.0139 |
| imoex | 2022-2026 | 1273 | reported | -0.0004 | 0.0006 | 0.0195 | -6.6600 | 153.4405 | -0.0242 | 0.0006 | 0.0220 | 0.0251 | 0.0236 |
| mcftr | 2014-2019 | 788 | reported | 0.0008 | 0.0007 | 0.0089 | -1.0804 | 12.3081 | -0.0136 | 0.0007 | 0.0137 | 0.0076 | 0.0228 |
| mcftr | 2020-2021 | 505 | reported | 0.0007 | 0.0017 | 0.0137 | -0.8853 | 9.3241 | -0.0189 | 0.0017 | 0.0177 | 0.0436 | 0.0356 |
| mcftr | 2022-2026 | 1247 | reported | -0.0001 | 0.0009 | 0.0197 | -6.6008 | 150.3966 | -0.0240 | 0.0009 | 0.0228 | 0.0794 | 0.0730 |
| gold_rub | 2008-2013 | 12 | low_support | -0.0061 | -0.0065 | 0.0101 | 0.4009 | -1.1361 | -0.0179 | -0.0065 | 0.0098 | 0.0000 | 0.0000 |
| gold_rub | 2014-2019 | 1339 | reported | 0.0007 | 0.0000 | 0.0147 | 1.0267 | 11.0580 | -0.0192 | 0.0000 | 0.0226 | 0.0366 | 0.0508 |
| gold_rub | 2020-2021 | 499 | reported | 0.0007 | 0.0007 | 0.0123 | -0.4635 | 4.5211 | -0.0186 | 0.0007 | 0.0187 | 0.0341 | 0.0240 |
| gold_rub | 2022-2026 | 1266 | reported | 0.0006 | 0.0008 | 0.0175 | 1.2570 | 14.9888 | -0.0264 | 0.0008 | 0.0247 | 0.0711 | 0.0600 |
| cny_rub | 2008-2013 | 168 | reported | 0.0004 | 0.0005 | 0.0061 | -0.2546 | 3.6722 | -0.0087 | 0.0005 | 0.0087 | 0.0179 | 0.0238 |
| cny_rub | 2014-2019 | 1507 | reported | 0.0003 | -0.0000 | 0.0124 | 1.1613 | 32.5754 | -0.0161 | -0.0000 | 0.0177 | 0.0498 | 0.0577 |
| cny_rub | 2020-2021 | 505 | reported | 0.0006 | 0.0003 | 0.0084 | 1.4669 | 13.1381 | -0.0106 | 0.0003 | 0.0139 | 0.0178 | 0.0277 |
| cny_rub | 2022-2026 | 1266 | reported | 0.0000 | 0.0002 | 0.0158 | 2.3064 | 37.6753 | -0.0195 | 0.0002 | 0.0180 | 0.0679 | 0.0537 |
| rgbi | 2003-2007 | 1237 | reported | 0.0001 | 0.0001 | 0.0022 | 0.5159 | 13.3657 | -0.0026 | 0.0001 | 0.0031 | 0.0170 | 0.0210 |
| rgbi | 2008-2013 | 1448 | reported | 0.0001 | 0.0000 | 0.0074 | 0.3071 | 47.7926 | -0.0052 | 0.0000 | 0.0055 | 0.0511 | 0.0546 |
| rgbi | 2014-2019 | 1510 | reported | 0.0001 | 0.0002 | 0.0046 | -5.0743 | 126.7829 | -0.0051 | 0.0002 | 0.0052 | 0.0503 | 0.0490 |
| rgbi | 2020-2021 | 505 | reported | -0.0002 | -0.0001 | 0.0039 | -1.4559 | 24.4650 | -0.0043 | -0.0001 | 0.0040 | 0.0376 | 0.0337 |
| rgbi | 2022-2026 | 1310 | reported | -0.0002 | -0.0002 | 0.0067 | -8.3463 | 210.0286 | -0.0068 | -0.0002 | 0.0075 | 0.0847 | 0.0802 |
| rgb_itr | 2003-2007 | 1238 | reported | 0.0005 | 0.0004 | 0.0022 | 0.5236 | 13.1668 | -0.0023 | 0.0004 | 0.0034 | 0.0170 | 0.0226 |
| rgb_itr | 2008-2013 | 1442 | reported | 0.0004 | 0.0004 | 0.0073 | 0.3499 | 47.4563 | -0.0048 | 0.0004 | 0.0058 | 0.0541 | 0.0527 |
| rgb_itr | 2014-2019 | 1510 | reported | 0.0004 | 0.0005 | 0.0045 | -5.0094 | 125.0926 | -0.0047 | 0.0005 | 0.0054 | 0.0503 | 0.0490 |
| rgb_itr | 2020-2021 | 505 | reported | 0.0001 | 0.0002 | 0.0038 | -1.4377 | 24.1644 | -0.0041 | 0.0002 | 0.0041 | 0.0396 | 0.0337 |
| rgb_itr | 2022-2026 | 1310 | reported | 0.0002 | 0.0001 | 0.0065 | -8.3887 | 213.5616 | -0.0062 | 0.0001 | 0.0077 | 0.0809 | 0.0809 |

Subperiod tail-crossing shares use full-sample q05/q95 thresholds. This is retrospective, not point-in-time classification. Periods marked low_support should not carry strong conclusions.

## Limitations

- Consecutive source observations can span different calendar durations; multi-day returns are not rescaled.
- Autocorrelations are descriptive; no iid-based significance or independence claims are made.
- Moments and tail means can be dominated by a few extreme observations.
- Full-sample tail thresholds use future observations relative to earlier subperiods.
- This stage does not identify conditional distributions, establish H0/H1, estimate EWMA/GARCH, or build the PIT panel.
