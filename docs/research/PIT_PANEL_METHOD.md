# PIT Panel: Point-in-Time Construction Method

## Purpose

Construct a reproducible research panel for testing whether conditional return distributions are explained by changes in scale alone or also by changes in standardized shape. This stage creates measurements and forward outcomes; it does not fit a forecast model or establish H0/H1.

## Row clock and series alignment

- One predictor row represents one valid close-to-close return observation for one configured series, timestamped at the later close.
- Each series retains its native observation timestamps. There is no global common-date inner join, interpolation or calendar resampling.
- The one-step return is the log change between consecutive available valid closes. It can span more than one calendar day.
- elapsed_calendar_days records the interval from the preceding source observation. It is metadata, not a rescaling factor.
- All windows and target horizons count subsequent available source observations, not calendar days.

## Predictor information boundary

Predictors at timestamp t may use only returns observed at or before t. The current row's return is known at its close and may enter trailing features. No future return enters a predictor.

Candidate measurements:

1. last_return: the one-step log return ending at t.
2. rv_N: square root of the mean squared one-step log returns over the trailing N observations, including t. N = 5, 20, 60, 240.
3. nonoverlap_rv_N: the same RMS measure over fixed non-overlapping N-observation blocks anchored at the first return. It is populated only at a complete block end. N = 5, 20. These are diagnostics, not required model features.
4. ewma_variance_hl_N: recursively weighted squared returns with fixed half-life N observations. Decay is lambda = exp(log(0.5) / N). No parameters are fitted. The first five half-lives are withheld as warm-up so the initial seed weight falls to 1/32.

The RV and EWMA values are in one-step return units; no annualization or calendar-time normalization is applied.

## Forward targets

Targets are stored in a separate long-form file, never joined into the predictor file by the builder.

For each horizon h in 1, 5, 20, 60, 120 and 240 subsequent observations:

- forward_return = sum of returns r[t+1] through r[t+h].
- forward_rv = square root of the mean squared returns over exactly r[t+1] through r[t+h].
- target_end_timestamp is the timestamp of observation t+h.
- forward_elapsed_calendar_days is the actual elapsed calendar time from t to t+h.

Targets require the complete future window. The final h predictor rows per series therefore have no target for horizon h and are omitted from that horizon's target rows. There is no padding, partial-window substitution or target rescaling.

## Outputs

The local output directory is data/processed/pit_panel/:

- predictors.csv: point-in-time predictors and timestamp/gap metadata.
- targets.csv: forward outcomes, one row per series/timestamp/horizon.
- audit.csv: per-series feature availability, warm-up, missing shares, target coverage and calendar-gap summaries.
- docs/research/PIT_PANEL_REPORT.md: human-readable construction and coverage report.

Raw market data and generated CSVs remain local-only. The runner reads the frozen Parquet dataset; it does not refresh, rewrite or repair it.

## Interpretation boundary

- Candidate features are not presumed predictive.
- Observation horizons are not calendar-day horizons.
- The panel is evidence for the reasoning layer, not a new Joint Future Generator input.
- H0/H1 identification, standardization, conditional shape tests, walk-forward validation and any fitted volatility model are subsequent work.
