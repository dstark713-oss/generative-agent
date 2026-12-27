# EDA_1D: One-Step Return EDA Method

## Objective and boundary

EDA_1D describes one-step close-to-close log returns in the configured research series. It is a standalone descriptive stage. It does not construct a point-in-time predictor panel, future-return targets, volatility states, forecast horizons, fitted volatility models or simulated paths. The existing \`eda.py\` and its outputs remain untouched.

## Observation and return definition

For each series, sort valid positive closes by source timestamp and calculate:

\`r_t = log(C_t) - log(C_(t-1))\`

A step means two consecutive available source observations. It is not assumed to equal exactly one calendar day. The elapsed calendar-day interval is retained and summarized; intervals longer than three calendar days are counted. Weekend and venue-specific observations are preserved. Returns spanning gaps are not divided by elapsed calendar days or silently removed.

Rows with invalid timestamps or non-positive/non-numeric closes are excluded and counted in the input audit. Duplicate valid timestamps cause a hard failure rather than silent deduplication.

## Distribution and tails

For each series, report sample size and dates, mean, median, sample standard deviation, sample skewness and excess kurtosis, sign shares, absolute-return scale, configured empirical quantiles, and left/right 5% expected shortfall. Tail event counts are shown. No winsorization or outlier deletion is applied.

The extreme-observation file contains the largest and smallest one-step returns with their source dates and adjacent closes. It explicitly does not certify the underlying source candle or explain the event.

## Dependence and volatility clustering

For observation lags 1, 2, 5, 10 and 20, calculate descriptive autocorrelation of signed returns, signs, absolute returns and squared returns. Report sign persistence separately. These are sample autocorrelations; no iid-based p-values or independence claims are made.

As a second volatility-clustering diagnostic, split the return sequence into fixed non-overlapping blocks of 5 and 20 observations, anchored at the first return. For each block calculate RMS daily return, then summarize its distribution and lag-1/lag-2 autocorrelation. Trailing incomplete observations are discarded and counted. Non-overlap reduces shared-observation mechanics but does not guarantee independent blocks.

## Temporal stability

Compare distributions across fixed calendar periods 1997–2002, 2003–2007, 2008–2013, 2014–2019, 2020–2021 and 2022–2026, and export yearly summaries. Each period includes its own distribution statistics and sample size. Periods below 60 observations are marked low-support.

Subperiod tail-crossing shares are measured against the full-sample q05/q95 thresholds for that series. This is intentionally retrospective and is only a stability diagnostic, not point-in-time classification or a forecast probability.

## Outputs

The runner writes CSVs to \`data/processed/eda_1d/\`:
- \`input_audit.csv\`
- \`distribution.csv\`
- \`dependence.csv\`
- \`nonoverlap_volatility.csv\`
- \`period_stability.csv\`
- \`yearly_stability.csv\`
- \`extreme_observations.csv\`

The Markdown report is written to \`docs/research/EDA_1D_REPORT.md\`. Market data and generated CSVs remain local and are not committed.

## Interpretation limits

- One-step returns can span different calendar durations because source observation calendars differ.
- Serial dependence estimates are descriptive and may be affected by gaps, closures and changing source-calendar conventions.
- Sample moments and tail means can be dominated by a small number of extremes.
- Full-sample tail thresholds in temporal comparisons use future observations relative to earlier subperiods; they must not be interpreted as a tradable historical signal.
- This stage does not identify conditional distributions, establish H0/H1, estimate EWMA/GARCH parameters, or build the PIT panel. Those are explicitly deferred.
