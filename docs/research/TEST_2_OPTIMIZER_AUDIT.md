# Test 2A — Optimizer and Estimation Audit

**Status:** approved audit scope, 2026-12-31.  
**Mode:** read-only diagnosis first. No model redesign, data mutation, threshold relaxation or candidate expansion is authorized by this specification.

## 1. Decision question

Why did the Test 2A A/B estimators produce only roughly 20–55% optimizer convergence across the development origins, despite returning finite parameter vectors and forecast scores for many non-converged fits?

The audit must distinguish among:
1. objective/likelihood implementation defects;
2. parameterization, constraints or identifiability problems;
3. numerical scaling, gradient or optimizer configuration problems;
4. genuine weak identification / insufficient information in particular histories;
5. implementation or diagnostic-recording defects.

The audit is not intended to make convergence look better by redefining success. The existing minimum 95% valid-fit/convergence gate remains unchanged.

## 2. Frozen evidence and scope

- Audit the exact Test 2A implementation, config, run signature and local artifacts that generated `docs/research/TEST_2_REPORT.md`.
- Preserve the frozen dataset, Test 1 origin calendar, development/purged/sealed split, cached MBB baseline, candidate registry, feature definitions, path count, RNG seeds, scoring rules and inference families.
- Do not refresh, repair, rewrite or broadly re-audit the dataset.
- Do not inspect or use the sealed segment for model selection. It remains exploratory and previously inspected in Test 1.
- Audit both A variants (EGARCH/skew-t, leverage off/on) and all six B variants (feature ablation × ridge penalty), with results stratified by series and origin.
- The two forecast horizons share each origin-specific fit. Do not count horizon rows as independent optimizer fits.
- The owner runs local-data diagnostics. Only compact, non-sensitive diagnostic summaries and the final audit report may be committed; raw data, full runtime CSVs, arrays, checkpoints and caches remain local.

## 3. Phase I — Artifact and ledger census

Use the exact local `candidate_ledger.csv`, `run_manifest.json`, `config/research/test2.yaml`, source commit and run signature.

Report:
- total attempted fits and counts/rates by FIT_OK, OPTIMIZER_WARNING and FIT_FAILED;
- convergence share by candidate × series, and distribution across origins;
- exact SciPy termination messages and their frequencies;
- fit coverage versus convergence share, explicitly distinguishing them;
- train-history length, fit time and simulation time distributions;
- missing, non-finite or malformed parameters and objective values;
- origin clusters where several candidates fail together versus candidate-specific failures.

Do not infer optimizer failure reasons from the aggregate warning count alone.

## 4. Phase II — Optimizer telemetry gap

The current ledger records convergence boolean, message, training length, timings and fitted parameters. Determine whether this is enough to classify the warnings. If not, specify the minimum additional telemetry required for a controlled diagnostic rerun:

- SciPy `success`, `status`, exact `message`;
- `nit`, `nfev`, `njev` when available;
- final objective value;
- gradient vector finiteness and infinity norm / projected-gradient diagnostic;
- active or near-active parameter bounds for A;
- parameter vector and transformed distribution parameters;
- finite-difference gradient-check discrepancy on a deterministic subset;
- exception class/message and whether the fit was scored.

Instrumentation is diagnostic only. It must not alter objective values, starts, optimizer method, bounds, tolerances, seeds, or fit acceptance. If a rerun is required, first establish whether the current checkpoint/signature can safely reproduce the original run; never silently mix old and new ledger rows.

## 5. Phase III — Objective and parameterization audit

### A — EGARCH / skewed Student-t

Inspect:
- likelihood recursion and timing of variance updates;
- consistency between the likelihood recursion and forecast initial state;
- admissible EGARCH constraints and stationarity / persistence behaviour;
- leverage-disabled fixed parameter handling;
- Fernández-Steel skew-t log-density normalization, standardization to zero mean/unit variance, and parameter transforms;
- numerical stability at parameter extremes and tail degrees of freedom;
- objective scaling by sample length and sensitivity to long histories;
- start values, active bounds and flat/ridged likelihood regions.

### B — distributional regression

Inspect:
- feature matrix causal construction and training-only standardization;
- intercept versus slope regularization;
- scale, skewness and degrees-of-freedom transforms and clipping;
- likelihood normalization and ridge penalty scaling relative to sample size;
- collinearity, near-constant features, feature-scale pathologies and design-matrix conditioning;
- identifiability of conditional scale, skewness and tail thickness;
- whether the three conditional parameter blocks can compensate for one another along flat likelihood directions.

### Shared numerical checks

- Compare Numba likelihood values against an independent, straightforward reference implementation at fixed parameter vectors, including edge cases.
- Check deterministic finite-difference gradients and directional derivatives on representative histories.
- Inspect likelihood profiles / local perturbations around returned solutions for a representative stratified sample.
- Verify finite outputs and distributional constraints over the complete fitted-parameter ledger.
- Separate a mathematically invalid objective from an optimizer that simply fails to converge on a valid objective.

No objective, transform, bound, penalty or feature change is approved merely because it improves convergence. Any proposed change must identify the defect, show a reference calculation and receive approval before implementation.

## 6. Phase IV — Score contamination and sensitivity

The current runner creates forecast paths and score records whenever the optimizer returns finite parameters, even when `fit.success` is false. The official gate separately tracks convergence, so these rows cannot produce GO; however, they can still influence descriptive CRPS and calibration summaries.

Quantify this explicitly:
- fraction of scored origin × series × candidate records generated from non-converged fits;
- CRPS and calibration summaries on all finite fits versus the subset of converged fits only;
- common-origin counts and effective support for the converged-only comparison;
- whether apparent short-horizon CRPS improvements are concentrated in non-converged fits;
- whether warning classes, boundary hits or poor gradient diagnostics predict score instability.

The converged-only analysis is a labelled diagnostic sensitivity, not a replacement for the predeclared primary analysis and not a new candidate-selection route. Do not relax the 95% gate if the converged-only sample is small.

## 7. Phase V — Findings and controlled remediation proposal

For each root cause, classify:
- **CONFIRMED DEFECT** — supported by a reproducible counterexample or violated invariant;
- **LIKELY NUMERICAL / IDENTIFICATION LIMITATION** — evidence supports the explanation but does not prove a code defect;
- **NOT FOUND** — tested and not observed;
- **UNRESOLVED** — evidence insufficient.

For every proposed correction, state:
- exact affected function and mathematical/statistical issue;
- expected impact on parameter estimates and forecasts;
- reference implementation or analytic check;
- focused synthetic tests and regression tests;
- whether the correction changes methodology or only fixes implementation;
- required model-version/signature bump and checkpoint invalidation;
- runtime implications, with no speed-versus-quality compromise.

Do not silently expand the model registry, tune hyperparameters on the inspected sealed segment, change acceptance thresholds, reduce paths, alter RNG streams, or replace the frozen MBB baseline.

## 8. Second walk-forward decision rule

A second WF is **not authorized at the current stage**. The first run has an estimator-validity problem, so repeating it before diagnosing that problem would mostly reproduce uncertainty.

Distinguish two meanings:

1. **Rerun of the first WF after a confirmed implementation correction.** Required if the correction changes likelihood, parameterization, optimizer behaviour, convergence classification, forecasts or scoring. Use the same frozen dataset, origin calendar, splits, candidate registry, seeds, MBB baseline and gates, with a new run signature. This is a corrected replication of Test 2A, not independent validation.
2. **A genuinely second / independent WF confirmation.** Consider only after the corrected first WF passes its existing gates and the candidate set and all choices are frozen before new observations are scored. Prefer genuinely future, previously unseen observations. A different slice of the same inspected historical dataset can be a robustness exercise, but is not independent confirmation. The existing sealed segment is not an untouched holdout.

A second WF must answer a predeclared question that the corrected first WF cannot answer. Do not run it merely to increase the number of experiments or to compensate for low convergence.

## 9. Audit exit criteria

The audit checkpoint closes only when:
- warning messages and optimizer behaviour are classified by candidate and series;
- objective/parameterization correctness has been checked against independent references;
- the impact of non-converged scored rows is quantified;
- confirmed defects are separated from intrinsic identification limitations;
- each proposed code/method change is explicitly listed, with no unapproved implementation;
- a written decision is recorded: fix and rerun Test 2A, reject one or more candidates as non-estimable, or close the estimator branch as unsuitable.

**No candidate becomes suitable through this audit alone.** Suitability still requires a complete corrected empirical run passing the original statistical, calibration, robustness, PBO and fit-quality gates.
