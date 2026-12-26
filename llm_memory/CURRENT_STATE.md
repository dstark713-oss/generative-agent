# Current State

Updated: 2026-12-26

## Project status

Repository bootstrap committed. MOEX probe, daily candle downloader and structural candle audit are authored but have not yet been executed on the owner's local Windows machine. No downloaded dataset has been verified and no forecasting model exists.

## Initial universe

All four initial research series are in the first ingestion scope:

- IMOEX — MOEX equity index.
- GLDRUB_TOM — gold/ruble instrument.
- CNYRUB_TOM — yuan/ruble instrument.
- RGBI — Russian government bond index.

The data layer uses MOEX ISS `candles` and `candleborders`, not `/history`, for price bars. Daily candles are interval `24`. Index and currency/commodity-FX instruments share a storage and audit contract, while engine/market/board routing remains instrument-specific and subject to probe confirmation.

ETF and futures instruments are not yet registered. They require separate instrument definitions and audited adjustment/roll conventions.

## Implemented

- Repository README, Python project configuration and local-data ignore rules.
- Instrument and MOEX ISS source registries for all four initial series.
- Agent role, research governance, skill stack and current-state memory.
- MOEX metadata, candleborders and first-candle probe.
- Registry-driven daily candle downloader for all enabled initial series, retaining raw JSON pages and manifests.
- First-pass structural OHLCV candle audit.
- MOEX candle access assessment and staged audit documentation.

## Current data-access status

Candle availability is instrument-, engine-, market-, board- and interval-specific. The live probe must establish the exact route, board, supported interval and available date range for each series. Do not infer candle access from the separate `/history` access policy. Configured SECIDs and market paths remain provisional until the probe confirms them.

## Next actions

1. Owner runs the MOEX probe and returns `data/interim/moex_probe.json` or console output.
2. Review exact SECID, engine, market, board, candle columns, interval and candleborders results. Correct the registry before treating it as canonical.
3. Download daily candles for all four series from the requested start date, bounded by actual availability.
4. Run the initial OHLCV structural audit.
5. Inspect index methodology, trading calendars, missing sessions, candle sessions/timezones and historical continuity.
6. Only then begin regime and cross-asset dependency research.

## Execution boundary

The assistant can author repository files and inspect public GitHub/API documentation. It cannot execute code on the owner's local Windows machine or write local datasets directly. No claim of successful local download or test execution has been made.


## MOEX transport and refresh implementation (2026-12-26)

The MOEX HTTP transport now uses Python standard-library `urllib.request`, following the working transport pattern in the frozen `pipeline` repository. TLS verification remains enabled; no `verify=False`, custom certificate bypass or new CA bundle was introduced. Retryable HTTP/network errors use bounded exponential backoff and JSON response shape is validated.

Implemented:
- Shared `scripts/data/moex_http.py` transport used by probe and candle downloader.
- Probe now uses urllib rather than requests.
- Candle downloader supports `--mode full` and `--mode update`.
- Update mode refreshes a rolling overlap window (default 14 calendar days), allowing delayed/revised candles to replace previous rows.
- Update mode scans existing Parquet rows for invalid OHLC values and re-requests those dates individually.
- Only valid OHLC source candles are retained; existing rows are replaced only by valid newer source rows.
- Parquet output is atomically replaced after the full instrument operation succeeds. Request failure leaves the prior Parquet file unchanged.
- Raw pages, candleborders, per-series manifests and a run report are retained locally.
- Unresolved invalid rows are reported. Calendar gaps are not inferred without an authoritative trading calendar.
- `requests` removed from project dependencies.
- Unit tests and GitHub Actions workflow added.

GitHub Actions run for commit `785846fa900e4f1d60bc6c49b3f2ecccaa49a89d` completed successfully: 5 tests passed. This is CI validation on GitHub's Ubuntu/Python 3.11 runner, not execution on the owner's Windows machine and not a live MOEX data-access test.

Next local steps:
1. `git pull`.
2. `python -m pytest -q`.
3. Run `python scripts/data/moex_probe.py` and review live route/board/candle availability before bulk download.
4. After probe validation, run full initial download.
5. Subsequent daily refresh: `python scripts/data/moex_download_candles.py --mode update --overlap-days 14`.

Do not claim live MOEX access, verified instrument routes, downloaded datasets or local Windows test success until the owner returns those results.
