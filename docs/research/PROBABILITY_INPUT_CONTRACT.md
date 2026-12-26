# Probability Input Contract

## Status

**v0 is the first versioned contract**, not a claim that a previous repository contract existed. The JSON Schema is at `schemas/probability_input/v0.schema.json`; a non-forecast example is at `examples/probability_input/v0.example.json`.

## Purpose

The contract carries one coherent forecast vintage from the reasoning/scenario layer into downstream path generation. It separates forecast scenarios and probabilities, per-series/per-horizon return quantiles, aleatory path variation from epistemic uncertainty, and optional empirical context.

Historical EDA outputs are evidence, not future probabilities. They belong in `empirical_context` by reference or compact metadata. They must not be copied into forecast quantiles and presented as a prediction.

## v0 semantics

- Returns are cumulative log returns over the stated session horizon.
- Scenario probabilities are non-negative and must sum to one. The producer/consumer must recompute the sum from scenario probabilities; the schema only validates the declared check field.
- Quantile ordering must be validated by the producer/consumer: q05 <= q25 <= q50 <= q75 <= q95. JSON Schema alone does not enforce cross-field ordering.
- A scenario is one coherent joint future, not independent per-asset marginal draws.
- Empirical context is optional and descriptive. Regime labels must include their method.
- Example values are placeholders, not calibrated forecasts.

## Versioning

- Every payload declares an immutable `contract_version`.
- A breaking structural or semantic change creates a new schema file, e.g. `v1.schema.json`; do not silently mutate v0.
- v0 uses `additionalProperties: false`; additive fields therefore require a new version.
- Keep examples and validation tests version-specific.
- Producer and path generator must pin the same version. Never infer schema from payload shape.

## Known v0 limitations

v0 is a transport skeleton, not the final path-process specification. It does not encode daily transition kernels, duration survival curves, copula/tail dependence matrices, or path-level volatility innovations. Those research outputs are produced separately by `regimes_tails`; their inclusion requires an explicit contract revision after empirical inspection.
