# Test 2A — Comprehensive Audit Report

**Status:** PARTIAL — repository evidence reviewed; local origin-level artifacts required to complete the empirical diagnosis.  
**Audit specification:** `docs/research/TEST_2_OPTIMIZER_AUDIT.md`  
**First WF report:** `docs/research/TEST_2_REPORT.md`  
**Source run signature recorded in report:** `f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289`

## 1. Scope and evidence boundary

This is the first evidence review, not a closed audit. It uses the committed Test 2 report, Test 2 method/config/source, EDA synthesis, Stage 3A scale-versus-shape report, regimes/tails synthesis, governance and learning records.

No raw market data, local candidate ledger, origin score file, run manifest or checkpoint files are present in the repository. Consequently:
- aggregate first-WF findings below are directly supported by the committed report;
- model-structure observations are supported by the committed source and method;
- origin-level failure clustering, exact optimizer failure causes, dependence-aware power curves, score contamination sensitivity and detailed state/horizon attribution remain unresolved pending local artifacts.

No code, data, candidate, threshold or model-method change is made in this report.

## 2. First-WF evidence summary

### 2.1 Fit validity

The report records 6,368 candidate-origin fit attempts, 3,907 optimizer warnings and 14 failed fits. Therefore 2,447 attempts are marked converged, or 38.4% across the full run. Across the 32 development candidate × series × horizon rows, mean convergence share is approximately 36.4%; individual candidate-cell shares range roughly 16%–55%.

The runner generates forecasts and score records whenever the optimizer returns finite parameters, even when `fit.success == False`. This is explicit in `test2.py`: the fit is recorded as `OPTIMIZER_WARNING`, then simulation and CRPS/PIT/quantile scoring proceed. Therefore:
- reported CRPS and calibration summaries include non-converged parameter estimates;
- fit convergence is not a minor reporting issue; it affects the validity of all model-score interpretation;
- the official fit gate blocks GO, but does not prevent warning fits from influencing descriptive score summaries.

The report's `fit_coverage` field is calculated from the share of origins with score records, not the share of converged fits. Convergence is separately reported as `converged_share`. The current label can therefore be misread as successful-fit coverage. Treat it as forecast-record coverage until the output naming is corrected.

### 2.2 Comparative CRPS

Across the 32 candidate × series × horizon cells at H5:
- all 32 reported mean relative CRPS effects are positive;
- the unweighted mean reported improvement is approximately 3.72%;
- 16 of 32 reported 95% block-bootstrap intervals exclude zero;
- the smallest raw p-value is approximately 0.0055;
- the smallest Holm-adjusted p-value is approximately 0.176.

At H20:
- 21 of 32 mean effects are positive;
- the unweighted mean reported improvement is approximately 2.47%;
- only 1 of 32 reported intervals excludes zero;
- the smallest raw p-value is approximately 0.0085;
- the smallest Holm-adjusted p-value is approximately 0.272.

These unweighted cell averages are descriptive summaries, not pooled estimators. The results suggest a possible short-horizon advantage in the current scored sample, but the effect is not established under the registered 32-slot family. H20 evidence is substantially weaker and less consistent. Because non-converged fits are included, these effects must not yet be interpreted as valid model performance.

Best reported cells illustrate the distinction:
- CNY/RUB H5: B-volatility-tail-R0.03, +7.75%, raw p≈0.033, Holm p≈0.759, convergence≈20.1%.
- RGBITR H5: B-volatility-R0.03, +5.24%, raw p≈0.039, Holm p≈0.760, convergence≈34.2%.
- RGBITR H20: B-volatility-tail-R0.3, +8.44%, raw p≈0.0085, Holm p≈0.272, convergence≈39.6%; absolute calibration is rejected.
- MCFTR H20: the best reported candidate effect is negative (−0.94% for B-volatility-tail-R0.03).

The fact that all H5 mean effects are positive is worth investigating. It is not proof of a real effect: candidates share the same origins, the fits are often non-converged, the candidate set is multiplicity-controlled, and the per-origin paired score distribution is unavailable here.

### 2.3 Volatility-only versus volatility-plus-tail features

Across the 12 B-volatility candidate cells at H5, the unweighted mean relative CRPS improvement is approximately 3.65%; across the 12 B-volatility-tail cells it is approximately 3.96%. Both families have positive means in all 12 cells, and 6/12 intervals exclude zero in each family.

At H20, the corresponding means are approximately 2.22% and 3.32%; 8/12 volatility-only and 9/12 volatility-tail cells have positive means, but no volatility-only interval and only one volatility-tail interval excludes zero.

The volatility-tail family has lower average convergence: approximately 29.8% versus 37.5% for volatility-only. The apparent H20 CRPS difference is therefore not sufficient evidence that the extra tail features add predictive value. A fair comparison requires common-origin, converged-fit diagnostics and the per-origin paired loss differences.

### 2.4 Absolute calibration and baseline context

The absolute-calibration table contains:
- A/B: 64 candidate × series × horizon cells, 0 absolutely passing, 21 rejected and 43 unresolved;
- MBB: 8 cells, 4 absolutely passing and 4 unresolved.

Thus no A/B candidate has demonstrated acceptable absolute marginal calibration. This is separate from relative CRPS: a candidate can score better than MBB on average while still having an invalid predictive distribution.

MBB is not universally calibrated either, but it passes in half of the reported cells. It is not defensible to dismiss A/B failure as merely a weak baseline.

### 2.5 PBO

All eight series × horizon PBO cells report zero valid splits and zero eligible candidates. The runner filters PBO candidates using the 95% convergence requirement. With the observed convergence rates, PBO is unavailable by design. This is **INSUFFICIENT_SUPPORT**, not evidence that PBO is high or low.

## 3. Preliminary conceptual diagnosis

These are evidence-ranked hypotheses, not final root-cause findings.

### 3.1 A: conditional scale with static standardized shape

A-EGARCH changes conditional variance through an EGARCH recursion, while skewness and tail thickness of standardized innovations are fitted as constant parameters for the entire expanding history.

This is a structural restriction. The EDA establishes heavy tails and series-specific asymmetry, while the regimes/tails synthesis reports that near-term tail frequencies rise materially with volatility state. Those descriptive findings do not by themselves prove that standardized innovation shape changes predictably after conditioning on scale. However, A cannot represent such shape changes if they exist.

The Stage 3A prequential scale-versus-shape comparison is relevant but heterogeneous:
- conditional shape did not improve CRPS for CNY/RUB (mean improvement negative);
- Gold, IMOEX and MCFTR effects were positive but uncertainty intervals crossed zero;
- RGBI and RGBITR showed positive CRPS differences with intervals above zero across the reported block-length sensitivities.

This is not a universal conditional-shape signal. It is concentrated in the bond-index series in that experiment. Test 2 includes RGBITR but not RGBI; its positive RGBITR relative CRPS effects do not survive Test 2's 32-comparison Holm family and its absolute calibration gate rejects the H20 candidate cell. Stage 3A and Test 2 use different conditional-shape constructions, so they are related evidence, not direct replications.

### 3.2 B: linear distributional mapping and weak identification

B linearly maps standardized historical features to conditional scale, skewness and tail thickness. It has 5 volatility features or 9 volatility-plus-tail features, with separate coefficient blocks for all three distribution parameters.

This design can fail for at least three conceptually distinct reasons:
1. the features contain little stable incremental information about the next return distribution;
2. the relationship exists but is nonlinear, interaction-dependent or unstable across eras;
3. the parameters are weakly identified and compensate for one another, especially skewness and tail thickness.

The current aggregate report cannot distinguish these. The lower convergence of the volatility-tail family is a warning about the extra shape parameterization/features, but is not proof of collinearity or non-identifiability. Candidate parameter trajectories, optimizer messages, likelihood profiles and common-origin score comparisons are needed.

### 3.3 Conditional path dynamics versus MBB

Both A and B simulate daily innovations from fitted marginal distributions and update their own model states. The MBB baseline resamples historical blocks and therefore retains empirical within-block path structure. The EDA finds stronger persistence in absolute returns than signed returns, so a conditional scale model has a plausible target; nevertheless, a model that correctly estimates marginal scale/shape may still lose if its recursive path dynamics or residual dependence are misspecified.

The current report does not include residual serial-dependence diagnostics for standardized innovations, forecast-state transition errors or path-level comparisons. This remains an open explanation, not a confirmed cause.

## 4. Why significance is absent: what can and cannot be said now

The report demonstrates that raw evidence is not enough:
- H5 has some nominally positive effects, but the best raw p-value is still far above the first-step Holm threshold of 0.05/32 ≈ 0.00156.
- H20 has only one interval excluding zero, and its smallest raw p-value is also far above 0.00156.
- Calibration gates fail or remain unresolved independently of comparative CRPS.

The current evidence therefore supports a **multiplicity-limited result**, but it does not yet establish that multiplicity is the only reason. The paired loss-difference distributions, temporal clustering, effective support and bootstrap power curve are unavailable without `origin_scores.csv`. No valid minimum detectable effect or power estimate is reported at this stage.

## 5. Confirmed reporting / evidence limitations

1. The report's top-level status still says “implementation run required” even though it contains the completed run's numerical results. The report generator in `test2.py` hardcodes that stale status string. This is a confirmed report-provenance defect; no source correction is made as part of this evidence review.
2. `fit_coverage` is actually score-record coverage. `converged_share` is the actual convergence metric. The distinction must be preserved in interpretation.
3. Forecast records store CRPS, randomized PIT, q05/q50/q95 pinball losses and tail-hit flags, but do not store the realized return or predicted q05/q50/q95 values. This limits direct decomposition of forecast location/scale/shape errors and state-conditioned analysis from the committed score output alone.
4. The ledger records optimizer success and message, but not iterations, function/gradient evaluations, final objective, gradient norm or bound diagnostics. Exact optimizer root causes cannot be reconstructed from the compact report.

## 6. Required local artifacts to continue

Please provide these three files from the exact output directory matching the run signature above:
- `candidate_ledger.csv`;
- `origin_scores.csv`;
- `run_manifest.json`.

These are sufficient for the next analysis pass:
- candidate/series/origin convergence and warning-message census;
- parameter distribution, boundary and failure clustering;
- warning-fit versus converged-fit score sensitivity;
- per-origin paired CRPS and quantile-loss dependence diagnostics;
- block-length sensitivity and empirical power / detectable-effect analysis;
- PIT and tail-hit temporal clustering.

The origin checkpoint JSON files are not needed initially if the two CSV files are complete. Do not provide raw market data. Do not commit these local runtime files to Git.

After reviewing these files, any remaining missing telemetry or forecast-state diagnostics will be specified narrowly. Instrumentation or source changes require a separate explicit approval and must preserve the frozen objective, starts, optimizer, bounds, tolerances, seeds, candidate registry and acceptance gates.

## 7. Current audit status

| Workstream | Status | Reason |
|---|---|---|
| Aggregate evidence and run-level fit census | PARTIAL | Report contains totals and cell summaries |
| Exact optimizer failure causes | UNRESOLVED | Candidate ledger and optimizer telemetry missing |
| Score contamination sensitivity | UNRESOLVED | Per-origin score/fit join missing |
| Conceptual A/B restrictions | PARTIAL | Source and EDA support hypotheses, not root-cause attribution |
| Feature incremental information | UNRESOLVED | Requires origin-level features / score analysis |
| Forecast error decomposition | PARTIAL | Quantile losses, PIT and hit rates exist; predicted quantiles/realizations are not persisted |
| Statistical significance and power | PARTIAL | Aggregate p-values and intervals available; per-origin dependence and power analysis missing |
| Fine-tuning proposal | NOT READY | Must follow evidence-level diagnosis |

**No fine-tuning is authorized by this partial report.** The next step is to complete the artifact-level audit, then propose one bounded fine-tuning cycle with explicit evidence and acceptance criteria.
