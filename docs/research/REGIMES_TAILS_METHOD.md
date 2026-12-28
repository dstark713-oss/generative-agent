# Regimes and Conditional Tails: Method Notes

## Objective

Estimate observable state persistence, state durations, state-conditional forward return distributions and cross-market tail dependence from the local processed price history. This is a descriptive research layer, not a forecast model.

## State construction

- Input: configured daily close series from `config/instruments/universe.yaml`.
- Return: close-to-close log return.
- Volatility: rolling standard deviation of daily log returns, annualized by `sqrt(252)`, with a 20-observation window.
- Base state boundaries: per-series full-sample empirical P50/P80/P95 of realized volatility.
- Labels: low (<= P50), normal (P50-P80], high (P80-P95], extreme (> P95).
- These are retrospective statistical buckets. They are not point-in-time signals and not economic regime labels.
- Alternative threshold sets are recorded to expose how absolute cutoffs move; state labels are series-specific and cannot be compared as common absolute volatility levels.

## Transition estimates

For each state sequence, estimate empirical conditional transition frequencies at lags 1, 5, 20, 60 and 240 observations. Store transition counts, origin counts, probabilities and Wilson score intervals. A row is conditional on the origin state; probabilities across destination states sum to one when origin support is nonzero.

The lag-k estimate is a k-observation transition, not a one-step Markov transition iterated k times. Origin-state support below 30 is flagged as sparse. Overlapping origin/destination pairs make Wilson intervals optimistic under serial dependence; counts and intervals must be interpreted descriptively.

## Duration estimates

Contiguous state runs define spells. The first observed spell is left-censored because its true start may predate the sample. The final observed spell is right-censored because its true exit is unknown. Completed-spell mean, median and P90 exclude both boundary-censored spells.

Kaplan-Meier survival estimates use completed exits and right-censored durations while excluding the left-censored initial spell. A median duration is reported only when estimated survival falls to 0.5 or below. No parametric duration distribution is imposed.

## Conditional return distributions and tails

For horizon h, forward cumulative log return is `log(P[t+h] / P[t])`. The conditioning state is the volatility state observed at the starting date t. This does not imply the future h-session path remains in that state.

For each series/state/horizon, report empirical quantiles, negative-return probability, and probabilities of crossing the unconditional horizon-specific q05/q95 thresholds. Tail severity is the mean forward return among observations beyond the relevant threshold. The same threshold definition is applied to every starting state for a given series and horizon, making state-conditional tail frequencies comparable.

Wilson intervals quantify binomial uncertainty for tail-event probabilities. They do not correct for serial dependence, overlapping forward horizons or regime persistence. Quantile and severity estimates remain point estimates. In addition to a minimum state sample of 30, each tail side is separately flagged sparse until it contains at least 10 threshold events; this avoids calling a state sample usable merely because its total n is large. These support flags are descriptive and do not delete observations.

## Joint stress and tail behaviour

Pairs use exact common dates. Methodology-duplicate index pairs IMOEX/MCFTR and RGBI/RGBITR are excluded by default. Each pair/horizon is conditioned on the joint starting-state label. Joint left/right tail events require both legs to cross their own unconditional q05/q95 thresholds, estimated on the exact common-date forward sample. Conditional directional probabilities are also retained.

This is not a full multivariate copula or asymptotic tail-dependence estimator. It is an empirical joint-event table with support counts and Wilson intervals.

## Outputs

The runner writes CSV tables, a Parquet state sequence panel and a Markdown report under `data/processed/regimes_tails/` and `docs/research/REGIMES_TAILS_REPORT.md`. These outputs remain local and should not be committed as raw market data artifacts.

## Explicit non-goals

- No ML, HMM, clustering, regime classifier or parameter fitting.
- No trading signals, backtest, portfolio optimization or walk-forward experiment.
- No changes to `research/eda.py`.
- No claim that historical conditional frequencies are future scenario probabilities.
- No forced conversion of empirical outputs into the v0 forecast contract. That mapping is a separate, versioned design decision.
