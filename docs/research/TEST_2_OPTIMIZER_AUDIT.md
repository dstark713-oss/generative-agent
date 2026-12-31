# Test 2A — Comprehensive Model Failure Audit

**Status:** revised research-audit specification, 2026-12-31.  
**Position in roadmap:** first WF → comprehensive audit → one bounded fine-tuning cycle → second WF → final GO / DEAD / UNRESOLVED decision.  
**Mode:** diagnose the empirical model failure before proposing changes. The audit includes implementation and estimation integrity, but its primary purpose is to explain why the tested model classes did not deliver sufficiently accurate, calibrated and statistically significant forecasts.

## 1. Research question

The first Test 2A walk-forward did not establish that the conditional A/B models improve on the fixed Plain MBB baseline. In addition, optimizer convergence was only about 20–55%, below the frozen 95% fit gate.

The audit must answer two distinct questions:

1. **Can we trust the first WF evidence?** Were likelihoods, parameter estimates, recursive paths, scoring, calibration diagnostics and inference implemented and recorded correctly? How much of the reported result depends on non-converged fits?
2. **Why did the models fail empirically, even apart from implementation defects?** Did the chosen features contain insufficient incremental predictive information, were the model classes misspecified, did the conditional structure fail to persist or generalize, were distributional forecasts inaccurate in particular states/horizons, or was the experiment unable to distinguish a real but small effect from noise after dependence and multiplicity correction?

The audit must not collapse these into “optimizer did not converge.” Low convergence may explain why evidence is unreliable; it does not, by itself, explain why the model concept or forecast distribution failed.

## 2. Roadmap and decision boundary

The approved sequence is:

1. **First WF — completed.** Test the frozen standalone A/B registry against the fixed Plain MBB baseline.
2. **Comprehensive audit — current.** Diagnose implementation, estimation, model specification, feature information, forecast errors, calibration, statistical power and significance.
3. **Fine-tuning — one bounded iteration.** Make only evidence-linked changes justified by the audit. No open-ended search or repeated tuning loops.
4. **Second WF — planned.** Evaluate the post-audit, fine-tuned specification under a frozen run contract.
5. **Final decision.** GO / DEAD / UNRESOLVED under the approved gates.

The second WF is not cancelled by the first WF's failure. Nor is it an automatic rerun of unchanged code. It is the planned post-audit evaluation of a frozen, fine-tuned specification.

If the second WF reuses the same historical origins and data, it is a second development experiment, **not independent confirmation**: the first WF results have already informed fine-tuning. The previously inspected sealed segment remains exploratory and cannot be promoted to an untouched holdout. Independent confirmation requires observations unavailable during the audit and fine-tuning.

The audit itself does not change the dataset, candidate registry, primary horizons, MBB baseline, 2% practical threshold, 95% fit gate, multiplicity families or calibration gates. Any proposed change must be explicitly classified as an implementation correction, an estimation correction or a methodological/model change.

## 3. Frozen scope and evidence

Audit the exact run that generated `docs/research/TEST_2_REPORT.md`, using its source commit, run signature, config, origin manifest, local checkpoints, candidate ledger and run manifest.

Preserve:
- universe: MCFTR, RGBITR, CNY/RUB and RUB gold;
- primary horizons: 5 and 20 observations;
- 247 eligible origins: 149 development, 48 purged, 50 previously inspected sealed;
- exact Test 1 origin calendar and cached Plain MBB marginal scores;
- 20,000 paths, deterministic seeds and current scoring implementation;
- A: EGARCH(1,1) with standardized Fernández–Steel skew-t innovations, leverage disabled/enabled;
- B: regularized distributional regression, volatility-only and volatility-plus-tail/asymmetry feature sets, ridge penalties 0.03 / 0.3 / 3.0;
- causal feature definitions, training-only transformations, candidate registry and frozen inference families.

No dataset refresh, repair or broad data audit. No new predictors, cross-market variables, momentum/RS, copula, latent regime model, HMM, neural network, boosting, KDE or other candidate expansion during the audit. No use of sealed results for diagnosis that influences tuning or selection. The two horizons share the same origin-specific fit; do not count them as independent optimizer observations.

The existing EDA evidence is a hypothesis basis, not proof of predictive value:
- volatility clustering and persistence are present;
- return distributions are heavy-tailed and often asymmetric;
- asymmetry and tail behaviour differ by series;
- historical distribution parameters vary across eras;
- Stage 3A's prequential check did not establish predictive value for conditional standardized shape;
- these findings do not prove that the specific Test 2 features predict future conditional distributions.

This distinction is central: descriptive conditional differences can exist without being stable, point-in-time predictive information.

## 4. Audit workstreams

### A. Evidence integrity, implementation and estimation

Establish whether the first WF outputs are trustworthy before interpreting model failure.

**Ledger and fit census**
- Count attempted fits, fit coverage, convergence and valid forecast coverage separately.
- Break down by candidate × series × origin, not by horizon as if horizons were separate fits.
- Tabulate exact optimizer status/messages, exceptions, finite/malformed parameters, objective values, fit time and simulation time.
- Identify common-origin failure clusters versus candidate-specific failures.
- Record how often non-converged finite parameter vectors were nevertheless simulated and scored.

**Optimizer telemetry**
Where the current ledger is insufficient, identify the minimum diagnostic telemetry needed: SciPy success/status/message, nit/nfev/njev, final objective, gradient finiteness and norm, projected-gradient or bound diagnostics, active bounds, parameter transforms, exception details and whether a fit was scored. A diagnostic instrumentation run must preserve the objective, starts, method, bounds, tolerances, seeds and acceptance rules.

**A mathematical and implementation checks**
- EGARCH recursion, timing, persistence constraints, leverage handling and forecast-state initialization.
- Fernández–Steel skew-t density normalization, standardization, transforms and tail stability.
- Whether A's conditional variance changes while innovation skewness and tail thickness remain static, and whether that restriction is consistent with the observed series.
- Independent reference likelihoods, finite-difference gradients, directional derivatives and likelihood profiles.

**B mathematical and implementation checks**
- Causal feature construction and training-only scaling.
- Intercept/slope penalty treatment and penalty scaling relative to sample length.
- Conditional scale, skewness and degrees-of-freedom transforms.
- Collinearity, conditioning, near-constant features and parameter identifiability.
- Whether scale, skewness and tail parameters compensate for each other along weakly identified likelihood directions.
- Whether recursive feature updates match full causal recomputation.

**Score contamination**
Compare, as a diagnostic only:
- all finite-fit forecast records;
- converged-fit records only;
- common-origin subsets that make the comparison fair.

Quantify whether CRPS improvements or calibration failures are concentrated in non-converged fits. The converged-only subset is not a replacement primary analysis and cannot be used to bypass the 95% gate.

### B. Conceptual model adequacy and feature information

This is a core audit workstream, not an optional add-on.

**B1. Does the proposed conditional information exist point-in-time?**
For each series, examine whether the already-approved feature groups contain stable incremental information about future scale and standardized distribution shape:
- EWMA HL20 / HL60 and trailing RV20 / RV60 / RV240;
- rolling standardized-return skewness over 60 / 240;
- downside/upside semivolatility ratio;
- left/right exceedance-rate contrast.

Separate:
- contemporaneous descriptive association from forward predictive association;
- full-sample association from origin-by-origin point-in-time evidence;
- scale predictability from shape predictability;
- pooled results from series-specific behaviour;
- stable effects from effects driven by a few crisis episodes.

Use only the frozen development-origin information and causal definitions. Report effect sizes, uncertainty, temporal stability and effective support. A statistically visible feature association is not enough: it must add out-of-sample predictive information over the existing baseline/model. Do not use post-hoc univariate p-values to select features.

**B2. Did A test the right hypothesis?**
A's structure changes conditional scale through EGARCH, but uses a fixed standardized skew-t innovation shape. Audit whether the observed forecast failures are predominantly:
- scale-level or volatility-persistence errors;
- asymmetric volatility/leverage errors;
- conditional skewness or tail-thickness errors that A cannot represent by construction;
- a mismatch between one-step innovation fit and multi-step cumulative-return distribution.

Distinguish a failure of EGARCH estimation from a structural limitation of a scale-only conditional model. Leverage in the variance recursion is not equivalent to time-varying marginal skewness.

**B3. Did B test a plausible functional form?**
B maps the approved features linearly into conditional distribution parameters. Audit:
- whether predictive relationships are weak or unstable;
- whether a linear mapping is too restrictive;
- whether regularization suppresses real but weak effects or fails to suppress noise;
- whether scale, skewness and tail parameters are identifiable from the available history;
- whether the model's recursively updated features create unstable feedback or lagged adaptation;
- whether added tail/asymmetry features add information beyond volatility features.

Do not assume nonlinear models are needed merely because linear regression failed. First establish which conditional relationship is missing or misspecified.

**B4. State and temporal stability**
Using only predeclared features and development origins, diagnose whether performance changes across:
- low / normal / high volatility contexts defined point-in-time;
- high versus ordinary tail/asymmetry feature values;
- historical subperiods and volatility episodes where support permits;
- series and forecast horizons.

Report subgroup sample sizes and uncertainty. These are diagnostic slices, not new selection families. If inferential subgroup claims are made, label them exploratory and control multiplicity. Do not define new states from future outcomes or tune thresholds after seeing subgroup scores.

### C. Forecast accuracy and calibration failure analysis

Explain not just whether the models failed, but how their predictive distributions were wrong.

For each candidate × series × horizon, report and diagnose:
- paired CRPS differences versus MBB by origin, including distribution, sign consistency, uncertainty and temporal clustering;
- q05 / q50 / q95 quantile-loss differences;
- randomized PIT shape, dispersion, skew, tail excess and serial structure;
- q05 / q95 coverage error and interval uncertainty;
- tail exception counts and whether tail conclusions have adequate support;
- forecast distribution location, scale and shape errors where identifiable;
- whether errors are systematic, state-dependent, horizon-dependent or concentrated in a small number of origins.

Separate the following failure modes:
1. **Sharpness / scale error:** forecast distributions too wide or too narrow.
2. **Location error:** systematic displacement of the predictive distribution.
3. **Asymmetry error:** left/right tails or skew are incorrectly represented.
4. **Tail-thickness error:** extremes are under- or over-dispersed.
5. **Dynamics error:** volatility persistence, clustering or state transitions are not reproduced by recursive paths.
6. **Horizon aggregation error:** a model may look reasonable at H5 but degrade at H20 because daily errors compound or the assumed recursion is wrong.

Use proper scores and calibration diagnostics together. A lower CRPS does not prove calibration; acceptable PIT alone does not establish useful sharpness or predictive improvement.

**MBB comparison context**
Plain MBB is the fixed comparator, not a certified adequate forecasting model. Its prior absolute-validation failures must remain visible. Diagnose both:
- whether A/B add predictive value relative to MBB;
- whether A/B achieve acceptable absolute calibration in their own right.

Do not treat beating a weak baseline as sufficient, and do not treat MBB's weakness as an excuse for A/B failure.

### D. Why statistical significance was absent

This workstream must explain the inferential result rather than merely restate adjusted p-values.

For every primary candidate comparison:
- show raw paired effect, relative CRPS improvement, confidence interval and raw p-value;
- show Holm-adjusted p-value and exact family size;
- show paired-origin count, block length, valid bootstrap replicates and effective support;
- inspect the origin-level loss-difference distribution, dependence, outliers and temporal clustering;
- compare primary and predeclared block-length sensitivity results;
- identify whether nominal effects are consistent across series and horizons or driven by a small number of cells/origins.

Then separate four explanations:
1. **No or negligible incremental signal:** estimated effect is near zero and intervals are sufficiently tight to rule out the 2% practical threshold.
2. **Positive but small/unstable effect:** point estimate is positive but uncertainty includes zero or the practical threshold.
3. **Insufficient effective power:** dependence, overlapping horizons, limited origins or noisy loss differences make the interval too wide.
4. **Multiplicity penalty:** raw comparisons may look promising, but the complete predeclared 32-slot family prevents adjusted significance.

Estimate a dependence-aware minimum detectable effect / power curve using the observed paired loss-difference structure and the frozen block-bootstrap design. Include the 2% practical threshold. Report the probability of detecting effects at a small set of explicitly labelled effect sizes and explain assumptions. This is a diagnostic of experiment resolution, not permission to reduce the family, change the bootstrap or relax p-value thresholds.

Also check that the inferential implementation matches the registered design: paired origins, dependence-aware resampling, correct direction of improvement, family membership, missing-slot handling and Holm adjustment. A p-value implementation error is distinct from a genuinely underpowered experiment.

### E. Cross-workstream root-cause synthesis

For every candidate family and series, produce an evidence table with:
- observed failure;
- supporting diagnostics;
- strongest competing explanation;
- evidence against that explanation;
- confidence in diagnosis;
- whether the issue is implementation, estimation, model class, feature information, forecast dynamics, calibration, power/multiplicity or mixed.

Root-cause labels:
- **CONFIRMED IMPLEMENTATION DEFECT**
- **CONFIRMED MODEL / SPECIFICATION LIMITATION**
- **WEAK OR UNSTABLE PREDICTIVE INFORMATION**
- **ESTIMATION / IDENTIFICATION LIMITATION**
- **INSUFFICIENT STATISTICAL POWER**
- **MULTIPLICITY-LIMITED EVIDENCE**
- **NO MATERIAL DEFECT FOUND**
- **UNRESOLVED**

Do not force a single cause if several interact. Explicitly separate “why the optimizer failed” from “why forecasts were inaccurate” and “why the score difference was not significant.”

## 5. Fine-tuning proposal after audit

The audit must conclude with a bounded fine-tuning proposal for the next roadmap stage.

For each proposed change, state:
- diagnosed failure mode and direct supporting evidence;
- exact candidate/component affected;
- expected change in forecast behaviour and which score/calibration diagnostic should respond;
- whether it is an implementation fix, estimator change, feature/form change or model-class change;
- expected risks and competing hypotheses;
- exact tests and acceptance criteria;
- impact on candidate registry, multiplicity family, model version and run signature;
- whether the change is permitted under the current frozen method or requires explicit owner approval.

Rules:
- one fine-tuning cycle only;
- no broad hyperparameter search;
- no feature mining across the full dataset;
- no expanding candidate registry just because the initial registry failed;
- no sealed-segment tuning;
- no relaxing the 95% fit gate, 2% practical threshold, Holm correction or calibration gates;
- no reducing path count, precision or bootstrap quality to gain speed;
- no changes to the frozen dataset or cached MBB baseline.

The audit may recommend **no fine-tuning** for a candidate if the evidence indicates no stable predictive information or a fundamental mismatch that cannot be addressed within the approved scope. That is a valid result, not a reason to invent more complexity.

## 6. Second WF contract

The second WF remains the planned next empirical run after the single fine-tuning cycle.

Before execution, freeze:
- exact model equations, features, transformations and candidate registry;
- all optimizer settings and fit-validity rules;
- origin schedule, data cutoff, splits and baseline;
- path count, seeds and scoring;
- calibration, multiplicity, power and decision gates;
- the specific hypotheses and diagnostics expected to improve after fine-tuning.

The second WF report must compare first and second runs on a like-for-like basis where the same origins and baseline are reused. It must state explicitly that same-history fine-tuning makes the second run development evidence, not independent confirmation. If the second WF uses genuinely unseen future observations, record the cutoff and demonstrate they were unavailable during tuning.

A second run is not allowed to become another unbounded tuning round. After it, decide GO / DEAD / UNRESOLVED under the frozen gates. Any further model redesign requires a new research proposal and owner approval.

## 7. Audit deliverables and exit criteria

Required outputs:

1. **Evidence integrity report:** ledger census, optimizer telemetry, code/math checks and score-contamination analysis.
2. **Conceptual model diagnosis:** A and B structural assumptions, feature predictive information, state/horizon/series stability and root causes.
3. **Forecast failure report:** accuracy, calibration, PIT, quantile and tail error patterns.
4. **Significance/power report:** paired effects, dependence, Holm results, effective support and detectable-effect analysis.
5. **Root-cause matrix:** evidence-ranked explanations, alternatives and confidence.
6. **Fine-tuning proposal:** one bounded, testable iteration, or explicit recommendation not to tune.
7. **Roadmap decision:** audit closed; fine-tuning scope ready for owner approval; second WF remains the planned next run after that scope is frozen.

The audit closes only when all seven deliverables are complete or each unavailable item is explicitly marked UNRESOLVED with the missing evidence identified. No candidate becomes suitable through diagnosis alone. Suitability is decided only after the planned second WF passes the unchanged or explicitly re-approved gates.

## 8. Required local artifacts

Start with the exact local:
- `candidate_ledger.csv`;
- `run_manifest.json`;
- origin checkpoints / per-origin score arrays;
- Test 2 config and source signature;
- cached Test 1 MBB per-origin scores.

The ledger and manifest are sufficient to begin the fit census, but not necessarily to diagnose forecast-error structure or power. If the score arrays/checkpoints are needed, request only the required local artifacts or compact derived summaries. Do not ask for raw market data and do not commit runtime CSVs, arrays, checkpoints or caches.

## 9. Method and governance references

- Main method: `docs/research/TEST_2_METHOD.md`.
- First-run evidence: `docs/research/TEST_2_REPORT.md`.
- EDA hypothesis basis: `docs/research/EDA_SYNTHESIS.md`, `docs/research/SCALE_SHAPE_REPORT.md`, `docs/research/REGIMES_TAILS_SYNTHESIS.md`.
- Governance: `llm_memory/research/GOVERNANCE.md`, `llm_memory/learning/LEARNING_SYSTEM.md`.
- Current status: `llm_memory/system/STATE.md`.


## 10. Historical partial audit runner (superseded by 10.2)

Do not inspect or paste large CSV/JSON contents into the research discussion. The runner defaults to the exact first-WF artifact directory derived from the frozen run signature:

`data/processed/test2/f8449739b4a1cf71/`

Run it from the repository root; no path argument or manual directory search is needed:

```powershell
python scripts/research/run_test2_audit.py
```

Use `--run-dir` only when intentionally auditing a different, explicitly approved run directory.

Required inputs are only:
- `candidate_ledger.csv`;
- `origin_scores.csv`;
- `run_manifest.json`.

The runner produces or replaces `docs/research/TEST_2_AUDIT_REPORT.md`. It performs fit/status and warning-message census, joins fit convergence to scored forecast rows, compares all-scored versus converged-only CRPS and quantile-loss results, runs paired circular moving-block inference at block lengths 4 and 8, reports lag-1 dependence / approximate effective support / empirical MDE80, compares the B tail-feature ablation at matched ridge penalties and A leverage variants on common converged origins, and summarizes parameter stability across origins.

The runner does not load raw market data and does not commit machine artifacts. Only the Markdown report is a repository deliverable.

Important evidence boundary: the original run did not persist per-origin feature matrices, realized target values, forecast quantile values, optimizer gradients/Hessians or daily simulated path diagnostics. The runner must mark individual feature predictive information, direct location/scale/shape error attribution, exact optimizer geometry and recursive path error decomposition as unresolved. It must not infer them from coefficient magnitudes or substitute convenient proxies. Any new instrumentation is a separate, explicitly approved change for a future run.



## 8.1 Historical implementation corrections (superseded by 10.2)

The implementation must enforce the evidence boundary, not merely describe it:
- All parameter and model diagnostics used to inform fine-tuning must be restricted to development origins. Sealed and purged rows may appear only in separately labelled integrity counts, never in tuning-facing summaries.
- All-scored and converged-only inference are separate families of reported analyses. Apply Holm independently to each using the predeclared 32-slot family per horizon; unavailable slots remain unavailable and cannot pass.
- Bootstrap must operate on the complete ordered development-origin calendar with a missingness mask. Never drop failed/non-converged origins and then treat formerly separated observations as adjacent.
- Report power at relative CRPS effects of 1%, 2%, 3% and 5%, scaling effects by the paired MBB CRPS. Label this as a conditional design diagnostic, not as evidence of actual model skill.
- Parameter summaries must be stratified by convergence and map B coefficients to the exact registered feature order: intercept; log EWMA HL20, log EWMA HL60, log RV20, log RV60, log RV240; then, for the tail set, skew60, skew240, log downside/upside semivariance ratio, left/right exceedance contrast.

The existing first-WF artifacts do not contain all evidence required for the conceptual audit. Feature-to-future-target attribution, realized outcome / forecast-quantile decomposition, daily path-state error diagnostics, causal regime labels and optimizer gradient/Hessian/profile telemetry remain UNRESOLVED. Do not infer them from aggregate CRPS or parameter medians. Any extra telemetry requires a separately approved diagnostic run and must not be silently added to fine-tuning.


## 10.2 Canonical full audit runner — supersedes sections 8.1 and 10

The canonical audit is one executable, scripts/research/run_test2_audit.py. The earlier implementation that only summarized the ledger and score CSVs is superseded and must not be used to close this audit.

Run from the repository root:

    python scripts/research/run_test2_audit.py

The default run directory is data/processed/test2/f8449739b4a1cf71/. The script requires the first-WF candidate ledger, origin scores and run manifest, plus the frozen local Test 2 panel inputs and Test 1 cached MBB baseline/origin manifest. It verifies the reconstructed origin/split map before performing diagnostics. It does not refresh, repair or rewrite the dataset, and does not refit the candidate models.

The single run performs:

The source-level check has already identified a concrete defect to be quantified in the report: the two Numba B kernels use eta + log1p(exp(-abs(eta))) rather than stable softplus max(eta, 0) + log1p(exp(-abs(eta))). For negative eta this can produce degrees of freedom below the intended lower bound 2.1, including values below 2. The Python reference uses logaddexp. This is a kernel/reference implementation mismatch, not a result about the distributional-regression model class.

1. Verify the frozen run signature and every recorded input hash; reconcile the persisted MBB rows against the cached Test 1 baseline; statically inspect the registered Numba distribution-parameter transforms; then perform the fit census once per origin × series × candidate, optimizer status/message census, scored-nonconverged contamination and development-only parameter stability.
2. All-scored and converged-only paired CRPS/quantile-loss comparisons, gap-preserving moving-block inference at blocks 4 and 8, fixed 32-slot Holm families, effective support, MDE80 and power at 1/2/3/5% relative effects; matched B tail-feature ablations and A leverage comparisons on common converged origins.
3. Reproduction of deterministic A/B path ensembles from saved fit parameters, the frozen panel, original path count and original seed derivation. Reconstructed CRPS and randomized PIT must reproduce the persisted first-WF scores within numerical tolerance before forecast decomposition is interpreted.
4. Lead-wise daily marginal diagnostics and H5/H20 cumulative forecast location, scale, asymmetry and tail summaries.
5. Causal feature-to-forward-target diagnostics for the already registered feature set, including expanding-window single-feature prediction comparisons against an expanding-mean baseline. These are diagnostics, not a feature-selection procedure.
6. Causal low/normal/high-volatility and ordinary/high-asymmetry state slices plus chronological stability slices, with all thresholds computed from earlier development-origin features only.
7. Finite-difference gradients at every saved development fit and deterministic Hessian-curvature samples by candidate × series × convergence status. This evaluates the saved objective locally without re-optimizing. The original L-BFGS iteration/evaluation trace was not persisted and remains unavailable.
8. An evidence-ranked root-cause matrix and one bounded fine-tuning proposal, without changing the model registry, dataset, gates, MBB baseline or method.

All tuning-facing analysis excludes purged and sealed origins. The script reconstructs all scored fits, including finite non-converged fits, so the contamination effect can be measured. A converged-only subset is sensitivity analysis only and cannot bypass the 95% fit gate.

The script writes only docs/research/TEST_2_AUDIT_REPORT.md. It keeps raw data, ledgers, checkpoints, reconstructed path arrays and intermediate tables local. The --skip-reconstruction option is permitted only for synthetic unit tests and is not a valid empirical audit.

If deterministic score reproduction fails, the forecast decomposition is marked unresolved and must not be used for fine-tuning. Local finite-difference gradients and sampled Hessian curvature are diagnostics, not a substitute for the missing optimizer iteration history or a formal covariance estimate. No new diagnostic run, model refit, dataset change or extra audit phase is implied by this script.

### Runner performance and progress instrumentation — 2026-12-31

The full audit runner uses exact-workload optimizations only:
- moving-block bootstrap replicates are generated in a vectorized matrix; the implementation test verifies identical sampled means and identical NumPy RNG state versus the former scalar loop;
- forecast reconstruction indexes ledger fits and persisted scores once instead of repeatedly filtering full DataFrames, and computes all 20 daily marginal quantile columns in one vectorized call;
- B training matrices are cached by origin × series × feature-set and reused across the three Ridge penalties;
- MDE80 shift-power calculations are vectorized;
- no path count, bootstrap replicate count, sample size, optimizer-fit coverage, or statistical gate is reduced.

The CLI displays a six-stage overall progress bar, plus workload bars for provenance hashes, paired bootstrap cells, matched ablations, reconstructed origins, optimizer fits, feature construction and feature × target diagnostics. Progress bars are automatically disabled in non-interactive CI output. These changes have not yet been benchmarked on the owner's machine; no runtime speedup is claimed until comparable timing is measured.


## Final implementation correction record — 2026-12-31

The final source review localized the two failing equivalence checks and the PIT discrepancy. The v2 B softplus defect is corrected in production model version 3; the exact v2 transform remains behind an explicit legacy flag used only to reproduce the historical first WF. The Python recursive reference now handles scalar warm-window comparisons with array-safe integer conversion. The PIT audit preserves the original float32 ensemble dtype through rank comparison, explaining the former one-rank (1 / 20,001) discrepancy. The regression state template is read-only and was not the cause. No dataset, candidate, path count, bootstrap count, statistical gate or research hypothesis changed.

The existing empirical report remains historical v2 evidence and is not silently rewritten. The canonical runner now has the compatibility path required to reproduce that run and test exact CRPS/PIT equality. The source correction is complete; no additional audit layer is required.
