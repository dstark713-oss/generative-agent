# Current Research State

Updated: 2026-12-31

## Project identity

The repository is a **Research Only** system. Production path generation and external model-input contracts are not part of the active architecture.

- Charter: `llm_memory/system/CHARTER.md`.
- Architecture: `llm_memory/system/ARCHITECTURE.md`.
- Research role: `llm_memory/research/AGENT.md`.
- Governance: `llm_memory/research/GOVERNANCE.md`.
- Collaboration rules: `llm_memory/assistant/WORKING_MODEL.md`.

## Research foundation

- The frozen market dataset and existing data-audit artifacts are preserved.
- EDA, PIT Panel, Regimes & Tails, Scale & Shape, futures behaviour and Stage 4 research artifacts remain.
- The dataset is not to be refreshed, rewritten or broadly re-audited. Only a demonstrated critical defect can justify a narrowly scoped review, with owner authorization.
- The historical MBB + quantile-bridge comparison remains archived; the bridge is not active.
- Plain unconditional MBB absolute validation is closed. Decision: suitable only as the research baseline; not suitable for standalone calibrated marginal forecasting, tail-risk/VaR/ES inference, joint dependence modelling or drawdown/path-risk estimation. It is not approved for operational use.

## Active checkpoint: Test 2A — standalone conditional marginal models versus Plain MBB

**Question:** does feature conditioning improve marginal predictive distributions over the fixed Plain MBB control, while satisfying absolute marginal calibration?

The approved method is `docs/research/TEST_2_METHOD.md`. The first execution compares standalone A/B candidates; integration C is a gated second pass.

### Frozen scope

- Universe: MCFTR, RGBITR, CNY/RUB and RUB gold.
- Primary horizons: 5 and 20 only. Horizons 60/120/240 are not part of Test 2.
- Reuse the frozen common panel, loader and exact Test 1 origin/split manifest: 247 eligible origins, 149 development, 48 purged, 50 sealed.
- The sealed period was previously inspected in Test 1 and remains exploratory, not independent confirmation.
- Reuse Test 1's cached per-origin MBB marginal scores at `data/processed/plain_mbb_absolute/marginal_scores.parquet`, block length 5 and 20,000 paths. Do not regenerate a different baseline.
- Fit only with history available at each origin. The frozen dataset is read-only.

### Candidate registry

- A: EGARCH(1,1) with standardized Fernández-Steel skewed Student-t innovations, leverage disabled/enabled.
- B: regularized distributional regression estimating conditional scale, skewness and tail thickness. Feature ablations: volatility-only versus volatility + tail/asymmetry; ridge penalties 0.03, 0.3 and 3.0.
- Eight standalone candidates total: two A variants and six B configurations. All attempted configurations and fit failures remain in the local candidate ledger.
- Volatility features: EWMA HL20/HL60 and trailing RV20/RV60/RV240.
- Tail/asymmetry features: causal standardized-return skewness over 60/240, downside/upside semivolatility ratio, left/right exceedance-rate contrast at standardized ±2 thresholds.
- No directional, momentum, RS or cross-market predictors. Cross-market interaction remains a separate research stage.
- Conditional marginals only. No copula, joint-tail or multivariate dependence requirement.

### Multiplicity, PBO and statistical gates

- CRPS is the primary proper score; q05/q50/q95 quantile loss is secondary.
- Practical improvement threshold: at least 2% CRPS reduction versus MBB.
- Paired origin moving-block bootstrap for improvement uncertainty; primary block 4 and sensitivity block 8.
- Holm correction per primary horizon across all eight registered candidates × four series (32 comparison slots per horizon). Missing tests occupy their predeclared family slot conservatively for adjustment but remain missing and cannot pass.
- Calibration families: randomized finite-ensemble PIT CvM, dependence-aware Berkowitz score, q05 coverage and q95 coverage. Holm is applied across the complete eight-candidate + MBB × series × horizon registry (72 slots per diagnostic family); failed candidates remain visible.
- Absolute calibration also requires adequate tail-event support, coverage intervals consistent with nominal 5%, sufficient fit coverage/convergence and no material PIT-dynamics contradiction.
- PBO uses CSCV over 10 contiguous development-origin blocks, 5/5 splits, with overlap purging at split boundaries. It is calculated per series × horizon. PBO > 0.50 is a selection-risk warning, not automatic rejection; PBO does not replace Holm or walk-forward evaluation.
- GO requires absolute calibration, at least 2% CRPS improvement, Holm-adjusted significance, positive paired uncertainty intervals under sensitivity, fit coverage/convergence and an interpretable PBO result. Insufficient support is UNRESOLVED, never a pass.

### Integration gate

- Do not implement/run C in the initial A/B pass.
- Integration eligibility is cell-specific: at least one A and one B candidate must independently receive ABSOLUTELY_PASSING on the same series × horizon cell before C is implemented for that cell as a separate predeclared second pass.
- C uses EGARCH conditional scale and regression conditional shape. It must beat the best eligible standalone model, not merely MBB.
- Any C result on the inspected historical sample is exploratory; future observations are required for independent confirmation.

## Interpretation constraints

- CRPS has no universal absolute pass threshold. Report score levels, paired effects and uncertainty.
- Failure to reject a calibration null is not proof of calibration. Require support and effect intervals; report unresolved cells explicitly.
- The sealed segment cannot be used to select models or claim confirmation.
- Do not repeat the dataset audit. Reuse established loaders and frozen artifacts.
- Research outputs do not trigger autonomous actions.

## Test 2A comprehensive audit checkpoint

- First Test 2A WF reviewed: A/B did not establish suitability; optimizer convergence is roughly 20–55%, below the frozen 95% fit gate; CRPS effects did not survive Holm correction; PBO is unsupported; integration C is closed.
- The active audit is comprehensive, not optimizer-only: `docs/research/TEST_2_OPTIMIZER_AUDIT.md`.
- Audit workstreams: (1) evidence/implementation/estimation integrity and non-converged-score contamination; (2) conceptual A/B model adequacy and point-in-time predictive information in the already-approved feature groups; (3) forecast accuracy/calibration failure decomposition by scale, location, asymmetry, tails, dynamics, series, state and horizon; (4) statistical significance, dependence, Holm multiplicity, effective support and detectable-effect/power analysis; (5) root-cause synthesis and one bounded fine-tuning proposal.
- Research roadmap is fixed: first WF → comprehensive audit → one fine-tuning cycle → second WF → GO / DEAD / UNRESOLVED. The second WF remains planned; it is not cancelled or replaced by an optimizer-only rerun.
- If the second WF reuses the same historical origins after tuning, it is development evidence, not independent confirmation. The previously inspected sealed segment remains exploratory. Independent confirmation requires future unseen observations.
- No dataset, candidate registry, primary horizons, MBB baseline, 95% fit gate, 2% practical threshold, multiplicity family or calibration gate is changed by the audit specification.
- The audit may propose changes only with evidence, expected forecast impact, tests and explicit method/version implications. One fine-tuning cycle only; no open-ended search or sealed tuning.
- The current runner scores finite parameter vectors even when optimizer success is false. Quantify the effect, but keep this separate from conceptual forecast failure.
## Verification and implementation status

- Test 1 real-data WF report was reviewed. The quantile bridge showed no demonstrated incremental value and plain MBB was retained as the fixed control.
- Plain MBB absolute WF report completed with all 247 origin checkpoints. Its standalone calibration failures and four excluded task categories are recorded in `docs/JOURNAL.md`.
- Test 2 specification, config, A/B runner, local-only origin checkpoints, candidate ledger, multiplicity/PBO routines, absolute calibration diagnostics, focused synthetic tests and focused CI workflow have been committed.
- Runtime optimization: Numba-compiled likelihood, training-feature and recursive path-state kernels; precomputed regression matrices and shared origin/series warm state; path-level parallelism capped at four threads. RNG and candidate/origin orchestration remain deterministic and serial.
- Model version is 2; pre-optimization checkpoints are invalidated. Per-candidate fit/simulation timings are recorded.
- Numerical-equivalence tests cover likelihood objectives, training features and recursive path generation. Focused CI is pending; no speedup or test success is claimed yet.
- The owner completed the first local Test 2A WF and committed the report at `docs/research/TEST_2_REPORT.md`. A/B did not pass; integration C is closed.
- The current next stage is the comprehensive audit specified in `docs/research/TEST_2_OPTIMIZER_AUDIT.md`, followed by one bounded fine-tuning cycle and the planned second WF.
- Focused CI status and local empirical run status are separate; do not infer one from the other.


## Test 2A comprehensive audit — preliminary findings

- Preliminary report: `docs/research/TEST_2_AUDIT_REPORT.md`. Status is PARTIAL, not audit closure.
- First-WF report records 6,368 fit attempts, 3,907 optimizer warnings and 14 failed fits; 2,447 attempts converged (38.4% across the full run). The runner still simulates and scores finite parameter vectors when optimizer success is false.
- Across the 32 development candidate × series × horizon cells, H5 relative CRPS effects are positive in 32/32 (unweighted mean 3.72%; 16/32 intervals exclude zero), but the smallest Holm-adjusted p is 0.176. H20 effects are positive in 21/32 (unweighted mean 2.47%; only 1/32 interval excludes zero), smallest Holm-adjusted p 0.272. These are descriptive because non-converged fits are included.
- A/B absolute calibration: 0/64 cells pass; 21 rejected and 43 unresolved. MBB: 4/8 pass, 4 unresolved. PBO has zero eligible candidates because none meet the convergence gate; PBO is unsupported, not estimated.
- Confirmed implementation defect in B: the Numba likelihood and parameter-generation kernels use eta + log1p(exp(-abs(eta))) instead of stable softplus max(eta, 0) + log1p(exp(-abs(eta))); the recursive sampler consumes the resulting invalid nu values. For negative eta this is not softplus and can drive nu below the intended 2.1 lower bound, including below 2. The Python reference uses logaddexp. This is a confirmed kernel/reference mismatch and invalidates interpretation of B's first-WF empirical performance as a clean test of the distributional-regression concept. The existing CI likelihood-equivalence test reproduces the defect.
- Stage 3A conditional-shape evidence is heterogeneous: positive and robust in RGBI/RGBITR, not established in CNY/RUB, Gold, IMOEX or MCFTR. This is relevant prior evidence, not a direct replication of Test 2.
- The canonical full audit runner now reconstructs missing forecast-distribution, daily-lead and feature-to-forward-target diagnostics from the frozen local panel and saved fit parameters; it does not refit models or require manual result archaeology. It verifies run provenance and cached MBB baseline, reconstructs the original path ensembles and checks CRPS/PIT reproduction before interpreting forecast decompositions. Original optimizer iteration/evaluation history remains unavailable, while saved-parameter finite-difference gradients and sampled Hessian curvature are computed.
- Fine-tuning is not ready and is not authorized by the preliminary report. Roadmap remains first WF → comprehensive audit → one bounded fine-tuning cycle → second WF.


- Replaced the partial runner with a canonical full audit in `scripts/research/run_test2_audit.py`. It verifies frozen input hashes and MBB baseline reconciliation; performs fit census, score contamination, all-scored/converged-only inference, Holm/power analysis, saved-fit gradient and sampled Hessian diagnostics; reconstructs forecast ensembles and lead-wise dynamics; and measures causal feature-to-forward-target information and temporal/volatility-state stability. It writes only the compact Markdown report.
- Added synthetic tests in `tests/research/test_test2_audit.py` and included them in focused Test 2 CI. No local empirical audit has been run yet; the existing audit report remains preliminary until the owner runs the script against the exact local run directory.
- The first run did not persist forecast arrays, but the canonical runner reconstructs them deterministically from the frozen panel, saved parameters, path count and seed schedule. It computes local gradients/Hessian samples without re-optimizing. The original L-BFGS iteration trace remains unavailable; no proxy inference is allowed.


## Test 2A canonical full audit runner — 2026-12-31

The earlier runner was incomplete: it summarized persisted ledger/scores but declared the core conceptual and forecast-decomposition questions unresolved because the first run did not save forecast arrays and feature panels. That implementation is superseded.

The canonical single script is scripts/research/run_test2_audit.py. It reconstructs deterministic A/B path ensembles from the frozen local panel and saved fit parameters using the original 20,000 paths and seed derivation; reconciles CRPS/PIT against the persisted first-WF scores; computes causal feature-to-forward-target diagnostics, daily lead diagnostics, location/scale/asymmetry summaries, causal volatility/time slices, paired dependence-aware inference, power, and saved-fit gradient/Hessian diagnostics. It verifies run input hashes and cached MBB baseline consistency. It never refits models or changes the dataset, candidate registry, baseline or gates.

A source-level audit and the latest focused CI confirm a material B implementation defect: two Numba kernels (likelihood and parameter generation) implement the degrees-of-freedom transform incorrectly; the recursive sampler consumes the resulting invalid nu values for negative linear predictors. The stable Python reference uses logaddexp. This is a confirmed implementation defect, not evidence that distributional regression as a model class is invalid. No model-source correction has been made in this audit checkpoint.

Focused CI at run 52960090800: 14 tests passed and 3 failed. The audit-runner synthetic tests passed. Two failures are blocked by a scalar-bool bug in the Python recursive-feature reference helper; the third confirms the regression likelihood/softplus mismatch (actual 0.432255 versus reference 0.470839). The regression path-equivalence test cannot reach its comparison because of the reference-helper bug. CI is therefore red and model/path equivalence remains unverified.

Owner-side full audit regeneration remains required because the frozen panel and cached MBB baseline are local-only. Fine-tuning is not authorized until the report is regenerated and reviewed. The next correction should be narrowly scoped to numerical implementation equivalence, not a model redesign or relaxed gate.

- Audit runner performance pass: vectorized moving-block bootstrap with a synthetic equivalence test for identical draws/RNG state; cached B training matrices across Ridge penalties and regression state templates across candidates; indexed saved scores/fits instead of repeated DataFrame scans; vectorized daily quantiles and MDE80 shifts. Added a six-stage overall CLI progress bar and nested progress for hashes, inference, reconstruction, optimizer geometry and feature diagnostics. No path count, bootstrap repetitions, sample size or gate was reduced. Owner-side runtime benchmark remains outstanding.
- Focused CI after the runner optimization: 15 passed, 3 failed. The new vectorized-bootstrap equivalence test passes; the three failures remain in existing `test_test2.py` numerical/reference checks (two scalar-bool `.astype` failures in the Python path-state reference and the known regression NLL mismatch 0.432255 vs 0.470839). No audit-runner test failure was reported. Runtime speedup is not yet benchmarked on the owner machine.


### Final Test 2A audit implementation correction — 2026-12-31

- Corrected the historical v2 B softplus defect in production model version 3; retained the v2 transform only behind an explicit legacy flag for historical reproduction.
- Fixed scalar Boolean conversion in the Python recursive reference and preserved float32 dtype in PIT rank reconstruction.
- The existing empirical report remains historical v2 evidence. The implementation audit is closed; no further audit layer is planned.
