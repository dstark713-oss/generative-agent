"""Build a point-in-time predictor panel and strictly forward targets.

Rows use each series' native observation clock. Predictors include only returns
available at the row timestamp; future outcomes are written to a separate file.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from generative_agent.research.eda_1d import load_prices, one_step_returns


def read_config(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def _rolling_rv(returns: pd.Series, window: int) -> pd.Series:
    """RMS one-step log return over the trailing window, including t."""
    return np.sqrt(returns.pow(2).rolling(window, min_periods=window).mean())


def _ewma_variance(
    returns: pd.Series, half_life: int, warmup_half_lives: int,
) -> pd.Series:
    """Fixed, non-trained EWMA of squared returns with a declared warm-up."""
    decay = float(np.exp(np.log(0.5) / half_life))
    warmup = max(1, int(np.ceil(half_life * warmup_half_lives)))
    return returns.pow(2).ewm(
        alpha=1.0 - decay, adjust=False, min_periods=warmup,
    ).mean()


def _nonoverlap_rv(returns: pd.Series, block_size: int) -> pd.Series:
    """Place complete fixed-grid block RMS only on each block's end timestamp."""
    values = returns.to_numpy(dtype=np.float64)
    result = np.full(values.size, np.nan, dtype=np.float64)
    n_blocks = values.size // block_size
    for block in range(n_blocks):
        start = block * block_size
        end = start + block_size
        result[end - 1] = float(np.sqrt(np.mean(np.square(values[start:end]))))
    return pd.Series(result, index=returns.index, dtype=float)


def build_series_predictors(
    series_id: str,
    frame: pd.DataFrame,
    rv_windows: list[int],
    nonoverlap_block_sizes: list[int],
    ewma_half_lives: list[int],
    ewma_warmup_half_lives: int,
) -> pd.DataFrame:
    returns = frame["log_return"].astype(float)
    out = pd.DataFrame({
        "series": series_id,
        "timestamp": frame.index,
        "last_return": returns.to_numpy(),
        "elapsed_calendar_days": frame["elapsed_calendar_days"].to_numpy(dtype=float),
    })
    for window in rv_windows:
        out[f"rv_{window}"] = _rolling_rv(returns, window).to_numpy()
    for block_size in nonoverlap_block_sizes:
        out[f"nonoverlap_rv_{block_size}"] = _nonoverlap_rv(
            returns, block_size,
        ).to_numpy()
    for half_life in ewma_half_lives:
        out[f"ewma_variance_hl_{half_life}"] = _ewma_variance(
            returns, half_life, ewma_warmup_half_lives,
        ).to_numpy()
    return out


def build_series_targets(
    series_id: str, frame: pd.DataFrame, horizons: list[int],
) -> pd.DataFrame:
    """Forward outcomes use r[t+1] ... r[t+h], never r[t]."""
    returns = frame["log_return"].to_numpy(dtype=np.float64)
    timestamps = pd.DatetimeIndex(frame.index)
    rows: list[dict[str, Any]] = []
    n = len(returns)
    for horizon in horizons:
        for i in range(0, n - horizon):
            future = returns[i + 1:i + horizon + 1]
            end_timestamp = timestamps[i + horizon]
            elapsed = (end_timestamp - timestamps[i]).total_seconds() / 86400.0
            rows.append({
                "series": series_id,
                "timestamp": timestamps[i],
                "horizon_observations": horizon,
                "target_end_timestamp": end_timestamp,
                "forward_return": float(np.sum(future)),
                "forward_rv": float(np.sqrt(np.mean(np.square(future)))),
                "forward_elapsed_calendar_days": float(elapsed),
            })
    columns = [
        "series", "timestamp", "horizon_observations", "target_end_timestamp",
        "forward_return", "forward_rv", "forward_elapsed_calendar_days",
    ]
    return pd.DataFrame(rows, columns=columns)


def build_pit_panel(
    returns: dict[str, pd.DataFrame],
    rv_windows: list[int],
    nonoverlap_block_sizes: list[int],
    ewma_half_lives: list[int],
    ewma_warmup_half_lives: int,
    horizons: list[int],
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if any(x <= 0 for x in rv_windows + nonoverlap_block_sizes + ewma_half_lives + horizons):
        raise ValueError("All windows, half-lives and horizons must be positive integers")
    if len(set(horizons)) != len(horizons):
        raise ValueError("Target horizons must be unique")
    if ewma_warmup_half_lives <= 0:
        raise ValueError("ewma_warmup_half_lives must be positive")

    predictor_frames, target_frames, audit_rows = [], [], []
    for sid, frame in returns.items():
        predictors = build_series_predictors(
            sid, frame, rv_windows, nonoverlap_block_sizes,
            ewma_half_lives, ewma_warmup_half_lives,
        )
        targets = build_series_targets(sid, frame, horizons)
        predictor_frames.append(predictors)
        target_frames.append(targets)

        row: dict[str, Any] = {
            "series": sid,
            "source_observations": int(len(frame)),
            "predictor_rows": int(len(predictors)),
            "first_observation_timestamp": str(frame.index.min()),
            "last_observation_timestamp": str(frame.index.max()),
            "median_elapsed_calendar_days": float(frame["elapsed_calendar_days"].median()),
            "p95_elapsed_calendar_days": float(frame["elapsed_calendar_days"].quantile(.95)),
            "max_elapsed_calendar_days": float(frame["elapsed_calendar_days"].max()),
        }
        feature_columns = [
            c for c in predictors.columns
            if c not in {"series", "timestamp", "last_return", "elapsed_calendar_days"}
        ]
        for column in feature_columns:
            valid = predictors[column].notna()
            row[f"{column}_valid_n"] = int(valid.sum())
            row[f"{column}_missing_share"] = float(1.0 - valid.mean())
            row[f"{column}_first_eligible_timestamp"] = (
                str(predictors.loc[valid, "timestamp"].iloc[0]) if valid.any() else None
            )
        for horizon in horizons:
            count = int((targets["horizon_observations"] == horizon).sum())
            row[f"target_{horizon}_valid_n"] = count
            row[f"target_{horizon}_coverage"] = (
                float(count / len(predictors)) if len(predictors) else 0.0
            )
        candidate_columns = [
            column for column in feature_columns if not column.startswith("nonoverlap_")
        ]
        all_feature_valid = predictors[candidate_columns].notna().all(axis=1)
        row["all_candidate_features_valid_n"] = int(all_feature_valid.sum())
        row["all_candidate_features_first_eligible_timestamp"] = (
            str(predictors.loc[all_feature_valid, "timestamp"].iloc[0])
            if all_feature_valid.any() else None
        )
        audit_rows.append(row)

    predictors_all = pd.concat(predictor_frames, ignore_index=True)
    targets_all = pd.concat(target_frames, ignore_index=True)
    audit = pd.DataFrame(audit_rows)
    return predictors_all, targets_all, audit


def _md_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_No observations._"
    view = frame.copy()
    for column in view.select_dtypes(include=["float"]).columns:
        view[column] = view[column].map(
            lambda value: "" if pd.isna(value) else f"{value:.4f}"
        )
    headers = [str(column) for column in view.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for values in view.itertuples(index=False, name=None):
        cells = [str(value).replace("|", "\\|").replace("\n", " ") for value in values]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def build_report(
    audit: pd.DataFrame,
    rv_windows: list[int],
    nonoverlap_block_sizes: list[int],
    ewma_half_lives: list[int],
    ewma_warmup_half_lives: int,
    horizons: list[int],
) -> str:
    feature_definitions = [
        "- Trailing RV: square root of the mean squared one-step log returns in the last N available observations, including the row timestamp.",
        "- Non-overlapping RV: the same RMS measure on fixed, non-overlapping blocks anchored at the first return; value is populated only at a complete block end.",
        f"- EWMA variance: fixed decay with half-life in observations; no parameter fitting. Values are withheld for the first {ewma_warmup_half_lives} half-lives.",
        "- All feature windows count source observations, not calendar days. Elapsed calendar gaps remain explicit metadata.",
    ]
    target_definitions = [
        "- For horizon h, forward return is the sum of log returns r[t+1] through r[t+h].",
        "- Forward RV is the square root of the mean squared returns over exactly those same h future observations.",
        "- Target end timestamp and elapsed calendar days are stored. Incomplete future windows are omitted, never padded.",
        "- Predictor and target data are written to separate files. The panel does not impose a common calendar across series.",
    ]
    lines = [
        "# PIT Panel: Point-in-Time Predictors and Forward Targets", "",
        "**Status:** deterministic research panel construction. Not a fitted model, forecast, trading signal or generator input.", "",
        "## Row clock and information boundary", "",
        "Each predictor row represents one native source-observation timestamp for one series. No global date intersection, interpolation or calendar resampling is performed. A predictor may use information available at or before that timestamp only.", "",
        "## Predictor definitions", "",
        *feature_definitions,
        f"- Trailing RV windows: {rv_windows}.",
        f"- Fixed non-overlapping diagnostic blocks: {nonoverlap_block_sizes}.",
        f"- EWMA variance half-lives: {ewma_half_lives}.",
        "", "## Forward target definitions", "",
        *target_definitions,
        f"- Forward horizons: {horizons} subsequent source observations.",
        "", "## Coverage and warm-up", "",
        _md_table(audit), "",
        "Feature-specific valid counts, missing shares and first eligible timestamps expose warm-up loss. Target coverage is measured against each series' predictor-row count. Calendar-gap summaries describe the actual source clock; they do not convert observation horizons into calendar-day horizons.", "",
        "## Interpretation boundary", "",
        "- These columns are candidate measurements, not validated predictors. Their usefulness and conditional information content remain to be tested.",
        "- This panel is research evidence for the reasoning layer. It is not a new input contract for the Joint Future Generator.",
        "- H0 versus H1 scale-versus-shape identification is a subsequent experiment and is not performed by this builder.",
        "- The runner reads existing local Parquet files only. It does not refresh, rewrite or repair market data.",
        "",
    ]
    return "\n".join(lines)


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = read_config(config_path)
    prices, _ = load_prices(root, config)
    returns = one_step_returns(prices)
    predictors, targets, audit = build_pit_panel(
        returns,
        [int(x) for x in config["rv_windows"]],
        [int(x) for x in config["nonoverlap_block_sizes"]],
        [int(x) for x in config["ewma_half_lives"]],
        int(config["ewma_warmup_half_lives"]),
        [int(x) for x in config["target_horizons"]],
    )
    output_dir = root / config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "predictors": predictors,
        "targets": targets,
        "audit": audit,
    }
    paths: dict[str, Path] = {}
    for name, frame in outputs.items():
        path = output_dir / f"{name}.csv"
        frame.to_csv(path, index=False)
        paths[name] = path
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        build_report(
            audit, [int(x) for x in config["rv_windows"]],
            [int(x) for x in config["nonoverlap_block_sizes"]],
            [int(x) for x in config["ewma_half_lives"]],
            int(config["ewma_warmup_half_lives"]),
            [int(x) for x in config["target_horizons"]],
        ),
        encoding="utf-8",
    )
    paths["report"] = report_path
    return paths
