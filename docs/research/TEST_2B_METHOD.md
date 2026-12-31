# Test 2B — Scale-only Conditional Marginal Forecasting

**Status:** PROPOSED SPECIFICATION — awaiting owner approval before implementation.  
**Date:** 2026-12-31  
**Research branch:** Test 2, separate from the historical Test 2A implementation.  
**Purpose:** determine whether point-in-time conditional scale alone adds useful information to marginal return-distribution forecasts, without attempting to forecast conditional skewness or tail thickness.

## 1. Research question

Does a parsimonious scale-only conditional model improve out-of-sample marginal forecasts of cumulative returns at 5- and 20-observation horizons relative to the frozen Plain MBB baseline, while meeting the existing absolute calibration and estimation-coverage gates?

This experiment deliberately tests a narrower proposition than Test 2A:

- Conditional scale may be forecastable.
- Standardized innovation shape is held fixed and is not predicted from features.
- A failure rejects this scale-only specification under the tested design; it does not prove that all conditional-volatility or distributional models are invalid.
- A success supports only conditional scale contribution under the fixed innovation-shape assumption. It does not validate conditional skewness, dynamic tails, joint dependence or portfolio path risk.

## 2. Scope and frozen data

Reuse the Test 2A / Test 1 research universe and frozen local panel:

- Series: `mcftr`, `rgb_itr`, `cny_rub`, `gold_rub`.
- Primary cumulative-return horizons: H5 and H20, generated from the same 20-step recursive paths.
- Minimum history: 756 observations.
- Forecast-origin step: 5 observations.
- Existing origin calendar and split: 149 development origins, 48 purged origins, 50 previously inspected sealed origins. Only the 149 development origins may influence selection, inference or the decision. Purged and sealed origins are not used for Test 2B selection or confirmation.
- Frozen data, common panel, loader, origin calendar and exact cached Plain MBB baseline remain read-only.
- Plain MBB: exact Test 1 implementation, block length 5, 20,000 paths. Do not regenerate a substitute baseline.
- Test 2B path count: 20,000; deterministic origin/candidate seed derivation; base seed inherited from the frozen Test 2 run contract unless a separately versioned seed is approved.
- No refresh, repair, extension or mutation of the dataset.

The 50-origin sealed segment was previously inspected and is not an untouched holdout. It is excluded from Test 2B decision-making.

## 3. Model definition

For each series and forecast origin, fit a conditional log-variance model:

```
r_t = sigma_t * z_t
z_t ~ standardized Student-t(nu = 8.0)
log(sigma_t^2) = beta_0 + beta' * x_t
```

The standardized Student-t innovation has zero mean, unit variance, fixed degrees of freedom `nu = 8.0`, and zero skew. The shape is fixed within every origin and forecast path. No feature-conditioned skewness, degrees of freedom, leverage term, mean forecast or directional predictor is included.

The value `nu = 8.0` is a frozen nuisance-shape assumption, not a parameter selected within Test 2B. It is anchored to the approximately 8.1 degrees-of-freedom implied by the near-constant tail intercept seen in the converged Test 2A B fits. This is development-informed, not independent evidence. Test 2B therefore cannot be described as an independent confirmation experiment.

### 3.1 Volatility feature group

Use only the five already-registered causal volatility features:

1. log EWMA volatility, half-life 20;
2. log EWMA volatility, half-life 60;
3. log trailing realized volatility, 20 observations;
4. log trailing realized volatility, 60 observations;
5. log trailing realized volatility, 240 observations.

At origin t, each feature uses information available no later than t. Feature means and scales are estimated on the current origin's training history only. No tail/asymmetry features, cross-market variables, momentum, return sign, RS or future-derived variables are allowed.

### 3.2 Estimation

Because the innovation shape is fixed, estimate the log-variance equation by a deterministic ridge regression on log squared returns rather than a multi-head likelihood optimizer.

For standardized Student-t innovations with unit variance:

```
c_nu = E[log(z_t^2)]
     = digamma(1/2) - digamma(nu/2) + log(nu - 2)

y_t = log(r_t^2) - c_nu
```

Thus, under the model, `E[y_t | F_(t-1)] = log(sigma_t^2)`. Estimate the coefficient vector from the causal training design matrix. Apply the ridge penalty to slopes only; do not penalize the intercept. Any numerical floor for zero or near-zero squared returns must be scale-relative, predeclared, recorded per fit and tested synthetically. It must not be tuned against forecast outcomes.

This estimator avoids the three-head numerical optimization that undermined Test 2A B. It does not eliminate model misspecification, weak feature information, collinearity or finite-sample uncertainty.

### 3.3 Frozen candidate registry

Four candidates are registered before the run:

| Candidate | Scale features | Ridge penalty |
|---|---|---:|
| S0 — constant scale | Intercept only | N/A |
| S003 | Five volatility features | 0.03 |
| S03 | Five volatility features | 0.3 |
| S30 | Five volatility features | 3.0 |

S0 is an internal constant-scale parametric comparator. Plain MBB remains the primary external baseline. The three penalties reuse the previously registered B volatility-only values; no grid expansion or post-result tuning is permitted.

The four-candidate registry also provides the minimum candidate count for the predeclared PBO diagnostic. PBO remains a selection-risk diagnostic, not a GO certificate.

### 3.4 Recursive path generation

At each simulated daily step:

1. compute the five volatility features from the current path-specific history;
2. evaluate the fitted log-variance equation;
3. convert log variance to positive scale using a numerically bounded transform;
4. draw a standardized Student-t(8.0) innovation;
5. scale the innovation and append the simulated return;
6. update the volatility state and continue.

The scale state is path-dependent. Do not freeze the initial volatility forecast for all 20 steps. Do not concatenate independent H5/H20 point forecasts. Generate full 20-step paths and score cumulative log returns at H5 and H20.

Use common deterministic random-number streams across candidates where the existing runner's seed contract supports common random numbers. Preserve reproducibility and record model/config/source signatures.

## 4. Evaluation design

### Primary forecast comparison

- Primary score: cumulative-return ensemble CRPS versus the exact cached Plain MBB per-origin score.
- Practical threshold: at least 2% relative CRPS reduction.
- Paired origin inference: moving-block bootstrap, 2,000 replicates, block lengths 4 (primary) and 8 (sensitivity), preserving the full ordered development-origin calendar and missingness mask.
- Apply Holm correction across the full 4-candidate × 4-series family (16 slots) separately for H5 and H20.
- Report paired effects, relative effects, confidence intervals, raw and adjusted p-values, effective support and temporal concentration.
- Secondary proper scores: q05, q50 and q95 quantile loss.

### Absolute marginal calibration

For each candidate, series and horizon, report:

- randomized finite-ensemble PIT and dependence-aware CvM;
- Berkowitz transformed-PIT diagnostics with block-bootstrap inference;
- q05/q95 coverage and dependence-aware intervals;
- PIT serial dependence as a secondary diagnostic;
- forecast dispersion/sharpness;
- tail exception counts and support flags.

Calibration families include the four scale candidates plus MBB: 5 × 4 × 2 = 40 slots per registered calibration diagnostic. Apply Holm correction across the complete family for each diagnostic. Missing/invalid candidates remain visible and cannot pass.

### Scale-specific diagnostics

Also report, as secondary diagnostics:

- origin-wise forecast scale versus realized 5/20-observation sum of squared returns;
- QLIKE and MSE comparisons against the realized-variance proxy, with the proxy-noise limitation stated explicitly;
- scale forecast bias, dispersion and temporal stability;
- coefficient signs/magnitudes and stability by series/origin;
- feature collinearity and conditioning;
- whether CRPS changes are explained by scale sharpness or by a location/calibration failure.

These diagnostics do not replace the primary marginal CRPS and calibration gates.

### PBO

Compute CSCV PBO separately for each series × horizon using the four-candidate scale registry, 10 contiguous development-origin blocks, 5 in-sample blocks and 5 complementary out-of-sample blocks, with horizon-overlap purging at split boundaries. Preserve within-block chronology and report retained support.

If the four candidates do not have sufficient common support, report INSUFFICIENT_SUPPORT. PBO above 0.50 is a selection-risk warning, not automatic rejection; PBO at or below 0.50 is not proof against overfitting.

## 5. Decision gates

Retain the existing Test 2 thresholds unless explicitly re-approved:

- minimum valid fit/forecast coverage: 95% per candidate × series;
- practical CRPS improvement: at least 2%;
- paired CRPS improvement: Holm-adjusted p < 0.05;
- absolute calibration: no materially contradictory primary PIT/coverage result; non-rejection is not proof of calibration;
- sensitivity: directionally stable across block lengths 4 and 8;
- PBO: interpretable where support permits, reported as a selection-risk diagnostic.

Classifications:

- **GO:** all estimation, practical effect, adjusted significance and absolute calibration gates pass for the relevant series × horizon cell, with no material sensitivity contradiction.
- **DEAD:** adequately supported evidence rejects absolute calibration or rules out the 2% practical effect.
- **UNRESOLVED:** insufficient support, weak effective power, contradictory diagnostics or coverage below the gate prevents a binary conclusion.

A single significant cell does not establish a general model pass. Report each series × horizon separately and summarize the breadth of passing cells.

## 6. Failure audit and positive-result verification

The main walk-forward runner must save enough local artifacts to make one subsequent verification possible without rerunning or reconstructing the research ad hoc.

### If Test 2B fails or materially underperforms

Run exactly one comprehensive audit script. Its purpose is knowledge and causal understanding, not another tuning cycle. It must diagnose:

- integrity and deterministic score reproduction;
- valid-fit coverage and any score contamination;
- coefficient stability, collinearity and feature contribution;
- forward information in the five volatility features;
- forecast-scale errors and their contribution to CRPS;
- location/calibration and horizon-specific failure patterns;
- dependence-aware uncertainty, power and multiplicity;
- the strongest competing explanations for failure.

The audit writes one human-readable Markdown report. No second audit layer, follow-up archaeology, post-hoc feature mining or automatic model patch is authorized. The result may be DEAD or UNRESOLVED.

### If Test 2B is positive

Run one bounded positive-result verification using an independent reconstruction/reference implementation to verify:

- source/config/data provenance;
- exact or tolerance-bounded reproduction of forecasts, CRPS and PIT;
- absence of leakage and invalid fits;
- all GO gates, multiplicity and calibration;
- stability under the predeclared block-length sensitivity.

This is verification of the same experiment, not a second WF and not independent confirmation. The previously inspected sealed segment cannot be used to claim confirmation.

## 7. Implementation boundary

Implement Test 2B as a separate module/config/runner. Do not modify the historical Test 2A equations, report or frozen artifacts.

Proposed artifacts:

- `docs/research/TEST_2B_METHOD.md` — this specification;
- `config/research/test2b.yaml` — frozen run configuration;
- `src/generative_agent/research/test2b.py` — model and path logic;
- `scripts/research/run_test2b.py` — walk-forward runner;
- `tests/research/test_test2b.py` — synthetic equivalence, causality and numerical tests;
- `docs/research/TEST_2B_REPORT.md` — owner-generated empirical report;
- one conditional audit script/report on failure, or one positive verification script/report on success.

Raw data, runtime CSVs, arrays, checkpoints and caches remain local-only. Commit only source, configuration, tests, method and compact human-readable reports. The owner executes local-data runs; no local run or CI success may be claimed without evidence.

## 8. Mandatory transition to Path 2

After Test 2B reaches a documented terminal classification (GO, DEAD or UNRESOLVED) and its corresponding audit/verification step is complete, transition to **Path 2: Filtered Historical Simulation (FHS)** regardless of the Test 2B result.

FHS is a separate research branch, not a Test 2B candidate or fallback hidden inside the scale-only model. Test 2B uses a fixed parametric standardized Student-t innovation; FHS will separately investigate volatility filtering and resampling of standardized historical innovations. Do not merge the two methods or let a Test 2B outcome cancel the Path 2 transition.

## 9. Literature basis

- Corsi, F. (2009). “A Simple Approximate Long-Memory Model of Realized Volatility.” *Journal of Financial Econometrics*, 7(2), 174–196. DOI: https://doi.org/10.1093/jjfinec/nbp001. Supports parsimonious multi-horizon volatility components; it does not validate this exact feature regression or its close-to-close volatility proxies.
- Patton, A. J. (2011). “Volatility forecast comparison using imperfect volatility proxies.” *Journal of Econometrics*, 160(1), 246–256. DOI: https://doi.org/10.1016/j.jeconom.2010.03.034. Motivates QLIKE and proxy-noise-aware interpretation of scale diagnostics.
- Hansen, P. R., & Lunde, A. (2005). “A Forecast Comparison of Volatility Models: Does Anything Beat a GARCH(1,1)?” *Journal of Applied Econometrics*, 20, 873–889. DOI: https://doi.org/10.1002/jae.800. Supports cautious model comparison and warns against assuming complexity dominates parsimonious volatility baselines.
- Gneiting, T., Balabdaoui, F., & Raftery, A. E. (2007). “Probabilistic Forecasts, Calibration and Sharpness.” *JRSS B*, 69(2), 243–268. DOI: https://doi.org/10.1111/j.1467-9868.2007.00587.x. Supports joint evaluation of calibration and sharpness with proper scores.
- Barone-Adesi, G., Giannopoulos, K., & Vosper, L. (1999). “VaR without correlations for portfolios of derivative securities.” *Journal of Futures Markets*, 19(5), 583–602. DOI: https://doi.org/10.1002/(SICI)1096-9934(199908)19:5<583::AID-FUT5>3.0.CO;2-S. Foundational FHS reference for the separate Path 2 branch.

## 10. Explicit limitations

- Test 2B is a new development experiment informed by Test 2A. Reuse of the same historical origins means it is not independent confirmation.
- The fixed symmetric Student-t shape may be misspecified for instruments with asymmetric or changing tails. This is an intentional restriction of the scale-only hypothesis, not a claim that the true distribution is symmetric.
- Daily close-to-close squared returns are noisy volatility proxies. QLIKE/MSE diagnostics are secondary and must be interpreted accordingly.
- A GO result validates only the tested scale-only conditional marginal model under this data vintage, universe, horizons and gates. It does not validate conditional shape, cross-market dependence, joint tails, 60/240 horizons, portfolio risk or production use.
- A DEAD result rejects this specification under the tested design; it does not by itself reject FHS or all conditional-scale models.
