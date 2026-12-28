# Stage 3A: Scale versus Standardized Shape

## Scope

Test whether causal scale normalization is sufficient to describe each of the six native-clock return series (IMOEX, MCFTR, GOLD/RUB, CNY/RUB, RGBI, RGBITR), or whether standardized innovation shape varies across low/normal/high scale states.

The full eligible history is used for descriptive and inferential analysis. There is no train/validation/test split. A separate chronological prequential pass is mandatory before claiming predictive value. Full-sample shape differences and chronological forecast utility are distinct conclusions.

## Data flow and calculations

1. Load the frozen local Parquet histories through the existing EDA loader; calculate one-step close-to-close log returns on each native observation clock.
2. Precompute per series and scale specification: scale vector, expanding causal state labels, cutoffs, standardized next-observation innovations and (for location sensitivity) trailing 240-observation mean.
3. Primary scale: zero-mean EWMA variance proxy HL20, lambda = exp(log(0.5)/20), v[t] = lambda*v[t-1] + (1-lambda)*r[t]^2, sigma[t] = sqrt(v[t]). Robustness: EWMA HL60 and trailing RV240. Location sensitivity: causal trailing mean 240 with HL20 scale.
4. State at origin t is classified against expanding 1/3 and 2/3 quantiles of scale estimates strictly before t. Require 756 prior scale observations. States are per-series, never pooled.
5. Standardized target is z[t+1] = r[t+1]/sigma[t]; location sensitivity uses (r[t+1]-mu[t])/sigma[t]. No future value enters its own scale, state or location estimate.

Pandas handles file loading and source preparation. The numerical path (scale arrays, state labels, standardized innovations, bootstrap indices, statistics and scores) is NumPy. Numba is not used.

## Full-sample inference

Per state report n, mean, median, q01/q05/q50/q95/q99, skewness, excess kurtosis, P(z<-2), P(z>2), P(z<-3), P(z>3). Report Wasserstein-1 distances as descriptive effect sizes.

Primary contrasts are low-normal and high-normal. Metrics: skewness, excess kurtosis, q05 and q95. Practical equivalence margins: ±0.20, ±0.50, ±0.10 and ±0.10 respectively. Low-high is secondary.

Use moving-block bootstrap on the already computed chronological (z, state) pairs. State labels are carried with their observations; do not reclassify resampled values or shuffle states independently. Primary block length 20; sensitivities 10/40; 5,000 replicates; seed 20261228.

For each scale specification and each bootstrap block length, apply Holm at alpha .05 to its 6 series × 4 metrics × 2 primary contrasts. Difference testing and equivalence are separate families: TOST uses its own Holm correction over the same primary family. A non-significant difference is not equivalence. Low-high remains secondary and is not included in either primary correction family. HL60, RV240 and location sensitivity are robustness specifications, not opportunities to promote exploratory findings.

## Mandatory prequential evaluation

Run chronologically on the primary HL20 specification. At origin t, the scale-only forecast uses the pooled standardized innovations observed strictly before t. The conditional-shape forecast uses only prior innovations whose state was assigned at their own origin. Score both on common origins. Require 756 prior pooled innovations before scoring; conditional forecast is unavailable until its state archive reaches 250.

Score empirical-distribution CRPS and quantile loss at 5%, 50%, 95%. Report empirical q05/q50/q95 coverage and paired per-origin improvements. Positive improvement means lower conditional-shape loss. Use moving-block confidence intervals for paired mean improvement at block lengths 20 (primary), 10 and 40 (sensitivity), 5,000 replicates.

The first pooled innovations may be used by the baseline before causal state labels are available. They are never retroactively assigned to a state. Each newly observed innovation is appended only after the current origin has been forecast and scored.

A claim of predictive value requires chronological improvement in proper scores with uncertainty considered and no material calibration deterioration. Detectable full-sample shape differences alone do not establish forecasting utility.

## Engineering and parallelism

Independent tasks are (series, scale_spec). Inputs are immutable within a task; each task owns its arrays and deterministic RNG seed derived from the configured seed plus its series/spec key. ThreadPoolExecutor is capped at four workers. Workers return results only. The main thread resolves results in stable task order, applies Holm corrections and writes the report after all tasks succeed. Completion order cannot change report content; no worker writes shared output.

Precalculations are performed once per task before bootstrap/scoring. Bootstrap and score calculations use bounded NumPy batches. No Numba and no additional strategy-selection/PBO layer.

## Focused tests

Only methodological or nontrivial numerical checks are included:
- causal expanding thresholds exclude current/future scale values;
- standardized target alignment uses r[t+1] and sigma[t];
- moving-block indices preserve contiguous source blocks;
- empirical CRPS and quantile loss match hand calculations;
- Holm adjustment and seeded bootstrap are deterministic;
- sequential and parallel task results are identical on a small synthetic fixture.

No CLI failure matrix, defensive tests for every helper or broad concurrency harness. Debug ordinary implementation failures from the actual run.

## Outputs and boundary

Command: python scripts/research/run_scale_shape.py

Human-readable output: docs/research/SCALE_SHAPE_REPORT.md. Raw data, arrays and runtime CSVs are not committed. The frozen dataset is read-only. This is a fixed conditional-statistics experiment, not an economic strategy backtest; PBO is not calculated. Stage 3B remains gated on Stage 3A evidence.
