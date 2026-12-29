# Generator Validation & Model Selection

**Status:** owner-approved revised research sequence; unconditional MBB control implementation committed, local execution pending.  
**Revision:** 2026-12-30.  
**Branch:** `main`.  
**Production boundary:** unchanged. The production Joint Future Generator continues to accept exactly one validated Probability Input JSON. The research experiments below call mathematical generation functions directly and do not invent or simulate JSON contracts.

## 1. Research question

The current generator was assembled quickly and has not passed a full point-in-time walk-forward validation. Its current path engine is a multivariate moving-block bootstrap (MBB) followed by a marginal quantile bridge. It is not Filtered Historical Simulation (FHS).

The research question is whether:
1. the quantile bridge adds measurable value over plain unconditional MBB;
2. point-in-time market features add further predictive value through a statistical conditional model;
3. one tightly scoped remediation after the conditional-model audit can resolve the most important diagnosed failure.

The research must be able to reject the bridge, the conditional model, or the current architecture. Producing plausible charts is not a success criterion.

## 2. Why the research sequence changed

This section preserves the reasoning path. The earlier approved plan is superseded as an experiment sequence, not erased from project history.

### 2.1 Original hypothesis: validate the whole reasoning-to-generator chain

The 2026-12-29 plan proposed comparing unconditional MBB with the current generator driven by a causal EWMA-HL20 scale-only proxy Probability Input. That design tested several things together:
- the MBB path engine;
- the quantile bridge;
- scenario allocation;
- the proxy builder;
- the one-JSON reasoning-to-generator interface.

It was a reasonable end-to-end test, but it bundled too many possible sources of forecast improvement or failure into the first comparison.

### 2.2 Evidence and architecture review exposed the confounding

The source review established that the current engine is specifically:
- aligned multivariate moving-block resampling;
- scenario path allocation;
- marginal quantile mapping at cumulative-return checkpoints;
- winsorization at the outer target knots.

It does not implement volatility filtering, standardized innovation resampling or volatility re-scaling, so calling it FHS would be incorrect.

The EDA also showed why a conditional model is worth testing later, but not why it should be mixed into the first experiment:
- absolute-return dependence and volatility clustering are materially stronger than signed-return dependence;
- return distributions are heavy-tailed and asymmetric;
- short-horizon tail exposure varies with starting volatility, while longer-horizon effects are heterogeneous;
- rolling-volatility overlap contaminates short-lag state transitions;
- joint-tail estimates are too sparse to calibrate a copula or joint-crash probability.

The bridge itself can alter marginal shape and distort temporal or cross-asset dependence. If the first WF compares the whole current chain against plain MBB, a result cannot cleanly identify whether the bridge, scenario allocation or conditional inputs caused the difference.

### 2.3 Revised decision: isolate mechanisms in sequence

The first test now compares the actual MBB + quantile-bridge mechanics with plain unconditional MBB, using the same bootstrap paths and direct mathematical interfaces. This isolates the incremental effect of the bridge.

Only after that audit do we test whether point-in-time features improve on the best unconditional candidate selected by Test 1. This avoids crediting features for an effect that belongs to the bridge, or hiding bridge damage inside a larger conditional system.

After the conditional-model audit, exactly one consolidated remediation and one sealed confirmation run are allowed. The unconditional baseline does not receive a tuning budget.

If this conditional route is rejected, a separate Path 2 compares new statistical model families, including FHS. FHS is not retroactively treated as the current implementation.

### 2.4 Role boundary

ChatGPT's research-facing reasoning role is limited to fundamental analysis and news interpretation. Statistical feature construction, feature selection, conditional distribution estimation, dependence modelling and path generation belong to reproducible mathematical/statistical code. No LLM-generated feature values or narrative-to-JSON pseudo-contract are part of these experiments.

## 3. Current implementation and technical checkpoint

The current production path engine is:

`scenario_conditioned_multivariate_moving_block_bootstrap_quantile_bridge_v0`

The new control function is:

`generate_unconditional_mbb(...)`

It directly samples aligned historical return vectors in moving blocks. It has:
- no scenario allocation;
- no quantile bridge;
- no feature conditioning;
- no Probability Input parsing;
- deterministic seed handling and the existing bounded-memory bootstrap implementation;
- compact marginal checkpoint, temporal lag-1 and cross-asset Pearson diagnostics.

The diagnostic moments (mean, standard deviation, skewness and excess kurtosis) are descriptive controls, not predictive scores and not pass/fail evidence by themselves. Degenerate-sample skewness/kurtosis and undefined correlations are represented as null rather than fabricated numbers.

**Technical implementation commits**
- `d896a35e663bb9dec289ac50e3a46bd3c38287ff` — unconditional MBB control function.
- `31a19e9b4179b6be4fa979368c9ffc3a3340784e` — final formatting/static cleanup of the control implementation.
- `3e2ab7334aed57c7bd0f553b153d835289e3b5ca` — public package export.
- `68d680df6028a1b5ca51a3efdefe17269aab00c1` — focused synthetic tests.

The new local tests have not yet been run by the owner. Previously confirmed green tests for the existing bridge and runner remain recorded as such; they do not imply that the newly added tests have passed. CI has not been run.

## 4. Three-test research sequence

### Test 1 — current MBB + quantile bridge versus plain unconditional MBB

**Question:** does the quantile bridge improve future distribution forecasts enough to justify its marginal and path distortions?

This test isolates the bridge rather than comparing two unrelated random ensembles.

At each walk-forward origin:
1. Build the aligned joint-return panel using only observations available by the origin.
2. Generate one raw MBB path cube with a frozen seed policy, path count, block length and horizon.
3. Preserve the raw cube as the plain unconditional MBB forecast.
4. Copy the exact same cube and apply the existing `quantile_bridge` directly, without constructing a Probability Input JSON or scenario wrapper.
5. Supply bridge targets from unconditional empirical cumulative-return archives. Every archive window must be fully matured by the origin. For each series and checkpoint, calculate q05/q25/q50/q75/q95 from those past-only windows. No feature scaling, scenario probabilities or future data are permitted.
6. Score both ensembles against the same subsequently realized outcomes.

This direct mathematical call tests the current bridge algorithm. It intentionally excludes scenario allocation and scenario narratives, which are not needed to identify the bridge's incremental effect. The bridge target builder is research infrastructure, not a new production input contract.

**Pairing:** both candidates originate from identical raw paths. This gives exact common random numbers and makes the bridge's pathwise effect directly auditable. Any origin where the two paths cannot be paired must be excluded from paired comparisons and reported.

**Decision:** the better-supported candidate from Test 1 becomes the unconditional reference for Test 2. If the bridge has no meaningful predictive gain or causes material path/dependence damage, plain MBB remains the baseline. Do not tune the bridge repeatedly.

### Test 2 — feature-conditioned statistical generator versus the best unconditional baseline

**Question:** do point-in-time features add out-of-sample information beyond the unconditional method selected in Test 1?

Feature families may include:
- volatility scale: EWMA HL20/HL60, trailing RV20/RV60/RV240;
- causal volatility rank/state and scale ratios;
- distributional asymmetry and marginal tail shape estimated from past-only archives;
- volatility persistence using non-overlapping diagnostics where possible;
- recent signed returns / momentum as secondary candidates;
- cross-asset dependence features estimated only from available aligned history.

Feature selection, transforms, thresholds, hyperparameters and conditional distribution fitting must be performed inside each training window. The feature panel is a source of candidate measurements, not a pre-approved predictor set.

Known restrictions:
- no full-sample state labels or thresholds;
- no future or not-yet-matured return windows;
- no treating overlapping rolling-RV transitions as clean latent-state transitions;
- no using sparse joint-tail cells as calibrated copula or crash-probability parameters;
- no counting IMOEX/MCFTR or RGBI/RGBITR as independent replications;
- no LLM-generated features or narrative-to-JSON shortcuts.

The conditional candidate must be specified and frozen before its evaluation run. It is compared against the Test 1 winner on identical origins, horizons, future targets and path budgets.

### Test 3 — one audited remediation and one sealed confirmation of the conditional model

After Test 2:
1. Complete the statistical and implementation audit.
2. Identify one dominant failure mechanism, or a tightly coupled set that can be corrected in one batch.
3. Write a remediation note stating the exact method/code/config change and the expected diagnostic effect.
4. Implement one approved remediation batch.
5. Freeze code, features, parameters, origins and scoring before opening the sealed period.
6. Run one final WF confirmation and issue GO / DEAD / UNRESOLVED.

This single retry belongs to the **feature-conditioned model from Test 2**. It is not an extra tuning iteration for plain MBB, the quantile bridge, or every model family in the project. No further tuning of this conditional candidate is allowed after the sealed result.

## 4.1 Test 1 real-data WF implementation

The real-data runner is implemented in:
- `src/generative_agent/research/generator_wf.py`
- `scripts/research/run_generator_wf_test1.py`

Run from the repository root:

```powershell
python scripts/research/run_generator_wf_test1.py
```

Defaults are deliberately frozen to the research plan: 20,000 paths per origin, block length 5, seed 20261229 with deterministic origin-specific derivation, origins every 5 common observations, at least 756 matured historical windows for each target horizon, 1,000 paired bootstrap replicates, and 5/20/60/120/240-session checkpoints.

The runner reads the existing Parquet files through the established EDA loader. It intersects the four selected price series first and then computes returns on the common observation clock, avoiding mismatched source intervals in joint vectors. It records SHA-256 hashes of each input file. No data are refreshed, rewritten or committed.

The last 20% of eligible forecast origins is sealed. At least 240 source observations are purged between development and sealed periods. At each origin, MBB samples only the history available at that origin; empirical bridge target quantiles use only cumulative-return windows fully matured by that origin. The exact same raw MBB paths feed both candidates.

Primary CRPS is standardized by the trailing training-sample standard deviation to make the four domains comparable. Raw CRPS and raw/standardized quantile losses are retained in local per-origin score files. Joint guardrails are standardized Energy Score and Variogram Score. The report also includes randomized PIT summaries, q05/q95 coverage, archive-tail Brier, Kupiec POF only when at least 30 non-overlapping exception clusters exist, effective archive sample size, path autocorrelation, drawdown and cross-asset dependence.

Paired moving-block bootstrap intervals use origin blocks of at least max(4, ceil(horizon / origin_step)); inferential intervals are withheld unless the sample contains at least four such blocks. Primary CRPS additionally reports a 2x-block sensitivity interval. Holm correction is applied to the eight sealed primary marginal-CRPS comparisons.

The generated report is written to `docs/research/GENERATOR_WF_TEST1_REPORT.md`. Per-origin Parquet scores and the origin manifest are written to `data/processed/generator_wf_test1/` and must remain local-only. The report is created only after the owner runs the real-data experiment; no synthetic report is committed.

**Current checkpoint:** runner implementation committed; actual local market-data WF has not yet been run. C0b's 17 focused synthetic regression tests were owner-confirmed green, but that is not evidence of forecast skill.

## 5. Universe, horizons and walk-forward design

### Universe

Primary universe:
- MCFTR;
- RGBITR;
- CNY/RUB;
- RUB gold.

Report each series separately. Joint scores use only origins with all four future observations on the generator's actual common-date clock. Preserve native source-observation clocks for marginal scoring where the data and evaluation harness support it.

IMOEX/MCFTR and RGBI/RGBITR are related representations, not independent replications.

### Horizons

- Primary: 5 and 20 source observations.
- Secondary: 60.
- Exploratory/support-limited: 120 and 240.

All checkpoints must be extracted from the same 240-observation path where available. Do not fit separate unrelated horizon distributions and call them one coherent path process.

### Walk-forward

- Expanding training history; every feature, archive, parameter and target quantile is point-in-time.
- Fixed five-observation forecast-origin cadence.
- Score a target only after its complete horizon has matured.
- Preserve exact origin and target-end timestamps.
- Use the earlier eligible origins for development.
- Reserve the latest 20% of eligible origins as a sealed final period.
- Purge at least 240 source observations between the last development origin and first sealed origin.
- If support is insufficient, report UNRESOLVED. Do not move the split or reduce the purge after viewing results.
- Freeze source data vintage, code/config hashes, path count, block length, seeds, candidate set and scoring definitions before the run.

The frozen market dataset remains read-only. Raw data, generated arrays and runtime CSV/DB files remain local-only.

## 6. Statistical scorecard and control diagnostics

The scorecard is owned by the Research Agent and is frozen before each WF.

### Primary predictive scores

**Marginal CRPS** at horizons 5 and 20 is the primary distribution score. Report every series/horizon cell and an equal-weight summary across the four economic domains. Lower is better.

**Joint Energy Score** and **Variogram Score** at horizons 5 and 20 are structural guardrails. Energy Score measures joint distribution error; Variogram Score is more sensitive to pairwise dependence. Use variogram power 0.5 as primary and 1.0 as sensitivity. Lower is better.

Define skill relative to the selected unconditional baseline:

[
mathrm{Skill}=1-rac{mathrm{Score}_{candidate}}{mathrm{Score}_{baseline}}.
]

Positive skill means the candidate scores better.

### Marginal calibration and tail scores

- Quantile loss at q05/q50/q95, with q25/q75 as supporting diagnostics.
- Empirical coverage of q05/q95 and central intervals.
- Randomized PIT / randomized ranks for finite ensembles.
- Brier score for predeclared tail events using thresholds estimated only from matured history.
- Kupiec POF for lower/upper 5% exception frequency only when effective tail support is adequate.
- Ljung–Box on transformed PIT and tail-exception indicators at predeclared lags 5/10/20, with non-overlap or dependence-aware inference.
- Berkowitz as a joint PIT diagnostic only when sample support and assumptions are adequate.

Fewer than 30 effective exception clusters is support-limited: show counts and intervals, but do not present tail-test non-rejection as evidence of calibration or safety.

### Path and distribution controls

For empirical outcomes and generated paths, report:
- mean, standard deviation, skewness, excess kurtosis and q05/q25/q50/q75/q95;
- ACF of signed, absolute and squared returns;
- non-overlapping block-RMS persistence and volatility clustering;
- left/right tail frequency, severity and clustering;
- cross-asset Pearson/Spearman dependence;
- joint downside frequencies where support permits;
- cumulative-return and pathwise maximum-drawdown distributions;
- horizon aggregation consistency across the same paths.

These diagnostics locate model failure. They are not substitutes for proper predictive scores. Higher moments and sparse tail cells must carry sample-size and uncertainty warnings.

### Statistical inference

- Pair forecasts by origin and use paired moving-block bootstrap uncertainty.
- Primary bootstrap block length is at least the scored horizon; include shorter/longer sensitivity where support permits.
- Use at least 1,000 replicates and record the bootstrap seed.
- Apply Holm correction within the predeclared primary marginal-CRPS family.
- Report raw score differences, relative skill, 95% intervals, origin count, effective support, event counts and exception-cluster counts.
- A provisional minimum practically useful gain is +2% in the equal-weight primary CRPS summary. It is a predeclared operational margin, not a universal statistical constant.

Statistical significance, practical gain, calibration and structural fidelity remain separate decision dimensions.

## 7. GO / DEAD / UNRESOLVED

Verdicts apply to one frozen candidate and declared use.

### GO

All must hold:
1. Numerical, causal and reproducibility invariants pass.
2. On the sealed period, equal-weight primary CRPS skill is at least +2%, with paired 95% block-bootstrap interval entirely above zero after Holm correction.
3. No primary series has a reliable material deterioration.
4. Joint Energy/Variogram scores show no material degradation.
5. Adequately supported calibration and tail diagnostics show no repeated material failure.
6. Path diagnostics show no material temporal, dependence or aggregation contradiction.
7. The result is not driven by one episode, one related representation or one bootstrap block.

GO means eligible as a validated research candidate, not automatic production or Portfolio Agent promotion.

### DEAD

Use only with affirmative evidence:
- a critical causal/contract defect remains;
- predictive scores materially deteriorate with interval support;
- the candidate is practically equivalent to the baseline within the predeclared ±2% margin with adequate support and no compensating calibration/path benefit;
- or repeated material calibration/path failures persist across supported primary horizons.

Non-significance alone is not DEAD.

### UNRESOLVED

Use when:
- intervals cross zero and the practical margin;
- effective support or tail counts are inadequate;
- reasonable block/origin choices change the conclusion;
- marginal scores and joint/path diagnostics materially conflict;
- or the result depends on one episode/related representation.

UNRESOLVED blocks promotion. It does not grant another tuning iteration.

## 8. Separate Path 2 — new statistical model selection

Path 2 opens only if the current MBB/bridge and feature-conditioned route are closed or judged inadequate. It is a separate model-development program with its own frozen candidate set, walk-forward protocol and validation budget.

Candidate ladder:
1. **ARMA-GARCH with Student-t innovations** — interpretable conditional mean/scale baseline.
2. **Filtered Historical Simulation (FHS)** — fit a volatility filter, standardize innovations, resample historical standardized residuals, then re-scale using forecast volatility. This is a new candidate, not the current MBB implementation.
3. **KDE marginals + Student-t copula** — flexible marginal shape with explicit joint dependence.
4. **GARCH + EVT + Vine Copula** — advanced only if threshold stability and effective tail support are defensible.
5. **Scenario trees with copulas and moment matching** — later candidate after daily process and temporal aggregation are established.

Do not implement every candidate at once. Start with the simplest candidate that addresses a failure diagnosed in Tests 1–3. KDE does not solve tail estimation by itself. EVT requires threshold-stability and exceedance-support evidence. Moment matching is a constraint/diagnostic, not proof of realistic paths.

HMM and zero-coupon yield-curve work remain deferred.

## 9. Checkpoints and deliverables

| Checkpoint | Deliverable | Exit condition |
|---|---|---|
| C0a — Existing engine regression | Existing bridge/runner tests | Owner-confirmed green; already recorded |
| C0b — Unconditional MBB control | New function and focused synthetic tests | Owner runs focused tests; numerical invariants pass |
| C1 — Test 1 freeze | Origin map, target archive rules, bridge-vs-plain comparison config | No ambiguity in pairing, targets or leakage |
| C2 — Test 1 audit | Bridge incremental-value report | Select plain MBB or MBB+bridge as unconditional reference |
| C3 — Test 2 freeze/run | Frozen feature-conditioned candidate and development WF | Full scorecard and audit completed |
| C4 — One remediation | Approved change note, focused tests and frozen candidate | Exactly one remediation batch |
| C5 — Sealed confirmation | Final WF report | GO / DEAD / UNRESOLVED |
| C6 — Architecture decision | Close current route or approve Path 2 | Explicit owner checkpoint |

## 10. Explicit non-goals

- No change to the production Probability Input schema or one-JSON boundary.
- No fake or simulated JSON contract for research experiments.
- No data refresh, repair, rewrite or broad re-audit.
- No FHS implementation as part of the current MBB control.
- No HMM, yield-curve feature, LSTM or Transformer in this sequence.
- No portfolio optimization, allocation recommendation or production promotion.
- No repeated tuning after the single conditional-model remediation.
- No claim that synthetic tests validate the owner's local market dataset.

## References

- Politis & Romano (1994), stationary bootstrap.
- Berkowitz (2001), testing density forecasts.
- Kupiec (1995), techniques for verifying VaR.
- Christoffersen (1998), evaluating interval forecasts.
- Gneiting & Raftery (2007), proper scoring rules.
- Diebold & Mariano (1995), comparing predictive accuracy with dependent forecast errors.
- Altun et al. (2018), filtered historical simulation and innovation distributions: https://www.mdpi.com/1911-8074/11/1/7
- He & Zhang (2024), vine-copula scenario-tree generation: https://onlinelibrary.wiley.com/doi/10.1002/for.3112
