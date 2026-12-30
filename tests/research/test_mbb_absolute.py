from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from generative_agent.research.mbb import generate_unconditional_mbb, moving_block_bootstrap
from generative_agent.research.mbb_absolute_validation import (
    berkowitz_diagnostics,
    block_bootstrap_mean_ci,
    fissler_ziegel_score,
    christoffersen_tests,
    crps_ensemble,
    exact_binomial_interval,
    logistic_calibration,
    pit_cvm_block_test,
    quantile_coverage_test,
    _origin_design,
    _max_drawdown,
    _max_drawdown_checkpoints,
    _load_origin_checkpoint,
    _save_origin_checkpoint,
    _holm,
)


def sample_panel() -> np.ndarray:
    rng = np.random.default_rng(42)
    a = rng.standard_t(5, 1200) * 0.008
    b = 0.65 * a + rng.standard_t(6, 1200) * 0.006
    return np.column_stack([a, b])


def test_mbb_reproducibility_and_exact_primitive_equivalence():
    panel = sample_panel()
    expected = moving_block_bootstrap(
        panel, 512, 20, 5, np.random.default_rng(20261230), chunk_size=64,
    )
    actual = generate_unconditional_mbb(
        panel, 512, 20, 5, 20261230, chunk_size=64, memory_budget_mb=32,
    )
    assert actual.shape == (512, 20, 2)
    assert actual.dtype == np.float32
    assert np.isfinite(actual).all()
    assert np.array_equal(actual, expected)


def test_mbb_rejects_bad_panel_and_memory_budget():
    with pytest.raises(ValueError, match="2D"):
        moving_block_bootstrap(np.ones(20), 10, 5, 2, np.random.default_rng(1))
    with pytest.raises(MemoryError, match="exceeds budget"):
        moving_block_bootstrap(
            sample_panel(), 100_000, 240, 20, np.random.default_rng(1),
            chunk_size=512, memory_budget_mb=1,
        )


def test_crps_is_zero_for_perfect_degenerate_forecast():
    assert crps_ensemble(np.array([1.0, 1.0, 1.0]), 1.0) == 0.0
    assert crps_ensemble(np.array([0.0, 2.0]), 1.0) == 0.5


def test_block_bootstrap_ci_is_reproducible_and_contains_sample_mean():
    values = np.linspace(-1.0, 1.0, 100)
    first = block_bootstrap_mean_ci(values, 5, 300, 11)
    second = block_bootstrap_mean_ci(values, 5, 300, 11)
    assert first == second
    assert first["ci95_low"] <= values.mean() <= first["ci95_high"]


def test_pit_cvm_rejects_extreme_nonuniformity_with_fixed_seed():
    rng = np.random.default_rng(9)
    uniform = rng.uniform(size=120)
    clustered = np.r_[np.full(60, 0.02), np.full(60, 0.98)]
    good = pit_cvm_block_test(uniform, 5, 499, 7)
    bad = pit_cvm_block_test(clustered, 5, 499, 7)
    assert 0.0 <= good["p_value"] <= 1.0
    assert bad["statistic"] > good["statistic"]


def test_coverage_test_and_exact_binomial_interval_are_bounded():
    hits = np.array([0, 1] * 25, dtype=float)
    result = quantile_coverage_test(hits, 0.05, 4, 300, 3)
    low, high = exact_binomial_interval(5, 100)
    assert 0.0 <= result["p_value"] <= 1.0
    assert 0.0 <= low < 0.05 < high <= 1.0


def test_berkowitz_and_christoffersen_return_valid_diagnostics():
    rng = np.random.default_rng(17)
    z = rng.normal(size=160)
    result = berkowitz_diagnostics(z, 5, 300, 8)
    assert result["lr_statistic"] >= 0.0
    assert 0.0 <= result["asymptotic_p_value"] <= 1.0
    assert 0.0 <= result["block_bootstrap_p_value"] <= 1.0
    hits = np.array([0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1] * 5, dtype=bool)
    tests = christoffersen_tests(hits)
    assert 0.0 <= tests["lr_ind_p_value"] <= 1.0
    assert 0.0 <= tests["lr_cc_p_value"] <= 1.0



def test_existing_walk_forward_calendar_is_reused_without_split_changes():
    eligible, split_map, manifest = _origin_design(2466, 756, 5)
    assert len(eligible) == 247
    assert sum(value == "development" for value in split_map.values()) == 149
    assert sum(value == "purged" for value in split_map.values()) == 48
    assert sum(value == "sealed" for value in split_map.values()) == 50
    assert manifest.training_observations.iloc[0] == 995


def test_fz0_joint_var_es_score_is_finite_and_validates_es():
    score = fissler_ziegel_score(loss=0.12, var_forecast=0.10, es_forecast=0.15)
    assert np.isfinite(score)
    with pytest.raises(ValueError, match="ES must be positive"):
        fissler_ziegel_score(loss=0.12, var_forecast=0.10, es_forecast=0.0)



def test_event_logistic_calibration_returns_block_bootstrap_intervals():
    rng = np.random.default_rng(2026)
    probabilities = np.linspace(0.05, 0.55, 180)
    events = rng.binomial(1, probabilities)
    result = logistic_calibration(events, probabilities, 5, 200, 19)
    assert result["n"] == 180
    assert result["status"] in {"ESTIMATED", "BOOTSTRAP_SUPPORT_LIMITED"}
    if result["status"] == "ESTIMATED":
        assert result["intercept_ci95_low"] <= result["intercept_ci95_high"]
        assert result["slope_ci95_low"] <= result["slope_ci95_high"]



def test_drawdown_checkpoints_match_direct_pathwise_calculation():
    rng = np.random.default_rng(77)
    paths = rng.normal(0.0, 0.01, size=(128, 40, 3))
    cumulative = np.cumsum(paths, axis=1)
    checkpoints = _max_drawdown_checkpoints(cumulative, (5, 20, 40))
    for asset in range(3):
        for horizon in (5, 20, 40):
            expected = _max_drawdown(paths[:, :horizon, asset])
            assert np.allclose(checkpoints[(horizon, asset)], expected)



@pytest.mark.parametrize(
    "hits",
    [
        np.zeros(80, dtype=bool),
        np.ones(80, dtype=bool),
        np.array([False, True] * 40, dtype=bool),
        np.array([False] * 79 + [True], dtype=bool),
        np.array([True] + [False] * 79, dtype=bool),
    ],
)
def test_christoffersen_handles_boundary_transition_probabilities(hits):
    result = christoffersen_tests(hits)
    assert np.isfinite(result["lr_ind"])
    assert np.isfinite(result["lr_ind_p_value"])
    assert np.isfinite(result["lr_cc"])
    assert np.isfinite(result["lr_cc_p_value"])
    assert 0.0 <= result["lr_ind_p_value"] <= 1.0
    assert 0.0 <= result["lr_cc_p_value"] <= 1.0


def test_origin_checkpoint_round_trip_and_signature_validation(tmp_path):
    marginal = [{"origin_index": 12, "series": "mcftr", "crps": 0.1}]
    joint = [{"origin_index": 12, "horizon": 5, "energy_score": 0.2}]
    dependence = [{"origin_index": 12, "series_a": "mcftr", "series_b": "rgb_itr"}]
    path = tmp_path / "block_5" / "origin_000012"
    _save_origin_checkpoint(path, "signature-a", 5, 12, marginal, joint, dependence)
    loaded = _load_origin_checkpoint(path, "signature-a", 5, 12)
    assert loaded is not None
    assert loaded[0].to_dict("records")[0]["crps"] == pytest.approx(0.1)
    assert loaded[1].to_dict("records")[0]["energy_score"] == pytest.approx(0.2)
    assert len(loaded[2]) == 1
    assert _load_origin_checkpoint(path, "signature-b", 5, 12) is None
    assert _load_origin_checkpoint(path, "signature-a", 10, 12) is None



@pytest.mark.parametrize(
    "hits",
    [np.zeros(40, dtype=bool), np.ones(40, dtype=bool)],
)
def test_kupiec_handles_zero_and_all_exception_boundaries(hits):
    from generative_agent.research.mbb_absolute_validation import kupiec_pof

    result = kupiec_pof(hits, nominal=0.05)
    assert np.isfinite(result["lr_uc"])
    assert 0.0 <= result["p_value"] <= 1.0



def test_corrupt_origin_checkpoint_is_treated_as_cache_miss(tmp_path):
    path = tmp_path / "block_5" / "origin_000012"
    _save_origin_checkpoint(
        path, "signature-a", 5, 12,
        [{"origin_index": 12}], [{"origin_index": 12}], [{"origin_index": 12}],
    )
    (path / "joint.parquet").write_bytes(b"truncated")
    assert _load_origin_checkpoint(path, "signature-a", 5, 12) is None



def test_checkpoint_checksum_detects_modified_cache_file(tmp_path):
    path = tmp_path / "block_5" / "origin_000012"
    _save_origin_checkpoint(
        path, "signature-a", 5, 12,
        [{"origin_index": 12}], [{"origin_index": 12}], [{"origin_index": 12}],
    )
    with (path / "marginal.parquet").open("ab") as handle:
        handle.write(b"corruption")
    assert _load_origin_checkpoint(path, "signature-a", 5, 12) is None



@pytest.mark.parametrize(
    "probability, data_seed, expected_max_p",
    [
        (0.05, 2026, 1.0),
        (0.20, 2027, 0.01),
        (0.005, 2028, 0.01),
    ],
)
def test_coverage_bootstrap_is_centered_at_empirical_rate(
    probability, data_seed, expected_max_p,
):
    hits = np.random.default_rng(data_seed).binomial(1, probability, 1000).astype(float)
    result = quantile_coverage_test(hits, 0.05, 5, 999, data_seed + 500)
    assert result["status"] == "ESTIMATED"
    assert 0.0 <= result["p_value"] <= 1.0
    if probability == 0.05:
        assert result["p_value"] > 0.05
    else:
        assert result["p_value"] <= expected_max_p


def test_coverage_bootstrap_withholds_inference_for_zero_or_all_hits():
    zero = quantile_coverage_test(np.zeros(100), 0.05, 5, 999, 11)
    one = quantile_coverage_test(np.ones(100), 0.05, 5, 999, 12)
    for result in (zero, one):
        assert result["status"] == "DEGENERATE_NULL_SUPPORT"
        assert result["p_value"] is None
        assert result["ci95_low"] is None
        assert result["ci95_high"] is None
        assert result["exact_ci95_low"] is not None
        assert result["exact_ci95_high"] is not None


def test_coverage_bootstrap_validates_binary_hits_and_nominal_level():
    with pytest.raises(ValueError, match="zero/one"):
        quantile_coverage_test(np.array([0.0, 0.5, 1.0]), 0.05, 1, 100, 1)
    with pytest.raises(ValueError, match="nominal coverage"):
        quantile_coverage_test(np.array([0.0, 1.0]), 1.0, 1, 100, 1)



def test_holm_missing_p_values_are_nan_and_assignable_to_float_column():
    adjusted = _holm([0.01, None, 0.04, float("nan")])
    assert adjusted[0] == pytest.approx(0.02)
    assert adjusted[2] == pytest.approx(0.04)
    assert np.isnan(adjusted[1])
    assert np.isnan(adjusted[3])

    frame = pd.DataFrame({"p_holm": np.nan}, index=range(4))
    frame.loc[[True, True, True, True], "p_holm"] = adjusted
    assert frame.loc[0, "p_holm"] == pytest.approx(0.02)
    assert np.isnan(frame.loc[1, "p_holm"])
    assert frame.loc[2, "p_holm"] == pytest.approx(0.04)
    assert np.isnan(frame.loc[3, "p_holm"])
