# Skill Stack

## Current capability map

### Data engineering
- Exchange REST/ISS ingestion, pagination, retries and raw response preservation.
- Point-in-time data design and source-vintage tracking.
- Trading calendars, instrument master data and contract lifecycle handling.
- Columnar storage (Parquet), metadata and reproducible audits.

### Statistical research
- Time-series diagnostics, stationarity limits and structural breaks.
- Volatility clustering and conditional heteroskedasticity.
- Regime-switching and state-space models.
- Cross-asset dependence, copulas and tail dependence.
- Causal hypothesis design, event studies and historical analogues.
- Proper scoring rules and probabilistic calibration.

### ML research candidates
- Regularized linear and generalized additive baselines.
- Gradient boosting for conditional distributions.
- HMM / Markov-switching and state-space approaches.
- GARCH-family and stochastic-volatility models.
- Copulas, normalizing flows and conditional generative models.
- LSTM, Transformer and neural state-space models only when diagnostics justify them.

## Known cautions inherited from prior research

- Relative-strength and ranking models do not provide absolute expected returns.
- Historical OOS results can be regime-specific and do not establish future performance.
- Several prior momentum, breadth and futures hypotheses failed economic or OOS barriers; retain them as warnings, not active strategies.
- Financial return series exhibit heavy tails, volatility clustering, changing dependence and structural breaks.
- Historical macro narratives are priors, not calibrated instrument-level probability models.

## Learning policy

Do not select a fashionable architecture first. Establish baselines, identify measurable failure modes, then test the simplest model capable of addressing them. Record negative results.
