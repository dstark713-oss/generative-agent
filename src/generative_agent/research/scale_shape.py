"""Stage 3A: causal scale states, conditional shape inference and prequential scoring."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from generative_agent.research.eda_1d import load_prices, one_step_returns

METRICS = ("skewness", "excess_kurtosis", "q05", "q95")
MARGINS = {"skewness": 0.20, "excess_kurtosis": 0.50, "q05": 0.10, "q95": 0.10}
STATE_NAMES = ("low", "normal", "high")


def read_config(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def ewma_sigma(values: np.ndarray, half_life: int) -> np.ndarray:
    """Zero-mean EWMA variance proxy, initialized from the first squared return."""
    x = np.asarray(values, dtype=np.float64)
    decay = float(np.exp(np.log(0.5) / half_life))
    variance = np.empty(x.size, dtype=np.float64)
    if not x.size:
        return variance
    variance[0] = x[0] * x[0]
    for i in range(1, x.size):
        variance[i] = decay * variance[i - 1] + (1.0 - decay) * x[i] * x[i]
    return np.sqrt(np.maximum(variance, 0.0))


def rolling_rv(values: np.ndarray, window: int) -> np.ndarray:
    x = np.asarray(values, dtype=np.float64)
    out = np.full(x.size, np.nan, dtype=np.float64)
    if x.size < window:
        return out
    sums = np.concatenate(([0.0], np.cumsum(x * x, dtype=np.float64)))
    out[window - 1:] = np.sqrt((sums[window:] - sums[:-window]) / window)
    return out


def trailing_mean(values: np.ndarray, window: int) -> np.ndarray:
    x = np.asarray(values, dtype=np.float64)
    out = np.full(x.size, np.nan, dtype=np.float64)
    if x.size < window:
        return out
    sums = np.concatenate(([0.0], np.cumsum(x, dtype=np.float64)))
    out[window - 1:] = (sums[window:] - sums[:-window]) / window
    return out


def _quantile_sorted(sorted_values: np.ndarray, q: float) -> float:
    n = sorted_values.size
    if not n:
        return float("nan")
    pos = (n - 1) * q
    lo = int(np.floor(pos))
    hi = int(np.ceil(pos))
    return float(sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo))


def causal_states(scale: np.ndarray, minimum_prior: int = 756) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Classify scale[t] using expanding quantiles of scale[:t], never including t."""
    x = np.asarray(scale, dtype=np.float64)
    labels = np.full(x.size, -1, dtype=np.int8)
    lower = np.full(x.size, np.nan, dtype=np.float64)
    upper = np.full(x.size, np.nan, dtype=np.float64)
    ordered = np.empty(0, dtype=np.float64)
    for i, value in enumerate(x):
        if np.isfinite(value) and ordered.size >= minimum_prior:
            lo = _quantile_sorted(ordered, 1.0 / 3.0)
            hi = _quantile_sorted(ordered, 2.0 / 3.0)
            lower[i], upper[i] = lo, hi
            labels[i] = 0 if value <= lo else (2 if value > hi else 1)
        if np.isfinite(value):
            pos = int(np.searchsorted(ordered, value, side="right"))
            ordered = np.insert(ordered, pos, value)
    return labels, lower, upper


def prepare_series(frame: pd.DataFrame, spec: str, min_prior: int) -> dict[str, np.ndarray]:
    returns = frame["log_return"].to_numpy(dtype=np.float64)
    if spec == "ewma_hl20":
        sigma = ewma_sigma(returns, 20)
    elif spec == "ewma_hl60":
        sigma = ewma_sigma(returns, 60)
    elif spec == "rv240":
        sigma = rolling_rv(returns, 240)
    elif spec == "ewma_hl20_location":
        sigma = ewma_sigma(returns, 20)
    else:
        raise ValueError(f"Unknown scale specification: {spec}")
    states, lower, upper = causal_states(sigma, min_prior)
    mu = trailing_mean(returns, 240) if spec == "ewma_hl20_location" else np.zeros_like(returns)
    # z[i] is the next observation r[i+1], scaled only by information through origin i.
    z = np.full(returns.size, np.nan, dtype=np.float64)
    valid = np.isfinite(sigma[:-1]) & (sigma[:-1] > 0)
    if spec == "ewma_hl20_location":
        valid &= np.isfinite(mu[:-1])
    origins = np.flatnonzero(valid)
    z[origins] = (returns[origins + 1] - mu[origins]) / sigma[origins]
    return {
        "returns": returns, "sigma": sigma, "mu": mu, "states": states,
        "lower": lower, "upper": upper, "z": z, "origins": origins,
    }


def shape_statistics(values: np.ndarray) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    x = x[np.isfinite(x)]
    if not x.size:
        return {key: float("nan") for key in (
            "mean", "median", "q01", "q05", "q50", "q95", "q99",
            "skewness", "excess_kurtosis", "p_lt_2", "p_gt_2", "p_lt_3", "p_gt_3",
        )}
    centered = x - np.mean(x)
    m2 = float(np.mean(centered * centered))
    m3 = float(np.mean(centered ** 3))
    m4 = float(np.mean(centered ** 4))
    return {
        "mean": float(np.mean(x)), "median": float(np.median(x)),
        "q01": float(np.quantile(x, .01)), "q05": float(np.quantile(x, .05)),
        "q50": float(np.quantile(x, .50)), "q95": float(np.quantile(x, .95)),
        "q99": float(np.quantile(x, .99)),
        "skewness": m3 / (m2 ** 1.5) if m2 > 0 else float("nan"),
        "excess_kurtosis": m4 / (m2 * m2) - 3.0 if m2 > 0 else float("nan"),
        "p_lt_2": float(np.mean(x < -2)), "p_gt_2": float(np.mean(x > 2)),
        "p_lt_3": float(np.mean(x < -3)), "p_gt_3": float(np.mean(x > 3)),
    }


def wasserstein_1(left: np.ndarray, right: np.ndarray) -> float:
    a = np.sort(np.asarray(left, dtype=np.float64))
    b = np.sort(np.asarray(right, dtype=np.float64))
    a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if not a.size or not b.size:
        return float("nan")
    grid = np.linspace(0.0, 1.0, max(a.size, b.size), endpoint=True)
    return float(np.mean(np.abs(np.quantile(a, grid) - np.quantile(b, grid))))


def moving_block_indices(n: int, block: int, rng: np.random.Generator) -> np.ndarray:
    if n <= 0 or block <= 0:
        raise ValueError("n and block must be positive")
    count = int(np.ceil(n / block))
    starts = rng.integers(0, max(1, n - block + 1), size=count)
    offsets = np.arange(block, dtype=np.int64)
    return (starts[:, None] + offsets[None, :]).ravel()[:n]


def _metric_matrix(z: np.ndarray, states: np.ndarray) -> np.ndarray:
    """Return state x metric matrix for skew, excess kurtosis, q05, q95."""
    out = np.full((3, 4), np.nan, dtype=np.float64)
    for state in range(3):
        x = z[states == state]
        x = x[np.isfinite(x)]
        if x.size < 4:
            continue
        c = x - np.mean(x)
        m2 = np.mean(c * c)
        if m2 <= 0:
            continue
        out[state] = (
            np.mean(c ** 3) / (m2 ** 1.5),
            np.mean(c ** 4) / (m2 * m2) - 3.0,
            np.quantile(x, .05), np.quantile(x, .95),
        )
    return out


def holm_adjust(p_values: np.ndarray) -> np.ndarray:
    p = np.asarray(p_values, dtype=np.float64)
    adjusted = np.full(p.shape, np.nan, dtype=np.float64)
    valid = np.flatnonzero(np.isfinite(p))
    if not valid.size:
        return adjusted
    order = valid[np.argsort(p[valid])]
    running = 0.0
    m = len(order)
    for rank, idx in enumerate(order):
        running = max(running, (m - rank) * float(p[idx]))
        adjusted[idx] = min(1.0, running)
    return adjusted


def _bootstrap_shape(
    z: np.ndarray, states: np.ndarray, replicates: int, block: int,
    seed: int, batch_size: int = 32,
) -> tuple[np.ndarray, np.ndarray]:
    """Bootstrap chronological (z,state) pairs; state labels are held fixed within pairs."""
    point = _metric_matrix(z, states)
    contrasts = np.array([point[0] - point[1], point[2] - point[1], point[0] - point[2]])
    samples = np.full((replicates, 3, 4), np.nan, dtype=np.float64)
    rng = np.random.default_rng(seed)
    n = z.size
    for start in range(0, replicates, batch_size):
        count = min(batch_size, replicates - start)
        idx = np.stack([moving_block_indices(n, block, rng) for _ in range(count)])
        bz, bs = z[idx], states[idx]
        for state in range(3):
            mask = bs == state
            counts = mask.sum(axis=1)
            safe = np.where(mask, bz, np.nan)
            means = np.nanmean(safe, axis=1)
            centered = np.where(mask, bz - means[:, None], np.nan)
            m2 = np.nanmean(centered ** 2, axis=1)
            m3 = np.nanmean(centered ** 3, axis=1)
            m4 = np.nanmean(centered ** 4, axis=1)
            skew = np.divide(m3, m2 ** 1.5, out=np.full(count, np.nan), where=m2 > 0)
            kurt = np.divide(m4, m2 ** 2, out=np.full(count, np.nan), where=m2 > 0) - 3.0
            with np.errstate(all="ignore"):
                q05 = np.nanquantile(safe, .05, axis=1)
                q95 = np.nanquantile(safe, .95, axis=1)
            metric = np.column_stack((skew, kurt, q05, q95))
            metric[counts < 4] = np.nan
            if state == 0:
                low = metric
            elif state == 1:
                normal = metric
            else:
                high = metric
        samples[start:start + count, 0] = low - normal
        samples[start:start + count, 1] = high - normal
        samples[start:start + count, 2] = low - high
    return contrasts, samples


def _bootstrap_pvalue(sample: np.ndarray, observed: float) -> float:
    valid = sample[np.isfinite(sample)]
    if not valid.size or not np.isfinite(observed):
        return float("nan")
    centered = valid - observed
    return float((1 + np.sum(np.abs(centered) >= abs(observed))) / (valid.size + 1))


def _seed_for(seed: int, series: str, spec: str) -> int:
    digest = sha256(f"{seed}|{series}|{spec}".encode()).digest()
    return int.from_bytes(digest[:4], "little")


def _crps_sorted(sorted_x: np.ndarray, y: float) -> float:
    n = sorted_x.size
    if not n:
        return float("nan")
    k = int(np.searchsorted(sorted_x, y, side="right"))
    prefix = np.concatenate(([0.0], np.cumsum(sorted_x, dtype=np.float64)))
    absolute = y * k - prefix[k] + (prefix[-1] - prefix[k]) - y * (n - k)
    coeff = 2.0 * np.arange(n, dtype=np.float64) - n + 1.0
    pair_half = float(np.dot(coeff, sorted_x) / (n * n))
    return float(absolute / n - pair_half)


def quantile_loss(y: float, q_value: float, q: float) -> float:
    error = y - q_value
    return float(max(q * error, (q - 1.0) * error))


def _insert_sorted(values: np.ndarray, value: float) -> np.ndarray:
    pos = int(np.searchsorted(values, value, side="right"))
    return np.insert(values, pos, value)


def _prequential_summary(
    rows: list[dict[str, Any]], replicates: int, seed: int,
) -> list[dict[str, Any]]:
    """Joint block bootstrap of paired losses and their chronological state labels."""
    metrics = ("crps", "ql05", "ql50", "ql95")
    if not rows:
        return []
    state_code = np.array([STATE_NAMES.index(row["state"]) for row in rows], dtype=np.int8)
    differences = np.full((len(rows), len(metrics)), np.nan, dtype=np.float64)
    for i, row in enumerate(rows):
        if row.get("conditional_available"):
            for j, metric in enumerate(metrics):
                differences[i, j] = (
                    row[f"scale_only_{metric}"] - row[f"conditional_shape_{metric}"]
                )
    groups = [("overall", -1), *[(name, i) for i, name in enumerate(STATE_NAMES)]]
    summary: list[dict[str, Any]] = []
    ci_store: dict[tuple[int, int, int], tuple[float, float]] = {}
    for block in (10, 20, 40):
        rng = np.random.default_rng(seed + block * 31)
        draws = np.full((replicates, len(groups), len(metrics)), np.nan, dtype=np.float64)
        batch_size = 32
        for start in range(0, replicates, batch_size):
            count = min(batch_size, replicates - start)
            indices = np.stack([
                moving_block_indices(len(rows), block, rng) for _ in range(count)
            ])
            sampled_values = differences[indices]
            sampled_states = state_code[indices]
            for group_idx, (_, code) in enumerate(groups):
                mask = np.isfinite(sampled_values)
                if code >= 0:
                    mask &= sampled_states[:, :, None] == code
                counts = mask.sum(axis=1)
                totals = np.where(mask, sampled_values, 0.0).sum(axis=1)
                draws[start:start + count, group_idx] = np.divide(
                    totals, counts, out=np.full_like(totals, np.nan), where=counts > 0,
                )
        for group_idx in range(len(groups)):
            for metric_idx in range(len(metrics)):
                valid = draws[:, group_idx, metric_idx]
                valid = valid[np.isfinite(valid)]
                ci_store[(block, group_idx, metric_idx)] = (
                    (float(np.quantile(valid, .025)), float(np.quantile(valid, .975)))
                    if valid.size else (float("nan"), float("nan"))
                )
    for group_idx, (group_name, code) in enumerate(groups):
        group_mask = np.ones(len(rows), dtype=bool) if code < 0 else state_code == code
        for metric_idx, metric in enumerate(metrics):
            x = differences[group_mask, metric_idx]
            x = x[np.isfinite(x)]
            row: dict[str, Any] = {
                "group": group_name, "metric": metric, "n_paired": int(x.size),
                "mean_improvement": float(np.mean(x)) if x.size else float("nan"),
            }
            for block in (10, 20, 40):
                lo, hi = ci_store[(block, group_idx, metric_idx)]
                row[f"ci95_low_b{block}"] = lo
                row[f"ci95_high_b{block}"] = hi
            summary.append(row)
    # Calibration is a separate diagnostic and retains each model's available origins.
    for group_name, code in groups:
        group_rows = rows if code < 0 else [row for row in rows if row["state"] == group_name]
        for model in ("scale_only", "conditional_shape"):
            for hit, target_coverage in (("hit05", .05), ("hit50", .50), ("hit95", .95)):
                values = [
                    row[f"{model}_{hit}"] for row in group_rows
                    if f"{model}_{hit}" in row
                ]
                summary.append({
                    "group": group_name, "metric": f"{model}_{hit}",
                    "n_paired": len(values),
                    "observed_coverage": float(np.mean(values)) if values else float("nan"),
                    "target_coverage": target_coverage,
                    "coverage_error": float(np.mean(values) - target_coverage) if values else float("nan"),
                })
    return summary


def prequential_backtest(
    prepared: dict[str, np.ndarray], min_archive: int = 756,
    min_state_archive: int = 250, bootstrap_reps: int = 5000, seed: int = 20261228,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """One-step prequential scoring; forecasts use only innovations observed before origin."""
    z, states = prepared["z"], prepared["states"]
    sigma, mu = prepared["sigma"], prepared["mu"]
    pool = np.empty(0, dtype=np.float64)
    by_state = [np.empty(0, dtype=np.float64) for _ in range(3)]
    rows: list[dict[str, Any]] = []
    n = len(z)
    for origin in range(n - 1):
        target = z[origin]
        state = int(states[origin])
        scale = float(sigma[origin])
        if (origin >= min_archive and np.isfinite(target) and state >= 0
                and pool.size >= min_archive and np.isfinite(scale) and scale > 0):
            conditional = by_state[state]
            forecasts: dict[str, tuple[np.ndarray, bool]] = {
                "scale_only": (pool, True),
                "conditional_shape": (conditional, conditional.size >= min_state_archive),
            }
            scores: dict[str, dict[str, float]] = {}
            for model, (archive, available) in forecasts.items():
                if not available:
                    continue
                qvals = np.array([
                    _quantile_sorted(archive, .05),
                    _quantile_sorted(archive, .50),
                    _quantile_sorted(archive, .95),
                ])
                scores[model] = {
                    "crps": _crps_sorted(archive, target) * scale,
                    "ql05": quantile_loss(target, float(qvals[0]), .05) * scale,
                    "ql50": quantile_loss(target, float(qvals[1]), .50) * scale,
                    "ql95": quantile_loss(target, float(qvals[2]), .95) * scale,
                    "hit05": float(target <= qvals[0]),
                    "hit50": float(target <= qvals[1]),
                    "hit95": float(target <= qvals[2]),
                }
            row: dict[str, Any] = {
                "origin_index": origin, "state": STATE_NAMES[state],
                "conditional_available": "conditional_shape" in scores,
            }
            for model, values in scores.items():
                for key, value in values.items():
                    row[f"{model}_{key}"] = value
            rows.append(row)
        # r[origin+1] becomes observable only after both forecasts were scored.
        if np.isfinite(target):
            pool = _insert_sorted(pool, float(target))
            if state >= 0:
                by_state[state] = _insert_sorted(by_state[state], float(target))
    return [], _prequential_summary(rows, bootstrap_reps, seed)



def _analyze_task(
    series: str, frame: pd.DataFrame, spec: str, config: dict[str, Any],
) -> dict[str, Any]:
    prepared = prepare_series(frame, spec, int(config["minimum_prior_scale_observations"]))
    all_origins = prepared["origins"]
    inference_mask = prepared["states"][all_origins] >= 0
    origins = all_origins[inference_mask]
    z = prepared["z"][origins]
    states = prepared["states"][origins]
    lower = prepared["lower"][origins]
    upper = prepared["upper"][origins]
    if z.size < 4:
        return {"series": series, "spec": spec, "stats": [], "tests": [], "backtest": [], "scores": []}
    stats_rows = []
    group_values = {}
    for state, name in enumerate(STATE_NAMES):
        values = z[states == state]
        group_values[state] = values
        stats_rows.append({
            "series": series, "scale_spec": spec, "state": name, "n": int(values.size),
            "scale_cutoff_low_first": float(lower[states == state][np.flatnonzero(np.isfinite(lower[states == state]))[0]])
            if np.any(np.isfinite(lower[states == state])) else float("nan"),
            "scale_cutoff_low_median": float(np.nanmedian(lower[states == state]))
            if np.any(np.isfinite(lower[states == state])) else float("nan"),
            "scale_cutoff_low_last": float(lower[states == state][np.flatnonzero(np.isfinite(lower[states == state]))[-1]])
            if np.any(np.isfinite(lower[states == state])) else float("nan"),
            "scale_cutoff_high_first": float(upper[states == state][np.flatnonzero(np.isfinite(upper[states == state]))[0]])
            if np.any(np.isfinite(upper[states == state])) else float("nan"),
            "scale_cutoff_high_median": float(np.nanmedian(upper[states == state]))
            if np.any(np.isfinite(upper[states == state])) else float("nan"),
            "scale_cutoff_high_last": float(upper[states == state][np.flatnonzero(np.isfinite(upper[states == state]))[-1]])
            if np.any(np.isfinite(upper[states == state])) else float("nan"),
            **shape_statistics(values),
        })
    distance_rows = []
    for left, right in ((0, 1), (2, 1), (0, 2)):
        distance_rows.append({
            "series": series, "scale_spec": spec,
            "contrast": f"{STATE_NAMES[left]}-{STATE_NAMES[right]}",
            "wasserstein_1": wasserstein_1(group_values[left], group_values[right]),
        })
    rng_seed = _seed_for(int(config["random_seed"]), series, spec)
    tests = []
    for block_length in config["bootstrap_block_lengths"]:
        point, boot = _bootstrap_shape(
            z, states, int(config["bootstrap_replicates"]), int(block_length),
            rng_seed + int(block_length) * 13,
        )
        for contrast_idx, contrast in enumerate(("low-normal", "high-normal", "low-high")):
            for metric_idx, metric in enumerate(METRICS):
                samples = boot[:, contrast_idx, metric_idx]
                observed = float(point[contrast_idx, metric_idx])
                valid = samples[np.isfinite(samples)]
                ci_low, ci_high = (
                    np.quantile(valid, [.025, .975]) if valid.size else (np.nan, np.nan)
                )
                p = _bootstrap_pvalue(samples, observed)
                margin = MARGINS[metric]
                errors = valid - observed
                p_lower = (1 + np.sum(errors >= observed + margin)) / (valid.size + 1) if valid.size else np.nan
                p_upper = (1 + np.sum(errors <= observed - margin)) / (valid.size + 1) if valid.size else np.nan
                tost_p = max(float(p_lower), float(p_upper)) if valid.size and contrast_idx < 2 else np.nan
                ci90 = np.quantile(valid, [.05, .95]) if valid.size else (np.nan, np.nan)
                tests.append({
                    "series": series, "scale_spec": spec, "bootstrap_block_length": int(block_length),
                    "family": "primary" if contrast_idx < 2 else "secondary_low_high",
                    "contrast": contrast, "metric": metric,
                    "difference": observed, "ci95_low": float(ci_low), "ci95_high": float(ci_high),
                    "p_raw": p, "margin": margin, "tost_p_raw": tost_p,
                    "ci90_low": float(ci90[0]), "ci90_high": float(ci90[1]),
                    "bootstrap_valid_n": int(valid.size),
                })
    backtest_rows, score_rows = ([], [])
    if spec == "ewma_hl20":
        backtest_rows, score_rows = prequential_backtest(
            prepared, int(config["minimum_prequential_archive"]),
            int(config["minimum_state_archive"]), int(config["bootstrap_replicates"]),
            rng_seed + 7,
        )
        for row in backtest_rows:
            row.update({"series": series, "scale_spec": spec})
        for row in score_rows:
            row.update({"series": series, "scale_spec": spec})
    return {
        "series": series, "spec": spec, "stats": stats_rows,
        "distances": distance_rows, "tests": tests,
        "backtest": backtest_rows, "scores": score_rows,
    }


def _md_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_No observations._"
    view = frame.copy()
    for col in view.select_dtypes(include=["float"]).columns:
        view[col] = view[col].map(lambda x: "" if pd.isna(x) else f"{x:.5g}")
    headers = list(map(str, view.columns))
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in row) + " |")
    return "\n".join(lines)


def build_report(
    stats: pd.DataFrame, tests: pd.DataFrame, distances: pd.DataFrame,
    scores: pd.DataFrame, task_count: int,
    workers: int, config: dict[str, Any],
) -> str:
    lines = [
        "# Stage 3A: Scale versus Standardized Shape", "",
        "**Status:** full-sample conditional-statistics analysis plus mandatory point-in-time prequential check. "
        "No train/validation/test split; no fitted ML model.", "",
        "## Method and compute", "",
        "- Returns retain each series' native source-observation clock. At origin t, scale and state use data through t; target is r[t+1].",
        "- Primary scale is zero-mean EWMA variance proxy HL20. Robustness specifications: EWMA HL60 and trailing RV240; location sensitivity adds a causal trailing 240-observation mean.",
        "- Low/normal/high cutoffs are expanding 1/3 and 2/3 quantiles of prior scale estimates, with 756 prior estimates required. No pooled states.",
        "- Pandas is used only for source loading/preparation. Scale, states, standardization, bootstrap indices and scoring arrays use NumPy.",
        "- No Numba. Independent (series, scale_spec) tasks use ThreadPoolExecutor, capped at four workers. Each task owns its arrays and RNG; results are sorted by task key and only the main thread writes the report.",
        f"- Tasks: {task_count}; workers: {workers}; shape bootstrap: {config['bootstrap_replicates']} replicates at blocks {config['bootstrap_block_lengths']}, seed {config['random_seed']}.",
        "", "## Full-sample state distributions", "", _md_table(stats), "",
        "## Shape contrasts and multiplicity", "",
        "Primary differences are low-normal and high-normal; low-high is secondary. Difference tests use moving-block bootstrap intervals and p-values with Holm correction separately by scale specification and block length. TOST/equivalence is a separate Holm family. Margins: skewness ±0.20, excess kurtosis ±0.50, q05/q95 ±0.10.",
        "", _md_table(tests), "", "## Distribution distances", "", _md_table(distances), "",
        "Wasserstein-1 is descriptive effect-size context, not a hypothesis test.", "",
        "## Mandatory prequential evaluation (primary HL20)", "",
        "At each origin, forecasts use only prior standardized innovations. The scale-only baseline uses the pooled archive; conditional-shape uses the current state's archive and is unavailable below 250 observations. Paired loss differences use common origins; calibration coverage is reported on each model's available origins. Positive improvement means lower loss for conditional-shape.",
        "", _md_table(scores), "",
        "The table above includes paired loss improvements and empirical q05/q50/q95 coverage for both forecasts. Paired uncertainty is reported for moving-block lengths 10, 20 and 40.", "",
        "The full-sample result describes conditional shape. A claim of predictive value additionally requires a chronological prequential improvement with uncertainty and no material calibration deterioration. Descriptive shape differences alone do not establish forecasting utility.", "",
        "## Interpretation boundary", "",
        "- Holm-adjusted difference evidence and TOST equivalence are separate decisions. Failure to reject a difference is not evidence of equivalence.",
        "- If the prequential comparison does not improve proper scores, do not claim that conditional shape adds forecast value, even if full-sample differences are statistically detectable.",
        "- Results are per instrument. Similarity across instruments is descriptive and does not imply a pooled common process.",
        "- This is not a strategy backtest; PBO is not applicable. No raw data or runtime CSV is committed.",
        "- The frozen local Parquet data is read-only. This report is generated only by the owner's local run.",
        "",
    ]
    return "\n".join(lines)


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = read_config(config_path)
    prices, _ = load_prices(root, config)
    returns = one_step_returns(prices)
    specs = list(config["scale_specs"])
    tasks = [(sid, frame, spec) for sid, frame in sorted(returns.items()) for spec in specs]
    workers = min(int(config["max_workers"]), 4, len(tasks))
    if workers < 1:
        raise ValueError("No research tasks available")
    results = []
    if workers == 1:
        results = [_analyze_task(sid, frame, spec, config) for sid, frame, spec in tasks]
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = [pool.submit(_analyze_task, sid, frame, spec, config) for sid, frame, spec in tasks]
            # Resolve in task order, not completion order, for deterministic aggregation.
            results = [future.result() for future in futures]
    results.sort(key=lambda x: (x["series"], x["spec"]))
    stats = pd.DataFrame([row for result in results for row in result["stats"]])
    tests = pd.DataFrame([row for result in results for row in result["tests"]])
    distances = pd.DataFrame([row for result in results for row in result.get("distances", [])])
    scores = pd.DataFrame([row for result in results for row in result["scores"]])
    if not tests.empty:
        tests["p_holm"] = np.nan
        tests["tost_p_holm"] = np.nan
        for spec in specs:
            for block_length in config["bootstrap_block_lengths"]:
                mask = (
                    (tests.scale_spec == spec)
                    & (tests.bootstrap_block_length == int(block_length))
                    & (tests.family == "primary")
                )
                tests.loc[mask, "p_holm"] = holm_adjust(tests.loc[mask, "p_raw"].to_numpy())
                tests.loc[mask, "tost_p_holm"] = holm_adjust(tests.loc[mask, "tost_p_raw"].to_numpy())
        tests["difference_reject_holm_05"] = tests.p_holm < .05
        tests["equivalence_tost_holm_05"] = tests.tost_p_holm < .05
    # Keep raw runtime artifacts local; only the Markdown report is a deliverable.
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        build_report(stats, tests, distances, scores, len(tasks), workers, config),
        encoding="utf-8",
    )
    return {"report": report_path}
