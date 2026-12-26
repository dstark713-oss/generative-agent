# Exploratory Data Analysis: Market Reference Series

**Status:** implementation and report generator are committed together; empirical execution requires the local Parquet files in `data/interim`, which are intentionally not stored in Git.

## Purpose

This EDA describes historical statistical properties of the six configured market-reference series. It is not a price forecast, a trading strategy, or a portfolio optimizer. Historical distributions and dependencies are evidence for research and later calibration; they do not prescribe the shape or probabilities of future scenarios.

The runner consumes existing local Parquets. It does not call MOEX, rerun Data Audit, repair source data, or alter source candles. The enabled universe is read from `config/instruments/universe.yaml`.

## Run

From the repository root:

    python -m pip install -e ".[dev]"
    python scripts/research/run_eda.py

The run requires every enabled configured Parquet file in `data/interim`. It writes this report, a feature panel and CSV tables under `data/processed/eda`. Data outputs are ignored by Git.

## Methodology

### 1. Univariate statistics

For each series, close-to-close log returns are:

    r[t] = ln(P[t] / P[t-1])

The report includes sample count and coverage, mean, median, standard deviation, skewness, excess kurtosis, empirical quantiles, positive/negative shares, return autocorrelation, sign persistence and longest positive/negative streaks.

Momentum is the cumulative log return over 5, 20, 60 and 240 observations. Volatility-adjusted momentum divides cumulative return by the sample standard deviation over the same window times the square root of the window. It is descriptive, not a forward Sharpe estimate. Momentum acceleration compares the latest window with the immediately preceding window.

Trendiness includes the efficiency ratio, OLS slope and R-squared on log price, and directional consistency. The efficiency ratio is:

    ER[n] = abs(log(P[t]) - log(P[t-n])) / sum(abs(diff(log(P))))

These statistics are window-sensitive and overlapping windows reduce effective sample size.

### 2. Volatility dynamics

Rolling sample standard deviation of daily log returns is annualized by sqrt(252). The report includes latest and median realized volatility, 90th percentile, volatility-of-volatility, lag-1 autocorrelation, log-volatility slope/acceleration, and longest rising/falling volatility streaks.

High-volatility episodes are defined relative to trailing expanding quantiles (80th, 90th and 95th percentile candidates). The threshold is shifted by one observation, so an observation cannot affect its own threshold. The initial threshold requires at least max(60, window) observations. These are descriptive high-volatility flags, not inferred economic regimes.

### 3. Relative strength

For each eligible pair A/B, relative strength is the difference between their log returns on exact common dates. It is equivalent to the log change in relative wealth. Positive values favour A.

The output includes relative momentum, acceleration, persistence, recent volatility and a simple reversal indicator. IMOEX/MCFTR and RGBI/RGBITR are excluded from cross-market rankings because each pair represents price-return and total-return versions of the same underlying index family. Their differences are methodology comparisons, not independent markets.

### 4. Cross-market dependencies

The dependency layer includes Pearson and Spearman correlations, downside correlation conditional on A being at or below its own 20th percentile, simultaneous negative-return frequency, joint bottom-decile frequency, and lead-lag cross-correlations over +/-20 common observations.

Positive lag means A at t is compared with B at t+lag. Lead-lag is descriptive and does not establish causality or tradable predictability. Selecting the largest absolute lag correlation creates a multiple-comparison problem. Joint bottom-decile frequency is not a formal asymptotic tail-dependence coefficient.

All cross-market calculations use exact timestamp intersections. There is no forward fill, calendar interpolation or synthetic data.

### 5. Structural stability

The first implementation reports rolling mean and volatility ranges and a standardized cumulative-sum screening statistic. These are diagnostics, not calibrated break tests. It deliberately does not claim Bai-Perron or PELT break dates and does not automatically label economic regimes. PELT is run on returns and absolute returns with a variance-scaled penalty and minimum segment length. These are candidate breakpoints, not validated economic regime boundaries. Block-bootstrap uncertainty, penalty sensitivity and formal Bai-Perron inference remain further research.

## Instrument-specific interpretation limits

- IMOEX/MCFTR and RGBI/RGBITR are related index constructions, not independent markets.
- GLDRUB_TOM contains both gold and RUB effects. It is not a pure gold series; decomposition requires independent gold and FX inputs.
- Gold/CNY volume data are unavailable. Index volumes are not comparable with traded-security volume. No volume indicators are calculated.
- MCFTR/RGBITR are treated as close-only. No intraday range estimator is inferred from repeated OHLC fields.
- Weekend and irregular timestamps are preserved as supplied. No authoritative exchange calendar is imposed.
- Missing observations are not forward-filled. Cross-market sample sizes and coverage are reported explicitly.

## High-volatility regime dependence

The runner compares pairwise correlation, joint-negative frequency and relative-strength mean between observations where either series is in a trailing 90th-percentile 20-observation realized-volatility state and the remaining observations. This is a descriptive conditional comparison; sample sizes are shown and small stress subsets should not be over-interpreted.

## Research gaps

1. Introduce an authoritative session calendar before interpreting gaps or cross-market timing.
2. Decompose RUB gold into global gold and FX contributions using independently sourced series.
3. Add block-bootstrap confidence intervals and rolling-window sensitivity for dependence measures.
4. Add formal Bai-Perron inference and sensitivity analysis for PELT penalties/minimum segment lengths.
5. Keep price-return/total-return comparisons separate from cross-asset RS rankings.
6. Treat EDA as empirical context and calibration evidence, not as a substitute for forward scenario reasoning.

## Empirical results

No empirical results are embedded in this initial committed report because the local Parquet files are not available in the repository runtime. Running the command above replaces this methodology document with a report containing actual coverage, tables and findings from the user's local data. No synthetic results are presented as market observations.
