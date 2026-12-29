# Daily Operations

## B. EDA State Tool — read-only market context

Generate a descriptive market-state report for the reasoning layer:

    python scripts/research/run_eda_state.py

The report is written to `docs/reports/EDA_STATE_REPORT.md`. It includes data coverage/freshness, current rolling returns and realized volatility, past-only historical percentiles, distribution context and pairwise dependence. It does not emit a forecast, trading signal, JSON state contract or generator input. The tool reads the frozen local series only and does not refresh or modify them.

Review and commit the Markdown report so it is available through GitHub during reasoning. Raw data and temporary runtime artifacts remain local.

## A. Forecast vintage and forward calibration

Ingest an immutable Probability Input Contract v0 forecast and score matured horizons:

    python scripts/daily/forward_test.py --forecast path/to/probability_input.json
    python scripts/daily/forward_test.py

The SQLite store is the source of truth. Forecast IDs are immutable; changed content under an existing ID is rejected. The operational v0 scorer uses a scenario-probability-weighted five-quantile ensemble to approximate univariate CRPS, and reports median error and 90% interval coverage. This is a coarse operational score, not a full multivariate energy/variogram score and not path-level calibration. The last close available by the forecast cutoff defines the origin; subsequent observed rows define trading-session horizons. Local Parquet is read-only.

## C. Owner-supplied weights → agent-maintained portfolio ledger

The owner sends dated target weights. The agent records each allocation event and reconstructs portfolio holdings and NAV from local instrument closes. No historical portfolio NAV or returns file is requested from the owner.

The first event requires initial capital and base currency. Subsequent events need only date and weights. Weights must sum to 1 and may include CASH. Events are immutable; exact duplicates are idempotent. A changed allocation on the same date is a new event.

    python scripts/daily/record_allocation.py --date 2026-12-28 --initial-capital 100000 --currency RUB --weights '{"MCFTR":0.50,"GLDRUB_TOM":0.20,"CASH":0.30}'
    python scripts/daily/record_allocation.py --date 2026-12-29 --weights '{"MCFTR":0.45,"GLDRUB_TOM":0.25,"CASH":0.30}'
    python scripts/daily/analyze_portfolio.py

The ledger database, NAV, event log and reports are local-only under data/daily/. Cash flows are separate SQLite events and are not investment returns. Return calculations adjust NAV for external flows. Record a deposit or withdrawal with:

    python scripts/daily/record_cash_flow.py --date 2026-12-30 --amount 10000 --note "deposit"
    python scripts/daily/record_cash_flow.py --date 2026-12-30 --amount -5000 --note "withdrawal"

Flows are applied pro rata to existing holdings at that valuation date, preserving pre-flow portfolio weights. A non-positive NAV is rejected.

Valuation dates are the union of native observation dates for assets held over time plus allocation and cash-flow event dates. Each asset retains its own source history. If a held asset has no new close on a valuation date, the last available close is used only as a marked stale price; stale age and stale asset IDs are written to every NAV row. No interpolation or silent missing-data repair occurs. If an asset has no price at or before first acquisition, valuation fails closed.

### Benchmark windows

Each benchmark's metrics use its complete native return history. Portfolio-relative comparison uses only the overlap between the portfolio and that one benchmark. Adding BTC or another late-starting instrument therefore cannot truncate MCFTR, RGBITR, gold or FX histories.

The four-leg synthetic reference (MCFTR, RGBITR, GLDRUB_TOM, CNYRUB_TOM) is calculated only on dates common to those four constituents; it has its own start date and does not affect independent histories. Its convention is 25% per leg, daily rebalanced on its four-way common dates. It is a synthetic reference, not a claim of directly investable performance. Fees, taxes, slippage, liquidity and access restrictions are excluded.

The report separates independent native-history metrics from portfolio-window comparisons. CAGR, MDD, Sharpe (rf=0, sqrt(252)), annualized volatility, total return and observation counts are reported where sample size permits.

## Data refresh

An incremental refresh already exists in scripts/data/moex_download_candles.py with --mode update. It probes candleborders, uses a rolling overlap (14 calendar days by default), merges valid rows by candle timestamp, stores raw ISS responses and updates manifests. A fail-closed guard prevents unresolved invalid OHLC rows from replacing the last known-good Parquet file.

Refresh remains explicit and owner-controlled. In the 23-stage Portfolio Agent cycle, the owner authorizes the incremental refresh at stage 2 by starting that cycle and requesting the command batch. Outside that gate, do not refresh merely because a new hypothesis or daily operation exists. The updater writes Parquet, raw ISS responses, per-series manifests and a run summary under local/ignored data paths; these are not committed. Commit only the resulting human-readable EDA-State report needed for GitHub-based reasoning.

## Output handoff

The owner sends weights, not a NAV history. The agent records the event, rebuilds NAV and prepares the report. Forecast JSON is supplied separately for A. Runtime databases, generated NAV, reports, charts and raw market data remain local-only and must not be committed to Git.


## Owner GO protocol

The activation and execution contract is maintained in `llm_memory/portfolio/DAILY_PROTOCOL.md`. Always restore the current checkpoint from `llm_memory/system/STATE.md` before issuing commands. This document is a technical reference only; it does not authorize data refreshes, research runs, methodology changes or capital actions. Never reuse commands from an old checkpoint without checking the current state.

## Generator launch

After the owner approves the probability matrix, the Portfolio Agent writes and validates an immutable JSON under `workbench/probability_inputs/`. The v1 generator universe contains six mandatory instrument series: IMOEX, MCFTR, RGBI, RGBITR, CNY/RUB and Gold/RUB. IMOEX and RGBI are included in the aligned historical panel and receive rolling historical return/volatility diagnostics. Until their own scenario quantile checkpoints are supplied, they are explicitly marked historical-bootstrap diagnostics only and must not be interpreted as scenario-conditioned forecasts. Scenario quantile bridging applies only to series with explicit input quantiles. The report retains portfolio-level outcomes and adds per-instrument historical and generated distribution sections.

```powershell
python scripts/generation/run_generator.py --forecast workbench/probability_inputs/<filename>.json
```

## Learning checkpoints

- Forecast/market-view review: every 5 trading sessions; score each horizon only after its target matures.
- Record each owner-accepted allocation with `python scripts/daily/record_allocation.py`.
- Rebuild portfolio metrics with `python scripts/daily/analyze_portfolio.py`.
- Forward scorer commands exist: `python scripts/daily/forward_test.py --forecast <path>` and `python scripts/daily/forward_test.py`.

**Implementation status:** v1 forward-scoring support and the four-leg benchmark implementation were committed in `af246300`, with focused tests added. These tests have not yet been run in the owner's local environment. The five-session review orchestration and immutable decision log are still open tasks.


## D. MOEX futures behaviour — descriptive price / volume / OI

Download the four perpetual futures using daily candles for OHLCV and the history endpoint for daily OPENPOSITION:

    python scripts/data/moex_download_futures_history.py --from 2025-01-01 --till 2026-12-30

The candles endpoint supplies HLOCV/volume but not OPENPOSITION. The history endpoint remains necessary for OI and may be delayed. The downloader aligns both sources by native trade date and records candle, OI and common coverage dates separately in each manifest. Local Parquet files and manifests remain uncommitted under `data/interim/futures/` and `data/raw/moex_iss/futures_history/`.

Generate the separate descriptive report only when explicitly requested:

    python scripts/research/run_futures_behavior.py

The report is written to `docs/reports/FUTURES_BEHAVIOR_REPORT.md`. It describes price changes, traded volume, OI changes and their co-movement over 5/20/60 observations. It does not infer participant intent, forecast outcomes, produce probabilities or trading signals, or feed the Joint Future Generator. See `docs/research/FUTURES_BEHAVIOR_METHOD.md`.
