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
6. **Joint path generation** — transform one Probability Input JSON into coherent multivariate future paths over 240 sessions, evaluated at 5/20/60/120/240 sessions.
7. **Portfolio-space analysis** — evaluate broad feasible allocations against owner objectives; no execution.
8. **Calibration** — compare each forecast vintage with realized outcomes every five trading sessions.

Optional research tools produce reports for the reasoning layer. Their outputs are not additional generator inputs. The EDA State Tool is a read-only descriptive report, not a forecast or signal.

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
- `docs/research/` — research methods, syntheses and historical research reports.
- `docs/reports/` — committed human-readable reports required by the reasoning layer.
- `workbench/probability_inputs/` — working, immutable Probability Input JSON vintages supplied to the generator.
- `outputs/` — ignored local runtime artifacts, including large generated path arrays.
- [System design](docs/architecture/system_design.md) — purpose, architecture, lifecycle, uncertainty and calibration.
- [Joint Future Generator design](docs/architecture/generator_design.md) — path generation, portfolio search, Decision Report and calibration acceptance gates.\n- [Architecture diagrams](docs/architecture/diagrams.md) — editable Mermaid system and process diagrams.\n- [LLM memory index](llm_memory/README.md) — concise LLM handoff with current architecture, EDA evidence and stage outcomes.
- [Project journal](docs/JOURNAL.md) — chronological record of experiments, data decisions and unresolved issues.
- `src/generative_agent/` — reusable ingestion, audit, research and generation code.
- [EDA State Tool method](docs/research/EDA_STATE_METHOD.md) — point-in-time descriptive market-state report.\n- [Futures Behaviour Tool method](docs/research/FUTURES_BEHAVIOR_METHOD.md) — descriptive futures price/volume/open-interest analysis, separate from forecasting and generation.
- [Probability Input Contract](docs/research/PROBABILITY_INPUT_CONTRACT.md) — the generator's only external run interface.
- `scripts/` — command-line entry points.
- [Daily operations](docs/operations/DAILY_OPERATIONS.md) — forecast forward testing, portfolio benchmarking and explicit data refresh commands.
- `llm_memory/` — agent role, governance, skills and current state.
