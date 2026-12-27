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
