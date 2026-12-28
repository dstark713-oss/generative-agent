"""Market-group-aware calendar screen; never modifies source prices or returns."""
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
    sessions: pd.DatetimeIndex | None,
    timezone: str = "Europe/Moscow",
    market_group: str = "unspecified",
    known_closures: list[dict[str, Any]] | None = None,
    calendar_verified: bool = True,
) -> pd.DataFrame:
    """Classify intervals without inferring missing sessions from an unsupported calendar."""
    observed = pd.DatetimeIndex([_session_date(x, timezone) for x in observations])
    closures = known_closures or []
    rows: list[dict[str, Any]] = []

    if not calendar_verified or sessions is None:
        for previous, current in zip(observed[:-1], observed[1:]):
            rows.append({
                "series": series_id, "market_group": market_group,
                "previous_observation": previous.date().isoformat(),
                "current_observation": current.date().isoformat(),
                "elapsed_calendar_days": int((current - previous).days),
                "expected_sessions_between": pd.NA,
                "missing_expected_sessions": pd.NA,
                "missing_session_dates": "",
                "known_closure_dates": "",
                "classification": "market_calendar_unverified",
            })
        return pd.DataFrame(rows)

    expected = pd.DatetimeIndex(sessions).tz_localize(None).normalize().unique().sort_values()
    session_set = set(expected)
    coverage_start = expected.min() if len(expected) else None
    coverage_end = expected.max() if len(expected) else None

    for previous, current in zip(observed[:-1], observed[1:]):
        in_coverage = (
            coverage_start is not None and coverage_end is not None
            and previous >= coverage_start and current <= coverage_end
        )
        if not in_coverage:
            rows.append({
                "series": series_id, "market_group": market_group,
                "previous_observation": previous.date().isoformat(),
                "current_observation": current.date().isoformat(),
                "elapsed_calendar_days": int((current - previous).days),
                "expected_sessions_between": pd.NA,
                "missing_expected_sessions": pd.NA,
                "missing_session_dates": "", "known_closure_dates": "",
                "classification": "calendar_out_of_coverage",
            })
            continue

        between = expected[(expected > previous) & (expected <= current)]
        closure_dates: list[pd.Timestamp] = []
        for closure in closures:
            start = pd.Timestamp(closure["start"]).normalize()
            end = pd.Timestamp(closure["end"]).normalize()
            closure_dates.extend(d for d in between if start <= d <= end)
        closure_set = set(closure_dates)
        effective = pd.DatetimeIndex([d for d in between if d not in closure_set])
        missing = effective[effective < current]
        observation_off_calendar = previous not in session_set or current not in session_set
        if len(missing):
            classification = (
                "missing_expected_sessions_with_known_closure"
                if closure_dates else "missing_expected_sessions"
            )
        elif closure_dates:
            classification = "known_market_closure_only"
        elif observation_off_calendar:
            classification = "observation_off_calendar"
        else:
            classification = "adjacent_sessions"

        rows.append({
            "series": series_id, "market_group": market_group,
            "previous_observation": previous.date().isoformat(),
            "current_observation": current.date().isoformat(),
            "elapsed_calendar_days": int((current - previous).days),
            "expected_sessions_between": int(len(between)),
            "missing_expected_sessions": int(len(missing)),
            "missing_session_dates": ";".join(d.date().isoformat() for d in missing),
            "known_closure_dates": ";".join(
                d.date().isoformat() for d in sorted(closure_set)
            ),
            "classification": classification,
        })
    return pd.DataFrame(rows)


def summarize(intervals: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for sid, frame in intervals.groupby("series", sort=True):
        missing = frame[frame.missing_expected_sessions.fillna(0) > 0]
        rows.append({
            "series": sid,
            "market_group": str(frame.market_group.iloc[0]),
            "intervals": int(len(frame)),
            "adjacent_sessions": int((frame.classification == "adjacent_sessions").sum()),
            "known_market_closure_only": int(
                (frame.classification == "known_market_closure_only").sum()
            ),
            "observations_off_calendar_intervals": int(
                (frame.classification == "observation_off_calendar").sum()
            ),
            "intervals_with_missing_sessions": int(len(missing)),
            "missing_sessions_total": int(missing.missing_expected_sessions.sum()),
            "max_missing_sessions_in_interval": (
                int(missing.missing_expected_sessions.max()) if len(missing) else 0
            ),
            "calendar_unverified_intervals": int(
                (frame.classification == "market_calendar_unverified").sum()
            ),
            "intervals_outside_calendar_coverage": int(
                (frame.classification == "calendar_out_of_coverage").sum()
            ),
            "max_elapsed_calendar_days": int(frame.elapsed_calendar_days.max()),
        })
    return pd.DataFrame(rows)


def build_report(
    summary: pd.DataFrame,
    intervals: pd.DataFrame,
    calendar_version: str,
    group_config: dict[str, Any],
    requested_start: str,
    requested_end: str,
) -> str:
    anomaly_mask = ~intervals.classification.isin(
        ["adjacent_sessions", "known_market_closure_only"]
    )
    anomalies = intervals.loc[anomaly_mask].copy()
    # Keep the report readable: at most 10 most material intervals per series.
    if not anomalies.empty:
        anomalies = (
            anomalies.sort_values(
                ["series", "missing_expected_sessions", "elapsed_calendar_days"],
                ascending=[True, False, False], na_position="last",
            ).groupby("series", sort=True).head(10)
        )
        anomaly_table = anomalies[[
            "series", "market_group", "previous_observation", "current_observation",
            "elapsed_calendar_days", "missing_expected_sessions", "classification",
        ]].to_markdown(index=False)
    else:
        anomaly_table = "_No candidate intervals._"

    group_lines = []
    for name, cfg in group_config.items():
        calendar_name = cfg.get("calendar_name") or "not configured"
        state = "screening calendar" if cfg.get("calendar_verified", False) else "unverified"
        group_lines.append(
            f"- `{name}`: series={', '.join(cfg['series_ids'])}; "
            f"calendar=`{calendar_name}`; status={state}."
        )
        for closure in cfg.get("known_closures", []):
            group_lines.append(
                f"  - Known closure {closure['start']} to {closure['end']}: "
                f"{closure['reason']} ([MOEX notice]({closure['source']}))."
            )

    return "\n".join([
        "# Market-Grouped Calendar Screen", "",
        f"- Source-data date range: `{requested_start}` to `{requested_end}`",
        f"- exchange-calendars package: `{calendar_version}`",
        "- This is a calendar metadata screen, not a dataset acceptance or repair step.",
        "- Source Parquet files, prices and returns are read-only and are not modified.", "",
        "## Market groups", "", *group_lines, "",
        "## Per-series summary", "", summary.to_markdown(index=False), "",
        "## Candidate intervals (maximum 10 per series)", "", anomaly_table, "",
        "## Classification", "",
        "- `adjacent_sessions`: consecutive sessions under the configured screening calendar.",
        "- `known_market_closure_only`: the interval crosses a documented closure; those dates are "
        "excluded from expected-session counts.",
        "- `missing_expected_sessions`: candidate missing observations under the configured calendar, "
        "not proof of a source defect.",
        "- `market_calendar_unverified`: no suitable market-specific calendar is configured; "
        "no missing-session claim is made.",
        "- `calendar_out_of_coverage`: interval touches dates outside package coverage.",
        "",
        "Calendar results never authorize deleting, interpolating, rescaling, or re-downloading data. "
        "A flagged interval is metadata for interpretation only. The XMOS calendar is a third-party "
        "screening schedule, not an authoritative reconstruction of every historical MOEX market session.",
        "",
    ])


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = read_config(config_path)
    prices, _ = load_prices(root, config)
    timezone = str(config.get("timezone", "Europe/Moscow"))
    start = min(s.index.min() for s in prices.values()).date().isoformat()
    end = max(s.index.max() for s in prices.values()).date().isoformat()
    group_config = config["market_groups"]

    frames = []
    for group_name, group in group_config.items():
        for sid in group["series_ids"]:
            if sid not in prices:
                continue
            if group.get("calendar_verified", False):
                calendar = xcals.get_calendar(str(group["calendar_name"]))
                requested_start = pd.Timestamp(prices[sid].index.min()).tz_localize(None)
                requested_end = pd.Timestamp(prices[sid].index.max()).tz_localize(None)
                coverage_start = max(requested_start, calendar.first_session.tz_localize(None))
                coverage_end = min(requested_end, calendar.last_session.tz_localize(None))
                sessions = (
                    calendar.sessions_in_range(coverage_start, coverage_end)
                    if coverage_start <= coverage_end else pd.DatetimeIndex([])
                )
            else:
                sessions = None
            frames.append(audit_series(
                sid, prices[sid].index, sessions, timezone, group_name,
                group.get("known_closures", []), bool(group.get("calendar_verified", False)),
            ))

    intervals = pd.concat(frames, ignore_index=True)
    summary = summarize(intervals)
    output_dir = root / config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)
    interval_path = output_dir / "calendar_intervals.csv"
    summary_path = output_dir / "calendar_summary.csv"
    intervals.to_csv(interval_path, index=False)
    summary.to_csv(summary_path, index=False)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(build_report(
        summary, intervals, version("exchange-calendars"), group_config, start, end,
    ), encoding="utf-8")
    return {"calendar_intervals": interval_path, "calendar_summary": summary_path, "report": report_path}
