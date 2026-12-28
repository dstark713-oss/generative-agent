# System Design

**Status:** architecture draft v0.2  
**Date:** 2026-12-28

## 1. Purpose and primary objective

Generative Agent is a probabilistic future-generation and portfolio decision-support system. Its primary objective is to learn to calibrate coherent joint generations of possible futures and use those generations to make defensible portfolio-allocation decisions.

It is not a point-price predictor, LLM wrapper around Monte Carlo, Quant-rank executor, broker or trading bot. Research, statistics and model experiments are supporting instruments. The product loop is:

Evidence → Forecast vintage → Joint future paths → Portfolio decision → Realized future → Calibration and error attribution → Improved generation.

Forecast calibration and portfolio-decision quality are evaluated separately.

## 2. Immutable vintages

The system preserves three linked immutable records:
- Forecast vintage: what future distributions/states were asserted, using which evidence, cutoff, assumptions and contract.
- Generation vintage: which generator/configuration/seed/path ensemble transformed that forecast into future trajectories.
- Decision vintage: which candidate allocations, objectives, constraints and report produced the recommendation.

No vintage is overwritten after outcomes become known. Every result is traceable to its input vintage and code/configuration version.

## 3. Architecture

1. Data Foundation: instrument identity, native histories, calendars, point-in-time timestamps and source provenance.
2. Evidence & World Representation: dated macro-financial state, evidence quality and unknowns.
3. Probabilistic Forecasting: scenario/event/return distributions with explicit aleatory and epistemic uncertainty.
4. Joint Path Generation: dependent multivariate trajectories consistent with the forecast vintage.
5. Portfolio Search: candidate allocation evaluation on common generated path IDs.
6. Decision Reporting: mandatory human- and machine-readable report, recommendation and abstention.
7. Calibration & Learning: compare forecast and generation distributions to realized outcomes; attribute errors by layer.
8. Governance & Orchestration: versioning, provenance, approvals and run reproducibility.

The reasoning layer may synthesize and challenge evidence, including reports from optional research tools. The Joint Future Generator accepts exactly one external run input: a validated Probability Input JSON authored by the reasoning layer. Research reports and state snapshots are not additional generator inputs. Numerical probabilities and path properties must be supported by empirical or validated model outputs. Python/statistical components provide reproducible constraints.

## 4. End-to-end lifecycle

1. Check readiness of existing point-in-time inputs. Frozen data is not re-audited or refreshed for every new hypothesis.
2. Build the dated world/evidence snapshot.
3. Construct and validate an immutable forecast contract.
4. Generate one coherent joint path ensemble to 240 trading sessions, with 5/20/60/120/240 checkpoints on the same paths.
5. Audit marginal distributions, volatility, temporal dependence, cross-asset dependence, joint tails, path continuity and Monte Carlo error.
6. Evaluate candidate allocations on the same path IDs; apply hard risk constraints before return objectives.
7. Emit the mandatory Decision Report, including alternatives, binding constraints, uncertainty and abstention conditions.
8. Record the owner's dated target-weight events and reconstruct portfolio NAV from local price histories.
9. At the five-session calibration cadence, score matured forecasts and generated paths against realized outcomes.
10. Attribute errors to evidence/state, scenario probabilities, marginal distributions, path dynamics, dependence/tails, bridge/assembly or portfolio optimization. Propose targeted changes; do not silently self-modify methodology.

## 5. Portfolio ledger and history semantics

The owner supplies dated target weights. The agent records immutable allocation events and reconstructs holdings/NAV from native instrument close series. Initial capital and base currency are set once. Deposits/withdrawals are separate cash-flow events. The owner is not asked to supply an already-computed daily NAV or returns history.

Each instrument retains its own available history. Portfolio/benchmark comparisons intersect only the portfolio window with the single benchmark under comparison. A late-starting instrument cannot truncate unrelated series. Synthetic multi-leg benchmarks use only their own constituent intersection and are reported separately.

Missing prices are never silently interpolated. Any explicitly permitted stale mark carries an age and appears in the report; inability to establish an initial price blocks valuation.

## 6. Forecast and generation uncertainty

Aleatory uncertainty is path dispersion conditional on a model/state. Epistemic uncertainty covers model form, parameters, state, evidence and structural change. More paths reduce Monte Carlo error only. Model-variant dispersion and unsupported tail extrapolation must remain visible.

The current Probability Input Contract v0 is a transport skeleton. It does not specify daily transition kernels, duration survival, copula/tail dependence matrices or path-level volatility innovations. These require explicit design and acceptance tests before implementation.

## 7. Portfolio objectives

Owner objectives and constraints belong to portfolio selection, not forecast training. Risk constraints take priority. If no candidate satisfies hard constraints, the system reports infeasibility or abstains rather than silently relaxing constraints. CAGR, MDD and Sharpe are never used as forecasting labels.

## 8. Calibration

At the five-trading-session review cadence, score matured forecast checkpoints with proper distributional/event scores. Where full path ensembles are retained, evaluate multivariate distribution and path properties: energy/variogram scores, marginal coverage, volatility clustering, serial dependence, joint-tail frequency/severity, drawdown and recovery dynamics.

Error attribution separates world-state/evidence, scenario probability, marginal distribution, daily path dynamics and volatility, cross-asset dependence and joint tails, path bridge/assembly, and portfolio search/objective implementation.

A good allocation outcome does not prove a calibrated forecast; a calibrated forecast does not guarantee a good optimizer.

## 9. Data and governance

- Native histories remain independent; no global common-start truncation.
- Raw market data and local runtime artifacts stay out of Git.
- The dataset is frozen. A new hypothesis does not trigger refresh or audit.
- New sources/instruments or confirmed material defects require a narrowly scoped impact assessment and explicit owner authorization before mutation.
- No broker connection, orders or live trading.
- All repository work defaults to main; no branches/worktrees/PRs without owner approval.

## 10. Generator and research-tool references

See [generator_design.md](generator_design.md) for the approved v0.1 generator specification, including the JSON-only external interface, scenario-conditioned joint resampling, forecast-conditioned distribution bridge, common-path portfolio search, mandatory Decision Report and runtime/memory acceptance gates.

Research tools are optional reasoning instruments. Their human-readable reports are stored under `docs/reports/`; they do not feed the generator directly. Working forecast JSON vintages are stored under `workbench/probability_inputs/`.
