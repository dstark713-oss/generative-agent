from __future__ import annotations

import numpy as np
import pytest

from generative_agent.generation.joint_paths import (
    allocate_scenario_counts,
    generate_scenario_ensemble,
    moving_block_bootstrap,
    quantile_bridge,
)


def forecast_paths() -> list[dict]:
    return [
        {
            "series_id": series_id,
            "horizon_sessions": horizon,
            "return_quantiles": {
                "q05": -0.08 * horizon / 20,
                "q25": -0.025 * horizon / 20,
                "q50": 0.002 * horizon / 20,
                "q75": 0.03 * horizon / 20,
                "q95": 0.10 * horizon / 20,
            },
        }
        for series_id in ("a", "b")
        for horizon in (5, 10, 20)
    ]


def sample_panel() -> np.ndarray:
    rng = np.random.default_rng(42)
    a = rng.standard_t(5, 1200) * 0.008
    b = 0.65 * a + rng.standard_t(6, 1200) * 0.006
    return np.column_stack([a, b])


def test_scenario_count_allocation_is_exact_and_validated():
    counts = allocate_scenario_counts(np.array([0.6, 0.3, 0.1]), 101)
    assert counts.sum() == 101
    assert counts.tolist() == [61, 30, 10]
    with_zero = allocate_scenario_counts(np.array([0.6, 0.3, 0.1, 0.0]), 101)
    assert with_zero.tolist() == [61, 30, 10, 0]
    with pytest.raises(ValueError, match="sum"):
        allocate_scenario_counts(np.array([0.6, 0.3]), 100)


def test_block_bootstrap_is_reproducible_and_shape_safe():
    panel = sample_panel()
    first = moving_block_bootstrap(
        panel, 100, 20, 5, np.random.default_rng(7), chunk_size=16,
    )
    second = moving_block_bootstrap(
        panel, 100, 20, 5, np.random.default_rng(7), chunk_size=16,
    )
    assert first.shape == (100, 20, 2)
    assert first.dtype == np.float32
    assert np.array_equal(first, second)
    assert np.isfinite(first).all()


def test_memory_budget_fails_before_large_allocation():
    with pytest.raises(MemoryError, match="exceeds budget"):
        moving_block_bootstrap(
            sample_panel(), 100_000, 240, 20, np.random.default_rng(1),
            chunk_size=512, memory_budget_mb=1,
        )


def test_quantile_bridge_hits_requested_checkpoint_quantiles():
    raw = moving_block_bootstrap(
        sample_panel(), 5000, 20, 5, np.random.default_rng(10), chunk_size=256,
    )
    bridged = quantile_bridge(raw, ["a", "b"], forecast_paths())
    for asset_index in range(2):
        for horizon, factor in ((5, 0.25), (10, 0.5), (20, 1.0)):
            actual = np.quantile(
                np.sum(bridged[:, :horizon, asset_index], axis=1),
                [0.05, 0.25, 0.50, 0.75, 0.95],
            )
            expected = np.array([-0.08, -0.025, 0.002, 0.03, 0.10]) * factor
            assert np.allclose(actual, expected, atol=2e-5)


def test_joint_ensemble_preserves_scenario_counts_and_is_reproducible():
    scenarios = [
        {"scenario_id": "base", "probability": 0.7, "paths": forecast_paths()},
        {"scenario_id": "stress", "probability": 0.3, "paths": forecast_paths()},
    ]
    first, labels, diagnostics = generate_scenario_ensemble(
        sample_panel(), ["a", "b"], scenarios, 1000, 20, 5, 99,
        chunk_size=100, memory_budget_mb=32,
    )
    second, labels2, _ = generate_scenario_ensemble(
        sample_panel(), ["a", "b"], scenarios, 1000, 20, 5, 99,
        chunk_size=100, memory_budget_mb=32,
    )
    assert first.shape == (1000, 20, 2)
    assert np.array_equal(first, second)
    assert np.array_equal(labels, labels2)
    assert diagnostics["scenario_path_counts"] == {"base": 700, "stress": 300}


def test_quantile_bridge_rejects_degenerate_raw_distribution():
    from generative_agent.generation.joint_paths import quantile_bridge

    paths = np.zeros((100, 10, 1), dtype=np.float32)
    forecasts = [{
        "series_id": "a",
        "horizon_sessions": 10,
        "return_quantiles": {
            "q05": -0.1, "q25": -0.05, "q50": 0.0, "q75": 0.05, "q95": 0.1,
        },
    }]
    with pytest.raises(ValueError, match="degenerate"):
        quantile_bridge(paths, ["a"], forecasts)



def test_quantile_bridge_preserves_unforecasted_diagnostic_series():
    raw = moving_block_bootstrap(
        sample_panel(), 200, 20, 5, np.random.default_rng(23), chunk_size=64,
    )
    diagnostic = np.linspace(-0.01, 0.01, 20, dtype=np.float32)[None, :].repeat(200, axis=0)
    panel = np.concatenate([raw, diagnostic[:, :, None]], axis=2)
    bridged = quantile_bridge(panel, ["a", "b", "imoex"], forecast_paths())
    assert np.array_equal(bridged[:, :, 2], panel[:, :, 2])
    assert np.isfinite(bridged).all()


def test_scenario_bridge_uses_full_scenario_quantiles_not_chunk_local_quantiles(monkeypatch):
    import generative_agent.generation.joint_paths as joint_paths

    scenarios = [
        {"scenario_id": "base", "probability": 0.7, "paths": forecast_paths()},
        {"scenario_id": "stress", "probability": 0.3, "paths": forecast_paths()},
    ]
    bridge_input_shapes = []
    original_quantile_bridge = joint_paths.quantile_bridge

    def recording_quantile_bridge(paths, series_ids, scenario_paths, *, diagnostics=None):
        bridge_input_shapes.append(paths.shape)
        return original_quantile_bridge(
            paths, series_ids, scenario_paths, diagnostics=diagnostics,
        )

    monkeypatch.setattr(joint_paths, "quantile_bridge", recording_quantile_bridge)
    paths, labels, diagnostics = generate_scenario_ensemble(
        sample_panel(), ["a", "b"], scenarios, 1000, 20, 5, 20261228,
        chunk_size=128, memory_budget_mb=64,
    )

    assert paths.shape == (1000, 20, 2)
    assert np.count_nonzero(labels == "base") == 700
    assert np.count_nonzero(labels == "stress") == 300
    assert bridge_input_shapes == [(700, 20, 2), (300, 20, 2)]
    assert diagnostics["scenario_path_counts"] == {"base": 700, "stress": 300}
    assert diagnostics["quantile_bridge_tail_policy"] == "winsorized_at_target_q05_q95_no_linear_extrapolation"
    assert len(diagnostics["quantile_bridge_diagnostics"]) == 12
    assert all(
        item["tail_policy"] == "winsorized_at_target_q05_q95_no_linear_extrapolation"
        for item in diagnostics["quantile_bridge_diagnostics"]
    )


def test_quantile_map_clips_extremes_instead_of_extrapolating():
    from generative_agent.generation.joint_paths import _linear_quantile_map

    values = np.array([-100.0, -1.0, 0.0, 1.0, 100.0])
    source = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])
    target = np.array([-0.1, -0.05, 0.0, 0.05, 0.1])
    mapped = _linear_quantile_map(values, source, target)
    assert mapped[0] == -0.1
    assert mapped[-1] == 0.1
    assert mapped.min() >= -0.1 and mapped.max() <= 0.1



def test_unconditional_mbb_control_matches_plain_bootstrap_and_reports_statistics():
    from generative_agent.generation.joint_paths import generate_unconditional_mbb

    panel = sample_panel()
    expected = moving_block_bootstrap(
        panel, 512, 20, 5, np.random.default_rng(20261230), chunk_size=64,
    )
    paths, diagnostics = generate_unconditional_mbb(
        panel, ["a", "b"], 512, 20, 5, 20261230,
        chunk_size=64, memory_budget_mb=32,
    )

    assert np.array_equal(paths, expected)
    assert paths.shape == (512, 20, 2)
    assert paths.dtype == np.float32
    assert np.isfinite(paths).all()
    assert diagnostics["path_engine"] == "unconditional_multivariate_moving_block_bootstrap_v1"
    assert diagnostics["conditioning"] == "none"
    assert diagnostics["quantile_bridge"] is False
    assert diagnostics["scenario_allocation"] is False
    assert diagnostics["diagnostic_horizons"] == [5, 20]
    assert len(diagnostics["marginal_checkpoint_diagnostics"]) == 4
    assert len(diagnostics["cross_asset_pearson_diagnostics"]) == 2
    assert len(diagnostics["temporal_diagnostics"]) == 2
    for row in diagnostics["marginal_checkpoint_diagnostics"]:
        assert row["quantiles"]["q05"] <= row["quantiles"]["q25"]
        assert row["quantiles"]["q25"] <= row["quantiles"]["q50"]
        assert row["quantiles"]["q50"] <= row["quantiles"]["q75"]
        assert row["quantiles"]["q75"] <= row["quantiles"]["q95"]
        assert np.isfinite(row["mean"]) and np.isfinite(row["std"])
    for row in diagnostics["cross_asset_pearson_diagnostics"]:
        assert row["pearson"] is None or -1.0 <= row["pearson"] <= 1.0


def test_unconditional_mbb_rejects_mismatched_series_and_bad_checkpoints():
    from generative_agent.generation.joint_paths import generate_unconditional_mbb

    with pytest.raises(ValueError, match="asset dimension"):
        generate_unconditional_mbb(sample_panel(), ["a"], 100, 20, 5, 1)
    with pytest.raises(ValueError, match="diagnostic_horizons"):
        generate_unconditional_mbb(
            sample_panel(), ["a", "b"], 100, 20, 5, 1,
            diagnostic_horizons=[20, 5],
        )
