"""Descriptive one-step return EDA; no PIT panel or forecasting logic."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
import yaml


def read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def load_prices(root: Path, config: dict[str, Any]) -> tuple[dict[str, pd.Series], pd.DataFrame]:
    universe = read_yaml(root / config["universe_path"])
    prices: dict[str, pd.Series] = {}
    audit: list[dict[str, Any]] = []
    failures: list[str] = []
    for spec in universe["research_series"]:
        if not spec.get("enabled", True):
            continue
        sid = str(spec["id"])
        path = root / config["data_dir"] / f"{sid}_candles.parquet"
        try:
            if not path.exists():
                raise FileNotFoundError(path)
            frame = pd.read_parquet(path)
            if not {"begin", "close"}.issubset(frame.columns):
                raise ValueError("required columns begin/close are missing")
            dates = pd.to_datetime(frame["begin"], errors="coerce")
            close = pd.to_numeric(frame["close"], errors="coerce")
            valid_date = dates.notna()
            if dates.loc[valid_date].duplicated().any():
                raise ValueError("duplicate timestamps; refusing silent deduplication")
            valid_close = close.notna() & np.isfinite(close) & (close > 0)
            valid = valid_date & valid_close
            series = pd.Series(
                close.loc[valid].to_numpy(dtype=float),
                index=pd.DatetimeIndex(dates.loc[valid]),
                name=sid,
            ).sort_index()
            if len(series) < 3:
                raise ValueError("fewer than three valid positive closes")
            prices[sid] = series
            audit.append({
                "series": sid, "source_rows": len(frame), "valid_closes": len(series),
                "invalid_dates_dropped": int((~valid_date).sum()),
                "invalid_closes_dropped": int((valid_date & ~valid_close).sum()),
                "date_start": str(series.index.min().date()),
                "date_end": str(series.index.max().date()),
            })
        except Exception as exc:
            failures.append(f"{sid}: {type(exc).__name__}: {exc}")
    if failures:
        raise RuntimeError("Incomplete configured universe:\n" + "\n".join(failures))
    return prices, pd.DataFrame(audit)


def one_step_returns(prices: dict[str, pd.Series]) -> dict[str, pd.DataFrame]:
    """Close-to-close log changes between consecutive available observations."""
    result: dict[str, pd.DataFrame] = {}
    for sid, close in prices.items():
        frame = pd.DataFrame({"close": close.astype(float)})
        frame["previous_close"] = frame["close"].shift(1)
        frame["log_return"] = np.log(frame["close"]).diff()
        frame["elapsed_calendar_days"] = (
            frame.index.to_series().diff().dt.total_seconds() / 86400.0
        )
        result[sid] = frame.dropna(subset=["log_return"]).copy()
    return result


def _acf(values: np.ndarray, lag: int) -> float:
    x = np.asarray(values, dtype=float)
    if lag <= 0 or len(x) <= lag + 2:
        return float("nan")
    left, right = x[:-lag], x[lag:]
    if np.std(left) == 0 or np.std(right) == 0:
        return float("nan")
    return float(np.corrcoef(left, right)[0, 1])


def _stats(values: pd.Series, quantiles: list[float]) -> dict[str, Any]:
    x = values.dropna().astype(float)
    if x.empty:
        return {"n": 0}
    q = {f"q{int(level * 100):02d}": float(x.quantile(level)) for level in quantiles}
    q05, q95 = float(x.quantile(.05)), float(x.quantile(.95))
    return {
        "n": int(len(x)), "mean": float(x.mean()), "median": float(x.median()),
        "std": float(x.std(ddof=1)) if len(x) > 1 else float("nan"),
        "skew": float(x.skew()) if len(x) > 2 else float("nan"),
        "excess_kurtosis": float(x.kurt()) if len(x) > 3 else float("nan"),
        "positive_share": float((x > 0).mean()), "negative_share": float((x < 0).mean()),
        "zero_share": float((x == 0).mean()), "mean_absolute_return": float(x.abs().mean()),
        "median_absolute_return": float(x.abs().median()),
        "left_es05": float(x[x <= q05].mean()), "right_es95": float(x[x >= q95].mean()),
        "left_q05_event_count": int((x <= q05).sum()),
        "right_q95_event_count": int((x >= q95).sum()), **q,
    }


def distribution_summary(
    returns: dict[str, pd.DataFrame], quantiles: list[float],
) -> pd.DataFrame:
    rows = []
    for sid, frame in returns.items():
        row = _stats(frame["log_return"], quantiles)
        gaps = frame["elapsed_calendar_days"].dropna()
        row.update({
            "series": sid, "date_start": str(frame.index.min().date()),
            "date_end": str(frame.index.max().date()),
            "median_elapsed_calendar_days": float(gaps.median()),
            "p95_elapsed_calendar_days": float(gaps.quantile(.95)),
            "intervals_over_3_calendar_days": int((gaps > 3).sum()),
        })
        rows.append(row)
    return pd.DataFrame(rows)


def dependence_summary(
    returns: dict[str, pd.DataFrame], lags: list[int],
) -> pd.DataFrame:
    rows = []
    for sid, frame in returns.items():
        x = frame["log_return"].to_numpy(dtype=float)
        abs_x, sq_x, signs = np.abs(x), np.square(x), np.sign(x)
        row: dict[str, Any] = {
            "series": sid, "n": len(x),
            "sign_persistence": (
                float(np.mean(signs[1:] == signs[:-1])) if len(signs) > 1 else float("nan")
            ),
        }
        for lag in lags:
            row[f"return_acf_{lag}"] = _acf(x, lag)
            row[f"sign_acf_{lag}"] = _acf(signs, lag)
            row[f"abs_return_acf_{lag}"] = _acf(abs_x, lag)
            row[f"squared_return_acf_{lag}"] = _acf(sq_x, lag)
        rows.append(row)
    return pd.DataFrame(rows)


def nonoverlap_volatility_summary(
    returns: dict[str, pd.DataFrame], block_sizes: list[int],
) -> pd.DataFrame:
    """RMS daily return in fixed non-overlapping observation blocks."""
    rows = []
    for sid, frame in returns.items():
        values = frame["log_return"].to_numpy(dtype=float)
        for size in block_sizes:
            n_blocks = len(values) // size
            if n_blocks < 1:
                continue
            blocks = values[:n_blocks * size].reshape(n_blocks, size)
            rms = np.sqrt(np.mean(np.square(blocks), axis=1))
            rows.append({
                "series": sid, "block_observations": size, "n_blocks": n_blocks,
                "block_rms_mean": float(np.mean(rms)),
                "block_rms_median": float(np.median(rms)),
                "block_rms_p90": float(np.quantile(rms, .90)),
                "block_rms_acf_1": _acf(rms, 1), "block_rms_acf_2": _acf(rms, 2),
                "block_alignment": "anchored_at_first_return_observation",
                "discarded_trailing_observations": int(len(values) - n_blocks * size),
            })
    return pd.DataFrame(rows)


def temporal_stability(
    returns: dict[str, pd.DataFrame], periods: list[dict[str, str]],
    minimum_period_observations: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    period_rows, yearly_rows = [], []
    for sid, frame in returns.items():
        values = frame["log_return"].dropna()
        global_q05, global_q95 = float(values.quantile(.05)), float(values.quantile(.95))
        for period in periods:
            sample = values.loc[
                (values.index >= period["start"]) & (values.index <= period["end"])
            ]
            if sample.empty:
                continue
            stats = _stats(sample, [.05, .50, .95])
            period_rows.append({
                "series": sid, "period": period["label"],
                "date_start": str(sample.index.min().date()),
                "date_end": str(sample.index.max().date()),
                "support_status": (
                    "low_support" if len(sample) < minimum_period_observations else "reported"
                ),
                "full_sample_q05_crossing_share": float((sample <= global_q05).mean()),
                "full_sample_q95_crossing_share": float((sample >= global_q95).mean()),
                **stats,
            })
        for year, sample in values.groupby(values.index.year):
            stats = _stats(sample, [.05, .50, .95])
            yearly_rows.append({
                "series": sid, "year": int(year),
                "support_status": (
                    "low_support" if len(sample) < minimum_period_observations else "reported"
                ),
                "full_sample_q05_crossing_share": float((sample <= global_q05).mean()),
                "full_sample_q95_crossing_share": float((sample >= global_q95).mean()),
                **stats,
            })
    return pd.DataFrame(period_rows), pd.DataFrame(yearly_rows)


def extreme_observations(
    returns: dict[str, pd.DataFrame], n_each_tail: int,
) -> pd.DataFrame:
    rows = []
    for sid, frame in returns.items():
        tails = (
            ("left", frame.nsmallest(n_each_tail, "log_return")),
            ("right", frame.nlargest(n_each_tail, "log_return")),
        )
        for side, sample in tails:
            for rank, (date, row) in enumerate(sample.iterrows(), start=1):
                rows.append({
                    "series": sid, "tail_side": side, "tail_rank": rank,
                    "date": str(date.date()), "log_return": float(row.log_return),
                    "previous_close": float(row.previous_close), "close": float(row.close),
                    "elapsed_calendar_days": float(row.elapsed_calendar_days),
                    "source_candle_review": "not_performed_by_eda_1d",
                })
    return (
        pd.DataFrame(rows)
        .sort_values(["series", "tail_side", "tail_rank"])
        .reset_index(drop=True)
    )


def _md_table(frame: pd.DataFrame, columns: list[str] | None = None) -> str:
    if frame.empty:
        return "_No observations._"
    view = frame[columns].copy() if columns else frame.copy()
    for column in view.select_dtypes(include=["float"]).columns:
        view[column] = view[column].map(
            lambda value: "" if pd.isna(value) else f"{value:.4f}"
        )
    headers = [str(column) for column in view.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in view.itertuples(index=False, name=None):
        cells = [str(value).replace("|", "\\|").replace("\n", " ") for value in row]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def build_report(
    audit: pd.DataFrame, distribution: pd.DataFrame, dependence: pd.DataFrame,
    blocks: pd.DataFrame, periods: pd.DataFrame,
) -> str:
    lines = [
        "# EDA_1D: One-Step Return Distribution and Dependence", "",
        "**Status:** descriptive one-step historical analysis. Not a forecast, PIT feature panel, "
        "volatility model or walk-forward experiment.", "",
        "## Scope and return definition", "",
        "Returns are close-to-close log changes between consecutive valid source observations. "
        "A step is one source observation, not necessarily one calendar day. Calendar gaps are "
        "reported and are not normalized away. All results are retrospective descriptions.",
        "No predictor/target panel, volatility states, fitted model, EWMA, forecast horizon or "
        "future-return conditioning is constructed here.", "",
        "## Input coverage", "", _md_table(audit), "",
        "## One-step return distributions", "",
        _md_table(distribution, [
            "series", "n", "date_start", "date_end", "mean", "median", "std", "skew",
            "excess_kurtosis", "positive_share", "negative_share", "q01", "q05", "q50",
            "q95", "q99", "left_es05", "right_es95", "median_elapsed_calendar_days",
            "intervals_over_3_calendar_days",
        ]), "",
        "Quantiles and expected shortfall are sample estimates. Left/right ES are mean returns "
        "in the empirical 5% tails using each series' own full-sample thresholds. No outliers "
        "are deleted or winsorized.", "",
        "## Serial dependence and volatility clustering", "", _md_table(dependence), "",
        "Signed-return and magnitude dependence are reported separately. Positive autocorrelation "
        "in absolute or squared returns is descriptive evidence of volatility clustering, not "
        "a volatility forecast model.", "",
        "### Fixed non-overlapping blocks", "", _md_table(blocks), "",
        "Block RMS is the square root of mean squared one-step return in fixed non-overlapping "
        "blocks anchored at the first return. It is not rolling. Long block sizes can have "
        "limited support; non-overlap does not guarantee independence.", "",
        "## Temporal stability", "", _md_table(periods, [
            "series", "period", "n", "support_status", "mean", "median", "std", "skew",
            "excess_kurtosis", "q05", "q50", "q95", "full_sample_q05_crossing_share",
            "full_sample_q95_crossing_share",
        ]), "",
        "Subperiod tail-crossing shares use full-sample q05/q95 thresholds. This is retrospective, "
        "not point-in-time classification. Periods marked low_support should not carry strong "
        "conclusions.", "",
        "## Limitations", "",
        "- Consecutive source observations can span different calendar durations; multi-day returns are not rescaled.",
        "- Autocorrelations are descriptive; no iid-based significance or independence claims are made.",
        "- Moments and tail means can be dominated by a few extreme observations.",
        "- Full-sample tail thresholds use future observations relative to earlier subperiods.",
        "- This stage does not identify conditional distributions, establish H0/H1, estimate EWMA/GARCH, "
        "or build the PIT panel.",
        "",
    ]
    return "\n".join(lines)


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = read_yaml(config_path)
    prices, audit = load_prices(root, config)
    returns = one_step_returns(prices)
    distribution = distribution_summary(returns, config["distribution_quantiles"])
    dependence = dependence_summary(returns, config["dependence_lags"])
    blocks = nonoverlap_volatility_summary(returns, config["nonoverlap_block_sizes"])
    periods, yearly = temporal_stability(
        returns, config["historical_periods"], int(config["minimum_period_observations"])
    )
    extremes = extreme_observations(returns, int(config["extreme_returns_each_tail"]))
    output_dir = root / config["output_dir"]
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "input_audit": audit, "distribution": distribution, "dependence": dependence,
        "nonoverlap_volatility": blocks, "period_stability": periods,
        "yearly_stability": yearly, "extreme_observations": extremes,
    }
    paths: dict[str, Path] = {}
    for name, frame in outputs.items():
        path = output_dir / f"{name}.csv"
        frame.to_csv(path, index=False)
        paths[name] = path
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        build_report(audit, distribution, dependence, blocks, periods), encoding="utf-8"
    )
    paths["report"] = report_path
    return paths
