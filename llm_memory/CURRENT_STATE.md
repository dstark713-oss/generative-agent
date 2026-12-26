# Current State

Updated: 2026-12-26

## Project status

Repository bootstrap and MOEX data-ingestion foundation are in progress. The MOEX probe and downloader have not been executed on the owner's local Windows machine after the latest universe expansion. No local market dataset has been downloaded or validated. No forecasting model exists.

## Initial research universe

Six independent MOEX daily series are configured:

- IMOEX — equity-market price index.
- MCFTR — equity-market total-return index.
- GLDRUB_TOM — gold/ruble instrument.
- CNYRUB_TOM — yuan/ruble FX instrument.
- RGBI — government-bond price index.
- RGBITR — government-bond total-return index.

MCFTR and RGBITR are configured as provisional index routes (`stock/index`, board unset); the live probe must confirm their exact SECID metadata, route, board identifiers and interval-24 candle availability before bulk retrieval is considered successful.

The ingestion contract deliberately does not synchronize series to common dates. Each instrument is downloaded from its own earliest available daily candleborders start. Calendar alignment, missingness treatment and common observation windows belong to later research layers and must not mutate the source series.

## Implemented

- Repository README, Python project configuration and local-data ignore rules.
- Six-series instrument registry and MOEX ISS source registry.
- Agent role, research governance, skill stack and current-state memory.
- MOEX metadata, complete candleborders and first-candle probe.
- Probe JSON now retains both candleborders and durations column schemas.
- Markdown probe report now prints every candleborders row with all original columns and values, including BOARDID and INTERVAL where returned.
- Registry-driven daily candle downloader with raw JSON pages and per-series manifests.
- Full-download mode resolves its own start date from the earliest candleborders row for interval 24. It fails closed if no usable start bound is returned; it no longer silently defaults to 2010-01-01.
- Optional `--start YYYY-MM-DD` remains available as an explicit later lower bound.
- Rolling-overlap update mode and invalid-OHLC repair.
- First-pass structural OHLCV candle audit.
- Unit tests cover complete candleborders reporting and per-series earliest-start selection.

## Important ingestion semantics

- No common-start truncation or cross-series calendar synchronization during download.
- Market-level candle retrieval is not assumed to be equivalent to retrieving each board separately. Returned BOARDID rows are exposed in the report; board semantics still require review.
- Raw MOEX JSON, source timestamps and manifests are retained locally.
- Raw market data stays out of Git.
- A clean OHLC structure does not prove complete trading-session coverage, methodology consistency or economic comparability.
- Index seed/base observations (for example all-100 initial index rows) are not silently removed merely because they look unusual; their treatment must be audited explicitly before return calculations.

## Next local execution

1. `git pull`.
2. `python -m pip install -e ".[dev]"`.
3. `python -m pytest -q`.
4. `python scripts/data/moex_probe.py`.
5. `python scripts/reports/moex_probe_to_markdown.py`.
6. Inspect all six SECIDs, route identities, candleborders columns/BOARDID/INTERVAL rows, supported durations and first candle samples in `docs/data_audit/moex_probe_report.md`.
7. If all six interval-24 routes are confirmed, run the full independent-history download: `python scripts/data/moex_download_candles.py --mode full`. Do not pass a shared `--start`.
8. Run the structural audit and inspect each series' actual first/last candle, row count, invalid OHLC count and unresolved issues.

No small test download is planned. The first bulk retrieval is intended to be the full available history per series, after the six-series live probe confirms routes and candleborders.

## Execution boundary

The assistant can author repository files and inspect GitHub state. It cannot execute code on the owner's local Windows machine or write local datasets directly. No claim of successful local test execution, live MOEX access or completed bulk download is made.
