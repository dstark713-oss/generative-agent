"""Point-in-time descriptive market-state report for reasoning support.

This module reads existing local series and writes a Markdown report only.
It does not modify source data, produce forecasts or expose a generator input.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any
import json

import numpy as np
import pandas as pd
import yaml

from generative_agent.research.eda_1d import load_prices, one_step_returns


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid config: {path}")
    return value


def _finite(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if np.isfinite(number) else None


def _past_percentile(history: pd.Series, current: float) -> tuple[float | None, int]:
    """Empirical percentile of current against strictly prior finite observations."""
    prior = history.iloc[:-1].to_numpy(dtype=np.float64)
    prior = prior[np.isfinite(prior)]
    if not np.isfinite(current) or prior.size == 0:
        return None, int(prior.size)
    # Mid-rank handles ties without assuming a parametric distribution.
    less = np.count_nonzero(prior < current)
    equal = np.count_nonzero(prior == current)
    return float(100.0 * (less + 0.5 * equal) / prior.size), int(prior.size)


def _rolling_rv(returns: pd.Series, window: int, annualization: float) -> pd.Series:
    # Rolling calculations are delegated to pandas' vectorized window implementation.
    return returns.rolling(window, min_periods=window).std(ddof=1) * np.sqrt(annualization)


def _rolling_return(returns: pd.Series, window: int) -> pd.Series:
    return returns.rolling(window, min_periods=window).sum()


def _distribution_row(series_id: str, values: pd.Series) -> dict[str, Any]:
    x = values.dropna().to_numpy(dtype=np.float64)
    if x.size == 0:
        return {"series": series_id, "n": 0}
    q = np.quantile(x, [.01, .05, .25, .50, .75, .95, .99])
    left = x[x <= q[1]]
    right = x[x >= q[5]]
    return {
        "series": series_id, "n": int(x.size),
        "mean": float(np.mean(x)), "median": float(np.median(x)),
        "std": float(np.std(x, ddof=1)) if x.size > 1 else None,
        "skew": float(pd.Series(x).skew()) if x.size > 2 else None,
        "excess_kurtosis": float(pd.Series(x).kurt()) if x.size > 3 else None,
        "q01": float(q[0]), "q05": float(q[1]), "q25": float(q[2]),
        "q50": float(q[3]), "q75": float(q[4]), "q95": float(q[5]),
        "q99": float(q[6]),
        "left_es05": float(np.mean(left)) if left.size else None,
        "right_es95": float(np.mean(right)) if right.size else None,
        "left_tail_n": int(left.size), "right_tail_n": int(right.size),
    }


def _state_tables(
    returns: dict[str, pd.DataFrame],
    rv_windows: list[int],
    return_windows: list[int],
    annualization: float,
    min_reference: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    state_rows: list[dict[str, Any]] = []
    distribution_rows: list[dict[str, Any]] = []
    for sid, frame in returns.items():
        r = frame["log_return"].astype(float)
        row: dict[str, Any] = {
            "series": sid,
            "latest_observation": str(frame.index[-1].date()) if len(frame) else None,
            "observations": int(r.notna().sum()),
            "last_1_step_return": _finite(r.iloc[-1]) if len(r) else None,
        }
        for window in return_windows:
            rolling = _rolling_return(r, window)
            current = _finite(rolling.iloc[-1]) if len(rolling) else None
            pct, n_ref = _past_percentile(rolling, current if current is not None else np.nan)
            row[f"return_{window}s"] = current
            row[f"return_{window}s_past_pct"] = pct if n_ref >= min_reference else None
            row[f"return_{window}s_reference_n"] = n_ref
        for window in rv_windows:
            rolling = _rolling_rv(r, window, annualization)
            current = _finite(rolling.iloc[-1]) if len(rolling) else None
            pct, n_ref = _past_percentile(rolling, current if current is not None else np.nan)
            row[f"rv_{window}_ann"] = current
            row[f"rv_{window}_past_pct"] = pct if n_ref >= min_reference else None
            row[f"rv_{window}_reference_n"] = n_ref
        if 20 in rv_windows and 60 in rv_windows:
            rv20, rv60 = row.get("rv_20_ann"), row.get("rv_60_ann")
            row["rv20_to_rv60_ratio"] = (
                float(rv20 / rv60) if rv20 is not None and rv60 not in (None, 0.0) else None
            )
        row["state_support"] = (
            "usable" if all(row.get(f"rv_{w}_ann") is not None for w in rv_windows)
            and all(row.get(f"rv_{w}_reference_n", 0) >= min_reference for w in rv_windows)
            else "limited"
        )
        state_rows.append(row)
        distribution_rows.append(_distribution_row(sid, r))
    return pd.DataFrame(state_rows), pd.DataFrame(distribution_rows)


def _dependence_table(
    returns: dict[str, pd.DataFrame], window: int, min_pair_n: int,
) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    ids = list(returns)
    for i, left_id in enumerate(ids):
        left = returns[left_id]["log_return"].rename("left")
        for right_id in ids[i + 1:]:
            right = returns[right_id]["log_return"].rename("right")
            aligned = pd.concat([left, right], axis=1, join="inner").dropna()
            if aligned.empty:
                continue
            current = aligned.tail(window)
            corr_current = _finite(current["left"].corr(current["right"])) if len(current) >= 3 else None
            corr_full = _finite(aligned["left"].corr(aligned["right"])) if len(aligned) >= 3 else None
            rows.append({
                "series_a": left_id, "series_b": right_id,
                "current_window_observations": int(len(current)),
                "current_corr": corr_current if len(current) >= min_pair_n else None,
                "full_overlap_corr_descriptive": corr_full,
                "full_overlap_n": int(len(aligned)),
                "support_status": "usable" if len(current) >= min_pair_n else "limited",
            })
    return pd.DataFrame(rows)


def _md_table(frame: pd.DataFrame, columns: list[str] | None = None) -> str:
    if frame.empty:
        return "_No supported observations._"
    view = frame[columns].copy() if columns else frame.copy()
    for col in view.select_dtypes(include=["float", "float64", "float32"]).columns:
        view[col] = view[col].map(lambda x: "" if pd.isna(x) else f"{x:.5f}")
    headers = [str(x) for x in view.columns]
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join(["---"] * len(headers)) + " |"]
    for values in view.itertuples(index=False, name=None):
        cells = [str(x).replace("|", "\\|").replace("\n", " ") for x in values]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def build_report(
    audit: pd.DataFrame,
    state: pd.DataFrame,
    distribution: pd.DataFrame,
    dependence: pd.DataFrame,
    config: dict[str, Any],
    run_timestamp: str,
) -> str:
    lines = [
        "# EDA State Tool — Market State Report", "",
        f"**Run timestamp (UTC):** {run_timestamp}  ",
        "**Purpose:** descriptive, point-in-time market context for the reasoning layer.  ",
        "**Boundary:** this report is not a forecast, trading signal, generator input or probability contract.",
        "",
        "## Data coverage and freshness", "",
        _md_table(audit), "",
        "Source histories remain independent. Returns are calculated between consecutive available source observations; no common-start truncation or interpolation is performed.",
        "",
        "## Current market state", "",
        _md_table(state), "",
        "Returns are cumulative log returns over the stated number of source observations. RV is annualized sample standard deviation over the stated rolling window. Past percentiles compare the latest rolling value only with strictly earlier rolling observations. They are descriptive ranks, not probabilities of future outcomes.",
        "",
        "## Historical distribution context", "",
        _md_table(distribution), "",
        "Distribution statistics use each series' available historical sample. They describe the sample and must not be copied into forecast probabilities without a separate, explicit reasoning step. Tail estimates can be unstable when extreme-event support is small.",
        "",
        "## Current cross-series dependence", "",
        _md_table(dependence), "",
        f"Current correlation uses the latest {int(config['dependence_window'])} pairwise common observations. Full-overlap correlation is included only as retrospective context. Pairwise overlap is calculated separately for each pair; no global common calendar is imposed.",
        "",
        "## Evidence quality and interpretation limits", "",
        f"- Minimum prior observations for percentile display: {int(config['minimum_reference_observations'])}.",
        f"- Minimum pairwise observations for current correlation: {int(config['minimum_pair_observations'])}.",
        "- A metric below its support threshold is blank or marked limited, not replaced with a guessed value.",
        "- No statistical-significance gate is imposed on every metric. Support, sample size and interpretation limits are shown instead.",
        "- The report does not infer a future regime transition, conditional tail probability or causal relationship.",
        "- The report reads the existing dataset only. It does not refresh, rewrite, clean or rebuild source data.",
        "- This report is an information source for reasoning. The generator receives only the Probability Input JSON authored after reasoning.",
        "",
    ]
    return "\n".join(lines)


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = _read_yaml(config_path)
    prices, audit = load_prices(root, config)
    returns = one_step_returns(prices)
    state, distribution = _state_tables(
        returns,
        [int(x) for x in config["rv_windows"]],
        [int(x) for x in config["return_windows"]],
        float(config["annualization_factor"]),
        int(config["minimum_reference_observations"]),
    )
    dependence = _dependence_table(
        returns, int(config["dependence_window"]),
        int(config["minimum_pair_observations"]),
    )
    now = pd.Timestamp.now(tz="UTC").normalize()
    latest_dates = pd.to_datetime(audit["date_end"], errors="coerce", utc=True)
    audit["freshness_age_calendar_days"] = (now - latest_dates.dt.normalize()).dt.days
    stale_after = int(config.get("stale_after_calendar_days", 7))
    audit["freshness_status"] = np.where(
        audit["freshness_age_calendar_days"] <= stale_after, "current", "stale"
    )
    timestamp = pd.Timestamp.now(tz="UTC").isoformat()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        build_report(audit, state, distribution, dependence, config, timestamp),
        encoding="utf-8",
    )
    return {"report": report_path}


__all__ = ["run", "build_report"]
