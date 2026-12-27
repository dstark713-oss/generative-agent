"""Historical source-observation audit against an exchange session calendar.

This is a data-quality diagnostic. It does not alter prices or returns and does not
assume that calendar-day gaps imply missing market observations.
"""
from __future__ import annotations

from importlib.metadata import version
from pathlib import Path
from typing import Any

import exchange_calendars as xcals
import pandas as pd
import yaml

from generative_agent.research.eda_1d import load_prices


def read_config(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def _session_date(value: Any, timezone: str) -> pd.Timestamp:
    stamp = pd.Timestamp(value)
    if stamp.tzinfo is not None:
        stamp = stamp.tz_convert(timezone).tz_localize(None)
    return stamp.normalize()


def audit_series(
    series_id: str,
    observations: pd.DatetimeIndex,
    sessions: pd.DatetimeIndex,
    timezone: str = "Europe/Moscow",
) -> pd.DataFrame:
    """Classify each adjacent source-observation interval by expected sessions."""
    observed = pd.DatetimeIndex([_session_date(x, timezone) for x in observations])
    expected = pd.DatetimeIndex(sessions).tz_localize(None).normalize().unique().sort_values()
    session_set = set(expected)
    rows: list[dict[str, Any]] = []

    coverage_start = expected.min() if len(expected) else None
    coverage_end = expected.max() if len(expected) else None

    for previous, current in zip(observed[:-1], observed[1:]):
        in_coverage = (
            coverage_start is not None
            and coverage_end is not None
            and previous >= coverage_start
            and current <= coverage_end
        )
        if not in_coverage:
            rows.append({
                "series": series_id,
                "previous_observation": previous.date().isoformat(),
                "current_observation": current.date().isoformat(),
                "elapsed_calendar_days": int((current - previous).days),
                "previous_observation_is_session": pd.NA,
                "current_observation_is_session": pd.NA,
                "expected_sessions_between": pd.NA,
                "missing_expected_sessions": pd.NA,
                "missing_session_dates": "",
                "classification": "calendar_out_of_coverage",
            })
            continue

        previous_in_calendar = previous in session_set
        current_in_calendar = current in session_set
        between = expected[(expected > previous) & (expected <= current)]
        missing = between[between < current] if current_in_calendar else between

        if len(missing):
            classification = "missing_expected_sessions"
        elif not previous_in_calendar or not current_in_calendar:
            classification = "observation_off_calendar"
        else:
            classification = "adjacent_sessions"

        rows.append({
            "series": series_id,
            "previous_observation": previous.date().isoformat(),
            "current_observation": current.date().isoformat(),
            "elapsed_calendar_days": int((current - previous).days),
            "previous_observation_is_session": previous_in_calendar,
            "current_observation_is_session": current_in_calendar,
            "expected_sessions_between": int(len(between)),
            "missing_expected_sessions": int(len(missing)),
            "missing_session_dates": ";".join(x.date().isoformat() for x in missing),
            "classification": classification,
        })
    return pd.DataFrame(rows)


def summarize(intervals: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for sid, frame in intervals.groupby("series", sort=True):
        missing = frame[frame.missing_expected_sessions.fillna(0) > 0]
        off_calendar = frame[frame.classification == "observation_off_calendar"]
        rows.append({
            "series": sid,
            "intervals": int(len(frame)),
            "adjacent_sessions": int((frame.classification == "adjacent_sessions").sum()),
            "intervals_with_missing_sessions": int(len(missing)),
            "missing_sessions_total": int(missing.missing_expected_sessions.sum()),
            "max_missing_sessions_in_interval": (
                int(missing.missing_expected_sessions.max()) if len(missing) else 0
            ),
            "observations_off_calendar_intervals": int(len(off_calendar)),
            "intervals_outside_calendar_coverage": int(
                (frame.classification == "calendar_out_of_coverage").sum()
            ),
            "max_elapsed_calendar_days": int(frame.elapsed_calendar_days.max()),
        })
    return pd.DataFrame(rows)


def build_report(
    summary: pd.DataFrame,
    intervals: pd.DataFrame,
    calendar_name: str,
    calendar_version: str,
    coverage_start: str,
    coverage_end: str,
    requested_start: str,
    requested_end: str,
) -> str:
    anomalies = intervals[
        intervals.classification != "adjacent_sessions"
    ].copy()
    if anomalies.empty:
        anomaly_table = "_No non-adjacent or off-calendar intervals detected._"
    else:
        cols = [
            "series", "previous_observation", "current_observation",
            "elapsed_calendar_days", "expected_sessions_between",
            "missing_expected_sessions", "missing_session_dates", "classification",
        ]
        anomaly_table = anomalies[cols].to_markdown(index=False)
    return "\n".join([
        "# Historical Trading-Calendar Audit", "",
        f"- Calendar: `{calendar_name}`",
        f"- exchange-calendars package: `{calendar_version}`",
        "- Timezone used to map source timestamps to session dates: `Europe/Moscow`",
        f"- Calendar supported coverage: `{coverage_start}` to `{coverage_end}`",
        f"- Requested source-data range: `{requested_start}` to `{requested_end}`",
        "- Intervals outside supported calendar coverage are marked `calendar_out_of_coverage`; "
        "they are not classified as missing sessions or off-calendar observations.",
        "- Scope: classify adjacent source observations; no price or return is modified.", "",
        "## Per-series summary", "",
        summary.to_markdown(index=False), "",
        "## Non-adjacent / off-calendar intervals", "",
        anomaly_table, "",
        "## Interpretation", "",
        "- `adjacent_sessions`: the observations are on consecutive sessions in the configured calendar. "
        "A long calendar-day gap can therefore be a normal holiday closure.",
        "- `missing_expected_sessions`: one or more calendar sessions occur between two observed bars. "
        "The close-to-close return spans multiple expected sessions and must not be treated as an ordinary "
        "single-session innovation without an explicit policy.",
        "- `observation_off_calendar`: at least one source observation date is not a session in the "
        "configured calendar. This can indicate a timestamp convention, a market-specific calendar "
        "difference, or a source-data issue; it is not automatically a bad bar.",
        "- `calendar_out_of_coverage`: the interval touches dates outside the package's supported "
        "calendar range. No missing-session conclusion is made for that interval.",
        "",
        "The calendar is a maintained third-party schedule, not an authoritative reconstruction of every "
        "historical MOEX market/board exception. Treat flagged dates as candidates for source-level review. "
        "Do not silently delete, rescale, or interpolate any observation based on this report.",
        "",
    ])


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = read_config(config_path)
    prices, _ = load_prices(root, config)
    calendar_name = str(config["calendar_name"])
    timezone = str(config.get("timezone", "Europe/Moscow"))
    start = min(s.index.min() for s in prices.values()).date().isoformat()
    end = max(s.index.max() for s in prices.values()).date().isoformat()
    # Calendar packages have finite supported bounds. Clamp the requested data
    # range to those bounds and mark any intervals beyond them as unverified.
    calendar = xcals.get_calendar(calendar_name)
    requested_start = pd.Timestamp(start)
    requested_end = pd.Timestamp(end)
    coverage_start = max(requested_start, calendar.first_session.tz_localize(None))
    coverage_end = min(requested_end, calendar.last_session.tz_localize(None))
    if coverage_start <= coverage_end:
        sessions = calendar.sessions_in_range(coverage_start, coverage_end)
    else:
        sessions = pd.DatetimeIndex([])
    frames = [
        audit_series(sid, series.index, sessions, timezone)
        for sid, series in prices.items()
    ]
    intervals = pd.concat(frames, ignore_index=True)
    summary = summarize(intervals)
    output_dir = root / config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)
    interval_path = output_dir / "calendar_intervals.csv"
    summary_path = output_dir / "calendar_summary.csv"
    intervals.to_csv(interval_path, index=False)
    summary.to_csv(summary_path, index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        build_report(
            summary,
            intervals,
            calendar_name,
            version("exchange-calendars"),
            calendar.first_session.date().isoformat(),
            calendar.last_session.date().isoformat(),
            start,
            end,
        ),
        encoding="utf-8",
    )
    return {
        "calendar_intervals": interval_path,
        "calendar_summary": summary_path,
        "report": report_path,
    }
