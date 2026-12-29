# Probability Input Contract

## Status

**v0 is the first versioned forecast-only contract. v1 adds interim portfolio candidates without changing v0.** Schemas: `schemas/probability_input/v0.schema.json` and `schemas/probability_input/v1.schema.json`; examples: `examples/probability_input/v0.example.json` and `examples/probability_input/v1.example.json`.

## Purpose and system boundary

The contract carries one coherent forecast vintage authored by the reasoning layer into the Joint Future Generator. **One validated Probability Input JSON is the generator's only external run input.**

Research reports, EDA outputs, market-state snapshots, feature panels, narrative documents and other research artifacts are not separate generator inputs. They may inform the reasoning process that produces the JSON. Research findings do not automatically create new fields, dependencies or versions of this contract.

The generator resolves its operational data and configuration internally. The JSON represents the reasoning layer's forecast, not a bundle of raw data or every research artifact used to form that forecast.

EDA State Tool reports and other research-tool outputs are read by the reasoning layer as evidence. They are not generator inputs, are not embedded as separate payloads, and do not extend this contract. The reasoning layer may use their findings when authoring the forecast JSON, but the generator receives exactly that JSON and nothing else from the assistant.

## v0 semantics

- Returns are cumulative log returns over the stated session horizon.
- Scenario probabilities are non-negative and must sum to one. The producer/consumer must recompute the sum from scenario probabilities; the schema only validates the declared check field.
- Quantile ordering must be validated by the producer/consumer: q05 <= q25 <= q50 <= q75 <= q95. JSON Schema alone does not enforce cross-field ordering.
- A scenario is one coherent joint future, not independent per-asset marginal draws.
- Optional `empirical_context` is compact descriptive context authored by the reasoning layer. It is not a transport channel for raw EDA reports, research tables or separate tool outputs. Omit it when it adds no useful context.
- Example values are placeholders, not calibrated forecasts.

## Versioning

- Every payload declares an immutable `contract_version`.
- A breaking structural or semantic change creates a new schema file, e.g. `v1.schema.json`; do not silently mutate v0.
- v0 uses `additionalProperties: false`; additive fields therefore require a new version.
- Keep examples and validation tests version-specific.
- Producer and path generator must pin the same version. Never infer schema from payload shape.
- A new research result does not by itself justify a contract revision. Only a demonstrated need to change the forecast information actually required by generation can motivate a proposal for a new contract version, subject to owner approval.

## Known v0 limitations

v0 is a transport skeleton, not the final path-process specification. It does not encode daily transition kernels, duration survival curves, copula/tail dependence matrices or path-level volatility innovations. These are generator implementation/model choices and validation questions, not additional inputs silently attached to each research stage.


## v1 interim portfolio candidates

v1 adds portfolio_variants to the same single external JSON. Each item contains a unique portfolio_id and a weights map from series_id to portfolio weight. Weights must be finite, non-negative and sum to one. Every weight key must reference a series that has scenario-conditioned paths in every scenario, not merely a series listed in the broader universe. At runtime those forecasted series must have actual local dataset files and valid observations at the input cutoff. Diagnostic-only rows without scenario paths cannot be portfolio constituents in a generator-evaluated variant. The v1 universe must also include the six configured dataset series, and scenario paths must forecast all four fixed-baseline series: mcftr, rgb_itr, cny_rub and gold_rub. The runner appends that fixed baseline automatically, so omitting a baseline series from scenario paths would otherwise evaluate it using unconditioned historical bootstrap paths.

This is deliberately candidate evaluation, not portfolio search. The reasoning layer supplies candidate allocations; the generator evaluates every candidate on the same generated path ensemble. It does not construct, optimize, rank or select new allocations. The fixed comparison baseline is 25% each in MCFTR, RGBITR, CNY/RUB and GLD/RUB.

Interim accounting convention: weights are maintained through daily rebalancing. For every candidate and baseline, the report shows:
- Profit: median terminal cumulative return across paths.
- DD: median pathwise maximum drawdown.
- Vol: median annualized realized daily volatility (daily standard deviation multiplied by sqrt(252)).
- EV: mean terminal cumulative return across paths.

The report also exposes compact generated-asset return distributions, strongest pairwise dependence by horizon, scenario mixture and support limitations. The Markdown Decision Report is separate from the local technical run_log.json. v0 remains unchanged and is retained for forecast-only compatibility; v1 is the working input for portfolio decision evaluation.


## Owner-approved model/execution universe firewall

Scenario-conditioned model portfolios are built only from tickers/series IDs present in the refreshed research dataset. ETF/fund and futures tickers belong to a separate execution layer and must not be inserted into `universe`, `scenarios[].paths` or `portfolio_variants.weights` as substitutes for dataset series.

The owner-approved 23-stage workflow is defined in `llm_memory/portfolio/DAILY_PROTOCOL.md`. The first dataset-only scenario portfolios are prepared at stage 7; final dataset-only portfolios are presented at stage 11. The owner must approve them before the JSON is authored at stage 12. Executable ETF/futures selection is deferred until stage 16, after the generator result is analyzed.

A dataset row that is present in `universe` but omitted from scenario paths is diagnostic-only for that forecast vintage. Including it in a portfolio weight map would combine scenario-conditioned paths for some assets with unconditional historical-bootstrap paths for others. The v1 validator must reject that mixed-evidence portfolio.
