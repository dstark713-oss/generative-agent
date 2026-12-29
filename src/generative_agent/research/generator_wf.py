"""Real-data walk-forward: current MBB+quantile bridge vs plain MBB."""
from __future__ import annotations

import argparse
from hashlib import sha256
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from tqdm import tqdm

from generative_agent.generation.joint_paths import (
    QUANTILE_KEYS, QUANTILE_LEVELS, generate_unconditional_mbb, quantile_bridge,
)
from generative_agent.research.eda_1d import load_prices

SERIES = ("mcftr", "rgb_itr", "cny_rub", "gold_rub")
HORIZONS = (5, 20, 60, 120, 240)
PRIMARY_HORIZONS = (5, 20)
CANDIDATES = ("plain_mbb", "mbb_quantile_bridge")


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def _sha256_file(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_common_panel(
    root: Path, config_path: Path,
) -> tuple[np.ndarray, pd.DatetimeIndex, pd.DataFrame, dict[str, str]]:
    config = _read_yaml(config_path)
    prices, _ = load_prices(root, config)
    missing = [sid for sid in SERIES if sid not in prices]
    if missing:
        raise ValueError(f"Configured market universe is missing required series: {missing}")
    common = pd.concat(
        [prices[sid].rename(sid) for sid in SERIES], axis=1, join="inner",
    ).sort_index().dropna()
    if common.empty:
        raise ValueError("No common timestamps across the four primary research series")
    returns = np.log(common.astype(np.float64)).diff().dropna()
    if not np.isfinite(returns.to_numpy()).all():
        raise ValueError("Common-clock return panel contains non-finite values")
    if len(returns) < max(HORIZONS) + 756:
        raise ValueError(
            f"Insufficient common-clock history ({len(returns)} returns); "
            f"need at least {max(HORIZONS) + 756}"
        )
    audit_rows = []
    hashes: dict[str, str] = {}
    for sid in SERIES:
        source_path = root / config["data_dir"] / f"{sid}_candles.parquet"
        hashes[str(source_path.relative_to(root))] = _sha256_file(source_path)
        audit_rows.append({
            "series": sid,
            "native_valid_price_observations": int(len(prices[sid])),
            "common_price_observations": int(len(common)),
            "native_rows_not_on_common_clock": int(len(prices[sid]) - len(common)),
            "common_return_observations": int(len(returns)),
            "common_start": str(common.index.min().date()),
            "common_end": str(common.index.max().date()),
        })
    return (
        returns.to_numpy(dtype=np.float64), pd.DatetimeIndex(returns.index),
        pd.DataFrame(audit_rows), hashes,
    )


def _rolling_archive(panel: np.ndarray, horizon: int) -> np.ndarray:
    cumulative = np.vstack([
        np.zeros((1, panel.shape[1]), dtype=np.float64),
        np.cumsum(panel, axis=0, dtype=np.float64),
    ])
    return cumulative[horizon:] - cumulative[:-horizon]


def _effective_sample_size(values: np.ndarray, horizon: int) -> float:
    """Initial-positive-sequence ESS for overlapping historical horizon returns."""
    x = np.asarray(values, dtype=np.float64)
    x = x[np.isfinite(x)]
    n = x.size
    if n < 8:
        return float(n)
    centered = x - x.mean()
    variance = float(np.dot(centered, centered) / n)
    if variance <= np.finfo(np.float64).eps:
        return float(n)
    max_lag = min(horizon - 1, n // 4, 240)
    acf = [
        float(np.dot(centered[:-lag], centered[lag:]) / ((n - lag) * variance))
        for lag in range(1, max_lag + 1)
    ]
    positive_sum = 0.0
    for i in range(0, len(acf), 2):
        pair = acf[i] + (acf[i + 1] if i + 1 < len(acf) else 0.0)
        if not np.isfinite(pair) or pair <= 0:
            break
        positive_sum += pair
    tau = max(1.0, 1.0 + 2.0 * positive_sum)
    return float(min(n, n / tau))


def _build_targets(
    history: np.ndarray, origin: int, series_ids: tuple[str, ...],
) -> tuple[list[dict[str, Any]], dict[tuple[str, int], dict[str, Any]]]:
    bridge_targets: list[dict[str, Any]] = []
    metadata: dict[tuple[str, int], dict[str, Any]] = {}
    for horizon in HORIZONS:
        # Construct archives from the truncated history itself: no full-sample
        # rolling calculation is available to the point-in-time target builder.
        matured = _rolling_archive(history, horizon)
        matured_n = int(matured.shape[0])
        expected_n = origin - horizon + 2
        if matured_n != expected_n or matured_n <= 0 or not np.isfinite(matured).all():
            raise ValueError(f"Invalid matured archive at origin={origin}, horizon={horizon}")
        for asset_index, series_id in enumerate(series_ids):
            sample = matured[:, asset_index]
            q = np.quantile(sample, QUANTILE_LEVELS)
            target = {key: float(value) for key, value in zip(QUANTILE_KEYS, q, strict=True)}
            bridge_targets.append({
                "series_id": series_id, "horizon_sessions": int(horizon),
                "return_quantiles": target,
            })
            metadata[(series_id, horizon)] = {
                "archive_n": int(sample.size),
                "archive_ess": _effective_sample_size(sample, horizon),
                "archive_q05": target["q05"],
            }
    return bridge_targets, metadata


def _crps(values: np.ndarray, observation: float) -> float:
    x = np.sort(np.asarray(values, dtype=np.float64))
    n = x.size
    first = float(np.mean(np.abs(x - observation)))
    weights = 2.0 * np.arange(1, n + 1, dtype=np.float64) - n - 1.0
    return first - float(np.dot(weights, x) / (n * n))


def _pinball(y: float, q: float, p: float) -> float:
    error = y - q
    return float(max(p * error, (p - 1.0) * error))


def _pit(values: np.ndarray, observation: float, uniform: float) -> float:
    less = int(np.count_nonzero(values < observation))
    equal = int(np.count_nonzero(values == observation))
    return float((less + uniform * (equal + 1)) / (len(values) + 1))


def _corr(left: np.ndarray, right: np.ndarray) -> float | None:
    x = np.asarray(left, dtype=np.float64)
    y = np.asarray(right, dtype=np.float64)
    if np.std(x) <= np.finfo(np.float64).eps or np.std(y) <= np.finfo(np.float64).eps:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def _spearman(left: np.ndarray, right: np.ndarray) -> float | None:
    x = pd.Series(np.asarray(left, dtype=np.float64)).rank(method="average").to_numpy()
    y = pd.Series(np.asarray(right, dtype=np.float64)).rank(method="average").to_numpy()
    return _corr(x, y)


def _energy(paths: np.ndarray, observation: np.ndarray, rng: np.random.Generator) -> float:
    x = np.asarray(paths, dtype=np.float64)
    first = float(np.mean(np.linalg.norm(x - observation[None, :], axis=1)))
    pair = []
    for _ in range(8):
        pair.append(float(np.mean(np.linalg.norm(x - x[rng.permutation(len(x))], axis=1))))
    return first - 0.5 * float(np.mean(pair))


def _variogram(paths: np.ndarray, observation: np.ndarray, power: float = 0.5) -> float:
    x = np.asarray(paths, dtype=np.float64)
    terms = []
    for i in range(x.shape[1]):
        for j in range(i + 1, x.shape[1]):
            observed = abs(float(observation[i] - observation[j])) ** power
            simulated_expectation = float(np.mean(np.abs(x[:, i] - x[:, j]) ** power))
            terms.append((observed - simulated_expectation) ** 2)
    return float(np.mean(terms))


def _lag_acf(
    paths: np.ndarray, lag: int = 1, *, absolute: bool = False, squared: bool = False,
) -> float | None:
    values = np.asarray(paths, dtype=np.float64)
    if absolute:
        values = np.abs(values)
    elif squared:
        values = np.square(values)
    if lag <= 0 or values.shape[1] <= lag:
        return None
    return _corr(values[:, :-lag].reshape(-1), values[:, lag:].reshape(-1))


def _max_drawdown(paths: np.ndarray) -> np.ndarray:
    cumulative = np.cumsum(paths, axis=1, dtype=np.float64)
    with_zero = np.concatenate([np.zeros((len(paths), 1)), cumulative], axis=1)
    peaks = np.maximum.accumulate(with_zero, axis=1)[:, 1:]
    return np.min(cumulative - peaks, axis=1)


def _score_marginals(
    cumulative: np.ndarray, actual: np.ndarray, horizon: int, split: str,
    origin: int, date: str, candidate: str,
    archive_meta: dict[tuple[str, int], dict[str, Any]],
    scales: np.ndarray, pit_uniforms: np.ndarray,
) -> list[dict[str, Any]]:
    rows = []
    for asset, sid in enumerate(SERIES):
        values = np.asarray(cumulative[:, asset], dtype=np.float64)
        y, scale = float(actual[asset]), float(scales[asset])
        q05, q25, q50, q75, q95 = (
            float(v) for v in np.quantile(values, [0.05, 0.25, 0.50, 0.75, 0.95])
        )
        archive = archive_meta[(sid, horizon)]
        probability = float(np.mean(values <= archive["archive_q05"]))
        event = float(y <= archive["archive_q05"])
        rows.append({
            "split": split, "origin_index": origin, "origin_date": date,
            "candidate": candidate, "series": sid, "horizon": horizon,
            "crps_raw": _crps(values, y),
            "crps_standardized": _crps(values / scale, y / scale),
            "q05_loss_raw": _pinball(y, q05, .05),
            "q25_loss_raw": _pinball(y, q25, .25),
            "q50_loss_raw": _pinball(y, q50, .50),
            "q75_loss_raw": _pinball(y, q75, .75),
            "q95_loss_raw": _pinball(y, q95, .95),
            "q05_loss_standardized": _pinball(y / scale, q05 / scale, .05),
            "q50_loss_standardized": _pinball(y / scale, q50 / scale, .50),
            "q95_loss_standardized": _pinball(y / scale, q95 / scale, .95),
            "q05_coverage": float(y <= q05), "q95_coverage": float(y >= q95),
            "pit": _pit(values, y, float(pit_uniforms[asset])),
            "archive_tail_brier": (probability - event) ** 2,
            "forecast_q05": q05, "forecast_q95": q95, "actual": y,
            "archive_n": archive["archive_n"], "archive_ess": archive["archive_ess"],
        })
    return rows


def _path_diagnostics(
    paths: np.ndarray, split: str, origin: int, date: str, candidate: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    marginal, joint = [], []
    for asset, sid in enumerate(SERIES):
        values = paths[:, :, asset]
        dd = _max_drawdown(values)
        marginal.append({
            "split": split, "origin_index": origin, "origin_date": date,
            "candidate": candidate, "series": sid,
            "lag1_return_acf": _lag_acf(values, 1),
            "lag5_return_acf": _lag_acf(values, 5),
            "lag20_return_acf": _lag_acf(values, 20),
            "lag1_absolute_return_acf": _lag_acf(values, 1, absolute=True),
            "lag5_absolute_return_acf": _lag_acf(values, 5, absolute=True),
            "lag1_squared_return_acf": _lag_acf(values, 1, squared=True),
            "max_drawdown_q05": float(np.quantile(dd, .05)),
            "max_drawdown_q50": float(np.quantile(dd, .50)),
            "max_drawdown_q95": float(np.quantile(dd, .95)),
        })
    for horizon in (20, 240):
        cumulative = np.sum(paths[:, :horizon, :], axis=1, dtype=np.float64)
        for i in range(len(SERIES)):
            for j in range(i + 1, len(SERIES)):
                joint.append({
                    "split": split, "origin_index": origin, "origin_date": date,
                    "candidate": candidate, "horizon": horizon,
                    "series_a": SERIES[i], "series_b": SERIES[j],
                    "pearson": _corr(cumulative[:, i], cumulative[:, j]),
                    "spearman": _spearman(cumulative[:, i], cumulative[:, j]),
                })
    return marginal, joint


def _block_indices(n: int, block: int, rng: np.random.Generator) -> np.ndarray:
    if block <= 0 or n < block:
        raise ValueError("Bootstrap block must be positive and no longer than sample")
    count = int(math.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=count)
    return (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]


def _paired_inference(
    differences: np.ndarray, block: int, reps: int, seed: int,
) -> dict[str, float | int | None]:
    x = np.asarray(differences, dtype=np.float64)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(12, 4 * block):
        return {"n": n, "block_length_origins": block,
                "ci95_low": None, "ci95_high": None, "p_value": None}
    rng = np.random.default_rng(seed)
    centered = x - float(np.mean(x))
    draws = np.empty(reps)
    null_draws = np.empty(reps)
    for b in range(reps):
        idx = _block_indices(n, block, rng)
        draws[b] = float(np.mean(x[idx]))
        null_draws[b] = float(np.mean(centered[idx]))
    p = (1 + np.count_nonzero(np.abs(null_draws) >= abs(float(np.mean(x))))) / (reps + 1)
    return {
        "n": n, "block_length_origins": block,
        "ci95_low": float(np.quantile(draws, .025)),
        "ci95_high": float(np.quantile(draws, .975)), "p_value": float(p),
    }


def _exception_clusters(origin_indices: np.ndarray, hits: np.ndarray, horizon: int) -> int:
    selected = np.sort(np.asarray(origin_indices, dtype=np.int64)[np.asarray(hits, dtype=bool)])
    if selected.size == 0:
        return 0
    return 1 + int(np.count_nonzero(np.diff(selected) >= horizon))


def _kupiec_pof(hits: np.ndarray, expected_rate: float, clusters: int) -> float | None:
    # Do not run a frequency test when dependence-adjusted tail support is inadequate.
    if clusters < 30:
        return None
    values = np.asarray(hits, dtype=bool)
    n = int(values.size)
    exceptions = int(values.sum())
    if n == 0:
        return None
    observed_rate = exceptions / n
    eps = np.finfo(np.float64).tiny
    p0 = min(max(expected_rate, eps), 1.0 - eps)
    phat = min(max(observed_rate, eps), 1.0 - eps)
    log_likelihood_null = exceptions * math.log(p0) + (n - exceptions) * math.log(1.0 - p0)
    log_likelihood_alt = exceptions * math.log(phat) + (n - exceptions) * math.log(1.0 - phat)
    statistic = max(0.0, -2.0 * (log_likelihood_null - log_likelihood_alt))
    return float(math.erfc(math.sqrt(statistic / 2.0)))


def _holm(values: list[float | None]) -> list[float | None]:
    valid = sorted(
        [(i, p) for i, p in enumerate(values) if p is not None and np.isfinite(p)],
        key=lambda item: item[1],
    )
    result: list[float | None] = [None] * len(values)
    running = 0.0
    for rank, (index, p) in enumerate(valid):
        running = max(running, (len(valid) - rank) * float(p))
        result[index] = min(1.0, running)
    return result


def _md(frame: pd.DataFrame, columns: list[str] | None = None) -> str:
    if frame.empty:
        return "_No supported observations._"
    view = frame[columns].copy() if columns else frame.copy()
    for col in view.select_dtypes(include=["float", "float64", "float32"]).columns:
        view[col] = view[col].map(lambda x: "" if pd.isna(x) else f"{x:.5g}")
    headers = [str(x) for x in view.columns]
    lines = ["| " + " | ".join(headers) + " |",
             "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(x).replace("|", "\\|") for x in row) + " |")
    return "\n".join(lines)


def _summaries(
    scores: pd.DataFrame, joint: pd.DataFrame, split: str,
    origin_step: int, reps: int, seed: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    selected = scores[scores["split"] == split]
    rows = []
    for h in HORIZONS:
        for sid in SERIES:
            part = selected[(selected.horizon == h) & (selected.series == sid)]
            pivot = part.pivot(index="origin_index", columns="candidate", values="crps_standardized")
            if not set(CANDIDATES).issubset(pivot.columns):
                continue
            pivot = pivot.dropna(subset=list(CANDIDATES)).sort_index()
            if pivot.empty:
                continue
            diff = pivot.plain_mbb.to_numpy() - pivot.mbb_quantile_bridge.to_numpy()
            raw_pivot = part.pivot(index="origin_index", columns="candidate", values="crps_raw")
            raw_pivot = raw_pivot.reindex(pivot.index).dropna(subset=list(CANDIDATES))
            block = max(4, int(math.ceil(h / origin_step)))
            infer = _paired_inference(
                diff, block, reps, seed + h * 101 + SERIES.index(sid) * 1009 + (50000 if split == "sealed" else 0),
            ) if split == "sealed" else {
                "n": len(diff), "block_length_origins": block,
                "ci95_low": None, "ci95_high": None, "p_value": None,
            }
            sensitivity = _paired_inference(
                diff, block * 2, reps,
                seed + h * 101 + SERIES.index(sid) * 1009 + 70000,
            ) if split == "sealed" else {"ci95_low": None, "ci95_high": None}
            plain, bridge = float(pivot.plain_mbb.mean()), float(pivot.mbb_quantile_bridge.mean())
            plain_raw = float(raw_pivot.plain_mbb.mean())
            bridge_raw = float(raw_pivot.mbb_quantile_bridge.mean())
            rows.append({
                "split": split, "series": sid, "horizon": h, "origins": len(diff),
                "plain_crps_raw": plain_raw, "bridge_crps_raw": bridge_raw,
                "bridge_skill_raw_pct": 100 * (1 - bridge_raw / plain_raw) if plain_raw else None,
                "plain_crps_standardized": plain, "bridge_crps_standardized": bridge,
                "bridge_skill_pct": 100 * (1 - bridge / plain) if plain else None,
                "plain_minus_bridge": float(np.mean(diff)),
                "ci95_2x_low": sensitivity["ci95_low"],
                "ci95_2x_high": sensitivity["ci95_high"],
                **infer,
            })
    summary = pd.DataFrame(rows)
    if split == "sealed" and not summary.empty:
        mask = summary.horizon.isin(PRIMARY_HORIZONS)
        summary.loc[mask, "p_holm"] = _holm(summary.loc[mask, "p_value"].tolist())

    joint_rows = []
    js = joint[joint["split"] == split]
    for h in HORIZONS:
        part = js[js.horizon == h]
        for metric in ("energy_score", "variogram_score"):
            pivot = part.pivot(index="origin_index", columns="candidate", values=metric)
            if not set(CANDIDATES).issubset(pivot.columns):
                continue
            pivot = pivot.dropna(subset=list(CANDIDATES)).sort_index()
            if pivot.empty:
                continue
            diff = pivot.plain_mbb.to_numpy() - pivot.mbb_quantile_bridge.to_numpy()
            block = max(4, int(math.ceil(h / origin_step)))
            infer = _paired_inference(
                diff, block, reps, seed + h * 211 + (1 if metric == "energy_score" else 2) + (50000 if split == "sealed" else 0),
            ) if split == "sealed" else {
                "n": len(diff), "block_length_origins": block,
                "ci95_low": None, "ci95_high": None, "p_value": None,
            }
            plain, bridge = float(pivot.plain_mbb.mean()), float(pivot.mbb_quantile_bridge.mean())
            joint_rows.append({
                "split": split, "horizon": h, "metric": metric, "origins": len(diff),
                "plain": plain, "bridge": bridge,
                "bridge_skill_pct": 100 * (1 - bridge / plain) if plain else None,
                "plain_minus_bridge": float(np.mean(diff)), **infer,
            })
    return summary, pd.DataFrame(joint_rows)


def _calibration(scores: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (h, sid, candidate), group in scores.groupby(["horizon", "series", "candidate"], sort=True):
        origin_indices = group.origin_index.to_numpy(dtype=np.int64)
        q05_hits = group.q05_coverage.to_numpy(dtype=bool)
        q95_hits = group.q95_coverage.to_numpy(dtype=bool)
        q05_clusters = _exception_clusters(origin_indices, q05_hits, int(h))
        q95_clusters = _exception_clusters(origin_indices, q95_hits, int(h))
        rows.append({
            "horizon": int(h), "series": sid, "candidate": candidate, "origins": len(group),
            "q05_coverage": float(q05_hits.mean()),
            "q95_coverage": float(q95_hits.mean()),
            "q05_loss_standardized": float(group.q05_loss_standardized.mean()),
            "q50_loss_standardized": float(group.q50_loss_standardized.mean()),
            "q95_loss_standardized": float(group.q95_loss_standardized.mean()),
            "q05_exception_count": int(q05_hits.sum()),
            "q95_exception_count": int(q95_hits.sum()),
            "q05_exception_clusters": q05_clusters,
            "q95_exception_clusters": q95_clusters,
            "q05_kupiec_pof": _kupiec_pof(q05_hits, .05, q05_clusters),
            "q95_kupiec_pof": _kupiec_pof(q95_hits, .05, q95_clusters),
            "pit_mean": float(group.pit.mean()), "pit_std": float(group.pit.std(ddof=1)),
            "archive_tail_brier": float(group.archive_tail_brier.mean()),
            "median_archive_n": float(group.archive_n.median()),
            "median_archive_ess": float(group.archive_ess.median()),
            "minimum_archive_ess": float(group.archive_ess.min()),
        })
    return pd.DataFrame(rows)


def _path_summaries(marginal: pd.DataFrame, joint: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    mr = []
    for (sid, candidate), group in marginal.groupby(["series", "candidate"], sort=True):
        mr.append({
            "series": sid, "candidate": candidate, "origins": len(group),
            "mean_lag1_return_acf": float(group.lag1_return_acf.mean()),
            "mean_lag5_return_acf": float(group.lag5_return_acf.mean()),
            "mean_lag20_return_acf": float(group.lag20_return_acf.mean()),
            "mean_lag1_absolute_return_acf": float(group.lag1_absolute_return_acf.mean()),
            "mean_lag5_absolute_return_acf": float(group.lag5_absolute_return_acf.mean()),
            "mean_lag1_squared_return_acf": float(group.lag1_squared_return_acf.mean()),
            "mean_max_drawdown_q05": float(group.max_drawdown_q05.mean()),
            "mean_max_drawdown_q50": float(group.max_drawdown_q50.mean()),
            "mean_max_drawdown_q95": float(group.max_drawdown_q95.mean()),
        })
    jr = []
    for (h, a, b, candidate), group in joint.groupby(
        ["horizon", "series_a", "series_b", "candidate"], sort=True,
    ):
        jr.append({
            "horizon": int(h), "series_a": a, "series_b": b, "candidate": candidate,
            "origins": len(group), "mean_pearson": float(group.pearson.mean()),
            "mean_spearman": float(group.spearman.mean()),
        })
    return pd.DataFrame(mr), pd.DataFrame(jr)


def _report(
    panel: np.ndarray, dates: pd.DatetimeIndex, audit: pd.DataFrame,
    hashes: dict[str, str], origins: pd.DataFrame, dev: pd.DataFrame,
    sealed: pd.DataFrame, dev_joint: pd.DataFrame, sealed_joint: pd.DataFrame,
    calibration: pd.DataFrame, path_marginal: pd.DataFrame, path_joint: pd.DataFrame,
    run_config: dict[str, Any], timestamp: str,
) -> str:
    dev_origins = origins[origins["split"] == "development"]
    sealed_origins = origins[origins["split"] == "sealed"]
    purged_n = int((origins["split"] == "purged").sum())
    ranges = origins.groupby("split", as_index=False).agg(
        origins=("origin_date", "count"), first_origin=("origin_date", "min"),
        last_origin=("origin_date", "max"), first_target_end=("target_end_240", "min"),
        last_target_end=("target_end_240", "max"),
    )
    primary = sealed[sealed.horizon.isin(PRIMARY_HORIZONS)]
    primary_joint = sealed_joint[sealed_joint.horizon.isin(PRIMARY_HORIZONS)]
    calendar_gaps = dates.to_series().diff().dt.total_seconds().div(86400.0).dropna()
    lines = [
        "# Generator WF Test 1 — MBB + Quantile Bridge vs Plain MBB", "",
        f"**Run timestamp UTC:** {timestamp}  ",
        "**Purpose:** real historical point-in-time statistical forecast comparison.  ",
        "**Pairing:** identical raw MBB paths at every origin; candidate two is the same path cube transformed by the current quantile bridge.  ",
        "**Data:** existing local Parquet files, read-only.", "",
        "## Frozen run configuration", "", _md(pd.DataFrame([run_config])), "",
        "## Actual market data", "",
        f"- Common return observations: **{len(panel):,}**.",
        f"- Common source-clock range: **{dates.min().date()} to {dates.max().date()}**.",
        f"- Calendar gaps between common observations: median {calendar_gaps.median():.2f}d, p95 {calendar_gaps.quantile(.95):.2f}d, max {calendar_gaps.max():.2f}d.",
        "- Joint panel: MCFTR, RGBITR, CNY/RUB and RUB gold. Prices are intersected first, then close-to-close log returns are calculated on the common clock.",
        "- IMOEX and RGBI price-index variants are excluded; their total-return counterparts are used.", "",
        _md(audit), "", "### Input file SHA-256", "",
    ]
    lines.extend([f"- {p}: {h}" for p, h in hashes.items()])
    lines += [
        "", "## Walk-forward chronology", "",
        f"- Eligible origins: {len(origins)}; development: {len(dev_origins)}; purged: {purged_n}; sealed: {len(sealed_origins)}.",
        f"- Origins every {run_config['origin_step']} common observations. Sealed period is the latest 20% of eligible origins.",
        "- Purge: at least 240 common observations between development and sealed periods.",
        "- At origin t, bootstrap history ends at t. All bridge quantile archives contain only windows ending on/before t. Realized target is t+1 through t+h.", "",
        _md(ranges), "", "## Primary sealed-period results", "",
        "Primary score is marginal CRPS standardized by trailing training-sample volatility. Positive bridge skill and positive plain-minus-bridge indicate bridge improvement. Inference is paired moving-block bootstrap over origins; Holm correction covers the eight primary series × horizon tests.",
        "",
        _md(primary, [
            "series", "horizon", "origins", "plain_crps_raw", "bridge_crps_raw", "bridge_skill_raw_pct", "plain_crps_standardized",
            "bridge_crps_standardized", "bridge_skill_pct", "plain_minus_bridge",
            "block_length_origins", "ci95_low", "ci95_high", "ci95_2x_low", "ci95_2x_high", "p_value", "p_holm",
        ]),
        "", "## Development results", "",
        _md(dev, [
            "series", "horizon", "origins", "plain_crps_standardized",
            "bridge_crps_standardized", "bridge_skill_pct", "plain_minus_bridge",
        ]),
        "", "## Joint distribution guardrails", "",
        "Energy Score uses standardized four-series cumulative returns; its ensemble pair term is estimated with eight random pairings. Variogram Score uses all six asset pairs with power 0.5. Lower is better.",
        "", "### Sealed", "",
        _md(primary_joint, [
            "horizon", "metric", "origins", "plain", "bridge", "bridge_skill_pct",
            "plain_minus_bridge", "block_length_origins", "ci95_low", "ci95_high", "p_value",
        ]),
        "", "### Development", "",
        _md(dev_joint, ["horizon", "metric", "origins", "plain", "bridge", "bridge_skill_pct", "plain_minus_bridge"]),
        "", "## Calibration and tail diagnostics — sealed", "",
        "q05/q95 coverage is realized frequency outside forecast quantiles. PIT is a randomized finite-ensemble rank. Archive-tail Brier scores the event that the future return is below the point-in-time historical archive q05.",
        "",
        _md(calibration[calibration.horizon.isin(PRIMARY_HORIZONS)], [
            "horizon", "series", "candidate", "origins", "q05_coverage", "q95_coverage",
            "q05_loss_standardized", "q50_loss_standardized", "q95_loss_standardized",
            "q05_exception_count", "q95_exception_count",
            "q05_exception_clusters", "q95_exception_clusters", "q05_kupiec_pof", "q95_kupiec_pof",
            "pit_mean", "pit_std", "archive_tail_brier", "median_archive_n",
            "median_archive_ess", "minimum_archive_ess",
        ]),
        "", "## Generated path diagnostics — sealed", "",
        "Lag-1/5/20 signed-return ACF, lag-1/5 absolute-return ACF, lag-1 squared-return ACF, maximum drawdown, and cross-asset Pearson/Spearman correlations are structural diagnostics, not predictive scores.",
        "", _md(path_marginal), "", _md(path_joint),
        "", "## Historical quantile archive support", "",
        "Bridge targets use overlapping historical cumulative-return windows ending no later than each origin. Raw archive count overstates independent support. archive_ess is an initial-positive-sequence effective sample-size estimate truncated at the overlap horizon. Long-horizon bridge targets are exploratory when ESS is low.",
        "",
        _md(calibration[calibration.horizon.isin(HORIZONS)], [
            "horizon", "series", "candidate", "origins", "median_archive_n",
            "median_archive_ess", "minimum_archive_ess",
        ]),
        "", "## Interpretation boundary", "",
        "- This is a forecast test on future realized market returns, not a code-correctness test.",
        "- Identical raw paths isolate the incremental effect of applying the current quantile bridge.",
        "- Primary inference is limited to 5/20-session horizons. 60/120/240 are secondary or exploratory; effective archive support and sealed-origin count may be inadequate.",
        "- Bootstrap intervals quantify variation across forecast origins, not all uncertainty in estimating historical archive quantiles.",
        "- CRPS and joint proper scores take priority; calibration, tails and path diagnostics are guardrails.",
        "- No conditional features, Probability Input JSON, scenario allocation, FHS or LLM-generated input is involved.",
        "- No automatic GO/DEAD verdict is assigned from one metric. The decision must combine skill, uncertainty, calibration, joint scores, path distortions and effective support.",
        "", "## Local artifacts", "",
        "- Per-origin scores, joint scores, path diagnostics and origin manifest are written under data/processed/generator_wf_test1/ and must remain local-only.",
        "- This Markdown report is the research artifact intended for docs/research/ and subsequent review.", "",
    ]
    return "\n".join(lines)


def run(
    root: Path, config_path: Path, report_path: Path, output_dir: Path, *,
    n_paths: int = 20_000, block_length: int = 5, seed: int = 20261229,
    origin_step: int = 5, minimum_archive: int = 756, bootstrap_reps: int = 1_000,
    chunk_size: int = 256, memory_budget_mb: int = 1_024,
) -> dict[str, Path]:
    root = root.resolve()
    config_path = (root / config_path).resolve() if not config_path.is_absolute() else config_path.resolve()
    report_path = (root / report_path).resolve() if not report_path.is_absolute() else report_path.resolve()
    output_dir = (root / output_dir).resolve() if not output_dir.is_absolute() else output_dir.resolve()
    if min(n_paths, block_length, origin_step, minimum_archive, bootstrap_reps) <= 0:
        raise ValueError("All run parameters must be positive")
    panel, dates, audit, data_hashes = _load_common_panel(root, config_path)
    max_h = max(HORIZONS)
    first_origin = max(minimum_archive + h - 2 for h in HORIZONS)
    last_origin = len(panel) - max_h - 1
    eligible = np.arange(first_origin, last_origin + 1, origin_step, dtype=np.int64)
    if eligible.size < 30:
        raise ValueError(f"Only {eligible.size} eligible origins; at least 30 are required")
    sealed_start = int(math.floor(.8 * eligible.size))
    purge_n = int(math.ceil(max_h / origin_step))
    dev_end = max(0, sealed_start - purge_n)
    if dev_end < 20:
        raise ValueError("Insufficient development origins after 240-observation purge; do not weaken it")
    development, purged, sealed = eligible[:dev_end], eligible[dev_end:sealed_start], eligible[sealed_start:]
    split_map = {
        **{int(x): "development" for x in development},
        **{int(x): "purged" for x in purged},
        **{int(x): "sealed" for x in sealed},
    }
    origin_rows = [{
        "origin_index": int(i), "origin_date": str(dates[i].date()),
        "target_end_240": str(dates[i + max_h].date()),
        "split": split_map[int(i)], "training_observations": int(i + 1),
    } for i in eligible]
    origin_frame = pd.DataFrame(origin_rows)

    score_rows: list[dict[str, Any]] = []
    joint_rows: list[dict[str, Any]] = []
    path_rows: list[dict[str, Any]] = []
    path_joint_rows: list[dict[str, Any]] = []
    for origin in tqdm(eligible, desc="Generator WF Test 1", unit="origin"):
        origin = int(origin)
        split = split_map[origin]
        history = panel[:origin + 1]
        scales = np.std(history, axis=0, ddof=1)
        if not np.isfinite(scales).all() or np.any(scales <= np.finfo(np.float64).eps):
            raise ValueError(f"Invalid training volatility at origin {origin}")
        targets, archive_meta = _build_targets(history, origin, SERIES)
        origin_seed = int((seed + origin * 1_000_003) % (2**32 - 1))
        raw, _ = generate_unconditional_mbb(
            history, list(SERIES), n_paths, max_h, block_length, origin_seed,
            chunk_size=chunk_size, memory_budget_mb=memory_budget_mb,
        )
        bridged = quantile_bridge(raw, list(SERIES), targets)
        actuals = {
            h: np.sum(panel[origin + 1:origin + h + 1], axis=0, dtype=np.float64)
            for h in HORIZONS
        }
        pit_rng = np.random.default_rng(origin_seed + 91_827)
        pit_uniforms = {h: pit_rng.random(len(SERIES)) for h in HORIZONS}

        for candidate, paths in (("plain_mbb", raw), ("mbb_quantile_bridge", bridged)):
            cumulative = np.cumsum(paths, axis=1, dtype=np.float64)
            for h in HORIZONS:
                actual = actuals[h]
                score_rows.extend(_score_marginals(
                    cumulative[:, h - 1, :], actual, h, split, origin,
                    str(dates[origin].date()), candidate, archive_meta, scales,
                    pit_uniforms[h],
                ))
                standardized_paths = cumulative[:, h - 1, :] / scales[None, :]
                standardized_actual = actual / scales
                joint_rows.append({
                    "split": split, "origin_index": origin,
                    "origin_date": str(dates[origin].date()), "candidate": candidate,
                    "horizon": h,
                    "energy_score": _energy(
                        standardized_paths, standardized_actual,
                        np.random.default_rng(origin_seed + h * 31),
                    ),
                    "variogram_score": _variogram(standardized_paths, standardized_actual),
                })
            mr, jr = _path_diagnostics(
                paths, split, origin, str(dates[origin].date()), candidate,
            )
            path_rows.extend(mr)
            path_joint_rows.extend(jr)

    scores, joint_scores = pd.DataFrame(score_rows), pd.DataFrame(joint_rows)
    path_marginal, path_joint = pd.DataFrame(path_rows), pd.DataFrame(path_joint_rows)
    dev_summary, dev_joint = _summaries(scores, joint_scores, "development", origin_step, bootstrap_reps, seed)
    sealed_summary, sealed_joint = _summaries(scores, joint_scores, "sealed", origin_step, bootstrap_reps, seed)
    calibration = _calibration(scores[scores["split"] == "sealed"])
    path_marginal_summary, path_joint_summary = _path_summaries(
        path_marginal[path_marginal["split"] == "sealed"],
        path_joint[path_joint["split"] == "sealed"],
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "marginal_scores": output_dir / "marginal_scores.parquet",
        "joint_scores": output_dir / "joint_scores.parquet",
        "path_marginal_diagnostics": output_dir / "path_marginal_diagnostics.parquet",
        "path_joint_diagnostics": output_dir / "path_joint_diagnostics.parquet",
        "origin_manifest": output_dir / "origin_manifest.csv",
    }
    scores.to_parquet(outputs["marginal_scores"], index=False)
    joint_scores.to_parquet(outputs["joint_scores"], index=False)
    path_marginal.to_parquet(outputs["path_marginal_diagnostics"], index=False)
    path_joint.to_parquet(outputs["path_joint_diagnostics"], index=False)
    origin_frame.to_csv(outputs["origin_manifest"], index=False)

    run_config = {
        "n_paths": n_paths, "block_length": block_length,
        "seed_policy": "base_seed + origin_index * 1000003 modulo 2^32-1",
        "base_seed": seed, "origin_step": origin_step,
        "minimum_matured_archive_windows": minimum_archive,
        "horizons": list(HORIZONS), "bootstrap_replicates": bootstrap_reps,
        "bootstrap_primary_block_origins": {str(h): max(4, int(math.ceil(h / origin_step))) for h in HORIZONS},
        "chunk_size": chunk_size, "memory_budget_mb": memory_budget_mb,
        "series": list(SERIES), "data_config": str(config_path.relative_to(root)),
        "config_sha256": _sha256_file(config_path),
        "research_module_sha256": _sha256_file(Path(__file__)),
        "generator_engine_sha256": _sha256_file(
            root / "src/generative_agent/generation/joint_paths.py"
        ),
        "cli_sha256": _sha256_file(root / "scripts/research/run_generator_wf_test1.py"),
        "dataset_hashes": data_hashes, "forecast_origins": len(eligible),
        "development_origins": len(development), "purged_origins": len(purged),
        "sealed_origins": len(sealed),
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(_report(
        panel, dates, audit, data_hashes, origin_frame, dev_summary, sealed_summary,
        dev_joint, sealed_joint, calibration, path_marginal_summary,
        path_joint_summary, run_config, pd.Timestamp.now(tz="UTC").isoformat(),
    ), encoding="utf-8")
    outputs["report"] = report_path
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Real-data WF: MBB+bridge vs plain MBB")
    parser.add_argument("--config", type=Path, default=Path("config/research/eda.yaml"))
    parser.add_argument("--report", type=Path, default=Path("docs/research/GENERATOR_WF_TEST1_REPORT.md"))
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/generator_wf_test1"))
    parser.add_argument("--paths", type=int, default=20_000)
    parser.add_argument("--block-length", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20261229)
    parser.add_argument("--origin-step", type=int, default=5)
    parser.add_argument("--minimum-archive", type=int, default=756)
    parser.add_argument("--bootstrap-reps", type=int, default=1_000)
    parser.add_argument("--chunk-size", type=int, default=256)
    parser.add_argument("--memory-budget-mb", type=int, default=1_024)
    args = parser.parse_args()
    root = Path.cwd().resolve()
    outputs = run(
        root, args.config, args.report, args.output_dir,
        n_paths=args.paths, block_length=args.block_length, seed=args.seed,
        origin_step=args.origin_step, minimum_archive=args.minimum_archive,
        bootstrap_reps=args.bootstrap_reps, chunk_size=args.chunk_size,
        memory_budget_mb=args.memory_budget_mb,
    )
    for name, output_path in outputs.items():
        print(f"{name}: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
