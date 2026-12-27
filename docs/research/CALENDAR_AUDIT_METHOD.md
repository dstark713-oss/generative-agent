# Historical Trading-Calendar Audit

## Purpose

This audit answers one narrow question: between two consecutive source observations, did the configured exchange calendar contain any expected sessions with no corresponding source bar?

A long calendar-day gap is not itself an error. Friday-to-Monday, or a multi-day holiday closure, is classified as adjacent sessions when the configured calendar has no intervening session. A missing expected session is different: the observed close-to-close return spans more than one expected market session.

## Method

- Reads the same local Parquet sources and configured research universe as EDA_1D.
- Uses the `XMOS` calendar from `exchange_calendars`, mapping timezone-aware timestamps to Europe/Moscow session dates. Naive source dates are treated as local market dates.
- For each consecutive pair of observed bars, enumerates expected sessions in the interval and records any unobserved session dates.
- Separately flags observations that fall on dates not recognized as sessions by the configured calendar.
- Does not delete, interpolate, divide, or otherwise modify prices or returns.

## Outputs

- `data/processed/calendar_audit/calendar_intervals.csv`: one row per adjacent source-observation interval.
- `data/processed/calendar_audit/calendar_summary.csv`: per-series counts.
- `docs/research/CALENDAR_AUDIT_REPORT.md`: readable anomaly report.

## Run

```bash
pip install -e ".[dev]"
python scripts/research/run_calendar_audit.py
```

## Limitations

`exchange_calendars` is a maintained third-party calendar. Its XMOS schedule is useful for screening but is not an authoritative reconstruction of every historical MOEX market, board, or exceptional-session change. In particular, off-calendar source observations require checking timestamp conventions and market-specific schedules before being called bad data. The report is a historical QA artifact, not a daily runtime dependency of the generator.
