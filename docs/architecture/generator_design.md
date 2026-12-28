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

## 4. Interim portfolio candidate evaluation

The working input is Probability Input v1. In addition to forecast scenarios, it carries an explicit list of candidate portfolios supplied by the reasoning layer. Each candidate is a named weight map over the forecast universe.

This stage evaluates only the supplied candidates. It does not search for weights, generate a candidate grid, optimize an objective, apply owner constraints, or select a portfolio. Candidate construction and the decision remain with the reasoning agent. The current portfolio is not an optimization anchor and is not required as an input to this stage.

A fixed comparison baseline is always evaluated: 25% MCFTR, 25% RGBITR, 25% CNY/RUB and 25% GLD/RUB. All four series must be present in a v1 universe. Candidate weights are finite, non-negative, sum to one and refer only to series in that universe.

For this interim implementation, portfolio weights are maintained through daily rebalancing. Every candidate and the baseline use the same generated path IDs. At each requested horizon, report:
- Profit: median terminal cumulative return across paths.
- DD: median pathwise maximum drawdown.
- Vol: median annualized realized daily volatility (daily standard deviation multiplied by sqrt(252)).
- EV: mean terminal cumulative return across paths.
- Aggregate portfolio terminal-return quantiles q05/q25/q50/q75/q95 and signed pathwise-MDD quantiles q05/q50/q95.
- Scenario-conditioned portfolio EV, terminal-return q05/q50/q95 and signed pathwise-MDD q05/q50/q95, with scenario probability and path count. Conditional statistics must be computed from paths carrying that scenario label; they must not be inferred from marginal instrument quantiles.

These accounting conventions are explicit interim mechanics, not an endorsed portfolio policy or an optimizer specification. Future quantitative search is a separate research problem and is not implemented here.

## 5. Generator Decision Report

The Markdown report is the compact decision artifact read by the reasoning agent and owner. It is not a technical execution log.

It contains:
- Portfolio outcomes for every JSON candidate and the fixed baseline at every supplied horizon: Profit, DD, Vol and EV.
- Aggregate portfolio path-risk distributions: terminal-return q05/q25/q50/q75/q95; signed pathwise maximum-drawdown q05/q50/q95; annualized volatility q50/q95.
- Scenario-conditioned portfolio distributions: EV, terminal-return q05/q50/q95 and signed pathwise maximum-drawdown q05/q50/q95, together with scenario probability and generated path count.
- Generated cumulative-return distributions by instrument and horizon: EV and q05/q50/q95.
- The strongest pairwise correlations of generated cumulative returns at each horizon.
- Scenario probabilities and generated path counts.
- One concise support/limitations section covering aligned historical support and known bootstrap/quantile-bridge limitations.

Portfolio return and drawdown quantiles are calculated pathwise from the same joint generated paths using the interim daily-rebalanced accounting convention. Aggregate quantiles describe the scenario mixture; conditional quantiles describe only paths assigned to the named scenario. MDD quantiles are signed, so q05 is the adverse drawdown tail. These are generated-distribution diagnostics, not calibrated risk guarantees.

The report-only rebuild command can reconstruct the decision report from the exact forecast JSON, saved run_log.json, joint_paths.npy and scenario_labels.npy. It verifies the forecast hash and does not read market data or regenerate paths. Execution details such as seed, memory estimate, output paths, array shape and hashes stay in local run_log.json. Large path arrays remain local. The report is evidence for the reasoning agent; it does not itself recommend or select a portfolio.

The current candidate evaluator still compares static weight maps under daily rebalancing. It does not simulate time-varying entry schedules, scenario-triggered additions/reductions or risk-targeted dynamic policies. Those require a separately specified and tested pathwise policy evaluator; the reasoning agent must not imply that such strategies were quantitatively backtested by this report.

## 6. Calibration and error attribution

At each 5-session review cadence, compare matured forecast checkpoints and generated-path distributions with realized outcomes. Score marginals with proper scores (CRPS/quantile score/Brier as appropriate), multivariate distributions with energy/variogram scores when the required path samples exist, and path properties with coverage, tail, dependence, volatility and duration diagnostics.

Attribute error separately to reasoning/evidence synthesis, scenario probability, marginal return distribution, daily transition and volatility dynamics, cross-asset dependence and joint tails, path assembly/bridge distortion, and portfolio candidate search/objective implementation.

No objective metric such as CAGR or MDD is used as a forecasting label. A material methodology change requires evidence, a recorded proposal and owner approval.

## 7. Acceptance gates before decision use

1. Contract mapping from versioned scenario/quantile inputs to generation constraints is explicit and testable.
2. Joint resampling preserves cross-sectional alignment and has no look-ahead.
3. Forecast quantile constraints are met within declared tolerance or the run is blocked.
4. Synthetic recovery tests cover independent, correlated, heavy-tail and regime-shift cases.
5. Generated paths pass marginal, temporal, cross-asset and tail diagnostics.
6. Interim portfolio metrics are reproducible from saved path artifacts and v1 candidate definitions.
7. Runtime and peak-memory benchmarks pass configured budgets at representative path counts.
8. The human-readable Decision Report is complete and contains the evidence required by the reasoning agent.
9. Calibration can trace each realized outcome to its exact forecast and generation vintage.

## 8. Implementation status

The first executable generation runner validates the versioned Probability Input JSON (v0 forecast-only or v1 with portfolio candidates), enforces the forecast `as_of` cutoff on internal price history, constructs joint returns only on actual common source dates, and writes chunked/memory-budgeted path arrays plus run metadata. v1 evaluates the explicitly supplied portfolio candidates and fixed baseline, but does not implement portfolio search or select an allocation. The reasoning agent makes the decision from the compact Decision Report. v0 remains forecast-only compatibility.

## 9. Implementation policy

Use NumPy for bulk array operations. Numba is an optional acceleration dependency for profiled kernels, not a blanket requirement or substitute for vectorization. Benchmark before and after compilation; avoid JIT overhead on small jobs. Use deterministic seeds, bounded loops, chunked path batches and preflight memory estimates. Tests must cover numerical correctness, reproducibility, memory-budget enforcement and runtime scaling on synthetic data.

The generator is a working instrument, not a demonstration notebook. A long local-data run is allowed only after fast synthetic smoke tests and a short benchmark pass.
