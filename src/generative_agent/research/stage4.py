"""Stage 4 Pass A: fast bond-domain robustness and effective-support screen."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Any

import numpy as np
import pandas as pd
import yaml

from generative_agent.research.eda_1d import load_prices, one_step_returns
from generative_agent.research.scale_shape import (
    _crps_sorted, ewma_sigma, moving_block_indices, quantile_loss, rolling_rv,
)

SERIES = ("rgbi", "rgb_itr")
SCALE_SPECS = ("ewma_hl20", "ewma_hl60", "rv240")
SCHEMES = {
    "primary_50_80_95": (0.50, 0.80, 0.95),
    "alternative_40_75_90": (0.40, 0.75, 0.90),
    "alternative_60_85_97": (0.60, 0.85, 0.97),
}
STATE_NAMES = ("low", "normal", "high", "extreme")
MARGINS = {"skewness": 0.20, "excess_kurtosis": 0.50, "q05": 0.10, "q95": 0.10}


def read_config(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def scale_series(returns: np.ndarray, spec: str) -> np.ndarray:
    if spec == "ewma_hl20":
        return ewma_sigma(returns, 20)
    if spec == "ewma_hl60":
        return ewma_sigma(returns, 60)
    if spec == "rv240":
        return rolling_rv(returns, 240)
    raise ValueError(f"Unknown scale specification: {spec}")


def _sorted_quantile(values: np.ndarray, q: float) -> float:
    position = (len(values) - 1) * q
    lower = int(np.floor(position))
    upper = int(np.ceil(position))
    return float(values[lower] + (values[upper] - values[lower]) * (position - lower))


def causal_rank_states(
    scale: np.ndarray, quantiles: tuple[float, float, float], minimum_prior: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Past-only percentile rank and four-state label at each origin."""
    values = np.asarray(scale, dtype=np.float64)
    ranks = np.full(values.size, np.nan, dtype=np.float64)
    labels = np.full(values.size, -1, dtype=np.int8)
    ordered = np.empty(0, dtype=np.float64)
    for i, current in enumerate(values):
        if np.isfinite(current) and ordered.size >= minimum_prior:
            left = int(np.searchsorted(ordered, current, side="left"))
            right = int(np.searchsorted(ordered, current, side="right"))
            ranks[i] = (left + right) / (2.0 * ordered.size)
            cuts = [_sorted_quantile(ordered, q) for q in quantiles]
            labels[i] = (
                0 if current <= cuts[0] else
                1 if current <= cuts[1] else
                2 if current <= cuts[2] else 3
            )
        if np.isfinite(current):
            pos = int(np.searchsorted(ordered, current, side="right"))
            ordered = np.insert(ordered, pos, current)
    return ranks, labels


def _moments(values: np.ndarray) -> dict[str, float]:
    x = np.asarray(values, dtype=np.float64)
    x = x[np.isfinite(x)]
    if x.size < 4:
        return {key: float("nan") for key in MARGINS}
    centered = x - np.mean(x)
    m2 = float(np.mean(centered ** 2))
    if m2 <= 0:
        skew = kurt = float("nan")
    else:
        skew = float(np.mean(centered ** 3) / m2 ** 1.5)
        kurt = float(np.mean(centered ** 4) / m2 ** 2 - 3.0)
    return {
        "skewness": skew, "excess_kurtosis": kurt,
        "q05": float(np.quantile(x, .05)), "q95": float(np.quantile(x, .95)),
    }


def _tail_cluster_count(indices: np.ndarray, separation: int) -> int:
    if not len(indices):
        return 0
    return 1 + int(np.sum(np.diff(np.asarray(indices, dtype=np.int64)) >= separation))


def stress_episodes(ranks: np.ndarray, threshold: float = .80, cooldown: int = 20) -> tuple[np.ndarray, list[dict[str, int]]]:
    """Episodes end only after cooldown consecutive observations below threshold."""
    episode_id = np.full(len(ranks), -1, dtype=np.int32)
    episodes: list[dict[str, int]] = []
    active = False
    current_id = -1
    below = 0
    start = -1
    high_count = 0
    for i, rank in enumerate(ranks):
        if not np.isfinite(rank):
            if active:
                episode_id[i] = current_id
            continue
        above = rank > threshold
        if not active and above:
            active, current_id, start, below, high_count = True, current_id + 1, i, 0, 0
        if active:
            episode_id[i] = current_id
            if above:
                below = 0
                high_count += 1
            else:
                below += 1
                if below >= cooldown:
                    episodes.append({"episode_id": current_id, "start": start, "end": i,
                                     "high_rank_observations": high_count})
                    active = False
    if active:
        episodes.append({"episode_id": current_id, "start": start, "end": len(ranks) - 1,
                         "high_rank_observations": high_count})
    return episode_id, episodes


def _support_grade(count: int) -> str:
    if count >= 100:
        return "A"
    if count >= 40:
        return "B"
    if count >= 20:
        return "C"
    return "D"


def support_rows(
    series: str, spec: str, scheme: str, origins: np.ndarray, z: np.ndarray,
    states: np.ndarray, ranks: np.ndarray, block_size: int, cooldown: int,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    episode_ids, episodes = stress_episodes(ranks, .80, cooldown)
    high_obs = int(np.sum(ranks > .80))
    largest = max((x["high_rank_observations"] for x in episodes), default=0)
    largest_share = largest / high_obs if high_obs else float("nan")
    rows = []
    for state, name in enumerate(STATE_NAMES):
        mask = states == state
        state_origins = origins[mask]
        state_z = z[mask]
        blocks = np.unique(state_origins // block_size)
        row = {
            "series": series, "scale_spec": spec, "scheme": scheme, "state": name,
            "valid_n": int(mask.sum()), "nonoverlap_20_blocks": int(blocks.size),
            "support_units": int(blocks.size), "support_grade": _support_grade(int(blocks.size)),
            **_moments(state_z),
            "p_z_lt_m2": float(np.mean(state_z < -2)) if state_z.size else float("nan"),
            "p_z_gt_p2": float(np.mean(state_z > 2)) if state_z.size else float("nan"),
            "p_z_lt_m3": float(np.mean(state_z < -3)) if state_z.size else float("nan"),
            "p_z_gt_p3": float(np.mean(state_z > 3)) if state_z.size else float("nan"),
            "left_events_m2": int(np.sum(state_z < -2)), "right_events_p2": int(np.sum(state_z > 2)),
            "left_clusters_m2": _tail_cluster_count(state_origins[state_z < -2], cooldown),
            "right_clusters_p2": _tail_cluster_count(state_origins[state_z > 2], cooldown),
            "left_events_m3": int(np.sum(state_z < -3)), "right_events_p3": int(np.sum(state_z > 3)),
            "left_clusters_m3": _tail_cluster_count(state_origins[state_z < -3], cooldown),
            "right_clusters_p3": _tail_cluster_count(state_origins[state_z > 3], cooldown),
            "stress_episode_count": len(episodes) if state in (2, 3) else 0,
            "largest_stress_episode_share": largest_share if state in (2, 3) else float("nan"),
        }
        if state in (2, 3):
            state_episode_count = int(np.unique(episode_ids[mask & (episode_ids >= 0)]).size)
            row["stress_episode_count"] = state_episode_count
            row["support_units"] = min(int(blocks.size), state_episode_count)
            row["support_grade"] = _support_grade(row["support_units"])
        rows.append(row)
    episode_summary = {
        "series": series, "scale_spec": spec, "scheme": scheme,
        "stress_episodes": len(episodes), "high_rank_observations": high_obs,
        "largest_episode_share": largest_share,
    }
    return rows, episode_summary


def rank_bin_rows(
    series: str, spec: str, scheme: str, z: np.ndarray, ranks: np.ndarray,
) -> list[dict[str, Any]]:
    rows = []
    for decile in range(10):
        lo, hi = decile / 10.0, (decile + 1) / 10.0
        mask = np.isfinite(ranks) & (ranks >= lo) & ((ranks < hi) if decile < 9 else (ranks <= hi))
        values = z[mask]
        rows.append({
            "series": series, "scale_spec": spec, "scheme": scheme,
            "rank_decile": decile + 1, "n": int(mask.sum()), **_moments(values),
            "p_z_lt_m2": float(np.mean(values < -2)) if values.size else float("nan"),
            "p_z_gt_p2": float(np.mean(values > 2)) if values.size else float("nan"),
            "p_z_lt_m3": float(np.mean(values < -3)) if values.size else float("nan"),
            "p_z_gt_p3": float(np.mean(values > 3)) if values.size else float("nan"),
        })
    return rows


def _metric_vector(values: np.ndarray) -> np.ndarray:
    stats = _moments(values)
    return np.array([stats["skewness"], stats["excess_kurtosis"], stats["q05"], stats["q95"]])


def shape_contrasts(z: np.ndarray, states: np.ndarray) -> dict[str, np.ndarray]:
    values = {s: z[states == s] for s in range(4)}
    metrics = {s: _metric_vector(v) for s, v in values.items()}
    return {
        "high-normal": metrics[2] - metrics[1],
        "extreme-normal": metrics[3] - metrics[1],
        "low-normal": metrics[0] - metrics[1],
    }


def bootstrap_shape_equivalence(
    z: np.ndarray, states: np.ndarray, replicates: int, block: int, seed: int,
) -> list[dict[str, Any]]:
    """90% block-bootstrap intervals; all contrasts must fit inside margins for equivalence."""
    if len(z) < block or len(z) == 0:
        return [
            {"contrast": contrast, "metric": metric, "difference": float("nan"),
             "ci90_low": float("nan"), "ci90_high": float("nan"),
             "margin": MARGINS[metric], "equivalent": False, "bootstrap_valid_n": 0}
            for contrast in ("high-normal", "extreme-normal") for metric in MARGINS
        ]
    observed = shape_contrasts(z, states)
    rng = np.random.default_rng(seed)
    samples = {name: np.full((replicates, 4), np.nan) for name in ("high-normal", "extreme-normal")}
    for b in range(replicates):
        idx = moving_block_indices(len(z), block, rng)
        boot = shape_contrasts(z[idx], states[idx])
        for name in samples:
            samples[name][b] = boot[name]
    rows = []
    for contrast, values in samples.items():
        for j, metric in enumerate(MARGINS):
            valid = values[:, j]
            valid = valid[np.isfinite(valid)]
            low, high = np.quantile(valid, [.05, .95]) if valid.size else (np.nan, np.nan)
            rows.append({
                "contrast": contrast, "metric": metric,
                "difference": float(observed[contrast][j]),
                "ci90_low": float(low), "ci90_high": float(high),
                "margin": MARGINS[metric],
                "equivalent": bool(valid.size >= replicates * .8 and low > -MARGINS[metric] and high < MARGINS[metric]),
                "bootstrap_valid_n": int(valid.size),
            })
    return rows


def _paired_block_ci_matrix(
    values: np.ndarray, block: int, reps: int, seed: int,
) -> list[tuple[float, float, float]]:
    """Jointly resample all paired score columns using the same source blocks."""
    x = np.asarray(values, dtype=np.float64)
    point_counts = np.isfinite(x).sum(axis=0)
    point = np.divide(
        np.nansum(x, axis=0), point_counts,
        out=np.full(x.shape[1], np.nan), where=point_counts > 0,
    )
    rng = np.random.default_rng(seed)
    draws = np.full((reps, x.shape[1]), np.nan)
    for b in range(reps):
        idx = moving_block_indices(len(x), block, rng)
        sample = x[idx]
        counts = np.isfinite(sample).sum(axis=0)
        totals = np.nansum(sample, axis=0)
        draws[b] = np.divide(
            totals, counts, out=np.full(x.shape[1], np.nan), where=counts > 0,
        )
    result = []
    for column, mean in enumerate(point):
        valid = draws[:, column]
        valid = valid[np.isfinite(valid)]
        if not valid.size:
            result.append((float(mean), float("nan"), float("nan")))
        else:
            low, high = np.quantile(valid, [.025, .975])
            result.append((float(mean), float(low), float(high)))
    return result


def prequential_scores(
    z: np.ndarray, states: np.ndarray, sigma: np.ndarray, min_pool: int,
    min_state: int, reps: int, seed: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    pool = np.empty(0, dtype=np.float64)
    by_state = [np.empty(0, dtype=np.float64) for _ in range(4)]
    paired = np.full((len(z), 8), np.nan)
    rows = []
    for i, target in enumerate(z):
        state = int(states[i])
        scale = float(sigma[i])
        if np.isfinite(target) and np.isfinite(scale) and scale > 0 and pool.size >= min_pool:
            conditional = by_state[state] if state >= 0 else np.empty(0)
            available = state >= 0 and conditional.size >= min_state
            crps_cache: dict[str, float] = {}
            quantile_cache: dict[str, list[float]] = {}
            if available:
                crps_cache["scale_only"] = _crps_sorted(pool, float(target))
                crps_cache["conditional_shape"] = _crps_sorted(conditional, float(target))
                quantile_cache["scale_only"] = [_quantile(pool, p) for p in (.05, .50, .95)]
                quantile_cache["conditional_shape"] = [
                    _quantile(conditional, p) for p in (.05, .50, .95)
                ]
                paired[i, 0] = (
                    crps_cache["scale_only"] - crps_cache["conditional_shape"]
                ) * scale
                paired[i, 1] = (
                    crps_cache["scale_only"] - crps_cache["conditional_shape"]
                )
                for metric_idx, (prob, q_index) in enumerate(((.05, 0), (.50, 1), (.95, 2))):
                    difference = (
                        quantile_loss(float(target), quantile_cache["scale_only"][q_index], prob)
                        - quantile_loss(float(target), quantile_cache["conditional_shape"][q_index], prob)
                    )
                    paired[i, 2 + metric_idx * 2] = difference * scale
                    paired[i, 3 + metric_idx * 2] = difference
            row: dict[str, Any] = {
                "origin_index": i, "state": STATE_NAMES[state] if state >= 0 else "unclassified",
                "conditional_available": bool(available), "pool_archive_n": int(pool.size),
                "state_archive_n": int(conditional.size),
            }
            for label, archive in (("scale_only", pool), ("conditional_shape", conditional)):
                if label == "conditional_shape" and not available:
                    continue
                if label not in crps_cache:
                    crps_cache[label] = _crps_sorted(archive, float(target))
                    quantile_cache[label] = [_quantile(archive, p) for p in (.05, .50, .95)]
                q = quantile_cache[label]
                row[f"{label}_crps_raw"] = crps_cache[label] * scale
                row[f"{label}_crps_standardized"] = crps_cache[label]
                for name, qv, prob in zip(("q05", "q50", "q95"), q, (.05, .50, .95)):
                    loss = quantile_loss(float(target), qv, prob)
                    row[f"{label}_{name}_loss_raw"] = loss * scale
                    row[f"{label}_{name}_loss_standardized"] = loss
                    row[f"{label}_{name}_coverage"] = float(target <= qv)
            rows.append(row)
        # Current innovation is appended only after the origin has been scored.
        if np.isfinite(target):
            pool = _insert(pool, float(target))
            if state >= 0:
                by_state[state] = _insert(by_state[state], float(target))
    ci_rows = []
    paired_metrics = (
        "crps_raw", "crps_standardized",
        "q05_loss_raw", "q05_loss_standardized",
        "q50_loss_raw", "q50_loss_standardized",
        "q95_loss_raw", "q95_loss_standardized",
    )
    for block in (10, 20, 40):
        intervals = _paired_block_ci_matrix(paired, block, reps, seed + block * 17)
        for metric_idx, metric in enumerate(paired_metrics):
            mean, low, high = intervals[metric_idx]
            values = paired[:, metric_idx]
            ci_rows.append({
                "metric": metric, "block_length": block, "paired_improvement": mean,
                "ci95_low": low, "ci95_high": high,
                "paired_origins": int(np.isfinite(values).sum()), "bootstrap_replicates": reps,
            })
    return rows, ci_rows


def _quantile(values: np.ndarray, q: float) -> float:
    """Linear quantile for an already sorted empirical archive."""
    position = (len(values) - 1) * q
    lower = int(np.floor(position))
    upper = int(np.ceil(position))
    return float(values[lower] + (values[upper] - values[lower]) * (position - lower))


def _insert(values: np.ndarray, value: float) -> np.ndarray:
    return np.insert(values, int(np.searchsorted(values, value, side="right")), value)


def _spearman_rank(x: np.ndarray, y: np.ndarray) -> float:
    mask = np.isfinite(x) & np.isfinite(y)
    if mask.sum() < 5:
        return float("nan")
    rx = pd.Series(x[mask]).rank(method="average").to_numpy()
    ry = pd.Series(y[mask]).rank(method="average").to_numpy()
    return float(np.corrcoef(rx, ry)[0, 1])


def standardized_next_returns(returns: np.ndarray, sigma: np.ndarray) -> np.ndarray:
    """At origin t, standardize only the next return by scale known at t."""
    values = np.asarray(returns, dtype=np.float64)
    scale = np.asarray(sigma, dtype=np.float64)
    if values.shape != scale.shape:
        raise ValueError("returns and sigma must have identical shapes")
    z = np.full(values.size, np.nan, dtype=np.float64)
    valid = np.isfinite(scale[:-1]) & (scale[:-1] > 0)
    origins = np.flatnonzero(valid)
    z[origins] = values[origins + 1] / scale[origins]
    return z


def analyze_combination(
    series: str, frame: pd.DataFrame, spec: str, scheme: str,
    config: dict[str, Any], seed_offset: int,
) -> dict[str, Any]:
    returns = frame["log_return"].to_numpy(dtype=np.float64)
    sigma = scale_series(returns, spec)
    ranks, labels = causal_rank_states(
        sigma, SCHEMES[scheme], int(config["minimum_prior_scale_observations"]),
    )
    z_full = standardized_next_returns(returns, sigma)
    valid = np.isfinite(sigma[:-1]) & (sigma[:-1] > 0)
    origins_full = np.flatnonzero(valid)
    eligible = (labels[origins_full] >= 0) & np.isfinite(z_full[origins_full])
    origins = origins_full[eligible]
    z = z_full[origins]
    states = labels[origins]
    rank = ranks[origins]
    support, episodes = support_rows(
        series, spec, scheme, origins, z, states, rank,
        int(config["nonoverlap_block_size"]), int(config["episode_cooldown"]),
    )
    rank_rows = rank_bin_rows(series, spec, scheme, z, rank)
    contrast = shape_contrasts(z, states)
    contrast_rows = [
        {"series": series, "scale_spec": spec, "scheme": scheme,
         "contrast": name, **{metric: float(value[i]) for i, metric in enumerate(MARGINS)}}
        for name, value in contrast.items()
    ]
    state_rows = []
    for state, name in enumerate(STATE_NAMES):
        values = z[states == state]
        state_rows.append({
            "series": series, "scale_spec": spec, "scheme": scheme,
            "state": name, "n": int(values.size), **_moments(values),
            "p_z_lt_m2": float(np.mean(values < -2)) if values.size else float("nan"),
            "p_z_gt_p2": float(np.mean(values > 2)) if values.size else float("nan"),
            "p_z_lt_m3": float(np.mean(values < -3)) if values.size else float("nan"),
            "p_z_gt_p3": float(np.mean(values > 3)) if values.size else float("nan"),
        })
    # Rank association is descriptive; no fitted curve or model is introduced.
    rank_bin_frame = pd.DataFrame(rank_rows)
    populated_bins = rank_bin_frame[rank_bin_frame.n >= 10]
    rank_assoc = {
        "series": series, "scale_spec": spec, "scheme": scheme,
        "spearman_rank_z3": _spearman_rank(rank, z ** 3),
        "spearman_rank_left_tail2": _spearman_rank(rank, (z < -2).astype(float)),
        "spearman_rank_right_tail2": _spearman_rank(rank, (z > 2).astype(float)),
        "rank_decile_spearman_q05": _spearman_rank(
            populated_bins.rank_decile.to_numpy(dtype=float),
            populated_bins.q05.to_numpy(dtype=float),
        ),
        "rank_decile_spearman_q95": _spearman_rank(
            populated_bins.rank_decile.to_numpy(dtype=float),
            populated_bins.q95.to_numpy(dtype=float),
        ),
    }
    eq_rows = bootstrap_shape_equivalence(
        z, states, int(config["shape_bootstrap_replicates"]), 20,
        int(config["random_seed"]) + seed_offset,
    ) if series == "rgbi" else []
    for row in eq_rows:
        row.update({"series": series, "scale_spec": spec, "scheme": scheme, "block_length": 20})
    # Prequential archive follows the same origin clock and only sees prior z values.
    score_rows, score_ci = prequential_scores(
        z_full, labels, sigma, int(config["minimum_prequential_archive"]),
        int(config["minimum_state_archive"]), int(config["prequential_bootstrap_replicates"]),
        int(config["random_seed"]) + seed_offset + 9000,
    )
    for row in score_rows:
        row.update({"series": series, "scale_spec": spec, "scheme": scheme})
    for row in score_ci:
        row.update({"series": series, "scale_spec": spec, "scheme": scheme})
    score_summary = []
    for model in ("scale_only", "conditional_shape"):
        model_rows = [
            row for row in score_rows
            if "conditional_shape_crps_raw" in row and f"{model}_crps_raw" in row
        ]
        if not model_rows:
            continue
        summary = {"series": series, "scale_spec": spec, "scheme": scheme,
                   "model": model, "forecast_origins": len(model_rows)}
        for metric in ("crps_raw", "crps_standardized",
                       "q05_loss_raw", "q50_loss_raw", "q95_loss_raw",
                       "q05_loss_standardized", "q50_loss_standardized", "q95_loss_standardized",
                       "q05_coverage", "q50_coverage", "q95_coverage"):
            key = f"{model}_{metric}"
            values = [row[key] for row in model_rows if key in row and np.isfinite(row[key])]
            summary[f"mean_{metric}"] = float(np.mean(values)) if values else float("nan")
        score_summary.append(summary)
    return {
        "states": state_rows, "support": support, "episodes": [episodes],
        "rank_bins": rank_rows, "contrasts": contrast_rows, "rank_assoc": [rank_assoc],
        "equivalence": eq_rows, "scores": score_rows, "score_summary": score_summary,
        "score_ci": score_ci,
    }


def decide_verdict(
    equivalence: pd.DataFrame, contrasts: pd.DataFrame, support: pd.DataFrame,
    score_ci: pd.DataFrame, score_summary: pd.DataFrame, rank_assoc: pd.DataFrame,
) -> tuple[str, str]:
    primary_support = support[
        (support.series == "rgbi") & (support.scale_spec == "ewma_hl20")
        & (support.scheme == "primary_50_80_95")
    ]
    adequate = bool(len(primary_support) == 4 and (primary_support.support_grade.isin(["A", "B"])).all())
    primary_eq = equivalence[equivalence.series == "rgbi"]
    screen_crps = score_ci[(score_ci.series == "rgbi")
                           & (score_ci.metric == "crps_raw")]
    utility_available = bool(len(screen_crps) and screen_crps.ci95_low.notna().any())

    def tail_comparison_ok(require_no_advantage: bool) -> bool:
        subset = score_summary[score_summary.series == "rgbi"]
        if subset.empty:
            return False
        for spec in SCALE_SPECS:
            for scheme in SCHEMES:
                rows = subset[(subset.scale_spec == spec) & (subset.scheme == scheme)].set_index("model")
                if not {"scale_only", "conditional_shape"}.issubset(rows.index):
                    return False
                baseline, conditional = rows.loc["scale_only"], rows.loc["conditional_shape"]
                for metric, nominal in (("q05", .05), ("q95", .95)):
                    base_loss = baseline[f"mean_{metric}_loss_raw"]
                    cond_loss = conditional[f"mean_{metric}_loss_raw"]
                    base_cal = abs(baseline[f"mean_{metric}_coverage"] - nominal)
                    cond_cal = abs(conditional[f"mean_{metric}_coverage"] - nominal)
                    if not np.isfinite([base_loss, cond_loss, base_cal, cond_cal]).all():
                        return False
                    if require_no_advantage:
                        if cond_loss < base_loss or cond_cal < base_cal:
                            return False
                    elif cond_loss > base_loss or cond_cal > base_cal:
                        return False
        return True

    no_tail_advantage = tail_comparison_ok(True)
    dead = (
        len(primary_eq) > 0 and bool(primary_eq.equivalent.all())
        and adequate and utility_available
        and not (screen_crps.ci95_low > 0).any()
        and no_tail_advantage
    )
    if dead:
        return "DEAD", "All screened RGBI shape contrasts are practically equivalent, support is A/B, and neither paired CRPS nor tail quantile-loss/coverage diagnostics show an advantage for conditional shape."
    # GO is deliberately hard: coherent sign across all scale/threshold cells plus primary score utility and no tail deterioration.
    primary = contrasts[contrasts.series == "rgbi"]
    coherent = True
    for contrast_name in ("high-normal", "extreme-normal"):
        subset = primary[primary.contrast == contrast_name]
        for metric in ("q05", "q95"):
            values = subset[metric].dropna().to_numpy()
            if len(values) != len(SCALE_SPECS) * len(SCHEMES) or not (np.all(values > 0) or np.all(values < 0)):
                coherent = False
    ci = score_ci[(score_ci.series == "rgbi") & (score_ci.scale_spec == "ewma_hl20")
                  & (score_ci.scheme == "primary_50_80_95")
                  & (score_ci.metric == "crps_raw") & (score_ci.block_length == 20)]
    score_positive = bool(len(ci) == 1 and ci.iloc[0].ci95_low > 0)
    no_tail_deterioration = tail_comparison_ok(False)
    rank_primary = rank_assoc[rank_assoc.series == "rgbi"].drop_duplicates("scale_spec")
    rank_metrics = (
        "spearman_rank_z3", "spearman_rank_left_tail2", "spearman_rank_right_tail2",
        "rank_decile_spearman_q05", "rank_decile_spearman_q95",
    )
    rank_consistent = False
    if len(rank_primary) == len(SCALE_SPECS):
        for metric in rank_metrics:
            values = rank_primary.set_index("scale_spec").reindex(SCALE_SPECS)[metric].to_numpy(dtype=float)
            if np.isfinite(values).all() and (np.all(values > 0) or np.all(values < 0)):
                rank_consistent = True
                break
    if adequate and coherent and rank_consistent and score_positive and no_tail_deterioration:
        return "GO TO PASS B", "Effect direction is coherent across all screened scales and threshold schemes, continuous-rank diagnostics are directionally consistent across scale specifications, primary support is A/B, the primary raw-return CRPS interval is positive, and tail quantile loss/coverage do not deteriorate. This is a basis for Pass B, not model acceptance."
    return "UNRESOLVED", "Pass A did not establish the strict DEAD equivalence gate or the strict GO robustness/utility gate. Do not interpret non-significance or weak support as evidence of no effect."


def _markdown_table(frame: pd.DataFrame, columns: list[str] | None = None) -> str:
    if frame.empty:
        return "_No eligible observations._"
    view = frame[columns].copy() if columns else frame.copy()
    for col in view.select_dtypes(include=["float"]).columns:
        view[col] = view[col].map(lambda value: "" if pd.isna(value) else f"{value:.5g}")
    lines = ["| " + " | ".join(map(str, view.columns)) + " |",
             "| " + " | ".join(["---"] * len(view.columns)) + " |"]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in row) + " |")
    return "\n".join(lines)


def build_report(results: list[dict[str, Any]], config: dict[str, Any]) -> str:
    frames = {
        key: pd.DataFrame([row for result in results for row in result[key]])
        for key in ("states", "support", "rank_bins", "contrasts", "rank_assoc", "equivalence", "score_ci", "score_summary")
    }
    verdict, rationale = decide_verdict(
        frames["equivalence"], frames["contrasts"], frames["support"], frames["score_ci"],
        frames["score_summary"], frames["rank_assoc"],
    )
    for frame in frames.values():
        if "series" in frame.columns:
            frame["series"] = frame["series"].map(
                {"rgbi": "RGBI", "rgb_itr": "RGBITR"},
            ).fillna(frame["series"])
    episode_frame = pd.DataFrame([result["episodes"][0] for result in results])
    if not episode_frame.empty:
        episode_frame["series"] = episode_frame["series"].map(
            {"rgbi": "RGBI", "rgb_itr": "RGBITR"},
        ).fillna(episode_frame["series"])
    lines = [
        "# Stage 4 — Pass A: fast robustness and effective-support screen", "",
        f"**Verdict: {verdict}**", "", rationale, "",
        "## Scope and limitations", "",
        "- RGBI is the primary target. RGBITR is a separate representation check; its evidence/support is never pooled with RGBI.",
        "- No cross-asset universality is required. The same frozen sample was used to select the bond candidate after inspecting six series; this screen is not independent confirmation.",
        "- All states/ranks are causal and use only prior scale observations. Each target is the next available one-step return.",
        f"- Minimum prior scale observations: {config['minimum_prior_scale_observations']}; stress cooldown: {config['episode_cooldown']} observations.",
        f"- Shape equivalence intervals: {config['shape_bootstrap_replicates']} moving-block replicates, block 20. Paired prequential intervals: {config['prequential_bootstrap_replicates']} replicates at blocks 10/20/40.",
        "- Positive paired score improvement means conditional-shape has lower loss than pooled scale-only. Raw-return scores multiply standardized losses by the origin scale; standardized scores isolate the normalized innovation comparison.",
        "", "## State distributions", "", _markdown_table(frames["states"]), "",
        "## Effective support, episodes and tails", "", _markdown_table(frames["support"]), "",
        "## High-rank stress episode summary", "",
        _markdown_table(episode_frame),
        "", "## Shape contrasts (point estimates)", "", _markdown_table(frames["contrasts"]), "",
        "## Continuous volatility-rank bins", "",
        _markdown_table(frames["rank_bins"]), "",
        "## Continuous-rank associations (descriptive)", "", _markdown_table(frames["rank_assoc"]), "",
        "## Practical-equivalence screen (RGBI primary)", "",
        _markdown_table(frames["equivalence"]), "",
        "Equivalence is established only when every required 90% block-bootstrap interval lies strictly inside its predeclared margin. A non-significant difference is not equivalence.", "",
        "## Prequential pooled versus conditional empirical forecasts", "",
        "Paired score uncertainty:", "", _markdown_table(frames["score_ci"]), "",
        "Prequential score and coverage aggregates:", "",
        _markdown_table(frames["score_summary"]), "",
        "Raw per-origin score rows and arrays are not written.",
        "", "## Interpretation", "",
        "- DEAD requires affirmative practical equivalence, adequate support and no meaningful forecast-utility advantage.",
        "- GO TO PASS B requires coherent q05/q95 contrast direction across all screened scales and threshold schemes, directionally consistent continuous-rank diagnostics, grade A/B primary support, a positive primary raw-return CRPS interval and no tail-score/calibration deterioration.",
        "- Otherwise the result is UNRESOLVED. Pass A does not authorize Stage 5/6 implementation automatically.",
        "- RGBI/RGBITR are not independent replications. Never add their support counts or treat their agreement as two independent confirmations.",
        "- No raw data, runtime CSV, arrays or local Parquet files are committed. The frozen dataset is read-only.",
        "",
    ]
    return "\n".join(lines)


def run(root: Path, config_path: Path, report_path: Path) -> dict[str, Path]:
    config = read_config(config_path)
    prices, _ = load_prices(root, config)
    returns = one_step_returns(prices)
    missing = [sid for sid in SERIES if sid not in returns]
    if missing:
        raise RuntimeError(f"Stage 4 bond series missing from configured frozen universe: {missing}")
    results = []
    task_index = 0
    for sid in SERIES:
        for spec in SCALE_SPECS:
            for scheme in SCHEMES:
                results.append(analyze_combination(
                    sid, returns[sid], spec, scheme, config, task_index * 100003,
                ))
                task_index += 1
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(build_report(results, config), encoding="utf-8")
    return {"report": report_path}


def main() -> int:
    root = Path(__file__).resolve().parents[3]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=root / "config/research/stage4.yaml")
    parser.add_argument("--report", type=Path, default=root / "docs/research/STAGE4_PASS_A_REPORT.md")
    args = parser.parse_args()
    for name, path in run(root, args.config, args.report).items():
        print(f"{name}: {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
