from __future__ import annotations

import pandas as pd

from generative_agent.research.calendar_audit import audit_series, summarize


def test_long_calendar_gap_is_normal_when_no_session_was_skipped():
    observations = pd.DatetimeIndex(["2024-05-08", "2024-05-13"])
    sessions = pd.DatetimeIndex(["2024-05-08", "2024-05-13"])
    result = audit_series("x", observations, sessions)
    assert result.iloc[0].classification == "adjacent_sessions"
    assert result.iloc[0].elapsed_calendar_days == 5
    assert result.iloc[0].missing_expected_sessions == 0


def test_missing_expected_session_is_flagged_not_rescaled():
    observations = pd.DatetimeIndex(["2024-11-01", "2024-11-05"])
    sessions = pd.DatetimeIndex(["2024-11-01", "2024-11-04", "2024-11-05"])
    result = audit_series("x", observations, sessions)
    row = result.iloc[0]
    assert row.classification == "missing_expected_sessions"
    assert row.missing_expected_sessions == 1
    assert row.missing_session_dates == "2024-11-04"


def test_observation_on_non_session_is_separately_flagged():
    observations = pd.DatetimeIndex(["2024-05-08", "2024-05-11"])
    sessions = pd.DatetimeIndex(["2024-05-08", "2024-05-13"])
    result = audit_series("x", observations, sessions)
    assert result.iloc[0].classification == "observation_off_calendar"


def test_summary_counts_missing_sessions():
    observations = pd.DatetimeIndex(["2024-11-01", "2024-11-05"])
    sessions = pd.DatetimeIndex(["2024-11-01", "2024-11-04", "2024-11-05"])
    summary = summarize(audit_series("x", observations, sessions))
    assert summary.iloc[0].missing_sessions_total == 1


def test_intervals_outside_calendar_coverage_are_unverified_not_missing():
    observations = pd.DatetimeIndex(["2026-12-25", "2026-12-26"])
    sessions = pd.DatetimeIndex(["2026-12-25"])
    result = audit_series("x", observations, sessions)
    row = result.iloc[0]
    assert row.classification == "calendar_out_of_coverage"
    assert pd.isna(row.missing_expected_sessions)

    summary = summarize(result)
    assert summary.iloc[0].intervals_outside_calendar_coverage == 1
    assert summary.iloc[0].intervals_with_missing_sessions == 0


def test_build_report_receives_explicit_calendar_coverage():
    from generative_agent.research.calendar_audit import build_report

    summary = pd.DataFrame([{'series': 'x', 'intervals': 0}])
    intervals = pd.DataFrame(columns=[
        'series', 'previous_observation', 'current_observation',
        'elapsed_calendar_days', 'expected_sessions_between',
        'missing_expected_sessions', 'missing_session_dates', 'classification',
    ])
    report = build_report(
        summary, intervals, 'XMOS', 'test-version',
        '2020-01-01', '2026-12-25', '2020-01-01', '2026-12-26',
    )
    assert 'Calendar supported coverage: `2020-01-01` to `2026-12-25`' in report
    assert 'Requested source-data range: `2020-01-01` to `2026-12-26`' in report
