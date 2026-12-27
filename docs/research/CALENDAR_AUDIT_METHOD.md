# Market-Grouped Calendar Screen

## Purpose

This is a bounded metadata screen for interpreting intervals between source observations. It is not a recurring dataset audit, data acceptance gate, or data repair pipeline.

## Market groups

- Equity indices (`IMOEX`, `MCFTR`) use the third-party `XMOS` calendar as a screening schedule.
- Bond indices (`RGBI`, `RGBITR`) are separate because their 2022 reopening date differed from the equity market.
- FX and precious-metals series (`CNYRUB_TOM`, `GLDRUB_TOM`) are explicitly marked `market_calendar_unverified`. The available XMOS schedule is not silently reused as if it were the FX/precious-metals market calendar.

## Documented exceptional closures

- Equity indices: 28 February through 23 March 2022. MOEX reported the suspension of equity and bond index publication, then announced that IMOEX calculation would resume on 24 March. Sources: https://www.moex.com/n43973 and https://www.moex.com/n45534.
- Bond indices: 28 February through 20 March 2022. MOEX announced resumption of OFZ trading on 21 March, while the equity market remained closed. Source: https://www.moex.com/n45401.

These are narrow, source-backed overlays, not an attempt to reconstruct every historical market schedule.

## Classifications

- `adjacent_sessions`: consecutive sessions under the configured screening calendar.
- `known_market_closure_only`: interval crosses a documented closure; closure dates are excluded from expected-session counts.
- `missing_expected_sessions`: candidate missing observations under the screening calendar, not proof of a source defect.
- `market_calendar_unverified`: no suitable market-specific calendar is configured; no missing-session claim is made.
- `calendar_out_of_coverage`: interval touches dates outside package coverage.

The report lists no more than ten candidate intervals per series. Full interval-level metadata remains in the local CSV output for optional inspection.

## Data immutability

The script reads local Parquet sources and writes only calendar-audit CSV/report outputs. It never writes to, transforms, deletes, interpolates, rescales, or downloads source data. A calendar flag never authorizes a data change. Re-running this screen is not required for a new research hypothesis.
