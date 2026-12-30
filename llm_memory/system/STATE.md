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

## Test 2A optimizer audit checkpoint

- First Test 2A local report reviewed: optimizer convergence is materially below the frozen 95% gate (roughly 20–55% across candidates/series); all A/B candidates remain unsuitable/unresolved, PBO is unsupported, and C integration is closed.
- Audit specification: `docs/research/TEST_2_OPTIMIZER_AUDIT.md`. It is read-only diagnosis first: classify optimizer warnings; inspect objective/parameterization and numerical correctness; quantify non-converged-fit score contamination; propose fixes without implementing unapproved changes.
- The current runner still scores finite parameter vectors when optimizer `success=False`. The fit/convergence gates prevent GO, but descriptive score/calibration summaries may include those fits. Audit this effect explicitly.
- No second WF before the audit. If a confirmed implementation correction changes estimates/forecasts/scoring, rerun the corrected first WF on the same frozen design with a new signature. Independent second-WF confirmation is considered only after the corrected first WF passes and the model/choices are frozen, preferably on future unseen observations. The existing sealed segment is not untouched.
- Dataset, candidate registry, optimizer settings, inference thresholds and method remain unchanged pending audit findings and owner approval.


- CRPS has no universal absolute pass threshold. Report score levels, paired effects and uncertainty.
- Failure to reject a calibration null is not proof of calibration. Require support and effect intervals; report unresolved cells explicitly.
- The sealed segment cannot be used to select models or claim confirmation.
- Do not repeat the dataset audit. Reuse established loaders and frozen artifacts.
- Research outputs do not trigger autonomous actions.

## Verification and implementation status

- Test 1 real-data WF report was reviewed. The quantile bridge showed no demonstrated incremental value and plain MBB was retained as the fixed control.
- Plain MBB absolute WF report completed with all 247 origin checkpoints. Its standalone calibration failures and four excluded task categories are recorded in `docs/JOURNAL.md`.
- Test 2 specification, config, A/B runner, local-only origin checkpoints, candidate ledger, multiplicity/PBO routines, absolute calibration diagnostics, focused synthetic tests and focused CI workflow have been committed.
- Runtime optimization: Numba-compiled likelihood, training-feature and recursive path-state kernels; precomputed regression matrices and shared origin/series warm state; path-level parallelism capped at four threads. RNG and candidate/origin orchestration remain deterministic and serial.
- Model version is 2; pre-optimization checkpoints are invalidated. Per-candidate fit/simulation timings are recorded.
- Numerical-equivalence tests cover likelihood objectives, training features and recursive path generation. Focused CI is pending; no speedup or test success is claimed yet.
- Test 2A has not yet been run against the owner's local frozen dataset.
- Next action after CI is green: owner runs `python scripts/research/run_test2.py` locally using the existing Test 1 baseline artifact. Review the report before deciding whether integration C is eligible.
