# Daily Operations

## Forward tester (A)

A forecast is ingested as an immutable probability-input v0 vintage. The local SQLite ledger is the source of truth; Markdown is not used as a live score database. The tester reads existing local Parquet series in read-only mode and scores a horizon only after the required number of subsequent observations exists.

\`\`\`powershell
python scripts/daily/forward_test.py --forecast path/to/probability_input.json
python scripts/daily/forward_test.py
\`\`\`

The first command stores the vintage and scores every matured forecast currently in the ledger. Re-running is safe: an existing forecast ID with changed content is rejected, and score rows are inserted once. CRPS is approximated from the scenario-probability-weighted five-point quantile ensemble; the report also records median error and 90% interval coverage. This is an operational v0 scorer, not a multivariate energy/variogram score implementation. Forecast returns are interpreted as cumulative log returns, matching the probability-input contract.

The tester uses the last available close on or before \`as_of\` as origin and counts subsequent observed rows as trading sessions. It never uses future rows to choose the origin.

## Portfolio analyzer (C)

The portfolio input must contain daily history, not just a one-time target allocation. Accepted CSV shapes:

- \`date,nav\` (or \`date,portfolio_nav\`): daily portfolio NAV; or
- \`date,return\` (or \`date,daily_return\`): daily simple returns as decimals.

\`\`\`powershell
python scripts/daily/analyze_portfolio.py path/to/portfolio_history.csv
\`\`\`

The analyzer compares the supplied portfolio with MCFTR, RGBITR and a 25%/25%/25%/25% daily-rebalanced benchmark built from MCFTR, RGBITR, GLDRUB_TOM and CNYRUB_TOM. It reports CAGR, Sharpe (rf=0, sqrt(252)), MDD, annualized volatility, total return and sample size. It writes daily returns, equity curves, JSON metrics, an equity-curve PNG and a drawdown PNG under \`data/daily/portfolio_report/\`.

All series are aligned by strict common-date intersection. No forward-fill, interpolation or silent missing-data repair is performed. Equal weighting is rebalanced daily on the common observed dates. MCFTR/RGBITR are total-return indices; gold and CNY/RUB are price/FX series, so the equal-weight result is a synthetic reference portfolio, not a claim of directly investable performance. Fees, taxes, slippage and access restrictions are excluded.

A single current allocation JSON is insufficient to calculate historical Sharpe/CAGR/MDD. Supply the portfolio agent's daily NAV or return history. The analyzer does not fabricate a backtest from today's weights.

## Data refresh

The repository already has an incremental refresh path in \`scripts/data/moex_download_candles.py\`; no second refresher is required. Run it explicitly:

\`\`\`powershell
python scripts/data/moex_download_candles.py --mode update
\`\`\`

It probes candleborders, refreshes a rolling overlap (14 calendar days by default), merges valid new rows by candle timestamp, attempts repairs for invalid historical rows outside the overlap, preserves raw ISS responses and updates per-series manifests. A new fail-closed guard prevents unresolved invalid OHLC rows from replacing the last known-good Parquet file. This command modifies local data and should only be run when the owner intentionally authorizes a refresh. It is not run by the daily scoring or portfolio commands. The frozen dataset remains untouched by this implementation.

## Output handoff

The owner supplies a forecast JSON or portfolio-history CSV. The assistant can inspect the supplied artifact, check its contract and provide the exact command. Runtime databases, reports, charts and market data are local-only and must not be committed to Git.
