# System Design

**Status:** architecture draft v0.1  
**Date:** 2026-12-26  
**Scope:** system-level design only. No forecasting or simulation implementation is specified here.

## 1. Purpose

Generative Agent is a research and decision-support system for constructing, evaluating and calibrating probabilistic representations of possible future financial-market paths.

It is not:
- a point-price prediction service;
- an LLM wrapper around a Monte Carlo script;
- a Quant-rank executor;
- a broker, trading bot or execution system;
- a claim that fluent reasoning produces calibrated probabilities.

The system must turn time-stamped evidence about the economy and markets into explicit distributions over future states and instrument paths, generate coherent joint trajectories, explore portfolio allocations against owner-defined objectives, and measure forecast quality against subsequent observations.

The primary research object is the **forecast vintage**: an immutable, time-stamped record of what the system believed could happen, why, under which assumptions, with what uncertainty, and using only information available at that time.

## 2. Design objectives

1. **Evidence before probability.** Probabilities must be supported by empirical base rates, historical analogues, fitted statistical models, causal mechanisms, current evidence and explicit assumptions. The LLM may synthesize and challenge these sources; it must not invent numerical confidence.
2. **World before ticker.** Represent the macro-financial environment and its transmission mechanisms before translating them into instrument-level distributions.
3. **Joint coherence.** Forecasts for assets must be generated as a dependent system. Independent per-ticker simulations are not an acceptable portfolio model.
4. **Uncertainty decomposition.** Keep aleatory uncertainty separate from epistemic uncertainty.
5. **Point-in-time integrity.** Every input, source, transformation and forecast must preserve availability time and vintage. No look-ahead leakage.
6. **Market-agnostic architecture.** The first implementation covers Russian market aggregates, but instrument identity, data adapters, forecasting and portfolio logic must not be hard-wired to Russia or to a fixed ticker list.
7. **Forecast learning, not objective gaming.** Calibration evaluates predictive distributions against realized outcomes. CAGR, MDD and Sharpe are owner objectives for comparing allocations, not labels used to train the forecasting layer.
8. **Auditable autonomy.** The agent may research and propose; material methodological changes require evidence and owner approval. No live execution.
9. **Graceful uncertainty.** Missing evidence, stale inputs, incompatible calendars or weak calibration must reduce the scope and confidence of outputs, not be hidden by imputation or confident prose.

## 3. System boundary and actors

### Owner
Defines investment objectives, constraints, risk tolerance and approval boundaries; reviews material methodology changes and allocation recommendations; controls any external capital and execution.

### Generative Agent
Owns the research-to-forecast-to-allocation-analysis cycle. It may retrieve public information, construct evidence records, form probabilistic forecasts, invoke the path generator, evaluate portfolios and initiate forecast diagnostics.

### External sources
Market-data providers, official statistics, central banks, government sources, issuer disclosures and other documented sources. Source reliability, publication time, revision policy and licensing are recorded.

### Quant research inputs
Quant signals and rankings are optional evidence and candidate-discovery inputs. A rank is not a probability, expected return or binding universe constraint. The agent must retain the ability to identify relevant states and instruments outside the current Quant selection.

### Explicit exclusions
No broker connection, order submission, account mutation or automatic portfolio execution. The frozen `pipeline` repository is a knowledge archive, not a runtime dependency.

## 4. Conceptual architecture

The system is divided into the following logical layers. These are responsibility boundaries, not a requirement to create one Python package per box.

| Layer | Responsibility | Primary output |
|---|---|---|
| 1. Data Foundation | Ingest, identify, timestamp, version and validate observations | Point-in-time data store and source registry |
| 2. Evidence & World Representation | Build a dated view of the macro-financial environment; track evidence quality and unknowns | World-state snapshot |
| 3. Causal & Dependency Research | Represent transmission channels, lags, conditional relationships and structural breaks | Dependency map and supported mechanisms |
| 4. Probabilistic Forecasting | Estimate scenario, event, severity, persistence, recovery and return distributions | Forecast contract / forecast vintage |
| 5. Joint Path Generation | Generate dependent multivariate paths consistent with forecast constraints | Path ensemble and diagnostics |
| 6. Portfolio Search | Evaluate broad allocation candidates across generated paths | Allocation frontier and candidate comparison |
| 7. Calibration & Learning | Compare forecast vintages with realized outcomes; diagnose failure modes | Calibration report and improvement proposals |
| 8. Governance & Orchestration | Enforce lifecycle, provenance, approvals, reproducibility and audit trail | Run manifest and decision record |

The LLM is principally a reasoning and synthesis component in layers 2–4 and 7–8. Statistical estimators and the path generator provide quantitative constraints and reproducible calculations. Neither the LLM nor Python is the system's sole source of truth.

## 5. End-to-end lifecycle

1. **Refresh inputs.** Update market series and macro/issuer data; preserve source timestamps, publication times, revisions and availability.
2. **Validate readiness.** Check instrument identity, freshness against instrument-specific calendars, schema, gaps, revisions and point-in-time availability. Mark each input as usable, degraded or unavailable.
3. **Build the world snapshot.** Summarize current conditions, relevant changes, evidence strength, conflicting observations and unresolved unknowns.
4. **Map transmission.** Identify plausible mechanisms and dependencies that could affect instruments. Separate observed relationships from causal claims and untested assumptions.
5. **Construct forecast distributions.** Form base, favorable, adverse and tail states where supported. Estimate probabilities and conditional severity from evidence and empirical/model-based references. Include timing, persistence, scope and recovery where relevant.
6. **Validate the forecast contract.** Enforce schema, units, horizon, probability coherence, source references, assumptions, uncertainty decomposition and consistency constraints. Reject incomplete or contradictory contracts.
7. **Generate joint paths.** Produce one coherent 240-trading-session multivariate path ensemble. Preserve the requested checkpoints at 5, 20, 60, 120 and 240 sessions.
8. **Audit generated paths.** Test marginal and joint distributions, event frequencies, dependence, tails, path continuity, OHLC validity and simulation error. Report epistemic uncertainty separately.
9. **Explore portfolio space.** Evaluate cash/reserve, individual exposures and combinations without anchoring to the current allocation. Apply owner objectives and risk constraints to generated outcomes.
10. **Publish a decision-support report.** Show the recommended candidate, alternatives, trade-offs, binding constraints, uncertainty and reasons to abstain. No orders are sent.
11. **Store the forecast vintage.** Persist inputs, source snapshots, contract, model/config versions, random seeds, generated-run metadata and outputs.
12. **Calibrate after five trading sessions.** Score the relevant forecast checkpoints against realized observations. If errors breach pre-defined diagnostic criteria, investigate and propose targeted changes; do not silently self-modify the methodology.

## 6. Forecast representation

The forecasting layer must not collapse the future into a single expected-return number or a small set of deterministic narratives.

At minimum, a forecast vintage should represent:

- **World states:** coherent macro-financial states and transition conditions.
- **Scenario families:** base/continuity, favorable, adverse and tail states, only where evidence supports them.
- **Event distributions:** probability, time window, scope, conditional severity and persistence for material events.
- **Instrument distributions:** horizon-specific return and price-level distributions, with OHLC treatment appropriate to the data class.
- **Dependence:** conditional relationships, common drivers, correlations/dependence uncertainty and joint-tail behaviour.
- **Recovery dynamics:** where a shock can persist, mean-revert or structurally alter the path.
- **Uncertainty:** aleatory dispersion conditional on a model and epistemic uncertainty across models, parameters, evidence and possible structural change.
- **Evidence trace:** source IDs, publication/availability timestamps, empirical references, model outputs, assumptions and unresolved conflicts.

A probability is not accepted merely because the LLM emits a number. The contract must identify the empirical or model-based basis for that number and expose when the basis is weak.

## 7. Horizon and path conventions

- One forecast run covers a maximum path length of **240 trading sessions**.
- Required evaluation checkpoints: **5 / 20 / 60 / 120 / 240 trading sessions**.
- These are checkpoints on the same path ensemble, not five unrelated forecasts.
- The system must not silently equate calendar days with trading sessions.
- Instrument-specific calendars and publication conventions govern alignment.
- The initial research history target is at least 10 years, with 15 years preferred where source quality permits. Actual history length is instrument-specific; do not fabricate depth by splicing proxies.

## 8. Uncertainty model

Two uncertainty classes must remain separately observable:

### Aleatory uncertainty
Variability of future outcomes conditional on a specified model/state. Increasing the number of simulated paths can reduce Monte Carlo estimation error for this component.

### Epistemic uncertainty
Uncertainty about the model form, parameters, causal structure, current state, source quality, structural stability and missing information. More Monte Carlo paths do not remove it.

The system should use multiple plausible model/parameter/state representations where feasible and report the dispersion between them. Where it cannot, it must explicitly state the limitation rather than presenting a narrow interval as total uncertainty.

## 9. Portfolio objectives and separation of concerns

The owner-defined objectives currently include:
- CAGR at least 30%;
- ordinary working-regime MDD below 25%;
- classified left-tail MDD below 35%;
- Sharpe ratio above 1, using daily returns, zero risk-free rate and annualization by sqrt(252);
- dynamic MDD tolerance that may range from approximately -15% in an extremely adverse regime to -30% in an extremely favorable regime.

Risk constraints take priority over return objectives. If the objectives are mutually infeasible under the generated evidence, the system must report infeasibility rather than manufacture a compliant allocation.

These objectives belong to portfolio evaluation and selection. They must not be used as shortcuts to train or tune forecast distributions. Forecast calibration asks whether predicted distributions match realized outcomes.

The current owner-approved portfolio is historical context only. It is not a prior, anchor or restriction on the search space.

## 10. Calibration and improvement loop

Every five trading sessions:
1. retrieve the forecast vintage due for evaluation;
2. align realized observations using the correct instrument calendar and point-in-time rules;
3. score distributions and events with appropriate proper scoring rules and calibration diagnostics;
4. compare errors by instrument, horizon, event class, regime and model version;
5. distinguish data errors, state-estimation errors, model misspecification, parameter drift, structural breaks and simulation defects;
6. create a documented diagnostic proposal when a material failure is found;
7. require evidence and owner approval before material changes to methodology, model architecture or objective interpretation.

The system must preserve old forecasts and old model versions. A new model must not rewrite the historical record to make its own performance appear better.

## 11. Research universe and initial coverage

Initial Data Foundation coverage:
- IMOEX and MCFTR;
- GLDRUB_TOM;
- CNYRUB_TOM;
- RGBI and RGBITR.

These are six research series, not the complete model universe and not all necessarily investable. MCFTR and RGBITR are close-only in the current data and must not be treated as intraday OHLC range sources. Futures proxies are deferred until a concrete basis, roll, liquidity or volume hypothesis justifies them.

The architecture must later accommodate US equity aggregates (including Nasdaq and S&P 500), selected sectors, issuers, ETFs, futures and other instruments through typed adapters and metadata. No hard-coded six-instrument ceiling.

## 12. Storage and reproducibility

Every material run should be reproducible from immutable references to:
- raw/source data vintages and retrieval metadata;
- instrument and calendar metadata versions;
- world-state and evidence snapshots;
- forecast contract and prompt/template version;
- statistical model and parameter versions;
- generator configuration and random seeds;
- portfolio candidate definitions and objective version;
- output reports, diagnostics and approval records.

Raw market/vendor data remains local unless redistribution rights are established. Git stores code, schemas, metadata, documentation and permitted research artifacts, not restricted raw datasets.

## 13. Failure and abstention behaviour

The system must be able to return:
- **READY** — required inputs and validations pass;
- **DEGRADED** — limited analysis is possible, with explicit restrictions;
- **BLOCKED** — critical data, provenance, schema or consistency requirements fail;
- **ABSTAIN** — evidence or calibration is insufficient for a defensible forecast or allocation comparison.

Missing data is not zero. Unknown is not neutral. A blocked or abstaining system is preferable to a fabricated forecast.

## 14. Decisions still open

The following are deliberately not frozen by this draft:

1. Exact formal schema and versioning strategy for the world-state snapshot and forecast contract.
2. Required evidence hierarchy and source-quality scoring.
3. Method for deriving empirical base rates and historical analogues without look-ahead or selection bias.
4. Representation of scenario probabilities when scenarios overlap or are conditional.
5. Model ensemble and epistemic uncertainty aggregation method.
6. Joint dependence architecture and tail-dependence representation.
7. OHLC generation rules for range-bearing series versus close-only indices.
8. Exact calibration metrics, diagnostic thresholds and escalation policy.
9. Portfolio search algorithm, constraints and treatment of path-dependent costs, liquidity and derivatives.
10. Calendar service and point-in-time data availability model.
11. Runtime orchestration, scheduling and compute budget.

These questions should be resolved in design documents and ADRs before they become implicit assumptions in code.

## 15. Non-goals for the current phase

- Do not implement the simulation engine yet.
- Do not begin with a single asset-specific trading hypothesis.
- Do not select an ML architecture because it is fashionable.
- Do not treat Quant rank as probability or as the full state space.
- Do not force all instruments into identical OHLC semantics.
- Do not certify portfolio MDD compliance without the required joint stress, exposure, liquidity and path evidence.
- Do not connect broker execution.
