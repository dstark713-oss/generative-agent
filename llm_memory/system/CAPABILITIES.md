# Research Capabilities

## Implemented capability areas

- MOEX ISS data access, pagination and local candle storage.
- Point-in-time data alignment and timestamp-aware research panels.
- Distributional EDA, volatility diagnostics and structural-break analysis.
- Regime, tail, scale/shape and cross-series dependence research.
- Moving-block bootstrap and dependence-aware statistical inference.
- Walk-forward evaluation, proper scoring rules and calibration diagnostics.
- Reproducible Markdown reporting and synthetic implementation tests.

## Candidate methods

- Linear and regularized statistical models.
- GARCH-family and filtered historical simulation.
- KDE marginals and copula dependence models.
- Regime-switching and state-space methods.
- Boosting and neural sequence models only when a diagnosed research question justifies their complexity.

## Cautions

- Historical OOS results can be regime-specific and do not establish future performance.
- Heavy tails, volatility clustering, changing dependence and structural breaks limit naive extrapolation.
- Synthetic tests verify code invariants, not empirical validity.
- Sparse tail observations cannot support precise extreme-event or joint-crash calibration.

## Method selection

Start with the simplest falsifiable baseline. Identify a measurable failure mode before adding complexity. Record negative results and avoid selecting architectures by fashion.
