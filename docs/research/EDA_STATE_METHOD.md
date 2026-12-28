# EDA State Tool v0.1 — Method

## Objective

Produce a compact, reproducible snapshot of observed market conditions for the reasoning layer. The report is descriptive evidence, not a forecast, trading signal, strategy, feature API or input to the Joint Future Generator.

The tool reads the existing frozen local series and writes one human-readable Markdown report to `docs/reports/EDA_STATE_REPORT.md`. It does not modify source data and does not create a new Probability Input contract.

## Inputs and point-in-time semantics

- Universe: `config/instruments/universe.yaml`.
- Existing local series: `data/interim/{series_id}_candles.parquet`.
- Tool parameters: `config/research/eda_state.yaml`.
- Report: `docs/reports/EDA_STATE_REPORT.md`.

Each series retains its native history. Returns are close-to-close log changes between consecutive valid source observations. Pairwise dependence uses each pair's own common observation dates. No global common-start intersection is imposed on the input histories.

Current rolling values are compared only with earlier values of the same rolling statistic. The current observation is excluded from its own historical reference distribution. Percentiles are suppressed when the configured minimum reference sample is not met.

## Report layers

1. **Coverage and freshness:** native start/end dates, valid observations, latest-observation age and a configurable freshness label.
2. **Current returns:** cumulative log returns over 5/20/60/240 source observations.
3. **Realized volatility:** annualized rolling standard deviation over 20/60/240 source observations, plus current RV20/RV60 ratio.
4. **Past-only context:** empirical percentile of each latest rolling return/RV value against strictly prior rolling observations.
5. **Distribution context:** historical quantiles, skew, excess kurtosis and empirical left/right 5% expected shortfall.
6. **Dependence:** latest pairwise 60-observation correlation and full pairwise-overlap correlation as retrospective context.

The annualization factor assumes daily-session observations and is configurable. Returns spanning gaps are not divided by elapsed calendar days; the report retains the source observation definition.

## Evidence and uncertainty rules

- Every metric includes support counts or has its sample size visible.
- Insufficient support is shown as limited/blank, not filled with a guessed value.
- There is no requirement to produce a significance test for every metric.
- Full-sample distribution statistics are explicitly historical and retrospective.
- Pairwise correlation is descriptive, not a fixed future dependence parameter.
- Empirical percentiles are ranks within a historical reference sample, not probabilities of future events.
- The report does not infer a future regime transition, conditional tail probability or causal relationship.

## Runtime and data safety

The tool uses NumPy and pandas vectorized rolling calculations. It reads the existing local Parquet files only. No download, refresh, rewrite, cleaning, deduplication, interpolation or dataset rebuild is performed. Duplicate timestamps or an incomplete configured universe fail closed through the shared read-only loader.

The report is the only persistent output. Temporary numerical tables are held in memory; no CSV feature panel or JSON state contract is emitted. The generated report must be reviewed and committed to GitHub so the reasoning layer can read it.
