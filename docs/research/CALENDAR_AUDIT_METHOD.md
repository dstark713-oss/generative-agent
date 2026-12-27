# Market-Grouped Calendar Screen

## Purpose

This is a bounded metadata screen for interpreting intervals between source observations. It is not a recurring dataset audit, data acceptance gate, or data repair pipeline.

## Market groups

- Equity and bond indices use the third-party `XMOS` calendar as a screening schedule. This is not an authoritative reconstruction of every historical MOEX session.
- FX and precious-metals series are explicitly marked `market_calendar_unverified`. The available XMOS schedule is not silently reused as if it were the FX/precious-metals market calendar.

## Documented exceptional closure

For equity/bond index series, 28 February through 23 March 2022 is overlaid as a known market closure. MOEX reported that equity and bond indices were not published on 28 February and 1 March due to the suspension, and announced resumption of IMOEX calculation on 24 March. The overlay prevents those dates from being misclassified as missing source observations. Source: https://www.moex.com/n43973 and https://www.moex.com/n45534.

This is a narrow, source-backed exception, not an attempt to reconstruct every historical market schedule.

## Classifications

- `adjacent_sessions`: consecutive sessions under the configured screening calendar.
- `known_market_closure_only`: interval crosses a documented closure; closure dates are excluded from expected-session counts.
- `missing_expected_sessions`: candidate missing observations under the screening calendar, not proof of a source defect.
- `market_calendar_unverified`: no suitable market-specific calendar is configured; no missing-session claim is made.
- `calendar_out_of_coverage`: interval touches dates outside package coverage.

The report lists no more than ten candidate intervals per series. Full interval-level metadata remains in the local CSV output for optional inspection.

## Data immutability

The script reads local Parquet sources and writes only calendar-audit CSV/report outputs. It never writes to, transforms, deletes, interpolates, rescales, or downloads source data. A calendar flag never authorizes a data change. Re-running this screen is not required for a new research hypothesis.
