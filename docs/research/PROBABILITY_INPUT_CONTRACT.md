# Probability Input Contract

## Status

**v0 is the first versioned contract**, not a claim that a previous repository contract existed. The JSON Schema is at `schemas/probability_input/v0.schema.json`; a non-forecast example is at `examples/probability_input/v0.example.json`.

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
