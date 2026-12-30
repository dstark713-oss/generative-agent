# Test 2: Feature-Conditioned Marginal Statistical Generator

**Status:** owner-approved specification, 2026-12-31.  
**Scope:** research-only conditional marginal distributions and recursive marginal paths. No production service, portfolio logic, joint dependence model or broker integration.

## 1. Research question and candidate sequence

Does a feature-conditioned statistical model improve the out-of-sample predictive distribution of each instrument's future returns relative to the fixed Plain MBB baseline, while satisfying absolute marginal calibration requirements?

A — EGARCH(1,1) with standardized Fernández-Steel skewed Student-t innovations. Two predeclared variants: leverage disabled and enabled. Leverage is tested, not assumed from unconditional skewness.

B — regularized distributional regression. It estimates conditional scale, skewness and tail thickness, not merely a conditional mean or quantile points. Six predeclared configurations: volatility-only versus volatility-plus-tail/asymmetry features, each with ridge penalties 0.03, 0.3 and 3.0.

C — integration is a gated second pass, not part of the initial A/B run. Eligibility is evaluated per series × horizon cell. Only where at least one A and one B configuration independently receive ABSOLUTELY_PASSING in the same cell do we implement and run C for that cell. EGARCH supplies conditional scale; regression supplies conditional skewness and tail thickness of standardized innovations. C must beat the best eligible standalone model, not merely MBB. A failed component cannot be rescued by integration. Because the historical sealed segment has already been inspected, any C result on this dataset remains exploratory; independent confirmation requires future observations.

A and B are assessed independently first. The initial candidate registry is frozen before empirical execution. The C extension receives its own frozen candidate record, comparison family and selection-bias assessment before its run.

## 2. Scope and exclusions

- Universe: MCFTR, RGBITR, CNY/RUB and RUB gold, using the existing Test 1 common-clock panel.
- Primary horizons: 5 and 20 observations, scored from the same recursively simulated 20-step paths.
- 60/120/240 are out of scope for Test 2.
- Conditional marginals only. No copula, joint-tail calibration, cross-market predictors or multivariate dependence requirement.
- Cross-market interaction remains a separate research stage. Directional/momentum predictors are excluded.
- No HMM, latent-state classifier, Markov transition model, GAS, neural network, boosting or KDE in this test.
- The frozen dataset is read-only. Reuse the established loader, Test 1 origin calendar and MBB baseline. No refresh, repair or broad audit.

## 3. Evidence basis and feature contract

EDA supports volatility clustering, heavy tails, instrument-specific asymmetry and a higher incidence of extreme forward outcomes after high initial volatility. It does not establish a universal directional signal, a stable economic regime model, or that conditional standardized-shape features improve forecasts. Stage 3A's prequential check did not establish predictive value for conditional shape. Shape features are therefore hypotheses, not presumed useful predictors.

All predictors are computed causally at each forecast origin using observations available through that origin. Models are fitted independently per series.

### Volatility feature group V

- EWMA volatility, half-life 20 observations.
- EWMA volatility, half-life 60 observations.
- Trailing realized volatility over 20 observations.
- Trailing realized volatility over 60 observations.
- Trailing realized volatility over 240 observations.

Use log-transformed positive scale features. No full-sample scaling, imputation or feature selection.

### Tail/asymmetry feature group T

- Rolling standardized-return skewness over 60 observations.
- Rolling standardized-return skewness over 240 observations.
- Downside/upside semivolatility ratio over 60 observations.
- Left/right exceedance-rate contrast over 240 observations at fixed standardized thresholds z < -2 and z > 2.

The tail/asymmetry group is an ablation, not a mandatory assumption. No return-sign, momentum, RS, cross-market or future-derived features are permitted.

### Candidate B registry

| ID | Features | Ridge penalty |
| --- | --- | ---: |
| B-V-003 | V | 0.03 |
| B-V-03 | V | 0.3 |
| B-V-30 | V | 3.0 |
| B-VT-003 | V + T | 0.03 |
| B-VT-03 | V + T | 0.3 |
| B-VT-30 | V + T | 3.0 |

Feature standardization is fitted on each origin's training history only. The regularizer applies to slopes, not intercepts. Hyperparameters are fixed; no post-result grid expansion is allowed.

## 4. Estimation and recursive path construction

### A — EGARCH/skew-t

Estimate a zero-mean EGARCH(1,1) conditional variance with standardized Fernández-Steel skewed Student-t innovations by maximum likelihood. Fit leverage-disabled and leverage-enabled forms. Enforce admissible parameter constraints and record convergence, boundary hits and optimizer diagnostics. Failed or inadmissible fits remain in the candidate ledger.

At each simulated step, update log variance recursively using the simulated standardized innovation and draw from the fitted standardized skew-t distribution.

### B — regularized distributional regression

Estimate a conditional standardized Fernández-Steel skewed-t density by penalized maximum likelihood. Conditional log scale, skewness transform and degrees-of-freedom transform are linear predictors of the allowed feature set. Use ridge regularization on slopes. This is distributional regression, not ordinary mean regression and not quantile-point interpolation.

At each simulated step, recompute causal volatility and tail/asymmetry features from the simulated history, evaluate conditional density parameters, draw a standardized innovation and append the simulated return. Each Monte Carlo draw is therefore a recursively generated path, not independently forecast points joined after the fact.

### C — integrated model

Use the eligible EGARCH scale recursion and eligible regression shape equations. Refit the shape component to standardized innovations using the same origin-specific training history and frozen feature contract. No duplicate scale equation is allowed. Only one integration candidate per series is eligible: best independently passing A plus best independently passing B, selected using development data only.

### Common controls

- Fit through origin t; forecast targets begin at t+1.
- Freeze ensemble size, seed derivation, optimizer tolerances, parameter bounds and path count in config and run signature.
- Generate complete 20-step marginal paths; score cumulative log return at 5 and 20.
- Use common origins and deterministic origin-specific seeds across candidates and MBB.
- No future observation enters features, fitting, scaling, thresholds or simulation state.
- Record every failed fit and invalid forecast. Do not silently drop candidate failures from denominators.

## 5. Walk-forward design

- Reuse Test 1's frozen loader, common panel, 247-origin calendar and split map.
- Minimum history 756 common observations; origin step 5 observations.
- Preserve the existing split: development 149 origins, purged 48, sealed 50, subject to exact reproduction from frozen source/config.
- Never score the purged region.
- The previously inspected sealed period is exploratory only. It cannot select candidates, features or hyperparameters.
- Model selection, multiplicity correction and PBO use development origins only.
- Sealed scores are reported as exploratory diagnostics after development decisions are frozen.

## 6. Baseline and primary scores

The control is the exact fixed Plain MBB implementation from Test 1, generation block length 5 and 20,000 paths. Reuse its saved per-origin marginal scores at data/processed/plain_mbb_absolute/marginal_scores.parquet and validate the origin/split map against origin_manifest.csv. Do not regenerate a superficially similar baseline or construct an easier control.

Primary score: marginal CRPS for cumulative log return at horizons 5 and 20. Lower is better. Report paired per-origin CRPS differences and dependence-aware origin-block-bootstrap 95% intervals.

Secondary proper scores: q05, q50 and q95 quantile loss. Calibration diagnostics are not replaced by proper scores.

Practical improvement threshold: at least 2% relative CRPS reduction versus MBB. This is a practical-effect gate, not a significance threshold.

## 7. Absolute marginal calibration gates

For each candidate, series and primary horizon, report randomized finite-ensemble PIT and dependence-aware CvM; q05/q95 coverage deviations with origin-block-bootstrap intervals; Berkowitz transformed-PIT diagnostics with dependence-aware bootstrap inference primary; Ljung–Box PIT dynamics as secondary diagnostics; CRPS and quantile-loss levels with origin-block-bootstrap intervals; tail exception counts and support flags.

A candidate is ABSOLUTELY PASSING only if:
1. Estimation and simulated distributions are valid on required common origins.
2. No primary calibration family has a Holm-adjusted rejection at 5% that is materially inconsistent with nominal calibration.
3. q05/q95 coverage intervals do not establish material miscalibration.
4. Tail diagnostics are not promoted when event support is sparse.

Non-rejection alone is not proof of calibration. If support or uncertainty prevents a decision, classify UNRESOLVED, not passing.

## 8. Multiplicity control

Multiplicity covers the complete candidate search, not just the final winner.

- Freeze the registry before execution: both A variants and all six B configurations. Add C only under its predeclared eligibility gate.
- Maintain an immutable ledger of every attempted configuration, fit failure, feature set, penalty, optimizer status, run signature and score availability.
- There are eight standalone candidates: two A variants and six B configurations. For each primary horizon, the paired candidate-versus-MBB CRPS improvement family contains 8 × 4 = 32 slots. Apply Holm step-down correction across the full family. Do not split families after observing results.
- Calibration families include the MBB diagnostic control and contain 9 × 4 × 2 = 72 slots for each diagnostic: PIT CvM, Berkowitz score, q05 coverage and q95 coverage. Candidate failures remain visible. An unavailable registered test occupies its family slot conservatively as p=1 for adjustment, while its reported p-value remains missing and it cannot pass the fit gate.
- Integration-versus-best-standalone tests form a separately predeclared family, Holm-corrected across series and primary horizons.
- Report raw and adjusted p-values, family size, test counts, failed tests and missing support. No unadjusted p-value may drive GO.
- Paired inference uses moving-block bootstrap over forecast origins, with origin block length max(4, ceil(horizon / origin_step)); primary and sensitivity block lengths are frozen in config.
- The 2% practical threshold is evaluated alongside adjusted significance and absolute calibration.

## 9. Probability of Backtest Overfitting

PBO is computed on the complete candidate score matrix using development origins only. It is a selection-bias diagnostic, not a substitute for chronological walk-forward evaluation, multiplicity correction or absolute calibration.

- Use combinatorially symmetric cross-validation over 10 contiguous, approximately equal-sized development-origin blocks, with 5 blocks assigned in-sample and the complementary 5 out-of-sample. At every boundary where adjacent blocks are assigned to different sides, purge the overlapping-origin margin implied by the forecast horizon.
- Preserve within-block chronological order. Purge boundary observations where target windows overlap across adjacent train/test block boundaries; record retained counts for every split.
- In each split, select the candidate with the lowest mean CRPS in-sample. Rank that candidate's mean CRPS among all candidates on complementary blocks.
- PBO is the fraction of splits where the in-sample winner ranks below the out-of-sample median (worse than median). Report full rank/logit distribution, valid split count and candidate count.
- Compute PBO separately for each series × primary horizon. Do not pool instruments.
- Initial PBO candidate universe is the complete standalone A+B registry. Integration C is evaluated separately after eligibility.
- If fewer than four candidates have valid scores across required common origins, PBO is INSUFFICIENT SUPPORT. Show nominal and valid candidate counts.
- PBO above 0.50 is a selection-risk warning, not automatic rejection. PBO at or below 0.50 is not proof against overfitting.

## 10. Decision gates

A standalone candidate receives GO only if it passes absolute marginal calibration; improves CRPS by at least 2% versus MBB on development origins; has Holm-adjusted paired improvement p below 0.05; has no material q05/q95, PIT or tail-support contradiction; remains directionally stable across predeclared block-length and feature-ablation sensitivities; and has an interpretable PBO result. PBO is reported as a selection-risk warning, not a pass certificate.

A candidate is DEAD when adequately supported evidence rejects absolute calibration or shows no practically meaningful predictive improvement. It is UNRESOLVED when power, support, failed fits or conflicting diagnostics prevent a binary conclusion.

Integration C receives GO only if A and B have independently passed, C passes its own absolute gate, C improves by at least 2% and significantly beats the best standalone candidate after its own Holm correction. Otherwise C is DEAD or UNRESOLVED; beating MBB alone is insufficient.

No candidate is promoted using the inspected sealed segment. Independent confirmation requires future observations unavailable during this experiment.

## 11. Reproducibility and artifacts

- Method: docs/research/TEST_2_METHOD.md.
- Config: config/research/test2.yaml.
- Runner: scripts/research/run_test2.py.
- Implementation: src/generative_agent/research/test2.py and src/generative_agent/research/test2_kernels.py.
- Focused synthetic tests: tests/research/test_test2.py.
- Runtime implementation uses Numba-compiled likelihood, feature-matrix and path-state kernels. Regression warm-history state and feature matrices are precomputed once per origin × series and reused across ridge candidates.
- The regression simulator stores the common historical window once and only allocates path-specific simulated observations. Independent path updates use at most four Numba threads; random draws are generated serially from the predeclared per-candidate seed before pathwise compiled updates. No candidate/origin orchestration is parallelized.
- The optimized likelihood kernels are numerically checked against the prior NumPy/SciPy objective; path generation is checked against the reference recursive implementation. Runtime timings are recorded per candidate in candidate_ledger.csv.
- Human-readable report: docs/research/TEST_2_REPORT.md.
- Local-only forecasts, candidate ledger and checkpoints: data/processed/test2/.

The run signature includes data/config/code hashes, candidate registry, feature definitions, optimizer settings, simulation count, seeds, origin schedule, score schema and model version. Raw data, arrays, runtime CSVs and checkpoints are never committed. The frozen dataset is read-only.


## 12. Literature and methodological references

- Nelson, D. B. (1991). Conditional Heteroskedasticity in Asset Returns: A New Approach. *Econometrica*, 59(2), 347–370. https://doi.org/10.2307/2938260
- Fernández, C., & Steel, M. F. J. (1998). On Bayesian Modeling of Fat Tails and Skewness. *Journal of the American Statistical Association*, 93(441), 359–371. https://doi.org/10.1080/01621459.1998.10474117
- Harvey, A. C., & Sucarrat, G. (2014). EGARCH models with fat tails, skewness and leverage. *Computational Statistics & Data Analysis*, 76, 320–337. https://doi.org/10.1016/j.csda.2013.09.022
- Jondeau, E., & Rockinger, M. (2003). Conditional volatility, skewness, and kurtosis: existence, persistence, and comovements. *Journal of Economic Dynamics and Control*, 27(10), 1699–1737. https://doi.org/10.1016/S0165-1889(02)00079-9
- Rigby, R. A., & Stasinopoulos, D. M. (2005). Generalized additive models for location, scale and shape. *Journal of the Royal Statistical Society: Series C*, 54(3), 507–554. https://doi.org/10.1111/j.1467-9876.2005.00510.x
- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2017). The Probability of Backtest Overfitting. *Journal of Computational Finance*, 20(4), 39–69. https://doi.org/10.21314/JCF.2016.322
- Holm, S. (1979). A Simple Sequentially Rejective Multiple Test Procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
