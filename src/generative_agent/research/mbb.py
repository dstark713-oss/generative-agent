"""Unconditional moving-block bootstrap primitives for statistical research."""
from __future__ import annotations

from pathlib import Path

import numpy as np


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
    """Sample aligned return vectors in bounded chunks.

    Returns paths × sessions × assets as float32. Starts are sampled uniformly
    from all valid non-circular historical blocks.
    """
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
    if estimated > int(memory_budget_mb) * 1024 * 1024:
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
        sampled = values[indices]
        flat = sampled.reshape(count, n_blocks * block_length, n_assets)
        output[start:stop] = flat[:, :horizon, :].astype(np.float32, copy=False)
    if isinstance(output, np.memmap):
        output.flush()
    return output


def generate_unconditional_mbb(
    panel: np.ndarray,
    n_paths: int,
    horizon: int,
    block_length: int,
    seed: int,
    *,
    chunk_size: int = 256,
    memory_budget_mb: int = 1024,
    output_path: Path | None = None,
) -> np.ndarray:
    """Generate an unconditional joint MBB ensemble with deterministic seeding."""
    return moving_block_bootstrap(
        panel, n_paths, horizon, block_length, np.random.default_rng(seed),
        chunk_size=chunk_size, memory_budget_mb=memory_budget_mb,
        output_path=output_path,
    )
