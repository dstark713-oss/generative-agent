# Generative Agent

Open research project for probabilistic modelling and generation of financial-market trajectories.

The system studies how observable economic and market conditions may evolve, how those conditions transmit across instruments, and what joint future price paths are consistent with the available evidence. It is not a price-point prediction service and does not claim that an LLM can infer calibrated probabilities by intuition.

## Research scope

Initial market coverage:

| Research series | MOEX identifier | Data class | Role |
|---|---|---|---|
| IMOEX | `IMOEX` | Price index candles | Russian equity-market aggregate |
| MCFTR | `MCFTR` | Total-return index candles | Russian equity-market total return |
| Gold / RUB | `GLDRUB_TOM` | Currency-market candles | Gold priced in rubles |
| CNY / RUB | `CNYRUB_TOM` | Currency-market candles | Yuan-ruble FX market |
| RGBI | `RGBI` | Price index candles | Russian government-bond aggregate |
| RGBITR | `RGBITR` | Total-return index candles | Russian government-bond total return |

All six series enter the initial Data Foundation. They are ingested through the MOEX ISS `candles` endpoint using daily candles (`interval=24`), not the `history` endpoint. The exact SECID, engine, market, board and available candle range remain subject to live probing.

Each series is downloaded from its own earliest available daily candleborders date. Series are not truncated to a common start date and are not calendar-synchronized during ingestion; alignment is a later research-layer operation that must preserve missingness and source timestamps.

The research series are not automatically investable instruments. ETF and futures contracts will be catalogued separately, with their own fees, roll, basis, expiry, liquidity and trading-session properties.

Expansion sequence: US Nasdaq and S&P 500 aggregates, then selected Russian equity sectors and issuers when a research question requires them. The research universe must not be restricted to a Quant ranking.

## Data ingestion design

- One shared ingestion and storage contract for all initial series.
- Instrument metadata and endpoint routing are registry-driven; index and currency/commodity-FX series are not assumed to share the same engine, market or board.
- Probe metadata and `candleborders` before downloading. Record the available intervals and date ranges rather than assuming ten or fifteen years exist.
- Download HLOCV candles with `interval=24`, retaining raw ISS JSON pages and a manifest for every series.
- Paginate with `start` and `limit`; never silently treat an empty or denied response as a zero-activity market day.
- Keep source timestamps (`begin`, `end`) and original OHLCV fields. Do not synthesize candles from history rows.
- A daily candle is an exchange-calculated aggregate, not a tick/trade archive. Its session and board semantics must be audited before cross-series alignment.

## Research cycle

1. **Data foundation** — point-in-time observations, source metadata, calendars, instrument identity and reproducible ingestion.
2. **Data audit** — coverage, duplicates, gaps, OHLC invariants, stale values, corporate actions, contract changes and revisions.
3. **World representation** — macro-financial state variables and explicit epistemic uncertainty.
4. **Transmission research** — testable causal hypotheses across macro factors, sectors and instruments.
5. **Probabilistic forecasting** — distributions and event probabilities anchored in evidence and empirical base rates.
6. **Joint path generation** — coherent multivariate OHLC paths over 240 sessions, evaluated at 5/20/60/120/240 sessions.
7. **Portfolio-space analysis** — evaluate broad feasible allocations against owner objectives; no execution.
8. **Calibration** — compare each forecast vintage with realized outcomes every five trading sessions.

## Principles

- No invented or hand-waved probabilities. Forecasts must carry evidence, assumptions, horizon, uncertainty and calibration status.
- Separate aleatory uncertainty (randomness conditional on a model) from epistemic uncertainty (uncertainty about the model, parameters and world).
- More Monte Carlo paths reduce simulation error, not epistemic uncertainty.
- Preserve forecast vintages and point-in-time information. No look-ahead leakage.
- Do not silently fill missing observations or splice incompatible instruments.
- Keep raw data out of Git. Commit code, schemas, metadata, audit reports and reproducible research artifacts only.
- Public code and methods do not grant redistribution rights for exchange or vendor data.
- No live trading, broker execution or investment advice.
- Existing `pipeline` research is a frozen knowledge archive, not a runtime dependency.

## Repository map

- `config/` — instrument and source registries.
- `data/raw/`, `data/interim/`, `data/processed/` — local-only datasets.
- `docs/data_audit/` — audit reports and data decisions.
- `docs/research/` — research notes and experiment reports.
- [System design](docs/architecture/system_design.md) — purpose, architecture, lifecycle, uncertainty, calibration and open design decisions.\n- [Architecture diagrams](docs/architecture/diagrams.md) — editable Mermaid system and process diagrams.\n- [Experimental journal](docs/experimental_log.md) — chronological record of experiments, data decisions and unresolved issues.
- `src/generative_agent/` — reusable ingestion, audit and modelling code.
- `scripts/` — command-line entry points.
- `llm_memory/` — agent role, governance, skills and current state.

## First run

Python 3.11+.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python scripts/data/moex_probe.py
python scripts/data/moex_download_candles.py --mode full --interval 24
python scripts/audit/run_data_audit.py
```

MOEX ISS access differs by data class and endpoint. The project uses the `candles` and `candleborders` methods for price bars; it does not use `/history` to construct OHLC. Actual candle availability and access must be established by the live probe for each instrument. See [MOEX ISS candle method](https://docshub.moex.com/docs/protocols/ISS/stock/stock_candles/iss_engines_stock_markets_shares_securities_candles) and [MOEX ISS getting started](https://docshub.moex.com/docs/protocols/ISS/developer_guide/getting_started).

## Status

Bootstrap phase. No validated forecasting model exists yet. Initial work is data discovery, candle ingestion and audit, not portfolio decisions.

## Daily candle refresh and OHLC repair

The MOEX transport uses Python's standard-library `urllib.request`, matching the working transport pattern in the frozen `pipeline` repository. TLS verification remains enabled and uses the Python/OS trust configuration. Retryable HTTP/network failures use bounded exponential backoff; malformed JSON or an invalid response shape is rejected.

Initial full-history download (each series resolves its own earliest available date from candleborders):

```powershell
python scripts/data/moex_probe.py
python scripts/data/moex_download_candles.py --mode full
```

Use `--start YYYY-MM-DD` only when intentionally imposing a later lower bound. If MOEX does not return a usable start bound for interval 24, that instrument fails closed instead of silently falling back to an arbitrary date.

Subsequent daily refresh:

```powershell
python scripts/data/moex_download_candles.py --mode update --overlap-days 14
```

Update mode re-fetches a rolling 14-calendar-day overlap so delayed and revised candles can replace previous observations. It also scans the existing series for invalid OHLC rows and requests those dates individually for repair. Only valid source candles are eligible to replace existing rows. The Parquet file is written atomically after the full instrument refresh succeeds; a failed request leaves the previous Parquet file untouched.

The raw ISS response pages, candle borders, run report and per-series manifest are retained locally. A calendar-gap audit is deliberately not inferred from OHLC data alone: missing exchange sessions require an authoritative trading calendar. Unresolved invalid rows are reported in the manifest rather than silently filled.

### Exporting the probe result to Markdown

After running `python scripts/data/moex_probe.py`, create a compact report for review from GitHub:

```powershell
python scripts/reports/moex_probe_to_markdown.py
```

Default output: `docs/data_audit/moex_probe_report.md`. Commit and push this Markdown report so it can be reviewed without sharing the full local JSON. Custom paths are supported with `--input` and `--output`.
`
