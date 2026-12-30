# Plain MBB Absolute Walk-Forward Validation

**Status:** owner-approved implementation checkpoint, 2026-12-30.  
**Purpose:** determine whether plain multivariate moving-block bootstrap is statistically adequate as a standalone predictive distribution, not merely whether it beats a rejected bridge.

## 1. Research question

Does unconditional multivariate MBB, trained only on information available at each forecast origin, produce marginal, joint and path distributions that are acceptably calibrated against subsequent realized returns?

The test evaluates the model on its own absolute properties. It does not use a competing model as the acceptance criterion.

## 2. Data and walk-forward design

Reuse the existing frozen-data loader, common return panel, Test 1 forecast-origin calendar and existing chronological segmentation. Do not refresh, rewrite or re-audit the dataset.

- Universe: MCFTR, RGBITR, CNY/RUB and RUB gold.
- Primary horizons: 5 and 20 source observations.
- Secondary/exploratory horizons: 60, 120 and 240.
- Main MBB block length: 5.
- Predeclared block-length sensitivity: 3, 10 and 20.
- Expanding history is truncated at each origin.
- Forecast target is the subsequent horizon only.
- Use the existing 247 eligible origins and preserve the original development/purge/sealed map.
- The 50-origin segment previously inspected in Test 1 is exploratory for this absolute validation, not an untouched confirmatory holdout.
- Do not move splits, origins or thresholds after viewing results.

The current common source clock and the prior Test 1 calendar are reused as-is. Any previously documented source-clock limitation remains an interpretation caveat; this work is not a data audit.

## 3. Forecast construction

At each origin and block-length configuration, sample aligned multivariate return vectors using the existing moving-block bootstrap primitive. Generate a finite ensemble with a frozen path count and deterministic origin-specific seed. Sum daily log returns to each horizon checkpoint. No scenario allocation, quantile bridge, feature conditioning or LLM-generated input is involved.

The production generator and JSON contract have been removed. This research module calls the mathematical MBB primitive directly.

## 4. Primary absolute calibration family

Primary horizons are 5 and 20. Tests are evaluated per series and horizon. Holm correction is applied separately to each predeclared family (PIT CvM, Berkowitz score, q05 coverage, q95 coverage), within each chronological split and block-length configuration:

1. **Randomized finite-ensemble PIT Cramér–von Mises.** Convert randomized ensemble ranks to PIT values. Compute the CvM statistic against Uniform(0,1). Calibrate its null distribution by a dependence-aware moving-block bootstrap over forecast origins, preserving the overlapping-horizon structure.
2. **q05 and q95 coverage.** Report observed hit rates, exact binomial intervals as an iid descriptive reference, and origin-block-bootstrap intervals for deviation from nominal 5%. For the null test, center the empirical hit sequence at its observed mean (not at the nominal rate), then compare the centered block-bootstrap statistic with the observed deviation from nominal. If the hit sequence is constant (all zero or all one), the empirical block bootstrap has no variation: withhold its p-value and interval rather than report an artificial minimum p-value; retain the exact binomial interval as a descriptive iid reference.
3. **Berkowitz transformed-PIT diagnostics.** Apply the inverse-normal transform to randomized PIT. Report the classical LR statistic and its asymptotic reference p-value. In parallel, test the three PIT moment restrictions (mean, variance and lag-one product) with a dependence-aware block-bootstrap score statistic. The score-bootstrap p-value is the primary dependence-aware result; the classical LR p-value is secondary.
4. **PIT dynamics.** Ljung–Box Q at lags 1, 5 and 10 on transformed PIT. Treat as secondary asymptotic diagnostics; overlapping forecast targets limit the classical reference distribution.

CRPS and q05/q50/q95 quantile loss are proper predictive scores, not null-hypothesis calibration tests. Report their means and origin-block-bootstrap 95% intervals. They have no universal absolute pass threshold.

## 5. Tail adequacy

For q05/q95, report exception counts, Kupiec LRuc, Christoffersen LRind and LRcc, plus dependence-aware confidence intervals. The classical LR tests are secondary because forecast horizons overlap.

For q01/q99, report exact binomial intervals and event counts. Report tail severity with origin-block-bootstrap intervals only when event support is adequate. Mark ES backtests as **INSUFFICIENT SUPPORT** when exception counts cannot sustain inference. Event calibration intercept/slope is estimated for joint-downside and drawdown events using origin-block-bootstrap intervals. Do not interpret a non-rejection with sparse events as tail safety.

## 6. Joint and path adequacy

- **Energy Score:** mean joint score and origin-block-bootstrap 95% interval.
- **Variogram Score:** mean score and origin-block-bootstrap 95% interval, with predeclared power 0.5.
- **Joint downside events:** Brier score and calibration interval for events fixed before the run.
- **Drawdown distribution:** CRPS and quantile loss for maximum drawdown at each supported horizon.
- **Dependence:** Pearson and Spearman forecast dependence compared with realized cross-origin dependence, with origin-block-bootstrap intervals.

Energy and Variogram scores have no universal absolute acceptance threshold. Interpret their levels, intervals and calibration guardrails together.

## 7. Risk-use diagnostics

- VaR95: Kupiec frequency and Christoffersen independence/conditional coverage, with origin-block-bootstrap intervals.
- VaR99: exact binomial interval; usually support-limited.
- Expected Shortfall: Acerbi–Szekely diagnostic statistic only when exception support is adequate; otherwise report INSUFFICIENT SUPPORT.
- Joint VaR/ES: Fissler–Ziegel score as a comparative proper score, not a universal threshold.
- Drawdown event probabilities: Brier score plus calibration regression.
- Expected drawdown: CRPS and quantile loss.

Drawdown thresholds and event definitions are frozen at -10% and -20% before running the evaluation. The current implementation does not yet score drawdown duration or recovery time.

## 8. Robustness and inference

- Main configuration: block length 5.
- Sensitivity: 3/10/20; these are not a competition for selecting the best configuration on the inspected sealed period.
- Additional history-window sensitivity: expanding by default, with rolling 756 and rolling 1260 available through `--history-window 756` or `--history-window 1260`. Run each configuration into a separate output/report directory.
- Use moving-block bootstrap over forecast origins for score and calibration intervals. The origin block is max(4, ceil(horizon / origin_step)); report the resulting block size and its sensitivity. The current runner reports CRPS, q05/q50/q95 quantile-loss, FZ0 and drawdown-score intervals; joint Energy/Variogram/Brier and dependence-error intervals are also produced.
- Block length for origin resampling must account for target overlap; predeclare the rule and report sensitivity.
- Apply Holm correction separately to PIT CvM, Berkowitz score, q05 coverage and q95 coverage families, within each chronological split and block-length configuration. Secondary diagnostics are labeled and not silently promoted to primary evidence.
- Report origin count, effective support, event/cluster counts, intervals and multiplicity-adjusted p-values.

## 9. Interpretation and verdict

A model is not accepted because it fails to be rejected by one test. Absolute adequacy requires coherent evidence across proper scores, PIT calibration, quantile coverage, tail support, joint scores and path-risk diagnostics.

Use:
- **ADEQUATE FOR DECLARED SCOPE** only when primary calibration tests, uncertainty and supported risk diagnostics are coherent and no material contradiction remains.
- **INADEQUATE** when adequately supported tests show repeated material calibration failure or severe path/dependence misspecification.
- **UNRESOLVED** when power, effective support, multiplicity, overlapping targets or conflicting diagnostics prevent a defensible conclusion.

The previously inspected sealed period cannot provide independent confirmation. A genuinely confirmatory result requires future observations that were unavailable during this experiment.

## 10. Run artifacts

The runner is `scripts/research/run_plain_mbb_absolute.py`. The report distinguishes the MBB generation block length from the origin-resampling block length in every inferential summary. Joint, dependence and event-calibration summaries are generated separately for both development and sealed splits. The focused synthetic suite is `tests/research/test_mbb_absolute.py`. It writes a Markdown report under `docs/research/` and keeps per-origin scores, joint/dependence diagnostics and manifests under local-only `data/processed/plain_mbb_absolute/`. The large path ensemble is memory-mapped temporarily and deleted after each origin. Completed origin-level marginal, joint and dependence records are atomically checkpointed under `data/processed/plain_mbb_absolute/checkpoints/<run-signature>/`. The signature includes data-file hashes, data-configuration hash, MBB primitive source hash, origin-scoring/checkpoint schema versions and all forecast-generation parameters. Aggregation-only settings such as bootstrap replicate count and report-module changes do not invalidate origin caches, so an aggregation bug fix can be rerun from cached scores. Increment `ORIGIN_SCORING_VERSION` whenever per-origin forecast generation or scoring logic changes; increment `CHECKPOINT_SCHEMA_VERSION` when the cached record format changes. A restart with an identical run automatically reuses completed origins; a changed dataset, code version or configuration creates a new cache namespace. Incomplete/corrupt checkpoints are ignored and recomputed; each Parquet payload is verified against its SHA-256 checksum before reuse. Cache files are local-only. Main block length is 5; sensitivity can be run with `--block-lengths 3,5,10,20`. The default history is expanding; rolling-window sensitivity is available with `--history-window 756` or `--history-window 1260`. Example main run: `python scripts/research/run_plain_mbb_absolute.py --paths 20000 --block-length 5 --seed 20261230 --origin-step 5 --minimum-history 756 --bootstrap-reps 1000`. Commit only the compact report and frozen method/config/code metadata. Per-origin checkpoints are never committed.
