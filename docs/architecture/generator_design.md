# Joint Future Generator — Design v0.1

**Status:** approved implementation specification.  
**Purpose:** transform one Probability Input JSON authored by the reasoning layer into coherent joint future paths, evaluate candidate portfolios, and emit an auditable decision report.

## 1. Role and system boundary

The generator is not a research agent, market-analysis agent or standalone Monte Carlo demo. The system learns to calibrate generated futures and use them for defensible portfolio-allocation decisions.

The generator has exactly one external run input: **one validated Probability Input JSON**. It does not accept EDA reports, research artifacts, state snapshots, feature panels, narrative documents or separately supplied research contracts. Research tools inform the reasoning layer; the reasoning layer may use their reports to construct the Probability Input JSON. Research does not create new generator interfaces.

The generator resolves operational resources internally from versioned repository configuration and local runtime stores. Instrument histories and calendars are runtime resources, not caller-supplied inputs. Portfolio state, investability metadata, owner objectives and constraints are also internal resources; their absence blocks portfolio selection rather than creating a second external interface. Compute settings are versioned internal configuration. None of these resources is supplied as a second payload alongside the Probability Input JSON.

The learning loop is:

Research evidence and market observation → reasoning → one Probability Input JSON → joint path generation → portfolio decision → realized future → calibration and error attribution → improved reasoning/generation.

The reasoning layer may read committed reports under `docs/reports/`, including EDA State Tool output. Those reports are evidence for the assistant's reasoning only. They are never opened, parsed or passed by the generator as runtime inputs. The assistant's single forecast JSON is the boundary between reasoning and generation.

Forecast quality and decision quality are measured separately.

## 2. Input, validation and immutable run identity

The only external payload is a Probability Input Contract v0 JSON. The producer/consumer validates:
- schema and pinned contract version;
- immutable forecast ID, timestamps and data cutoff;
- unique instrument/horizon combinations and universe consistency;
- scenario probabilities, recomputing their sum;
- quantile ordering and finite numeric values;
- required horizon coverage and coherent scenario definitions.

The generator must not silently repair malformed input, invent missing probabilities or infer unsupported daily dynamics from marginal quantiles. Invalid payloads fail closed with actionable validation errors.

Each generation run records the input JSON hash, forecast ID, contract version, internally resolved data/config references and hashes, data cutoff, generator version, seed, path count, creation time and status. A run never overwrites a previous run.

The v0 probability contract is a transport skeleton. It does not specify daily transition kernels, duration survival, copula/tail dependence matrices or path-level volatility innovations. The implementation must treat its path engine as an explicit, versioned modelling choice and expose unsupported assumptions.

## 3. Generation architecture

### Stage 1 — Scenario allocation

Allocate paths to scenarios using the scenario probabilities in the supplied JSON. Preserve scenario labels on every path. Scenario-probability uncertainty is epistemic and must not be confused with within-scenario path randomness. Use deterministic allocation or a seeded multinomial draw, record the method and test probability preservation.

### Stage 2 — Conditional joint path engine

Initial implementation candidate: scenario-conditioned multivariate moving-block bootstrap of aligned historical return vectors, with block length selected from a bounded candidate set and reported. Joint vectors are sampled together to retain observed cross-asset alignment and some serial dependence. Only instruments with valid overlapping observations enter the same joint block; independent native histories are not globally truncated.

This bootstrap is an engineering baseline, not a proven model of the future. It cannot generate structural breaks or unseen mechanisms by itself. If support is weak or the requested forecast lies materially outside empirical support, flag model limitations and widen epistemic uncertainty or abstain.

No unbounded search, rejection loop or Python per-path/per-session nested loop is permitted. The hot path must use vectorized NumPy operations and, where profiling justifies it, Numba-compiled kernels. All loops must have explicit finite bounds. Path generation must support chunked execution so peak memory is bounded by a configured memory budget. Estimate allocation size before execution and fail with a clear budget error rather than risking an out-of-memory crash.

### Stage 3 — Forecast-conditioned distribution bridge

Map bootstrap innovations to the marginal distributions specified by the forecast JSON using a monotone quantile bridge. Preserve joint rank structure as far as possible. Record bridge distortion, tail extrapolation and violations of forecast constraints. Do not independently shuffle assets after joint sampling.

The bridge is a numerical approximation. It must have explicit tests for quantile matching, monotonicity, finite outputs and dependence distortion. Do not claim exact preservation of both arbitrary marginals and arbitrary dependence.

### Stage 4 — Volatility and persistence

Conditional volatility scaling or state-duration models may be added only after separate evidence and acceptance tests. Do not assume constant volatility, Gaussian shocks, fixed correlation, or that a scenario lasts for the full horizon. Until transition/duration kernels are supported, disclose the bootstrap's persistence limitations.

### Stage 5 — Path assembly

Produce one joint ensemble up to 240 trading sessions, with 5/20/60/120/240 checkpoints extracted from the same paths. Preserve instrument-specific calendars and close-only versus OHLC-capable semantics. Never fabricate a price observation on a non-session date.

Store paths in chunked, memory-conscious arrays with explicit dtype and shape metadata. Keep compact run metadata and diagnostics separate from potentially large path arrays. Runtime path artifacts and databases stay local and out of Git; compact reports needed for reasoning live under `docs/reports/`.

## 4. Portfolio search

Portfolio state, candidate universe, objectives and constraints are resolved internally from versioned configuration and the local portfolio ledger, not supplied as a second generator input.

All candidate allocations are evaluated on the same generated path IDs (common random numbers), so differences are not dominated by independent Monte Carlo noise. Candidate set includes current allocation, cash/reserve, feasible single exposures and constrained combinations. Search must not be anchored to the current allocation.

For each candidate, compute pathwise:
- cumulative return and annualized growth at each horizon;
- maximum drawdown and drawdown duration/recovery time;
- volatility, downside deviation and tail loss;
- CVaR/expected shortfall at declared confidence levels;
- probability of violating owner-defined MDD and other constraints;
- turnover and explicit costs when reliable inputs exist.

The optimizer first applies hard risk constraints, then compares feasible candidates on owner objectives. If none pass, return infeasible/abstain; do not relax constraints silently. Forecast uncertainty is propagated across plausible model/parameter/scenario representations, not hidden inside one narrow Monte Carlo interval.

Portfolio evaluation must also be vectorized or chunked. Avoid Python loops over every path and every day in hot calculations. Bound candidate count and expose a compute budget.

## 5. Mandatory Decision Report

A run is not decision-ready unless it emits a machine-readable JSON report and a human-readable Markdown report.

### A. Run and evidence status
- forecast vintage, cutoff, generator/config versions, seed, path count;
- data readiness by instrument, native history window and stale/missingness warnings;
- READY / DEGRADED / BLOCKED / ABSTAIN status and reasons;
- estimated and actual runtime/memory footprint.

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

Human-readable reports required by the reasoning layer are committed under `docs/reports/`; schemas and examples live under `schemas/` and `examples/`; working forecast JSONs live under `workbench/probability_inputs/`. Large run outputs, raw data, caches and temporary artifacts remain local-only under ignored runtime paths.

## 6. Calibration and error attribution

At each 5-session review cadence, compare matured forecast checkpoints and generated-path distributions with realized outcomes. Score marginals with proper scores (CRPS/quantile score/Brier as appropriate), multivariate distributions with energy/variogram scores when the required path samples exist, and path properties with coverage, tail, dependence, volatility and duration diagnostics.

Attribute error separately to reasoning/evidence synthesis, scenario probability, marginal return distribution, daily transition and volatility dynamics, cross-asset dependence and joint tails, path assembly/bridge distortion, and portfolio candidate search/objective implementation.

No objective metric such as CAGR or MDD is used as a forecasting label. A material methodology change requires evidence, a recorded proposal and owner approval.

## 7. Acceptance gates before decision use

1. Contract mapping from v0 scenarios/quantiles to generation constraints is explicit and testable.
2. Joint resampling preserves cross-sectional alignment and has no look-ahead.
3. Forecast quantile constraints are met within declared tolerance or the run is blocked.
4. Synthetic recovery tests cover independent, correlated, heavy-tail and regime-shift cases.
5. Generated paths pass marginal, temporal, cross-asset and tail diagnostics.
6. Portfolio metrics are reproducible from saved path artifacts and candidate definitions.
7. Runtime and peak-memory benchmarks pass configured budgets at representative path counts.
8. Decision Report is complete and machine/human readable.
9. Calibration can trace each realized outcome to its exact forecast and generation vintage.

## 8. Implementation status

The first executable generation runner validates the v0 JSON, enforces the forecast `as_of` cutoff on internal price history, constructs joint returns only on actual common source dates, and writes chunked/memory-budgeted path arrays plus run metadata. It does not yet implement portfolio search or resolve the owner's internal objective/constraint set. Its current decision status is therefore always `ABSTAIN`; generated paths must not be presented as an allocation recommendation. The full portfolio-search and Decision Report acceptance gates below remain open.

## 9. Implementation policy

Use NumPy for bulk array operations. Numba is an optional acceleration dependency for profiled kernels, not a blanket requirement or substitute for vectorization. Benchmark before and after compilation; avoid JIT overhead on small jobs. Use deterministic seeds, bounded loops, chunked path batches and preflight memory estimates. Tests must cover numerical correctness, reproducibility, memory-budget enforcement and runtime scaling on synthetic data.

The generator is a working instrument, not a demonstration notebook. A long local-data run is allowed only after fast synthetic smoke tests and a short benchmark pass.
