# Joint Future Generator — Design v0.1

**Status:** design specification; implementation not started.  
**Purpose:** convert one validated forecast vintage into a coherent ensemble of multivariate future paths, evaluate candidate portfolios on that ensemble, and emit a decision report that can be audited without manually inspecting every path.

## 1. Role in the system

The generator is not a research agent and not a standalone Monte Carlo demo. The system's operating objective is to learn to calibrate generated futures and use those futures to make defensible portfolio-allocation decisions. Research, statistics and model experiments are supporting instruments.

The learning loop is:

Forecast vintage → Joint path generation → Portfolio decision → Realized future → Calibration and error attribution → Improved next vintage.

Forecast quality and decision quality are measured separately. A well-calibrated forecast can still produce a poor allocation if the optimizer is defective; a good realized allocation can occur by luck despite a bad forecast.

## 2. Inputs and immutable run identity

Required inputs:
- validated Probability Input Contract version and immutable forecast ID;
- point-in-time instrument price histories and per-instrument calendars;
- generator configuration and version;
- portfolio objective/constraint version;
- candidate universe and investability metadata;
- random seed(s), path count and compute budget.

Every generation run records input hashes/references, data cutoff, forecast ID, contract version, generator version, configuration, seed, creation time and status. A run never overwrites a previous run.

The v0 probability contract is a transport skeleton. It does not specify daily transition kernels, duration survival, copula/tail dependence matrices or path-level volatility innovations. The generator must reject unsupported claims rather than infer those objects from marginal quantiles.

## 3. Generation architecture

### Stage 1 — Scenario allocation

Draw a scenario identity using the forecast vintage's scenario probabilities. Preserve scenario labels on every generated path. Scenario probability uncertainty is epistemic and must not be confused with within-scenario path randomness.

### Stage 2 — Conditional path engine

Initial candidate: scenario-conditioned multivariate moving-block bootstrap of historical standardized residual vectors, with block length selected and reported from a bounded candidate set. Resampling vectors jointly preserves observed cross-asset co-movement and some serial dependence. Sampling is conditional on a compatible historical state/regime only when the state classifier has passed walk-forward validation.

The bootstrap is not presumed to extrapolate structural breaks or unseen tail mechanisms. Where no comparable historical support exists, the path is marked model-limited and epistemic uncertainty is widened or the run abstains.

### Stage 3 — Distribution bridge

Map raw bootstrap innovations to forecast-conditioned marginal distributions using a monotone quantile bridge. Preserve rank structure where possible. Record bridge distortion, tail extrapolation and any violations of the forecast's quantile constraints. Do not independently shuffle each asset after the joint draw.

### Stage 4 — Volatility and persistence

A future implementation may use conditional volatility scaling and state-duration models, but only after explicit validation. Do not assume constant volatility, Gaussian shocks, fixed correlation, or that a scenario lasts for the full horizon. Until duration and transition kernels are supported, disclose the bootstrap's persistence limitations.

### Stage 5 — Path assembly

Produce one joint path ensemble up to 240 trading sessions, with checkpoints at 5/20/60/120/240 sessions on the same paths. Preserve instrument-specific calendars and close-only versus OHLC-capable semantics. Never fabricate a price observation on a non-session date.

## 4. Portfolio search

All candidate allocations are evaluated on the same generated path IDs (common random numbers), so differences between candidates are not dominated by independent Monte Carlo noise. Candidate set includes current allocation, cash/reserve, feasible single exposures and constrained combinations. The search must not be anchored to the current allocation.

For each candidate, compute pathwise:
- cumulative return and annualized growth at each horizon;
- maximum drawdown and drawdown duration/recovery time;
- volatility, downside deviation and tail loss;
- CVaR/expected shortfall at declared confidence levels;
- probability of violating owner-defined MDD and other constraints;
- turnover and explicit costs when reliable inputs exist.

The optimizer first applies hard risk constraints, then compares feasible candidates on owner objectives. If none pass, return infeasible/abstain; do not relax constraints silently. Forecast uncertainty is propagated across plausible model/parameter/scenario representations, not hidden inside one narrow Monte Carlo interval.

## 5. Mandatory Decision Report

A run is not decision-ready unless it emits a machine-readable JSON report and a human-readable Markdown report.

### A. Run and evidence status
- forecast vintage, cutoff, generator/config versions, seed, path count;
- data readiness by instrument, native history window and stale/missingness warnings;
- READY / DEGRADED / BLOCKED / ABSTAIN status and reasons.

### B. Forecast and scenario view
- scenario probabilities and epistemic ranges where available;
- asset/horizon return distributions and event probabilities;
- marginal calibration history and limitations;
- explicit separation of aleatory dispersion and epistemic model uncertainty.

### C. Generated-future diagnostics
- quantile coverage and distributional fit against forecast constraints;
- volatility clustering, autocorrelation and block-length sensitivity;
- cross-asset dependence and joint-tail frequencies;
- tail severity, path continuity, drawdown and recovery distributions;
- quantile-bridge distortion and extrapolation flags;
- Monte Carlo standard errors, effective sample sizes and seed sensitivity.

### D. Portfolio decision comparison
For each candidate: horizon return distributions, CAGR, median and quantile MDD, CVaR, Sharpe distribution, probability of constraint violation, turnover/cost assumptions and robustness across epistemic model variants. Candidate metrics must be computed on identical path IDs.

### E. Recommendation and abstention
- selected allocation and delta from current weights;
- strongest alternatives and why they lose;
- binding risk constraints and risk/return trade-off;
- assumptions that would invalidate the choice;
- confidence/robustness range and explicit abstention reasons.

### F. Human inspection
Show representative median, adverse-tail and favorable-tail paths, selected joint stress cases and summary plots. Do not require manual review of all paths. The report must link every displayed statistic to run IDs and reproducible calculations.

## 6. Calibration and error attribution

At each 5-session review cadence, compare matured forecast checkpoints and generated-path distributions with realized outcomes. Score marginals with proper scores (CRPS/quantile score/Brier as appropriate), multivariate distributions with energy/variogram scores when the required path samples exist, and path properties with coverage, tail, dependence, volatility and duration diagnostics.

Attribute error separately to world-state/evidence snapshot, scenario probability, marginal return distribution, daily transition and volatility dynamics, cross-asset dependence and joint tails, path assembly/bridge distortion, and portfolio candidate search/objective implementation.

No objective metric such as CAGR or MDD is used as a forecasting label. A material methodology change requires evidence, a recorded proposal and owner approval.

## 7. Acceptance gates before implementation

1. Contract mapping from v0 quantiles/scenarios to generation constraints is explicit and testable.
2. Joint resampling preserves cross-sectional alignment and has no look-ahead.
3. Forecast quantile constraints are met within declared tolerance or the run is blocked.
4. Synthetic recovery tests cover independent, correlated, heavy-tail and regime-shift cases.
5. Generated paths pass marginal, temporal, cross-asset and tail diagnostics.
6. Portfolio metrics are reproducible from saved path artifacts and candidate definitions.
7. Decision Report is complete and machine/human readable.
8. Calibration can trace each realized outcome to its exact forecast and generation vintage.

Only after these gates should generator implementation begin. No generator code is included in this design checkpoint.
