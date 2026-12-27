from __future__ import annotations

import pandas as pd

from generative_agent.research.calendar_audit import audit_series, summarize, build_report


def test_long_calendar_gap_is_normal_when_no_session_was_skipped():
    result = audit_series("x", pd.DatetimeIndex(["2024-05-08", "2024-05-13"]),
                          pd.DatetimeIndex(["2024-05-08", "2024-05-13"]))
    assert result.iloc[0].classification == "adjacent_sessions"


def test_missing_expected_session_is_candidate_not_data_repair():
    result = audit_series("x", pd.DatetimeIndex(["2024-11-01", "2024-11-05"]),
                          pd.DatetimeIndex(["2024-11-01", "2024-11-04", "2024-11-05"]))
    assert result.iloc[0].classification == "missing_expected_sessions"
    assert result.iloc[0].missing_session_dates == "2024-11-04"


def test_observation_on_non_session_is_separately_flagged():
    result = audit_series(
        "x", pd.DatetimeIndex(["2024-05-08", "2024-05-11"]),
        pd.DatetimeIndex(["2024-05-08", "2024-05-13"]),
    )
    assert result.iloc[0].classification == "observation_off_calendar"


def test_known_market_closure_is_not_counted_as_missing():
    result = audit_series(
        "x", pd.DatetimeIndex(["2022-02-25", "2022-03-24"]),
        pd.bdate_range("2022-02-25", "2022-03-24"),
        known_closures=[{"start": "2022-02-28", "end": "2022-03-23"}],
    )
    row = result.iloc[0]
    assert row.classification == "known_market_closure_only"
    assert row.missing_expected_sessions == 0
    assert "2022-03-23" in row.known_closure_dates


def test_unsupported_market_calendar_never_claims_missing_sessions():
    result = audit_series(
        "fx", pd.DatetimeIndex(["2022-02-25", "2022-03-03"]), None,
        market_group="fx", calendar_verified=False,
    )
    assert result.iloc[0].classification == "market_calendar_unverified"
    assert pd.isna(result.iloc[0].missing_expected_sessions)


def test_out_of_coverage_is_unverified():
    result = audit_series("x", pd.DatetimeIndex(["2026-12-25", "2026-12-26"]),
                          pd.DatetimeIndex(["2026-12-25"]))
    assert result.iloc[0].classification == "calendar_out_of_coverage"
    assert pd.isna(result.iloc[0].missing_expected_sessions)


def test_summary_counts_groups_and_unverified_intervals():
    intervals = audit_series(
        "fx", pd.DatetimeIndex(["2022-02-25", "2022-03-03"]), None,
        market_group="fx", calendar_verified=False,
    )
    summary = summarize(intervals)
    assert summary.iloc[0].market_group == "fx"
    assert summary.iloc[0].calendar_unverified_intervals == 1


def test_report_is_bounded_and_explains_immutability():
    intervals = pd.DataFrame([{
        "series": "x", "market_group": "equity", "previous_observation": "2020-01-01",
        "current_observation": "2020-01-05", "elapsed_calendar_days": 4,
        "missing_expected_sessions": 1, "classification": "missing_expected_sessions",
    }])
    summary = pd.DataFrame([{"series": "x", "market_group": "equity", "intervals": 1}])
    report = build_report(summary, intervals, "test", {
        "equity": {"series_ids": ["x"], "calendar_name": "XMOS", "calendar_verified": True}
    }, "2020-01-01", "2020-01-05")
    assert "not a dataset acceptance" in report
    assert "never authorize" in report
