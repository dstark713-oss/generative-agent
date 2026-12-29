"""Vectorized, bounded-memory primitives for scenario-conditioned joint paths."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np


QUANTILE_LEVELS = np.asarray([0.05, 0.25, 0.50, 0.75, 0.95], dtype=np.float64)
QUANTILE_KEYS = ("q05", "q25", "q50", "q75", "q95")


def allocate_scenario_counts(probabilities: np.ndarray, n_paths: int) -> np.ndarray:
    """Largest-remainder allocation; exact total and deterministic for given probabilities."""
    probs = np.asarray(probabilities, dtype=np.float64)
    if probs.ndim != 1 or probs.size == 0 or n_paths < np.count_nonzero(probs > 0):
        raise ValueError("n_paths must be at least the number of positive-probability scenarios")
    if not np.all(np.isfinite(probs)) or np.any(probs < 0):
        raise ValueError("scenario probabilities must be finite and non-negative")
    total = float(probs.sum())
    if not np.isclose(total, 1.0, atol=1e-8):
        raise ValueError(f"scenario probabilities sum to {total:.12g}, expected 1")
    exact = probs * int(n_paths)
    counts = np.floor(exact).astype(np.int64)
    remainder = int(n_paths - counts.sum())
    if remainder:
        order = np.argsort(-(exact - counts), kind="stable")
        counts[order[:remainder]] += 1
    if np.any((counts == 0) & (probs > 0)):
        raise ValueError("path budget assigns zero paths to a positive-probability scenario; increase n_paths")
    return counts


def _memory_estimate_bytes(
    n_paths: int, horizon: int, n_assets: int, block_length: int,
    chunk_size: int, output_memmap: bool,
) -> int:
    n_blocks = (horizon + block_length - 1) // block_length
    chunk_temp = chunk_size * n_blocks * block_length * n_assets * 8
    chunk_work = chunk_size * horizon * n_assets * 8 * 3
    output = 0 if output_memmap else n_paths * horizon * n_assets * 4
    return int(chunk_temp + chunk_work + output)


def moving_block_bootstrap(
    panel: np.ndarray,
    n_paths: int,
    horizon: int,
    block_length: int,
    rng: np.random.Generator,
    *,
    chunk_size: int = 256,
    memory_budget_mb: int = 1024,
    output_path: Path | None = None,
) -> np.ndarray:
    """Sample aligned return vectors in bounded chunks; output shape is paths×sessions×assets."""
    values = np.asarray(panel, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] < block_length or values.shape[1] < 1:
        raise ValueError("panel must be 2D and contain at least one full block")
    if not np.all(np.isfinite(values)):
        raise ValueError("joint return panel must contain only finite values")
    if min(n_paths, horizon, block_length, chunk_size, memory_budget_mb) <= 0:
        raise ValueError("path, horizon, block, chunk and memory settings must be positive")
    if block_length > horizon:
        raise ValueError("block_length cannot exceed horizon")
    n_assets = values.shape[1]
    estimated = _memory_estimate_bytes(
        n_paths, horizon, n_assets, block_length, chunk_size, output_path is not None
    )
    budget = int(memory_budget_mb) * 1024 * 1024
    if estimated > budget:
        raise MemoryError(
            f"estimated working memory {estimated / 2**20:.1f} MiB exceeds "
            f"budget {memory_budget_mb} MiB; reduce chunk_size/path count or raise budget"
        )
    if output_path is None:
        output = np.empty((n_paths, horizon, n_assets), dtype=np.float32)
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output = np.lib.format.open_memmap(
            output_path, mode="w+", dtype=np.float32,
            shape=(n_paths, horizon, n_assets),
        )
    n_blocks = (horizon + block_length - 1) // block_length
    offsets = np.arange(block_length, dtype=np.int64)
    max_start = values.shape[0] - block_length
    for start in range(0, n_paths, chunk_size):
        stop = min(start + chunk_size, n_paths)
        count = stop - start
        starts = rng.integers(0, max_start + 1, size=(count, n_blocks))
        indices = starts[:, :, None] + offsets[None, None, :]
        sampled = values[indices]  # chunk × blocks × block_length × assets
        flat = sampled.reshape(count, n_blocks * block_length, n_assets)
        output[start:stop] = flat[:, :horizon, :].astype(np.float32, copy=False)
    if isinstance(output, np.memmap):
        output.flush()
    return output



def _moment_diagnostics(values: np.ndarray) -> dict[str, float | None]:
    sample = np.asarray(values, dtype=np.float64)
    mean = float(np.mean(sample))
    std = float(np.std(sample, ddof=1)) if sample.size > 1 else 0.0
    if sample.size < 3 or std <= np.finfo(np.float64).eps:
        skewness = None
        excess_kurtosis = None
    else:
        centered = sample - mean
        population_std = float(np.sqrt(np.mean(centered ** 2)))
        skewness = float(np.mean(centered ** 3) / population_std ** 3)
        excess_kurtosis = float(np.mean(centered ** 4) / population_std ** 4 - 3.0)
    return {
        "mean": mean,
        "std": std,
        "skewness": skewness,
        "excess_kurtosis": excess_kurtosis,
    }


def _lag_one_autocorrelation(paths: np.ndarray, *, absolute: bool = False) -> float | None:
    values = np.abs(paths) if absolute else paths
    left = np.asarray(values[:, :-1], dtype=np.float64).reshape(-1)
    right = np.asarray(values[:, 1:], dtype=np.float64).reshape(-1)
    if left.size < 2:
        return None
    left = left - left.mean()
    right = right - right.mean()
    denominator = float(np.sqrt(np.dot(left, left) * np.dot(right, right)))
    if denominator <= np.finfo(np.float64).eps:
        return None
    return float(np.dot(left, right) / denominator)


def generate_unconditional_mbb(
    panel: np.ndarray,
    series_ids: list[str],
    n_paths: int,
    horizon: int,
    block_length: int,
    seed: int,
    *,
    chunk_size: int = 256,
    memory_budget_mb: int = 1024,
    output_path: Path | None = None,
    diagnostic_horizons: list[int] | None = None,
) -> tuple[np.ndarray, dict[str, Any]]:
    """Generate an unconditional joint MBB ensemble and compact statistical controls.

    This is the plain bootstrap control: no scenarios, forecast quantiles, bridge,
    feature conditioning or Probability Input contract are involved.
    """
    values = np.asarray(panel)
    if values.ndim != 2 or values.shape[1] != len(series_ids):
        raise ValueError("series_ids must match the joint panel asset dimension")
    if len(series_ids) != len(set(series_ids)):
        raise ValueError("series_ids must be unique")
    if diagnostic_horizons is None:
        checkpoints = sorted({h for h in (5, 20, 60, 120, 240, horizon) if h <= horizon})
    else:
        checkpoints = [int(h) for h in diagnostic_horizons]
        if (
            not checkpoints
            or checkpoints != sorted(set(checkpoints))
            or checkpoints[0] <= 0
            or checkpoints[-1] > horizon
        ):
            raise ValueError("diagnostic_horizons must be positive, unique, ordered and <= horizon")

    paths = moving_block_bootstrap(
        values, n_paths, horizon, block_length, np.random.default_rng(seed),
        chunk_size=chunk_size, memory_budget_mb=memory_budget_mb,
        output_path=output_path,
    )

    marginal = []
    cross_asset = []
    for checkpoint in checkpoints:
        cumulative = np.empty((n_paths, len(series_ids)), dtype=np.float64)
        for asset_index, series_id in enumerate(series_ids):
            returns = np.sum(paths[:, :checkpoint, asset_index], axis=1, dtype=np.float64)
            cumulative[:, asset_index] = returns
            row = {
                "series_id": series_id,
                "horizon_sessions": int(checkpoint),
                **_moment_diagnostics(returns),
                "quantiles": {
                    key: float(value)
                    for key, value in zip(
                        QUANTILE_KEYS,
                        np.quantile(returns, QUANTILE_LEVELS),
                        strict=True,
                    )
                },
            }
            marginal.append(row)
        if len(series_ids) > 1:
            for left_index in range(len(series_ids)):
                for right_index in range(left_index + 1, len(series_ids)):
                    left = cumulative[:, left_index]
                    right = cumulative[:, right_index]
                    if (
                        np.std(left) <= np.finfo(np.float64).eps
                        or np.std(right) <= np.finfo(np.float64).eps
                    ):
                        correlation = None
                    else:
                        correlation = float(np.corrcoef(left, right)[0, 1])
                    cross_asset.append({
                        "horizon_sessions": int(checkpoint),
                        "series_a": series_ids[left_index],
                        "series_b": series_ids[right_index],
                        "pearson": correlation,
                    })

    temporal = []
    for asset_index, series_id in enumerate(series_ids):
        asset_paths = paths[:, :, asset_index]
        temporal.append({
            "series_id": series_id,
            "lag1_return_autocorrelation": _lag_one_autocorrelation(asset_paths),
            "lag1_absolute_return_autocorrelation": _lag_one_autocorrelation(
                asset_paths, absolute=True,
            ),
        })

    diagnostics = {
        "path_engine": "unconditional_multivariate_moving_block_bootstrap_v1",
        "conditioning": "none",
        "quantile_bridge": False,
        "scenario_allocation": False,
        "panel_shape": [int(values.shape[0]), int(values.shape[1])],
        "path_shape": [int(n_paths), int(horizon), int(len(series_ids))],
        "dtype": str(paths.dtype),
        "series_ids": list(series_ids),
        "block_length": int(block_length),
        "seed": int(seed),
        "n_paths": int(n_paths),
        "horizon_sessions": int(horizon),
        "diagnostic_horizons": checkpoints,
        "marginal_checkpoint_diagnostics": marginal,
        "cross_asset_pearson_diagnostics": cross_asset,
        "temporal_diagnostics": temporal,
        "memory_budget_mib": int(memory_budget_mb),
    }
    return paths, diagnostics


def _linear_quantile_map(values: np.ndarray, source_q: np.ndarray, target_q: np.ndarray) -> np.ndarray:
    # np.interp requires strictly increasing x values. Heavy ties can collapse
    # empirical quantile knots, so combine duplicate source knots explicitly.
    unique_source, inverse = np.unique(source_q, return_inverse=True)
    if unique_source.size < 2:
        raise ValueError("raw path distribution is degenerate; quantile bridge is unsupported")
    counts = np.bincount(inverse)
    target_sums = np.bincount(inverse, weights=target_q)
    unique_target = target_sums / counts
    # Do not extrapolate empirical tail slopes beyond q05/q95: the slope is
    # estimated from sparse empirical knots and can manufacture unbounded tails.
    # Winsorize to the outer target knots and expose the affected mass in diagnostics.
    return np.interp(
        values, unique_source, unique_target,
        left=float(unique_target[0]), right=float(unique_target[-1]),
    )


def quantile_bridge(
    paths: np.ndarray,
    series_ids: list[str],
    forecast_paths: list[dict[str, Any]],
    *,
    diagnostics: list[dict[str, Any]] | None = None,
) -> np.ndarray:
    """Bridge cumulative checkpoint marginals while retaining joint path ranks."""
    result = np.asarray(paths, dtype=np.float64).copy()
    if result.ndim != 3 or result.shape[2] != len(series_ids):
        raise ValueError("paths shape must be (n_paths, horizon, len(series_ids))")
    raw_cumulative = np.cumsum(result, axis=1)
    for asset_index, series_id in enumerate(series_ids):
        checkpoints = sorted(
            [item for item in forecast_paths if item["series_id"] == series_id],
            key=lambda item: int(item["horizon_sessions"]),
        )
        # Series without scenario quantile checkpoints remain as historical
        # diagnostic paths. They are never presented as scenario-conditioned forecasts.
        if not checkpoints:
            continue
        previous_horizon = 0
        for checkpoint in checkpoints:
            horizon = int(checkpoint["horizon_sessions"])
            if horizon <= previous_horizon or horizon > result.shape[1]:
                raise ValueError(f"invalid or unordered horizon {horizon} for {series_id}")
            target = np.asarray(
                [checkpoint["return_quantiles"][key] for key in QUANTILE_KEYS],
                dtype=np.float64,
            )
            if not np.all(np.isfinite(target)) or np.any(np.diff(target) < 0):
                raise ValueError(f"invalid forecast quantiles for {series_id} at {horizon}")
            raw = raw_cumulative[:, horizon - 1, asset_index]
            source_q = np.quantile(raw, QUANTILE_LEVELS)
            below = int(np.count_nonzero(raw < source_q[0]))
            above = int(np.count_nonzero(raw > source_q[-1]))
            if diagnostics is not None:
                diagnostics.append({
                    "series_id": series_id,
                    "horizon_sessions": horizon,
                    "source_q05": float(source_q[0]),
                    "source_q95": float(source_q[-1]),
                    "paths_below_source_q05": below,
                    "paths_above_source_q95": above,
                    "fraction_outside_outer_knots": float((below + above) / len(raw)),
                    "tail_policy": "winsorized_at_target_q05_q95_no_linear_extrapolation",
                })
            desired = _linear_quantile_map(raw, source_q, target)
            current = np.sum(result[:, :horizon, asset_index], axis=1)
            correction = (desired - current) / float(horizon - previous_horizon)
            result[:, previous_horizon:horizon, asset_index] += correction[:, None]
            previous_horizon = horizon
    return result.astype(np.float32, copy=False)


def generate_scenario_ensemble(
    panel: np.ndarray,
    series_ids: list[str],
    scenarios: list[dict[str, Any]],
    n_paths: int,
    horizon: int,
    block_length: int,
    seed: int,
    *,
    chunk_size: int = 256,
    memory_budget_mb: int = 1024,
    output_path: Path | None = None,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Generate scenario-weighted paths with a bounded, reproducible block bootstrap."""
    probabilities = np.asarray([item["probability"] for item in scenarios], dtype=np.float64)
    counts = allocate_scenario_counts(probabilities, n_paths)
    rng = np.random.default_rng(seed)
    estimated = _memory_estimate_bytes(
        n_paths, horizon, len(series_ids), block_length, chunk_size, output_path is not None
    )
    budget = int(memory_budget_mb) * 1024 * 1024
    if estimated > budget:
        raise MemoryError(
            f"estimated working memory {estimated / 2**20:.1f} MiB exceeds "
            f"budget {memory_budget_mb} MiB"
        )
    if output_path is None:
        all_paths = np.empty((n_paths, horizon, len(series_ids)), dtype=np.float32)
    else:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        all_paths = np.lib.format.open_memmap(
            output_path, mode="w+", dtype=np.float32,
            shape=(n_paths, horizon, len(series_ids)),
        )
    scenario_ids = np.empty(n_paths, dtype="U128")
    # Quantile knots must be estimated on the complete scenario ensemble.
    # Estimating them independently in each chunk creates a mixture of noisy
    # transforms and fails to reproduce the requested marginal quantiles.
    # Bootstrap sampling remains chunked internally; only one scenario's raw
    # path cube is resident while its common bridge is applied.
    max_scenario_count = int(counts.max()) if len(counts) else 0
    scenario_buffer_bytes = max_scenario_count * horizon * len(series_ids) * 4
    bridge_workspace_bytes = max_scenario_count * horizon * len(series_ids) * 16
    required_bytes = estimated + scenario_buffer_bytes + bridge_workspace_bytes
    if required_bytes > budget:
        raise MemoryError(
            f"two-pass scenario bridge requires approximately {required_bytes / 2**20:.1f} MiB, "
            f"exceeding budget {memory_budget_mb} MiB; reduce paths/horizon/assets or raise budget"
        )
    bridge_diagnostics: list[dict[str, Any]] = []
    cursor = 0
    for scenario, count in zip(scenarios, counts, strict=True):
        scenario_count = int(count)
        # Zero-probability scenarios intentionally receive zero paths. Do not
        # pass n_paths=0 into moving_block_bootstrap, whose public contract
        # correctly requires a positive path count.
        if scenario_count == 0:
            continue
        raw_scenario = moving_block_bootstrap(
            panel, scenario_count, horizon, block_length, rng,
            chunk_size=chunk_size, memory_budget_mb=memory_budget_mb,
        )
        bridged = quantile_bridge(
            raw_scenario, series_ids, scenario["paths"], diagnostics=bridge_diagnostics,
        )
        all_paths[cursor:cursor + scenario_count] = bridged
        scenario_ids[cursor:cursor + scenario_count] = str(scenario["scenario_id"])
        cursor += scenario_count
    if isinstance(all_paths, np.memmap):
        all_paths.flush()
    diagnostics = {
        "scenario_path_counts": {
            str(item["scenario_id"]): int(count)
            for item, count in zip(scenarios, counts, strict=True)
        },
        "path_shape": [int(n_paths), int(horizon), int(len(series_ids))],
        "dtype": str(all_paths.dtype),
        "block_length": int(block_length),
        "seed": int(seed),
        "memory_estimate_mib": round(required_bytes / 2**20, 3),
        "quantile_bridge_diagnostics": bridge_diagnostics,
        "quantile_bridge_tail_policy": "winsorized_at_target_q05_q95_no_linear_extrapolation",
        "memory_budget_mib": int(memory_budget_mb),
        "path_engine": "scenario_conditioned_multivariate_moving_block_bootstrap_quantile_bridge_v0",
    }
    return all_paths, scenario_ids, diagnostics
