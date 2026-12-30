# Plain MBB Absolute Validation

**Run timestamp UTC:** 2026-12-30T18:39:43.553578+00:00  
**Inference target:** absolute marginal/joint calibration and predictive score of unconditional MBB.  
**Data:** existing frozen local Parquet files, read-only.

## Frozen run configuration

| n_paths | block_lengths | seed | origin_step | minimum_history | history_window | origin_bootstrap_block_by_horizon | bootstrap_replicates | horizons | series | eligible_origins | development_origins | purged_origins | sealed_origins | data_config_sha256 | validation_module_sha256 | checkpoint_signature | checkpoint_cache | mbb_module_sha256 | dataset_sha256 | experiment_config_sha256 | cli_sha256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20000 | [5] | 20261230 | 5 | 756 | expanding | {'5': 4, '20': 4, '60': 12, '120': 24, '240': 48} | 1000 | [5, 20, 60, 120, 240] | ['mcftr', 'rgb_itr', 'cny_rub', 'gold_rub'] | 247 | 149 | 48 | 50 | 16b8392101940223cdaa968ab6222a9dbd74b7ef631aa6882e8e7ffeb887fc5e | fecdcfb2090fdd5e0c7aff9a1e98b8e566b68ce88337c387afe7c9a7248b738b | 55617478787bec35210933297fc0ec6b2216bb7eb46b4bc8a9dac696a1f46123 | C:\Users\Danil\Desktop\generative-agent\data\processed\plain_mbb_absolute\checkpoints\55617478787bec35210933297fc0ec6b2216bb7eb46b4bc8a9dac696a1f46123 | c6f4a91652123257b6bb32d83ff1b5f0e7e57f70af12037bdb67bb9a59d3c7d0 | {'data\\interim\\mcftr_candles.parquet': 'ccad6e1ad96c10e8fa3a88527b26471cf7c2ee2e29b3ae8736b4c1967a0859aa', 'data\\interim\\rgb_itr_candles.parquet': 'ed1491cf01c077f570e35725a45d6fa9032cf11180942fe92d987aed35181ba1', 'data\\interim\\cny_rub_candles.parquet': '54f22bd807f9c50559f5ac821b3f9c60f43989893ef3121246e5bfb13068c436', 'data\\interim\\gold_rub_candles.parquet': '03dcb8fc22d98009e2b25c0758f99b52c89dc9b132a04984a8b56ae942833f1a'} | a57408b8237442cdeb26e7bc93ed18f2f5845010d91d48bda8a4547d1b695a56 | 30b97cb00b03a7c4448acaad0a7b070f442f3c762d6fa305d8c11fbadcf91b18 |

## Data panel and origin design

- Common return observations: **2,466**; 2016-11-21 to 2026-12-28.
- Common-clock calendar gap median 1.00 days; p95 3.00; max 28.00.
- The established Test 1 loader, common panel and origin construction are reused. No new data audit or data mutation was performed.
- Forecast target is strictly t+1 through t+h; MBB history ends at t.
- The 2025-01-30 to 2026-01-19 segment was previously inspected in Test 1. It is exploratory here, not an untouched confirmation sample.
- All reported historical p-values and intervals are exploratory; genuinely confirmatory evidence requires future observations unavailable during this study.

## Absolute proper-score results

CRPS is reported as a score with origin-block-bootstrap 95% intervals. It is not treated as a null-hypothesis test and has no universal absolute pass threshold.

| block_length | split | horizon | series | origins | crps_mean | crps_ci95_low | crps_ci95_high | q05_loss_mean | q05_loss_ci95_low | q05_loss_ci95_high | q50_loss_mean | q50_loss_ci95_low | q50_loss_ci95_high | q95_loss_mean | q95_loss_ci95_low | q95_loss_ci95_high | fz05_score_mean | fz05_ci95_low | fz05_ci95_high | drawdown_crps_mean | drawdown_crps_ci95_low | drawdown_crps_ci95_high | drawdown_q05_loss_mean | drawdown_q05_loss_ci95_low | drawdown_q05_loss_ci95_high | drawdown_q50_loss_mean | drawdown_q50_loss_ci95_low | drawdown_q50_loss_ci95_high | drawdown_q95_loss_mean | drawdown_q95_loss_ci95_low | drawdown_q95_loss_ci95_high | drawdown_brier_10_mean | drawdown_brier_20_mean | origin_block |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | development | 5 | cny_rub | 149 | 0.018914 | 0.012745 | 0.026967 | 0.0060019 | 0.0032123 | 0.0098516 | 0.011724 | 0.0082928 | 0.015901 | 0.0056256 | 0.002672 | 0.009722 | -1.493 | -2.7652 | 0.080753 | 0.011014 | 0.0067083 | 0.017052 | 0.005793 | 0.0028455 | 0.010195 | 0.0068273 | 0.0044055 | 0.010172 | 0.00094954 | 0.00067943 | 0.0012887 | 0.033023 | 0 | 4 |
| 5 | development | 5 | gold_rub | 149 | 0.017955 | 0.013096 | 0.023525 | 0.0048713 | 0.0028956 | 0.0079189 | 0.011708 | 0.0088764 | 0.015019 | 0.0041677 | 0.0024297 | 0.0067877 | -2.1644 | -2.9494 | -1.075 | 0.011053 | 0.0075024 | 0.015927 | 0.0047604 | 0.0023374 | 0.0084328 | 0.0070874 | 0.0046749 | 0.010055 | 0.0010402 | 0.00079686 | 0.0013415 | 0.033224 | 0 | 4 |
| 5 | development | 5 | mcftr | 149 | 0.01989 | 0.013132 | 0.031186 | 0.0080231 | 0.0033754 | 0.015836 | 0.012547 | 0.0086645 | 0.01846 | 0.0037092 | 0.0022169 | 0.0063991 | -1.3041 | -2.6923 | 1.3963 | 0.014791 | 0.0084567 | 0.0239 | 0.0079763 | 0.0031824 | 0.016417 | 0.0091435 | 0.0054845 | 0.014067 | 0.0011769 | 0.0007811 | 0.0017103 | 0.026476 | 0.0067089 | 4 |
| 5 | development | 5 | rgb_itr | 149 | 0.0068838 | 0.0040164 | 0.010873 | 0.0024773 | 0.00097736 | 0.0051919 | 0.0041284 | 0.002642 | 0.0065902 | 0.002045 | 0.00094599 | 0.0039661 | -2.5582 | -3.9494 | -0.11359 | 0.0043649 | 0.0021655 | 0.0075654 | 0.0024912 | 0.00087286 | 0.005425 | 0.0026687 | 0.0015062 | 0.0045314 | 0.00030862 | 0.0001878 | 0.00047103 | 0.006719 | 0 | 4 |
| 5 | development | 20 | cny_rub | 149 | 0.035776 | 0.024254 | 0.05281 | 0.012227 | 0.0045395 | 0.024493 | 0.022981 | 0.016546 | 0.031886 | 0.0070954 | 0.004577 | 0.010801 | -0.41464 | -2.5703 | 3.0055 | 0.029226 | 0.014875 | 0.047688 | 0.016215 | 0.0058699 | 0.029584 | 0.017626 | 0.0096665 | 0.02961 | 0.0023439 | 0.0015547 | 0.003352 | 0.11402 | 0.046941 | 4 |
| 5 | development | 20 | gold_rub | 149 | 0.038948 | 0.02761 | 0.054964 | 0.012362 | 0.0055504 | 0.024197 | 0.025639 | 0.019367 | 0.034841 | 0.0073018 | 0.0054925 | 0.0097298 | -0.82047 | -2.4141 | 1.9607 | 0.02735 | 0.014652 | 0.04335 | 0.014103 | 0.0044926 | 0.027659 | 0.017073 | 0.0099819 | 0.026704 | 0.0024741 | 0.0016757 | 0.0034487 | 0.11227 | 0.04683 | 4 |
| 5 | development | 20 | mcftr | 149 | 0.0412 | 0.029166 | 0.060162 | 0.016023 | 0.0071745 | 0.030807 | 0.026557 | 0.019744 | 0.037958 | 0.0056269 | 0.0045463 | 0.0071291 | -0.54326 | -1.9962 | 2.1394 | 0.038184 | 0.018236 | 0.067325 | 0.021612 | 0.0072106 | 0.044607 | 0.022853 | 0.012547 | 0.038791 | 0.0029989 | 0.0018423 | 0.004517 | 0.1399 | 0.052291 | 4 |
| 5 | development | 20 | rgb_itr | 149 | 0.015952 | 0.010323 | 0.023371 | 0.0049564 | 0.0020852 | 0.0095341 | 0.0099446 | 0.0066375 | 0.013559 | 0.0043261 | 0.0020751 | 0.0083726 | -1.7142 | -3.1014 | 0.52459 | 0.012093 | 0.0054262 | 0.022201 | 0.0073671 | 0.0022643 | 0.015682 | 0.0072353 | 0.0036287 | 0.012303 | 0.00092445 | 0.00054931 | 0.0013953 | 0.026931 | 0.020137 | 4 |
| 5 | development | 60 | cny_rub | 149 | 0.069828 | 0.042023 | 0.11457 | 0.026469 | 0.0078229 | 0.062161 | 0.044729 | 0.028355 | 0.071412 | 0.011705 | 0.0083021 | 0.016901 | 1.4904 | -2.0945 | 8.409 | 0.061718 | 0.019398 | 0.13455 | 0.040686 | 0.0053383 | 0.10192 | 0.035509 | 0.011432 | 0.076615 | 0.0046335 | 0.0020862 | 0.0086569 | 0.21852 | 0.12019 | 12 |
| 5 | development | 60 | gold_rub | 149 | 0.081457 | 0.049528 | 0.13076 | 0.028088 | 0.0091704 | 0.063184 | 0.053747 | 0.03391 | 0.079742 | 0.012531 | 0.0088552 | 0.018443 | 0.90039 | -2.0517 | 6.6964 | 0.059315 | 0.01957 | 0.13113 | 0.03781 | 0.0061543 | 0.095688 | 0.034416 | 0.012171 | 0.070357 | 0.0046537 | 0.0022246 | 0.0085818 | 0.19738 | 0.11923 | 12 |
| 5 | development | 60 | mcftr | 149 | 0.083618 | 0.04779 | 0.14512 | 0.03591 | 0.012311 | 0.077582 | 0.053618 | 0.030825 | 0.089972 | 0.0094105 | 0.0064318 | 0.01362 | 1.3672 | -1.6379 | 6.4833 | 0.077067 | 0.030706 | 0.14968 | 0.042061 | 0.0098253 | 0.10068 | 0.047138 | 0.020882 | 0.087597 | 0.0056091 | 0.0026349 | 0.0098193 | 0.2539 | 0.17578 | 12 |
| 5 | development | 60 | rgb_itr | 149 | 0.030116 | 0.019058 | 0.043406 | 0.0074498 | 0.0035357 | 0.014357 | 0.019827 | 0.012723 | 0.02834 | 0.0070507 | 0.0039177 | 0.012889 | -1.1179 | -2.6503 | 1.6751 | 0.028581 | 0.010956 | 0.056708 | 0.016387 | 0.0031153 | 0.042259 | 0.01725 | 0.007702 | 0.033327 | 0.0020969 | 0.0011174 | 0.0037424 | 0.080882 | 0.073905 | 12 |
| 5 | development | 120 | cny_rub | 149 | 0.1109 | 0.071338 | 0.18001 | 0.040081 | 0.014788 | 0.091707 | 0.072493 | 0.047388 | 0.1146 | 0.016726 | 0.011171 | 0.024833 | 2.4504 | -1.6592 | 10.498 | 0.10549 | 0.02809 | 0.25384 | 0.07629 | 0.0085385 | 0.20456 | 0.059731 | 0.017902 | 0.13636 | 0.0072515 | 0.0027987 | 0.015495 | 0.29995 | 0.20785 | 24 |
| 5 | development | 120 | gold_rub | 149 | 0.1292 | 0.082196 | 0.2061 | 0.039885 | 0.01586 | 0.085543 | 0.085311 | 0.053825 | 0.1338 | 0.02355 | 0.012477 | 0.044824 | 1.466 | -1.6793 | 7.7293 | 0.10387 | 0.034074 | 0.24615 | 0.071295 | 0.0098693 | 0.19061 | 0.059776 | 0.02327 | 0.13393 | 0.0072515 | 0.0026658 | 0.015363 | 0.30579 | 0.20032 | 24 |
| 5 | development | 120 | mcftr | 149 | 0.15552 | 0.087238 | 0.29537 | 0.072709 | 0.021642 | 0.16731 | 0.097234 | 0.053513 | 0.17598 | 0.017757 | 0.01235 | 0.026682 | 4.6162 | -1.2014 | 15.331 | 0.12597 | 0.048405 | 0.26051 | 0.076781 | 0.019808 | 0.18796 | 0.077219 | 0.035358 | 0.15569 | 0.0085096 | 0.0030996 | 0.016624 | 0.31607 | 0.28527 | 24 |
| 5 | development | 120 | rgb_itr | 149 | 0.044226 | 0.027298 | 0.062621 | 0.011431 | 0.0048523 | 0.024752 | 0.030024 | 0.018837 | 0.039925 | 0.0082901 | 0.0064294 | 0.011262 | 0.19064 | -2.3491 | 5.4845 | 0.050959 | 0.016825 | 0.10906 | 0.030653 | 0.0070964 | 0.074329 | 0.031158 | 0.012963 | 0.057217 | 0.0036835 | 0.0016918 | 0.0065972 | 0.20639 | 0.15487 | 24 |
| 5 | development | 240 | cny_rub | 149 | 0.15348 |  |  | 0.040118 |  |  | 0.10336 |  |  | 0.028628 |  |  | 1.2931 |  |  | 0.18661 |  |  | 0.13756 |  |  | 0.10506 |  |  | 0.012124 |  |  | 0.1671 | 0.42601 | 48 |
| 5 | development | 240 | gold_rub | 149 | 0.18914 |  |  | 0.038753 |  |  | 0.13071 |  |  | 0.037649 |  |  | 0.32987 |  |  | 0.18554 |  |  | 0.12717 |  |  | 0.1075 |  |  | 0.012676 |  |  | 0.12683 | 0.3583 | 48 |
| 5 | development | 240 | mcftr | 149 | 0.2831 |  |  | 0.12461 |  |  | 0.18538 |  |  | 0.027931 |  |  | 9.074 |  |  | 0.21179 |  |  | 0.13445 |  |  | 0.12635 |  |  | 0.016032 |  |  | 0.24523 | 0.37796 | 48 |
| 5 | development | 240 | rgb_itr | 149 | 0.070884 |  |  | 0.01224 |  |  | 0.051515 |  |  | 0.011528 |  |  | 1.2405 |  |  | 0.086473 |  |  | 0.055849 |  |  | 0.051709 |  |  | 0.0064458 |  |  | 0.45173 | 0.3181 | 48 |
| 5 | sealed | 5 | cny_rub | 50 | 0.011535 | 0.0086619 | 0.013747 | 0.0025624 | 0.0016253 | 0.003501 | 0.0077048 | 0.0058911 | 0.0094104 | 0.0022522 | 0.0019602 | 0.0025509 | -2.8966 | -3.2306 | -2.5157 | 0.0082619 | 0.00567 | 0.010881 | 0.0022618 | 0.0014981 | 0.003127 | 0.0058324 | 0.0038801 | 0.0072068 | 0.00086049 | 0.00062927 | 0.0010411 | 9.3645e-05 | 0 | 4 |
| 5 | sealed | 5 | gold_rub | 50 | 0.01464 | 0.010332 | 0.017671 | 0.0030728 | 0.0020667 | 0.0045966 | 0.010093 | 0.0074091 | 0.011975 | 0.0032585 | 0.0019715 | 0.0042911 | -2.9052 | -3.1413 | -2.439 | 0.0075905 | 0.0055609 | 0.010132 | 0.0021326 | 0.0015483 | 0.0030953 | 0.0052183 | 0.0037758 | 0.0068686 | 0.0009269 | 0.00076637 | 0.0011355 | 8.2424e-05 | 0 | 4 |
| 5 | sealed | 5 | mcftr | 50 | 0.019682 | 0.016266 | 0.023755 | 0.0034932 | 0.0024835 | 0.0048606 | 0.014012 | 0.011787 | 0.016909 | 0.003474 | 0.0025555 | 0.0043671 | -2.627 | -2.8587 | -2.2783 | 0.012028 | 0.0086472 | 0.016593 | 0.0029334 | 0.0021442 | 0.003996 | 0.0085982 | 0.0063839 | 0.011694 | 0.0012161 | 0.00094642 | 0.0016165 | 0.0001568 | 1.4769e-05 | 4 |
| 5 | sealed | 5 | rgb_itr | 50 | 0.0076052 | 0.0060171 | 0.0092351 | 0.0013082 | 0.00098603 | 0.0017955 | 0.005112 | 0.0040981 | 0.006298 | 0.001586 | 0.00096688 | 0.0022019 | -3.7773 | -4.0354 | -3.3697 | 0.0033514 | 0.0021916 | 0.0048838 | 0.00089089 | 0.00061127 | 0.0014105 | 0.0024084 | 0.0015566 | 0.0033798 | 0.00030122 | 0.00020598 | 0.00041382 | 5.911e-06 | 0 | 4 |
| 5 | sealed | 20 | cny_rub | 50 | 0.019153 | 0.014807 | 0.022552 | 0.0038182 | 0.0031154 | 0.0042867 | 0.01325 | 0.0094414 | 0.015712 | 0.0047165 | 0.003949 | 0.0052595 | -2.4107 | -2.4735 | -2.3543 | 0.014175 | 0.0091394 | 0.018546 | 0.0040682 | 0.0032754 | 0.0044417 | 0.0095305 | 0.005382 | 0.013391 | 0.0018159 | 0.0012045 | 0.0021787 | 0.039249 | 2.3774e-06 | 4 |
| 5 | sealed | 20 | gold_rub | 50 | 0.030174 | 0.020951 | 0.040721 | 0.0053912 | 0.0043865 | 0.0066552 | 0.021275 | 0.014545 | 0.028925 | 0.0066466 | 0.0045173 | 0.010483 | -2.4661 | -2.4729 | -2.4603 | 0.016885 | 0.01044 | 0.020095 | 0.0035439 | 0.0029548 | 0.0041084 | 0.011814 | 0.0066468 | 0.014351 | 0.0019125 | 0.0011921 | 0.0023753 | 0.14182 | 1.3588e-05 | 4 |
| 5 | sealed | 20 | mcftr | 50 | 0.032253 | 0.024227 | 0.042808 | 0.0061129 | 0.0045347 | 0.0076017 | 0.022318 | 0.015778 | 0.030193 | 0.0055129 | 0.0046114 | 0.0068823 | -2.0133 | -2.1286 | -1.761 | 0.025099 | 0.015836 | 0.039463 | 0.0065185 | 0.0035179 | 0.011813 | 0.018089 | 0.011796 | 0.027484 | 0.0027043 | 0.0017702 | 0.0038701 | 0.18623 | 0.019592 | 4 |
| 5 | sealed | 20 | rgb_itr | 50 | 0.017625 | 0.012519 | 0.022671 | 0.002743 | 0.0021399 | 0.0033548 | 0.012054 | 0.0085581 | 0.015474 | 0.003078 | 0.0018009 | 0.0046876 | -3.1508 | -3.285 | -2.8887 | 0.0072814 | 0.004171 | 0.011888 | 0.0022459 | 0.00141 | 0.0035479 | 0.0049595 | 0.002818 | 0.0081577 | 0.00072623 | 0.0004392 | 0.0010704 | 0.00010505 | 3.0496e-06 | 4 |
| 5 | sealed | 60 | cny_rub | 50 | 0.033389 | 0.024857 | 0.038739 | 0.0068586 | 0.0053847 | 0.007924 | 0.021598 | 0.013898 | 0.026713 | 0.0085263 | 0.0067898 | 0.0096676 | -1.8751 | -1.9537 | -1.867 | 0.018569 | 0.012785 | 0.020592 | 0.0056448 | 0.0052596 | 0.0065561 | 0.011864 | 0.0065033 | 0.014433 | 0.0022838 | 0.0011981 | 0.0025216 | 0.15639 | 0.0010962 | 12 |
| 5 | sealed | 60 | gold_rub | 50 | 0.058781 | 0.041772 | 0.083985 | 0.010742 | 0.0080494 | 0.014104 | 0.041128 | 0.027761 | 0.060308 | 0.0085091 | 0.0066184 | 0.010011 | -2.0222 | -2.0342 | -2.0092 | 0.021609 | 0.015633 | 0.025951 | 0.0051959 | 0.0044535 | 0.0067333 | 0.015767 | 0.010083 | 0.019647 | 0.003341 | 0.0024212 | 0.0037876 | 0.27402 | 0.0017585 | 12 |
| 5 | sealed | 60 | mcftr | 50 | 0.050565 | 0.036603 | 0.06386 | 0.0091224 | 0.0069118 | 0.011552 | 0.034732 | 0.02328 | 0.045687 | 0.010457 | 0.0079409 | 0.012711 | -1.5887 | -1.593 | -1.5809 | 0.039975 | 0.024666 | 0.045521 | 0.0076838 | 0.0059046 | 0.0097504 | 0.029065 | 0.016985 | 0.034237 | 0.0052671 | 0.0036462 | 0.0061253 | 0.28048 | 0.12316 | 12 |
| 5 | sealed | 60 | rgb_itr | 50 | 0.02844 | 0.015844 | 0.050574 | 0.0052338 | 0.0038273 | 0.0068773 | 0.01948 | 0.011258 | 0.03186 | 0.0071912 | 0.0030259 | 0.015266 | -2.6865 | -2.7091 | -2.6629 | 0.012173 | 0.0076217 | 0.016137 | 0.0025927 | 0.001998 | 0.0032025 | 0.0089125 | 0.005253 | 0.012054 | 0.0011885 | 0.00059033 | 0.0018016 | 0.0013304 | 8.9137e-05 | 12 |
| 5 | sealed | 120 | cny_rub | 50 | 0.037509 |  |  | 0.0088731 |  |  | 0.018071 |  |  | 0.012198 |  |  | -1.6103 |  |  | 0.024699 |  |  | 0.0069701 |  |  | 0.016854 |  |  | 0.0035203 |  |  | 0.23815 | 0.049636 | 24 |
| 5 | sealed | 120 | gold_rub | 50 | 0.094401 |  |  | 0.014807 |  |  | 0.069107 |  |  | 0.013862 |  |  | -1.797 |  |  | 0.041926 |  |  | 0.016121 |  |  | 0.025535 |  |  | 0.0048853 |  |  | 0.20715 | 0.16617 | 24 |
| 5 | sealed | 120 | mcftr | 50 | 0.060683 |  |  | 0.012228 |  |  | 0.041058 |  |  | 0.016218 |  |  | -1.2889 |  |  | 0.035469 |  |  | 0.013643 |  |  | 0.026896 |  |  | 0.0052801 |  |  | 0.15871 | 0.1655 | 24 |
| 5 | sealed | 120 | rgb_itr | 50 | 0.041566 |  |  | 0.0085486 |  |  | 0.029056 |  |  | 0.0074404 |  |  | -2.3645 |  |  | 0.012814 |  |  | 0.005928 |  |  | 0.010004 |  |  | 0.001491 |  |  | 0.0072785 | 0.00058226 | 24 |
| 5 | sealed | 240 | cny_rub | 50 | 0.055007 |  |  | 0.014661 |  |  | 0.033165 |  |  | 0.015075 |  |  | -1.2911 |  |  | 0.025065 |  |  | 0.0098092 |  |  | 0.013111 |  |  | 0.0043198 |  |  | 0.013166 | 0.15906 | 48 |
| 5 | sealed | 240 | gold_rub | 50 | 0.098958 |  |  | 0.018688 |  |  | 0.071052 |  |  | 0.015022 |  |  | -1.6014 |  |  | 0.093192 |  |  | 0.013066 |  |  | 0.065933 |  |  | 0.009567 |  |  | 0.017802 | 0.34799 | 48 |
| 5 | sealed | 240 | mcftr | 50 | 0.11517 |  |  | 0.013876 |  |  | 0.088815 |  |  | 0.027039 |  |  | -1.03 |  |  | 0.062225 |  |  | 0.01542 |  |  | 0.044805 |  |  | 0.0095755 |  |  | 0.0085231 | 0.25709 | 48 |
| 5 | sealed | 240 | rgb_itr | 50 | 0.050481 |  |  | 0.011032 |  |  | 0.033281 |  |  | 0.0062491 |  |  | -2.1769 |  |  | 0.0096786 |  |  | 0.0072658 |  |  | 0.0031645 |  |  | 0.0018123 |  |  | 0.036135 | 0.003304 | 48 |

## Primary calibration tests

PIT CvM uses a centered empirical-process moving-block bootstrap. Quantile-coverage null draws are centered at the observed hit rate and tested against the nominal deviation. Constant all-zero/all-one hit sequences have no empirical block-bootstrap variation: their dependent-bootstrap p-value and interval are withheld, while exact binomial intervals remain a descriptive iid reference. Berkowitz LR is reported with its asymptotic p-value; a dependence-aware block-bootstrap score test for its three PIT moment restrictions is reported separately. Holm adjustment is applied within each predeclared family, split and MBB block length.

| block_length | origin_block | split | series | horizon | test | n | statistic | p_value | status | ci95_low | ci95_high | exact_ci95_low | exact_ci95_high | p_holm |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 4 | development | cny_rub | 5 | PIT_CvM_block | 149 | 0.32962 | 0.24975 | nan |  |  |  |  | 1 |
| 5 | 4 | development | cny_rub | 5 | Berkowitz_LR_asymptotic | 149 | 26.58 | 7.2091e-06 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 5 | Berkowitz_score_block | 149 | 6.752 | 0.088911 | nan |  |  |  |  | 0.26673 |
| 5 | 4 | development | cny_rub | 5 | Ljung_Box_lag1 | 149 | 4.0423 | 0.044374 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 5 | Ljung_Box_lag5 | 149 | 17.931 | 0.0030336 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 5 | Ljung_Box_lag10 | 149 | 23.719 | 0.008381 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 5 | q05_coverage_block | 149 | 0.057383 | 0.13786 | ESTIMATED | 0.040268 | 0.18809 | 0.062637 | 0.16852 | 0.96503 |
| 5 | 4 | development | cny_rub | 5 | q95_coverage_block | 149 | 0.030537 | 0.14186 | ESTIMATED | 0.04698 | 0.12752 | 0.042307 | 0.13646 | 1 |
| 5 | 4 | development | gold_rub | 5 | PIT_CvM_block | 149 | 0.11957 | 0.63836 | nan |  |  |  |  | 1 |
| 5 | 4 | development | gold_rub | 5 | Berkowitz_LR_asymptotic | 149 | 11.824 | 0.0080119 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 5 | Berkowitz_score_block | 149 | 4.5496 | 0.1988 | nan |  |  |  |  | 0.3976 |
| 5 | 4 | development | gold_rub | 5 | Ljung_Box_lag1 | 149 | 3.8871 | 0.04866 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 5 | Ljung_Box_lag5 | 149 | 10.563 | 0.060764 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 5 | Ljung_Box_lag10 | 149 | 13.902 | 0.17752 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 5 | q05_coverage_block | 149 | 0.037248 | 0.20879 | ESTIMATED | 0.033557 | 0.14765 | 0.047276 | 0.14458 | 1 |
| 5 | 4 | development | gold_rub | 5 | q95_coverage_block | 149 | 0.017114 | 0.44356 | ESTIMATED | 0.026846 | 0.11409 | 0.032651 | 0.11996 | 1 |
| 5 | 4 | development | mcftr | 5 | PIT_CvM_block | 149 | 0.26254 | 0.15584 | nan |  |  |  |  | 0.93506 |
| 5 | 4 | development | mcftr | 5 | Berkowitz_LR_asymptotic | 149 | 2.5152 | 0.47255 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 5 | Berkowitz_score_block | 149 | 1.4707 | 0.70629 | nan |  |  |  |  | 0.70629 |
| 5 | 4 | development | mcftr | 5 | Ljung_Box_lag1 | 149 | 0.053902 | 0.81641 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 5 | Ljung_Box_lag5 | 149 | 10.43 | 0.06392 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 5 | Ljung_Box_lag10 | 149 | 25.152 | 0.0050641 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 5 | q05_coverage_block | 149 | 0.017114 | 0.45355 | ESTIMATED | 0.026846 | 0.11409 | 0.032651 | 0.11996 | 1 |
| 5 | 4 | development | mcftr | 5 | q95_coverage_block | 149 | -0.016443 | 0.23377 | ESTIMATED | 0.0067114 | 0.067114 | 0.010984 | 0.076571 | 1 |
| 5 | 4 | development | rgb_itr | 5 | PIT_CvM_block | 149 | 1.1808 | 0.003996 | nan |  |  |  |  | 0.031968 |
| 5 | 4 | development | rgb_itr | 5 | Berkowitz_LR_asymptotic | 149 | 17.16 | 0.00065509 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 5 | Berkowitz_score_block | 149 | 10.329 | 0.021978 | nan |  |  |  |  | 0.087912 |
| 5 | 4 | development | rgb_itr | 5 | Ljung_Box_lag1 | 149 | 2.6143 | 0.1059 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 5 | Ljung_Box_lag5 | 149 | 5.8467 | 0.32143 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 5 | Ljung_Box_lag10 | 149 | 12.328 | 0.26371 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 5 | q05_coverage_block | 149 | 0.017114 | 0.54446 | ESTIMATED | 0.020134 | 0.12752 | 0.032651 | 0.11996 | 1 |
| 5 | 4 | development | rgb_itr | 5 | q95_coverage_block | 149 | 0.017114 | 0.48851 | ESTIMATED | 0.026846 | 0.12081 | 0.032651 | 0.11996 | 1 |
| 5 | 4 | development | cny_rub | 20 | PIT_CvM_block | 149 | 0.31617 | 0.41059 | nan |  |  |  |  | 1 |
| 5 | 4 | development | cny_rub | 20 | Berkowitz_LR_asymptotic | 149 | 127.49 | 1.8747e-27 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 20 | Berkowitz_score_block | 149 | 23.524 | 0.002997 | nan |  |  |  |  | 0.014985 |
| 5 | 4 | development | cny_rub | 20 | Ljung_Box_lag1 | 149 | 76.319 | 2.4139e-18 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 20 | Ljung_Box_lag5 | 149 | 136.18 | 1.1595e-27 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 20 | Ljung_Box_lag10 | 149 | 141.57 | 2.0077e-25 | nan |  |  |  |  |  |
| 5 | 4 | development | cny_rub | 20 | q05_coverage_block | 149 | 0.010403 | 0.7972 | ESTIMATED | 0 | 0.14094 | 0.027989 | 0.11156 | 1 |
| 5 | 4 | development | cny_rub | 20 | q95_coverage_block | 149 | 0.023826 | 0.46254 | ESTIMATED | 0.020134 | 0.14765 | 0.037428 | 0.12825 | 1 |
| 5 | 4 | development | gold_rub | 20 | PIT_CvM_block | 149 | 0.29648 | 0.43257 | nan |  |  |  |  | 1 |
| 5 | 4 | development | gold_rub | 20 | Berkowitz_LR_asymptotic | 149 | 156.15 | 1.2401e-33 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 20 | Berkowitz_score_block | 149 | 47.914 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | development | gold_rub | 20 | Ljung_Box_lag1 | 149 | 91.556 | 1.0845e-21 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 20 | Ljung_Box_lag5 | 149 | 161.59 | 4.5276e-33 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 20 | Ljung_Box_lag10 | 149 | 164.74 | 3.4001e-30 | nan |  |  |  |  |  |
| 5 | 4 | development | gold_rub | 20 | q05_coverage_block | 149 | 0.023826 | 0.5045 | ESTIMATED | 0.013423 | 0.15436 | 0.037428 | 0.12825 | 1 |
| 5 | 4 | development | gold_rub | 20 | q95_coverage_block | 149 | 0.050671 | 0.1988 | ESTIMATED | 0.040268 | 0.18121 | 0.057448 | 0.1606 | 1 |
| 5 | 4 | development | mcftr | 20 | PIT_CvM_block | 149 | 0.14458 | 0.71029 | nan |  |  |  |  | 1 |
| 5 | 4 | development | mcftr | 20 | Berkowitz_LR_asymptotic | 149 | 86.209 | 1.4277e-18 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 20 | Berkowitz_score_block | 149 | 49.798 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | development | mcftr | 20 | Ljung_Box_lag1 | 149 | 63.634 | 1.4984e-15 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 20 | Ljung_Box_lag5 | 149 | 101.97 | 2.0275e-20 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 20 | Ljung_Box_lag10 | 149 | 147.15 | 1.4388e-26 | nan |  |  |  |  |  |
| 5 | 4 | development | mcftr | 20 | q05_coverage_block | 149 | 0.04396 | 0.22478 | ESTIMATED | 0.033557 | 0.16779 | 0.052326 | 0.15262 | 1 |
| 5 | 4 | development | mcftr | 20 | q95_coverage_block | 149 | 0.0036913 | 0.91209 | ESTIMATED | 0.0067114 | 0.11409 | 0.023462 | 0.10305 | 1 |
| 5 | 4 | development | rgb_itr | 20 | PIT_CvM_block | 149 | 2.6491 | 0.004995 | nan |  |  |  |  | 0.034965 |
| 5 | 4 | development | rgb_itr | 20 | Berkowitz_LR_asymptotic | 149 | 159.64 | 2.193e-34 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 20 | Berkowitz_score_block | 149 | 96.995 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | development | rgb_itr | 20 | Ljung_Box_lag1 | 149 | 85.826 | 1.9645e-20 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 20 | Ljung_Box_lag5 | 149 | 133.33 | 4.681e-27 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 20 | Ljung_Box_lag10 | 149 | 144.82 | 4.3335e-26 | nan |  |  |  |  |  |
| 5 | 4 | development | rgb_itr | 20 | q05_coverage_block | 149 | 0.077517 | 0.080919 | ESTIMATED | 0.053691 | 0.22148 | 0.078551 | 0.19195 | 0.64735 |
| 5 | 4 | development | rgb_itr | 20 | q95_coverage_block | 149 | 0.0036913 | 0.89011 | ESTIMATED | 0.0067114 | 0.12752 | 0.023462 | 0.10305 | 1 |
| 5 | 4 | sealed | cny_rub | 5 | PIT_CvM_block | 50 | 0.22273 | 0.11089 | nan |  |  |  |  | 0.44356 |
| 5 | 4 | sealed | cny_rub | 5 | Berkowitz_LR_asymptotic | 50 | 2.8768 | 0.41102 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 5 | Berkowitz_score_block | 50 | 7.4195 | 0.10989 | nan |  |  |  |  | 0.21978 |
| 5 | 4 | sealed | cny_rub | 5 | Ljung_Box_lag1 | 50 | 0.92597 | 0.33591 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 5 | Ljung_Box_lag5 | 50 | 9.288 | 0.098113 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 5 | Ljung_Box_lag10 | 50 | 12.968 | 0.22546 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 5 | q05_coverage_block | 50 | 0.01 | 0.74725 | ESTIMATED | 0 | 0.1 | 0.012549 | 0.16548 | 1 |
| 5 | 4 | sealed | cny_rub | 5 | q95_coverage_block | 50 | -0.01 | 0.67333 | ESTIMATED | 0 | 0.1 | 0.0048814 | 0.13714 | 1 |
| 5 | 4 | sealed | gold_rub | 5 | PIT_CvM_block | 50 | 0.11364 | 0.52647 | nan |  |  |  |  | 1 |
| 5 | 4 | sealed | gold_rub | 5 | Berkowitz_LR_asymptotic | 50 | 1.0368 | 0.79236 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 5 | Berkowitz_score_block | 50 | 1.3632 | 0.7992 | nan |  |  |  |  | 0.7992 |
| 5 | 4 | sealed | gold_rub | 5 | Ljung_Box_lag1 | 50 | 0.069206 | 0.7925 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 5 | Ljung_Box_lag5 | 50 | 2.6165 | 0.75886 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 5 | Ljung_Box_lag10 | 50 | 5.2271 | 0.8755 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 5 | q05_coverage_block | 50 | -0.03 | 0.081918 | ESTIMATED | 0 | 0.06 | 0.00050623 | 0.10647 | 0.49151 |
| 5 | 4 | sealed | gold_rub | 5 | q95_coverage_block | 50 | 0.01 | 0.81918 | ESTIMATED | 0 | 0.12 | 0.012549 | 0.16548 | 1 |
| 5 | 4 | sealed | mcftr | 5 | PIT_CvM_block | 50 | 0.35586 | 0.070929 | nan |  |  |  |  | 0.38462 |
| 5 | 4 | sealed | mcftr | 5 | Berkowitz_LR_asymptotic | 50 | 6.8186 | 0.077909 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 5 | Berkowitz_score_block | 50 | 9.998 | 0.026973 | nan |  |  |  |  | 0.080919 |
| 5 | 4 | sealed | mcftr | 5 | Ljung_Box_lag1 | 50 | 3.4414 | 0.063581 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 5 | Ljung_Box_lag5 | 50 | 3.9518 | 0.55637 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 5 | Ljung_Box_lag10 | 50 | 10.787 | 0.37438 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 5 | q05_coverage_block | 50 | 0.01 | 0.76124 | ESTIMATED | 0 | 0.12 | 0.012549 | 0.16548 | 1 |
| 5 | 4 | sealed | mcftr | 5 | q95_coverage_block | 50 | 0.03 | 0.42258 | ESTIMATED | 0.02 | 0.16 | 0.022228 | 0.19234 | 1 |
| 5 | 4 | sealed | rgb_itr | 5 | PIT_CvM_block | 50 | 0.97566 | 0.041958 | nan |  |  |  |  | 0.33566 |
| 5 | 4 | sealed | rgb_itr | 5 | Berkowitz_LR_asymptotic | 50 | 11.431 | 0.0096074 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 5 | Berkowitz_score_block | 50 | 14.325 | 0.002997 | nan |  |  |  |  | 0.011988 |
| 5 | 4 | sealed | rgb_itr | 5 | Ljung_Box_lag1 | 50 | 0.36118 | 0.54785 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 5 | Ljung_Box_lag5 | 50 | 3.9707 | 0.55365 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 5 | Ljung_Box_lag10 | 50 | 9.1999 | 0.51324 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 5 | q05_coverage_block | 50 | 0.01 | 0.75025 | ESTIMATED | 0 | 0.14 | 0.012549 | 0.16548 | 1 |
| 5 | 4 | sealed | rgb_itr | 5 | q95_coverage_block | 50 | 0.13 | 0.004995 | ESTIMATED | 0.1 | 0.26 | 0.085762 | 0.31437 | 0.02997 |
| 5 | 4 | sealed | cny_rub | 20 | PIT_CvM_block | 50 | 0.74354 | 0.05994 | nan |  |  |  |  | 0.38462 |
| 5 | 4 | sealed | cny_rub | 20 | Berkowitz_LR_asymptotic | 50 | 48.282 | 1.855e-10 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 20 | Berkowitz_score_block | 50 | 766.98 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | sealed | cny_rub | 20 | Ljung_Box_lag1 | 50 | 22.703 | 1.891e-06 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 20 | Ljung_Box_lag5 | 50 | 37.155 | 5.5763e-07 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 20 | Ljung_Box_lag10 | 50 | 46.957 | 9.6154e-07 | nan |  |  |  |  |  |
| 5 | 4 | sealed | cny_rub | 20 | q05_coverage_block | 50 | -0.03 | 0.003996 | ESTIMATED | 0 | 0.04 | 0.00050623 | 0.10647 | 0.027972 |
| 5 | 4 | sealed | cny_rub | 20 | q95_coverage_block | 50 | -0.05 |  | DEGENERATE_NULL_SUPPORT |  |  | 0 | 0.071122 |  |
| 5 | 4 | sealed | gold_rub | 20 | PIT_CvM_block | 50 | 0.23626 | 0.48551 | nan |  |  |  |  | 1 |
| 5 | 4 | sealed | gold_rub | 20 | Berkowitz_LR_asymptotic | 50 | 48.079 | 2.0489e-10 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 20 | Berkowitz_score_block | 50 | 138.17 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | sealed | gold_rub | 20 | Ljung_Box_lag1 | 50 | 28.732 | 8.3101e-08 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 20 | Ljung_Box_lag5 | 50 | 49.675 | 1.6153e-09 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 20 | Ljung_Box_lag10 | 50 | 53.671 | 5.5879e-08 | nan |  |  |  |  |  |
| 5 | 4 | sealed | gold_rub | 20 | q05_coverage_block | 50 | -0.05 |  | DEGENERATE_NULL_SUPPORT |  |  | 0 | 0.071122 |  |
| 5 | 4 | sealed | gold_rub | 20 | q95_coverage_block | 50 | 0.07 | 0.29371 | ESTIMATED | 0.02 | 0.28 | 0.045335 | 0.2431 | 1 |
| 5 | 4 | sealed | mcftr | 20 | PIT_CvM_block | 50 | 0.2696 | 0.3956 | nan |  |  |  |  | 1 |
| 5 | 4 | sealed | mcftr | 20 | Berkowitz_LR_asymptotic | 50 | 30.289 | 1.1996e-06 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 20 | Berkowitz_score_block | 50 | 94.207 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | sealed | mcftr | 20 | Ljung_Box_lag1 | 50 | 19.732 | 8.9083e-06 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 20 | Ljung_Box_lag5 | 50 | 34.066 | 2.3104e-06 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 20 | Ljung_Box_lag10 | 50 | 49.139 | 3.8414e-07 | nan |  |  |  |  |  |
| 5 | 4 | sealed | mcftr | 20 | q05_coverage_block | 50 | 0.01 | 0.81818 | ESTIMATED | 0 | 0.1805 | 0.012549 | 0.16548 | 1 |
| 5 | 4 | sealed | mcftr | 20 | q95_coverage_block | 50 | -0.05 |  | DEGENERATE_NULL_SUPPORT |  |  | 0 | 0.071122 |  |
| 5 | 4 | sealed | rgb_itr | 20 | PIT_CvM_block | 50 | 1.388 | 0.054945 | nan |  |  |  |  | 0.38462 |
| 5 | 4 | sealed | rgb_itr | 20 | Berkowitz_LR_asymptotic | 50 | 71.146 | 2.4259e-15 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 20 | Berkowitz_score_block | 50 | 107.91 | 0.000999 | nan |  |  |  |  | 0.007992 |
| 5 | 4 | sealed | rgb_itr | 20 | Ljung_Box_lag1 | 50 | 36.119 | 1.8559e-09 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 20 | Ljung_Box_lag5 | 50 | 63.235 | 2.6022e-12 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 20 | Ljung_Box_lag10 | 50 | 100.51 | 4.3178e-17 | nan |  |  |  |  |  |
| 5 | 4 | sealed | rgb_itr | 20 | q05_coverage_block | 50 | 0.01 | 0.80919 | ESTIMATED | 0 | 0.18 | 0.012549 | 0.16548 | 1 |
| 5 | 4 | sealed | rgb_itr | 20 | q95_coverage_block | 50 | 0.15 | 0.06993 | ESTIMATED | 0.06 | 0.38 | 0.1003 | 0.33718 | 0.34965 |

## Tail and VaR diagnostics

Kupiec and Christoffersen LR tests are secondary because forecast targets overlap. Exact binomial intervals and origin-block intervals are reported alongside counts. Coverage bootstrap status is explicit; degenerate hit sequences do not receive artificial minimum p-values. ES is explicitly marked insufficient when fewer than 30 exceptions are observed.

| block_length | origin_block | split | horizon | series | tail | exceptions | observed_rate | exact_ci95_low | exact_ci95_high | block_ci95_low | block_ci95_high | block_p_value | coverage_status | kupiec_lr_uc | kupiec_p_value | christoffersen_lr_ind | christoffersen_p_ind | christoffersen_lr_cc | christoffersen_p_cc | tail_severity_mean | tail_severity_ci95_low | tail_severity_ci95_high | es_backtest_status | es_exceptions | es_statistic |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 4 | development | 5 | cny_rub | q05 | 16 | 0.10738 | 0.062637 | 0.16852 | 0.040268 | 0.18792 | 0.10989 | ESTIMATED | 7.8872 | 0.0049787 | 24.724 | 6.6166e-07 | 32.611 | 8.2917e-08 | 0.041637 | 0.028671 | 0.054568 | INSUFFICIENT_SUPPORT | 16 |  |
| 5 | 4 | development | 5 | cny_rub | q95 | 12 | 0.080537 | 0.042307 | 0.13646 | 0.040268 | 0.12081 | 0.17582 | ESTIMATED | 2.4885 | 0.11468 | 0.00088233 | 0.9763 | 2.4894 | 0.28803 | 0.050337 | 0.016749 | 0.092639 | NOT_APPLICABLE | 12 |  |
| 5 | 4 | development | 5 | cny_rub | q01 | 7 | 0.04698 | 0.019094 | 0.094399 | 0.0067114 | 0.09396 | 0.07992 | ESTIMATED | 10.848 | 0.00098886 | 4.7922 | 0.028588 | 15.641 | 0.00040151 |  |  |  | NOT_APPLICABLE | 7 |  |
| 5 | 4 | development | 5 | cny_rub | q99 | 4 | 0.026846 | 0.0073619 | 0.067307 | 0.0067114 | 0.053691 | 0.22777 | ESTIMATED | 2.9231 | 0.08732 | 0.22225 | 0.63733 | 3.1454 | 0.20749 |  |  |  | NOT_APPLICABLE | 4 |  |
| 5 | 4 | development | 5 | gold_rub | q05 | 13 | 0.087248 | 0.047276 | 0.14458 | 0.033557 | 0.14094 | 0.20579 | ESTIMATED | 3.5956 | 0.057932 | 10.009 | 0.0015577 | 13.605 | 0.0011111 | 0.033011 | 0.015737 | 0.049275 | INSUFFICIENT_SUPPORT | 13 |  |
| 5 | 4 | development | 5 | gold_rub | q95 | 10 | 0.067114 | 0.032651 | 0.11996 | 0.026846 | 0.11409 | 0.41858 | ESTIMATED | 0.83364 | 0.36122 | 0.15908 | 0.69 | 0.99272 | 0.60874 | 0.031586 |  |  | NOT_APPLICABLE | 10 |  |
| 5 | 4 | development | 5 | gold_rub | q01 | 5 | 0.033557 | 0.010984 | 0.076571 | 0.0067114 | 0.073826 | 0.16883 | ESTIMATED | 5.1708 | 0.02297 | 2.2034 | 0.13771 | 7.3742 | 0.025044 |  |  |  | NOT_APPLICABLE | 5 |  |
| 5 | 4 | development | 5 | gold_rub | q99 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.04698 | 0.3986 | ESTIMATED | 1.1945 | 0.27442 | 0.12415 | 0.72458 | 1.3187 | 0.51719 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | development | 5 | mcftr | q05 | 10 | 0.067114 | 0.032651 | 0.11996 | 0.026846 | 0.11409 | 0.44256 | ESTIMATED | 0.83364 | 0.36122 | 2.1011 | 0.1472 | 2.9347 | 0.23053 | 0.089781 |  |  | INSUFFICIENT_SUPPORT | 10 |  |
| 5 | 4 | development | 5 | mcftr | q95 | 5 | 0.033557 | 0.010984 | 0.076571 | 0.0067114 | 0.067114 | 0.21878 | ESTIMATED | 0.9544 | 0.3286 | 0.34972 | 0.55427 | 1.3041 | 0.52097 | 0.045615 |  |  | NOT_APPLICABLE | 5 |  |
| 5 | 4 | development | 5 | mcftr | q01 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.040436 | 0.37363 | ESTIMATED | 1.1945 | 0.27442 | 0.12415 | 0.72458 | 1.3187 | 0.51719 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | development | 5 | mcftr | q99 | 1 | 0.0067114 | 0.0001699 | 0.036825 | 0 | 0.020134 | 0.65435 | ESTIMATED | 0.18407 | 0.6679 | 0.013606 | 0.90714 | 0.19768 | 0.90589 |  |  |  | NOT_APPLICABLE | 1 |  |
| 5 | 4 | development | 5 | rgb_itr | q05 | 10 | 0.067114 | 0.032651 | 0.11996 | 0.020134 | 0.13423 | 0.53347 | ESTIMATED | 0.83364 | 0.36122 | 10.38 | 0.0012741 | 11.213 | 0.0036733 | 0.028415 |  |  | INSUFFICIENT_SUPPORT | 10 |  |
| 5 | 4 | development | 5 | rgb_itr | q95 | 10 | 0.067114 | 0.032651 | 0.11996 | 0.026846 | 0.12081 | 0.50749 | ESTIMATED | 0.83364 | 0.36122 | 5.6063 | 0.017897 | 6.4399 | 0.039957 | 0.019813 |  |  | NOT_APPLICABLE | 10 |  |
| 5 | 4 | development | 5 | rgb_itr | q01 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.040436 | 0.37463 | ESTIMATED | 1.1945 | 0.27442 | 0.12415 | 0.72458 | 1.3187 | 0.51719 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | development | 5 | rgb_itr | q99 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.04698 | 0.46853 | ESTIMATED | 1.1945 | 0.27442 | 0.12415 | 0.72458 | 1.3187 | 0.51719 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | development | 20 | cny_rub | q05 | 9 | 0.060403 | 0.027989 | 0.11156 | 0.0065436 | 0.14765 | 0.76523 | ESTIMATED | 0.31922 | 0.57207 | 37.37 | 9.7717e-10 | 37.689 | 6.5449e-09 | 0.14158 |  |  | INSUFFICIENT_SUPPORT | 9 |  |
| 5 | 4 | development | 20 | cny_rub | q95 | 11 | 0.073826 | 0.037428 | 0.12825 | 0.020134 | 0.14111 | 0.47952 | ESTIMATED | 1.5628 | 0.21126 | 20.267 | 6.7336e-06 | 21.83 | 1.8181e-05 | 0.044171 |  |  | NOT_APPLICABLE | 11 |  |
| 5 | 4 | development | 20 | cny_rub | q01 | 8 | 0.053691 | 0.023462 | 0.10305 | 0.0065436 | 0.12752 | 0.15884 | ESTIMATED | 14.162 | 0.0001677 | 32.281 | 1.3339e-08 | 46.444 | 8.2208e-11 |  |  |  | NOT_APPLICABLE | 8 |  |
| 5 | 4 | development | 20 | cny_rub | q99 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.067114 | 0.60639 | ESTIMATED | 1.1945 | 0.27442 | 13.565 | 0.00023048 | 14.759 | 0.00062383 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | development | 20 | gold_rub | q05 | 11 | 0.073826 | 0.037428 | 0.12825 | 0.013423 | 0.15436 | 0.4985 | ESTIMATED | 1.5628 | 0.21126 | 36.593 | 1.4553e-09 | 38.156 | 5.182e-09 | 0.10715 |  |  | INSUFFICIENT_SUPPORT | 11 |  |
| 5 | 4 | development | 20 | gold_rub | q95 | 15 | 0.10067 | 0.057448 | 0.1606 | 0.040268 | 0.18121 | 0.17982 | ESTIMATED | 6.3051 | 0.012039 | 35.386 | 2.7038e-09 | 41.691 | 8.8475e-10 | 0.028782 | 0.01684 | 0.038521 | NOT_APPLICABLE | 15 |  |
| 5 | 4 | development | 20 | gold_rub | q01 | 6 | 0.040268 | 0.014919 | 0.085585 | 0 | 0.10084 | 0.2997 | ESTIMATED | 7.8351 | 0.0051241 | 32.908 | 9.6649e-09 | 40.743 | 1.4218e-09 |  |  |  | NOT_APPLICABLE | 6 |  |
| 5 | 4 | development | 20 | gold_rub | q99 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.060403 | 0.60739 | ESTIMATED | 1.1945 | 0.27442 | 13.565 | 0.00023048 | 14.759 | 0.00062383 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | development | 20 | mcftr | q05 | 14 | 0.09396 | 0.052326 | 0.15262 | 0.033557 | 0.1745 | 0.22977 | ESTIMATED | 4.8715 | 0.027304 | 31.716 | 1.7846e-08 | 36.587 | 1.1354e-08 | 0.11702 | 0.028391 | 0.22716 | INSUFFICIENT_SUPPORT | 14 |  |
| 5 | 4 | development | 20 | mcftr | q95 | 8 | 0.053691 | 0.023462 | 0.10305 | 0.0067114 | 0.11409 | 0.91708 | ESTIMATED | 0.04178 | 0.83804 | 22.665 | 1.928e-06 | 22.707 | 1.1727e-05 | 0.01399 |  |  | NOT_APPLICABLE | 8 |  |
| 5 | 4 | development | 20 | mcftr | q01 | 4 | 0.026846 | 0.0073619 | 0.067307 | 0 | 0.080537 | 0.45554 | ESTIMATED | 2.9231 | 0.08732 | 20.347 | 6.4598e-06 | 23.27 | 8.8508e-06 |  |  |  | NOT_APPLICABLE | 4 |  |
| 5 | 4 | development | 20 | mcftr | q99 | 0 | 0 | 0 | 0.024454 |  |  |  | DEGENERATE_NULL_SUPPORT | 2.995 | 0.083522 | 0 | 1 | 2.995 | 0.22369 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | development | 20 | rgb_itr | q05 | 19 | 0.12752 | 0.078551 | 0.19195 | 0.04698 | 0.22148 | 0.085914 | ESTIMATED | 13.446 | 0.00024557 | 41.223 | 1.3585e-10 | 54.668 | 1.3457e-12 | 0.028733 | 0.0099338 | 0.053448 | INSUFFICIENT_SUPPORT | 19 |  |
| 5 | 4 | development | 20 | rgb_itr | q95 | 8 | 0.053691 | 0.023462 | 0.10305 | 0.0067114 | 0.11426 | 0.9041 | ESTIMATED | 0.04178 | 0.83804 | 22.665 | 1.928e-06 | 22.707 | 1.1727e-05 | 0.047304 |  |  | NOT_APPLICABLE | 8 |  |
| 5 | 4 | development | 20 | rgb_itr | q01 | 4 | 0.026846 | 0.0073619 | 0.067307 | 0 | 0.067114 | 0.38961 | ESTIMATED | 2.9231 | 0.08732 | 10.154 | 0.0014396 | 13.077 | 0.0014464 |  |  |  | NOT_APPLICABLE | 4 |  |
| 5 | 4 | development | 20 | rgb_itr | q99 | 3 | 0.020134 | 0.0041716 | 0.057712 | 0 | 0.060403 | 0.56943 | ESTIMATED | 1.1945 | 0.27442 | 13.565 | 0.00023048 | 14.759 | 0.00062383 |  |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | sealed | 5 | cny_rub | q05 | 3 | 0.06 | 0.012549 | 0.16548 | 0 | 0.12 | 0.73227 | ESTIMATED | 0.099211 | 0.75278 | 0.39158 | 0.53147 | 0.49079 | 0.78239 | 0.017014 |  |  | INSUFFICIENT_SUPPORT | 3 |  |
| 5 | 4 | sealed | 5 | cny_rub | q95 | 2 | 0.04 | 0.0048814 | 0.13714 | 0 | 0.1 | 0.7043 | ESTIMATED | 0.11267 | 0.73712 | 0.17026 | 0.67988 | 0.28293 | 0.86808 | 0.0075521 |  |  | NOT_APPLICABLE | 2 |  |
| 5 | 4 | sealed | 5 | cny_rub | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 5 | cny_rub | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 5 | gold_rub | q05 | 1 | 0.02 | 0.00050623 | 0.10647 | 0 | 0.08 | 0.081918 | ESTIMATED | 1.2143 | 0.27048 | 0.04167 | 0.83825 | 1.256 | 0.53367 | 0.037477 |  |  | INSUFFICIENT_SUPPORT | 1 |  |
| 5 | 4 | sealed | 5 | gold_rub | q95 | 3 | 0.06 | 0.012549 | 0.16548 | 0 | 0.1 | 0.82418 | ESTIMATED | 0.099211 | 0.75278 | 0.25819 | 0.61136 | 0.35741 | 0.83635 | 0.023182 |  |  | NOT_APPLICABLE | 3 |  |
| 5 | 4 | sealed | 5 | gold_rub | q01 | 1 | 0.02 | 0.00050623 | 0.10647 | 0 | 0.08 | 0.61239 | ESTIMATED | 0.39136 | 0.53158 | 0.04167 | 0.83825 | 0.43303 | 0.80532 |  |  |  | NOT_APPLICABLE | 1 |  |
| 5 | 4 | sealed | 5 | gold_rub | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 5 | mcftr | q05 | 3 | 0.06 | 0.012549 | 0.16548 | 0.02 | 0.12 | 0.77722 | ESTIMATED | 0.099211 | 0.75278 | 0.39158 | 0.53147 | 0.49079 | 0.78239 | 0.020285 |  |  | INSUFFICIENT_SUPPORT | 3 |  |
| 5 | 4 | sealed | 5 | mcftr | q95 | 4 | 0.08 | 0.022228 | 0.19234 | 0.02 | 0.16 | 0.40859 | ESTIMATED | 0.8079 | 0.36874 | 0.71205 | 0.39876 | 1.52 | 0.46768 | 0.014129 |  |  | NOT_APPLICABLE | 4 |  |
| 5 | 4 | sealed | 5 | mcftr | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 5 | mcftr | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 5 | rgb_itr | q05 | 3 | 0.06 | 0.012549 | 0.16548 | 0 | 0.14 | 0.79021 | ESTIMATED | 0.099211 | 0.75278 | 0.39158 | 0.53147 | 0.49079 | 0.78239 | 0.0063811 |  |  | INSUFFICIENT_SUPPORT | 3 |  |
| 5 | 4 | sealed | 5 | rgb_itr | q95 | 9 | 0.18 | 0.085762 | 0.31437 | 0.1 | 0.28 | 0.007992 | ESTIMATED | 10.99 | 0.00091611 | 4.0849 | 0.043268 | 15.075 | 0.00053279 | 0.005263 |  |  | NOT_APPLICABLE | 9 |  |
| 5 | 4 | sealed | 5 | rgb_itr | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 5 | rgb_itr | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | cny_rub | q05 | 1 | 0.02 | 0.00050623 | 0.10647 | 0 | 0.04 | 0.003996 | ESTIMATED | 1.2143 | 0.27048 | 0 | 1 | 1.2143 | 0.5449 | 0.01585 |  |  | INSUFFICIENT_SUPPORT | 1 |  |
| 5 | 4 | sealed | 20 | cny_rub | q95 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 5.1293 | 0.023525 | 0 | 1 | 5.1293 | 0.076945 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | cny_rub | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | cny_rub | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | gold_rub | q05 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 5.1293 | 0.023525 | 0 | 1 | 5.1293 | 0.076945 |  |  |  | INSUFFICIENT_SUPPORT | 0 |  |
| 5 | 4 | sealed | 20 | gold_rub | q95 | 6 | 0.12 | 0.045335 | 0.2431 | 0.02 | 0.28 | 0.31568 | ESTIMATED | 3.7701 | 0.052177 | 6.3551 | 0.011704 | 10.125 | 0.006329 | 0.023261 |  |  | NOT_APPLICABLE | 6 |  |
| 5 | 4 | sealed | 20 | gold_rub | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | gold_rub | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | mcftr | q05 | 3 | 0.06 | 0.012549 | 0.16548 | 0 | 0.18 | 0.82717 | ESTIMATED | 0.099211 | 0.75278 | 9.1172 | 0.0025321 | 9.2164 | 0.0099695 | 0.017794 |  |  | INSUFFICIENT_SUPPORT | 3 |  |
| 5 | 4 | sealed | 20 | mcftr | q95 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 5.1293 | 0.023525 | 0 | 1 | 5.1293 | 0.076945 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | mcftr | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | mcftr | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | rgb_itr | q05 | 3 | 0.06 | 0.012549 | 0.16548 | 0 | 0.18 | 0.81518 | ESTIMATED | 0.099211 | 0.75278 | 9.1172 | 0.0025321 | 9.2164 | 0.0099695 | 0.0069576 |  |  | INSUFFICIENT_SUPPORT | 3 |  |
| 5 | 4 | sealed | 20 | rgb_itr | q95 | 10 | 0.2 | 0.1003 | 0.33718 | 0.06 | 0.38 | 0.076923 | ESTIMATED | 13.978 | 0.00018498 | 16.219 | 5.6431e-05 | 30.197 | 2.7725e-07 | 0.0089891 |  |  | NOT_APPLICABLE | 10 |  |
| 5 | 4 | sealed | 20 | rgb_itr | q01 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |
| 5 | 4 | sealed | 20 | rgb_itr | q99 | 0 | 0 | 0 | 0.071122 |  |  |  | DEGENERATE_NULL_SUPPORT | 1.005 | 0.3161 | 0 | 1 | 1.005 | 0.60501 |  |  |  | NOT_APPLICABLE | 0 |  |

## Joint distribution

Energy Score and Variogram Score are proper joint scores with origin-block intervals. Joint-tail Brier uses a past-only 5% threshold on the standardized equal-weight four-series cumulative return. MBB generation and origin-resampling block lengths are shown separately.

| block_length | split | horizon | metric | origin_block | n | mean | ci95_low | ci95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | development | 5 | energy_score | 4 | 149 | 1.6183 | 1.1231 | 2.3631 |
| 4 | development | 5 | variogram_score | 4 | 149 | 0.34221 | 0.15599 | 0.66726 |
| 4 | development | 5 | joint_tail_brier | 4 | 149 | 0.12933 | 0.074967 | 0.19583 |
| 4 | development | 20 | energy_score | 4 | 149 | 1.7211 | 1.2222 | 2.3547 |
| 4 | development | 20 | variogram_score | 4 | 149 | 0.3129 | 0.15667 | 0.54042 |
| 4 | development | 20 | joint_tail_brier | 4 | 149 | 0.14427 | 0.074587 | 0.23078 |
| 12 | development | 60 | energy_score | 12 | 149 | 2.0079 | 1.2506 | 3.1613 |
| 12 | development | 60 | variogram_score | 12 | 149 | 0.31812 | 0.1429 | 0.58165 |
| 12 | development | 60 | joint_tail_brier | 12 | 149 | 0.18294 | 0.036657 | 0.3828 |
| 24 | development | 120 | energy_score | 24 | 149 | 2.3565 | 1.5185 | 3.9166 |
| 24 | development | 120 | variogram_score | 24 | 149 | 0.28303 | 0.13934 | 0.51693 |
| 24 | development | 120 | joint_tail_brier | 24 | 149 | 0.27349 | 0.028702 | 0.6057 |
| 48 | development | 240 | energy_score | 48 | 149 | 2.5525 |  |  |
| 48 | development | 240 | variogram_score | 48 | 149 | 0.17223 |  |  |
| 48 | development | 240 | joint_tail_brier | 48 | 149 | 0.26977 |  |  |
| 4 | sealed | 5 | energy_score | 4 | 50 | 1.2324 | 1.0479 | 1.3923 |
| 4 | sealed | 5 | variogram_score | 4 | 50 | 0.15179 | 0.11079 | 0.17767 |
| 4 | sealed | 5 | joint_tail_brier | 4 | 50 | 0.074461 | 0.020478 | 0.14651 |
| 4 | sealed | 20 | energy_score | 4 | 50 | 1.2258 | 1.0346 | 1.4083 |
| 4 | sealed | 20 | variogram_score | 4 | 50 | 0.17393 | 0.12909 | 0.21255 |
| 4 | sealed | 20 | joint_tail_brier | 4 | 50 | 0.05624 | 0.0040889 | 0.16086 |
| 12 | sealed | 60 | energy_score | 12 | 50 | 1.2548 | 1.0292 | 1.5402 |
| 12 | sealed | 60 | variogram_score | 12 | 50 | 0.1967 | 0.13965 | 0.24728 |
| 12 | sealed | 60 | joint_tail_brier | 12 | 50 | 0.0016561 | 0.0015901 | 0.0017292 |
| 24 | sealed | 120 | energy_score | 24 | 50 | 1.2456 |  |  |
| 24 | sealed | 120 | variogram_score | 24 | 50 | 0.21709 |  |  |
| 24 | sealed | 120 | joint_tail_brier | 24 | 50 | 2.2864e-05 |  |  |
| 48 | sealed | 240 | energy_score | 48 | 50 | 1.137 |  |  |
| 48 | sealed | 240 | variogram_score | 48 | 50 | 0.20781 |  |  |
| 48 | sealed | 240 | joint_tail_brier | 48 | 50 | 8.2377e-06 |  |  |

## Cross-series dependence

Forecast Pearson/Spearman dependence is compared with realized cross-origin dependence. Intervals use the origin-resampling block length shown separately from the MBB generation block length.

| split | block_length | origin_block | horizon | series_a | series_b | origins | forecast_pearson_mean | realized_pearson | pearson_error | pearson_error_ci95_low | pearson_error_ci95_high | forecast_spearman_mean | realized_spearman | spearman_error | spearman_error_ci95_low | spearman_error_ci95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | 5 | 4 | 5 | cny_rub | gold_rub | 149 | 0.6915 | 0.86555 | -0.17405 | -0.23141 | -0.078687 | 0.60787 | 0.76484 | -0.15696 | -0.24952 | -0.042552 |
| development | 5 | 4 | 5 | mcftr | cny_rub | 149 | -0.40714 | -0.45914 | 0.052009 | -0.65495 | 0.35011 | -0.23169 | -0.012247 | -0.21944 | -0.42842 | -0.024775 |
| development | 5 | 4 | 5 | mcftr | gold_rub | 149 | -0.24807 | -0.29886 | 0.050786 | -0.45857 | 0.36023 | -0.16972 | 0.052668 | -0.22238 | -0.42091 | -0.02632 |
| development | 5 | 4 | 5 | mcftr | rgb_itr | 149 | 0.62376 | 0.81412 | -0.19036 | -0.31691 | 0.54134 | 0.29944 | 0.22794 | 0.071492 | -0.11988 | 0.27362 |
| development | 5 | 4 | 5 | rgb_itr | cny_rub | 149 | -0.51434 | -0.54406 | 0.029719 | -0.56989 | 0.28377 | -0.38804 | -0.18592 | -0.20213 | -0.4038 | -0.020066 |
| development | 5 | 4 | 5 | rgb_itr | gold_rub | 149 | -0.23746 | -0.3768 | 0.13933 | -0.27938 | 0.39935 | -0.15544 | -0.1869 | 0.031457 | -0.1733 | 0.21496 |
| development | 5 | 4 | 20 | cny_rub | gold_rub | 149 | 0.69094 | 0.89681 | -0.20586 | -0.26231 | -0.099196 | 0.64272 | 0.82572 | -0.183 | -0.26457 | -0.085543 |
| development | 5 | 4 | 20 | mcftr | cny_rub | 149 | -0.40644 | -0.16005 | -0.24639 | -0.61738 | 0.047504 | -0.26971 | -0.0579 | -0.21181 | -0.46832 | 0.018761 |
| development | 5 | 4 | 20 | mcftr | gold_rub | 149 | -0.24867 | -0.049684 | -0.19899 | -0.55209 | 0.11442 | -0.18264 | 0.093009 | -0.27565 | -0.51479 | -0.040209 |
| development | 5 | 4 | 20 | mcftr | rgb_itr | 149 | 0.62221 | 0.53566 | 0.086545 | -0.16439 | 0.59779 | 0.37624 | 0.18276 | 0.19349 | -0.048838 | 0.48293 |
| development | 5 | 4 | 20 | rgb_itr | cny_rub | 149 | -0.51314 | -0.55741 | 0.044277 | -0.27359 | 0.22828 | -0.40288 | -0.3277 | -0.075184 | -0.3127 | 0.15315 |
| development | 5 | 4 | 20 | rgb_itr | gold_rub | 149 | -0.23658 | -0.43023 | 0.19365 | -0.075033 | 0.36312 | -0.1759 | -0.27697 | 0.10108 | -0.17021 | 0.3545 |
| sealed | 5 | 4 | 5 | cny_rub | gold_rub | 50 | 0.72822 | 0.50853 | 0.21969 | 0.03286 | 0.40896 | 0.63038 | 0.50444 | 0.12594 | -0.051409 | 0.31479 |
| sealed | 5 | 4 | 5 | mcftr | cny_rub | 50 | -0.29875 | -0.153 | -0.14576 | -0.61783 | 0.10991 | -0.13465 | -0.064202 | -0.070453 | -0.48754 | 0.19 |
| sealed | 5 | 4 | 5 | mcftr | gold_rub | 50 | -0.19626 | 0.04322 | -0.23948 | -0.58534 | 0.027558 | -0.07698 | 0.031933 | -0.10891 | -0.40984 | 0.13385 |
| sealed | 5 | 4 | 5 | mcftr | rgb_itr | 50 | 0.62647 | 0.71889 | -0.092422 | -0.18894 | 0.033905 | 0.31292 | 0.72466 | -0.41174 | -0.54705 | -0.24134 |
| sealed | 5 | 4 | 5 | rgb_itr | cny_rub | 50 | -0.40623 | -0.049557 | -0.35667 | -0.80093 | -0.11059 | -0.30092 | 0.07515 | -0.37607 | -0.74732 | -0.078494 |
| sealed | 5 | 4 | 5 | rgb_itr | gold_rub | 50 | -0.26285 | -0.0089554 | -0.2539 | -0.57037 | -0.059989 | -0.19213 | -0.022809 | -0.16932 | -0.50606 | 0.011982 |
| sealed | 5 | 4 | 20 | cny_rub | gold_rub | 50 | 0.72761 | 0.58951 | 0.13811 | -0.061307 | 0.5698 | 0.67002 | 0.47313 | 0.19689 | -0.045352 | 0.58602 |
| sealed | 5 | 4 | 20 | mcftr | cny_rub | 50 | -0.30085 | 0.11222 | -0.41306 | -0.89496 | -0.11273 | -0.16327 | 0.21085 | -0.37412 | -0.7703 | -0.031037 |
| sealed | 5 | 4 | 20 | mcftr | gold_rub | 50 | -0.19748 | -0.22411 | 0.026631 | -0.36013 | 0.26965 | -0.10684 | -0.20115 | 0.09431 | -0.32282 | 0.36208 |
| sealed | 5 | 4 | 20 | mcftr | rgb_itr | 50 | 0.62863 | 0.63533 | -0.0067063 | -0.16657 | 0.28494 | 0.40938 | 0.56149 | -0.15211 | -0.387 | 0.17646 |
| sealed | 5 | 4 | 20 | rgb_itr | cny_rub | 50 | -0.40662 | -0.10172 | -0.3049 | -0.8669 | 0.019011 | -0.27976 | 0.020888 | -0.30065 | -0.76932 | 0.081393 |
| sealed | 5 | 4 | 20 | rgb_itr | gold_rub | 50 | -0.26392 | -0.64659 | 0.38267 | 0.1149 | 0.50093 | -0.1844 | -0.65273 | 0.46832 | 0.088257 | 0.59936 |

## Event calibration

Calibration intercept/slope and origin-block-bootstrap intervals are reported for joint downside and fixed-threshold drawdown events. Rows with insufficient event support are labeled accordingly.

| block_length | origin_block | split | horizon | series | event | n | status | intercept | slope | intercept_ci95_low | intercept_ci95_high | slope_ci95_low | slope_ci95_high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 4 | development | 5 | cny_rub | mdd_le_minus10 | 149 | ESTIMATED | -2.6853 | 0.10613 | -24.003 | 21.34 | -1.7494 | 5.9517 |
| 5 | 4 | development | 5 | cny_rub | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | development | 5 | gold_rub | mdd_le_minus10 | 149 | ESTIMATED | -2.9123 | 0.067876 | -24.634 | 0.141 | -1.8153 | 1.0163 |
| 5 | 4 | development | 5 | gold_rub | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | development | 5 | mcftr | mdd_le_minus10 | 149 | ESTIMATED | -12.754 | -2.0398 | -1634.9 | -2.14 | -328.27 | 0.41246 |
| 5 | 4 | development | 5 | mcftr | mdd_le_minus20 | 149 | ESTIMATED | -30.08 | -4.0837 | -49.265 | -23.044 | -7.1776 | -3.0278 |
| 5 | 4 | development | 5 | rgb_itr | mdd_le_minus10 | 149 | ESTIMATED | -28.014 | -2.0918 | -29.787 | -27.302 | -2.3645 | -2.0025 |
| 5 | 4 | development | 5 | rgb_itr | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | development | 20 | cny_rub | mdd_le_minus10 | 149 | ESTIMATED | -1.7781 | 0.054773 | -4.5194 | 0.23762 | -0.44153 | 0.71105 |
| 5 | 4 | development | 20 | cny_rub | mdd_le_minus20 | 149 | ESTIMATED | -3.9323 | -0.10895 | -30.459 | -1.446 | -2.3714 | 0.38303 |
| 5 | 4 | development | 20 | gold_rub | mdd_le_minus10 | 149 | ESTIMATED | -2.5644 | -0.19946 | -8.3851 | 1.4856 | -1.8514 | 1.6059 |
| 5 | 4 | development | 20 | gold_rub | mdd_le_minus20 | 149 | ESTIMATED | -3.1933 | -0.024512 | -63.053 | -0.86051 | -5.2202 | 0.29785 |
| 5 | 4 | development | 20 | mcftr | mdd_le_minus10 | 149 | ESTIMATED | -4.8893 | -1.2916 | -9.9028 | -1.0041 | -3.1062 | 0.37096 |
| 5 | 4 | development | 20 | mcftr | mdd_le_minus20 | 149 | ESTIMATED | -6.1763 | -0.82098 | -23.589 | 6.2704 | -4.6717 | 2.5522 |
| 5 | 4 | development | 20 | rgb_itr | mdd_le_minus10 | 149 | ESTIMATED | -8.9727 | -0.84645 | -16.601 | -6.8052 | -1.7402 | -0.41671 |
| 5 | 4 | development | 20 | rgb_itr | mdd_le_minus20 | 149 | ESTIMATED | -51.024 | -4.191 | -59.466 | -30.214 | -4.9964 | -2.2837 |
| 5 | 12 | development | 60 | cny_rub | mdd_le_minus10 | 149 | ESTIMATED | -1.2455 | -0.15282 | -3.969 | 0.63594 | -1.9798 | 1.539 |
| 5 | 12 | development | 60 | cny_rub | mdd_le_minus20 | 149 | ESTIMATED | -3.4789 | -0.25501 | -8.85 | -1.3986 | -0.84892 | 0.20217 |
| 5 | 12 | development | 60 | gold_rub | mdd_le_minus10 | 149 | ESTIMATED | -1.8974 | -0.73417 | -6.8046 | 1.2675 | -5.4705 | 7.374 |
| 5 | 12 | development | 60 | gold_rub | mdd_le_minus20 | 149 | ESTIMATED | -4.9449 | -0.72831 | -104.72 | -1.8153 | -19.578 | 0.41726 |
| 5 | 12 | development | 60 | mcftr | mdd_le_minus10 | 149 | ESTIMATED | -1.9056 | -1.6015 | -8.9161 | 0.58429 | -14.975 | 1.3563 |
| 5 | 12 | development | 60 | mcftr | mdd_le_minus20 | 149 | ESTIMATED | -4.6828 | -1.3025 | -17.906 | 2.437 | -6.5679 | 2.1023 |
| 5 | 12 | development | 60 | rgb_itr | mdd_le_minus10 | 149 | ESTIMATED | -9.933 | -1.7035 | -58.466 | -7.3398 | -10.529 | -1.0652 |
| 5 | 12 | development | 60 | rgb_itr | mdd_le_minus20 | 149 | ESTIMATED | -6.8248 | -0.49823 | -66.65 | -5.0752 | -5.5334 | -0.28855 |
| 5 | 24 | development | 120 | cny_rub | mdd_le_minus10 | 149 | ESTIMATED | -0.1233 | -0.29097 | -1.2455 | 11.923 | -22.32 | 0.93273 |
| 5 | 24 | development | 120 | cny_rub | mdd_le_minus20 | 149 | ESTIMATED | -4.7968 | -0.98804 | -110.02 | -2.6185 | -43.438 | -0.44519 |
| 5 | 24 | development | 120 | gold_rub | mdd_le_minus10 | 149 | ESTIMATED | 0.53272 | -1.4179 | -0.36321 | 8.5256 | -12.707 | -0.10497 |
| 5 | 24 | development | 120 | gold_rub | mdd_le_minus20 | 149 | ESTIMATED | -5.6491 | -1.8095 | -36.867 | -3.2086 | -18.55 | -0.69971 |
| 5 | 24 | development | 120 | mcftr | mdd_le_minus10 | 149 | ESTIMATED | 0.71377 | -2.26 | -0.73669 | 41.909 | -99.214 | -0.83565 |
| 5 | 24 | development | 120 | mcftr | mdd_le_minus20 | 149 | ESTIMATED | -2.7893 | -1.5262 | -83.637 | 0.8455 | -47.377 | 0.61091 |
| 5 | 24 | development | 120 | rgb_itr | mdd_le_minus10 | 149 | ESTIMATED | -5.5675 | -1.3932 | -112.04 | -5.273 | -34.66 | -1.1528 |
| 5 | 24 | development | 120 | rgb_itr | mdd_le_minus20 | 149 | ESTIMATED | -7.6828 | -0.83091 | -14.636 | -5.6207 | -2.0848 | -0.59916 |
| 5 | 48 | development | 240 | cny_rub | mdd_le_minus10 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | cny_rub | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | gold_rub | mdd_le_minus10 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | gold_rub | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | mcftr | mdd_le_minus10 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | mcftr | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | rgb_itr | mdd_le_minus10 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | development | 240 | rgb_itr | mdd_le_minus20 | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | development | 5 | nan | joint_standardized_5pct_downside | 149 | ESTIMATED | -9.3321 | -2.5595 | -52.769 | 34.093 | -17.304 | 12.231 |
| 5 | 4 | development | 20 | nan | joint_standardized_5pct_downside | 149 | ESTIMATED | -4.9001 | -1.2301 | -24.095 | 9.7101 | -8.2883 | 4.4441 |
| 5 | 12 | development | 60 | nan | joint_standardized_5pct_downside | 149 | ESTIMATED | 6.8611 | 2.9096 | 2.5089 | 39.963 | 1.3338 | 14.375 |
| 5 | 24 | development | 120 | nan | joint_standardized_5pct_downside | 149 | ESTIMATED | 5.3441 | 1.8344 | 3.8828 | 64.116 | 1.4503 | 23.864 |
| 5 | 48 | development | 240 | nan | joint_standardized_5pct_downside | 149 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | cny_rub | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | cny_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | gold_rub | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | gold_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | mcftr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | mcftr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | rgb_itr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | rgb_itr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 20 | cny_rub | mdd_le_minus10 | 50 | BOOTSTRAP_SUPPORT_LIMITED | 37.548 | 15.891 |  |  |  |  |
| 5 | 4 | sealed | 20 | cny_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 20 | gold_rub | mdd_le_minus10 | 50 | ESTIMATED | -2.0621 | -0.15969 | -133.69 | 318 | -51.333 | 129.4 |
| 5 | 4 | sealed | 20 | gold_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 20 | mcftr | mdd_le_minus10 | 50 | ESTIMATED | -36.612 | -16.467 | -106.62 | -8.7822 | -48.875 | -3.4464 |
| 5 | 4 | sealed | 20 | mcftr | mdd_le_minus20 | 50 | ESTIMATED | 13.487 | 4.5127 | -8.8979 | 35.731 | -1.4886 | 10.085 |
| 5 | 4 | sealed | 20 | rgb_itr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 20 | rgb_itr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 12 | sealed | 60 | cny_rub | mdd_le_minus10 | 50 | ESTIMATED | -18.497 | -22.93 | -74.827 | 11.407 | -100.58 | 19.129 |
| 5 | 12 | sealed | 60 | cny_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 12 | sealed | 60 | gold_rub | mdd_le_minus10 | 50 | ESTIMATED | -31.679 | -45.608 | -56.555 | 6.809 | -79.904 | 11.509 |
| 5 | 12 | sealed | 60 | gold_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 12 | sealed | 60 | mcftr | mdd_le_minus10 | 50 | ESTIMATED | -15.795 | -40.792 | -51.286 | -2.0324 | -141.3 | -7.0407 |
| 5 | 12 | sealed | 60 | mcftr | mdd_le_minus20 | 50 | ESTIMATED | -110.96 | -49.067 | -823.29 | -67.92 | -365.49 | -29.527 |
| 5 | 12 | sealed | 60 | rgb_itr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 12 | sealed | 60 | rgb_itr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | cny_rub | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | cny_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | gold_rub | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | gold_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | mcftr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | mcftr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | rgb_itr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | rgb_itr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | cny_rub | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | cny_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | gold_rub | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | gold_rub | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | mcftr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | mcftr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | rgb_itr | mdd_le_minus10 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | rgb_itr | mdd_le_minus20 | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 4 | sealed | 5 | nan | joint_standardized_5pct_downside | 50 | ESTIMATED | 9.0968 | 3.9234 | -91.936 | 65.588 | -29.764 | 23.3 |
| 5 | 4 | sealed | 20 | nan | joint_standardized_5pct_downside | 50 | ESTIMATED | 40.98 | 16.467 | -16.082 | 1260.2 | -4.9236 | 486.55 |
| 5 | 12 | sealed | 60 | nan | joint_standardized_5pct_downside | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 24 | sealed | 120 | nan | joint_standardized_5pct_downside | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |
| 5 | 48 | sealed | 240 | nan | joint_standardized_5pct_downside | 50 | INSUFFICIENT_SUPPORT |  |  |  |  |  |  |

## Drawdown distribution and risk events

Per-series maximum-drawdown CRPS and q05/q50/q95 quantile losses are included in the proper-score table. Drawdown-event Brier scores use fixed -10% and -20% thresholds declared before the run. The FZ0 score jointly evaluates q05 VaR and ES forecasts; lower is better and the score is comparative, not a universal threshold.

## Interpretation limits

- Failure to reject a calibration null is not proof of calibration.
- q01/q99 and ES conclusions are support-limited when exception counts are small.
- 60/120/240 horizons are exploratory; origin counts and effective support are weaker.
- The sealed period is not independent confirmation because Test 1 results were already inspected.
- Block-length sensitivity is a robustness check, not a way to choose the best result after viewing the report.
- No model is declared operationally adequate by synthetic tests or a single favorable score.

## Local artifacts

- Per-origin score Parquet and manifests are stored under data/processed/plain_mbb_absolute/ and must remain local-only.
- Completed origins are atomically checkpointed under the signature-keyed checkpoints directory. A restart validates the data/code/config signature and skips completed origins; incompatible runs use a separate cache namespace.
- This Markdown report is the only intended committed output.
