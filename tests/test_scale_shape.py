from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from generative_agent.research.scale_shape import (
    _analyze_task, _bootstrap_shape, _crps_sorted, causal_states, holm_adjust,
    moving_block_indices, prepare_series, quantile_loss,
)


def test_causal_scale_states_exclude_current_and_future_scale_values():
    scale = np.linspace(1.0, 3.0, 40)
    labels, lower, upper = causal_states(scale, minimum_prior=10)
    changed = scale.copy()
    changed[25:] *= 100.0
    labels_changed, lower_changed, upper_changed = causal_states(changed, minimum_prior=10)
    np.testing.assert_array_equal(labels[:25], labels_changed[:25])
    np.testing.assert_allclose(lower[:25], lower_changed[:25], equal_nan=True)
    np.testing.assert_allclose(upper[:25], upper_changed[:25], equal_nan=True)
    assert labels[10] == 2  # current value is compared with the ten strictly prior values


def test_standardized_target_uses_next_return_and_origin_scale_only():
    frame = pd.DataFrame({"log_return": [0.01, 0.02, -0.01, 0.03]})
    prepared = prepare_series(frame, "ewma_hl20", min_prior=1)
    i = 1
    expected = frame.log_return.iloc[i + 1] / prepared["sigma"][i]
    assert np.isclose(prepared["z"][i], expected)
    assert prepared["states"][0] == -1
    assert np.isfinite(prepared["z"][0])  # pooled archive exists before causal states do
    changed = frame.copy()
    changed.loc[3, "log_return"] = 99.0
    altered = prepare_series(changed, "ewma_hl20", min_prior=1)
    assert np.isclose(prepared["sigma"][i], altered["sigma"][i])
    assert np.isclose(prepared["z"][i], altered["z"][i])


def test_moving_block_indices_preserve_contiguous_pairs_inside_each_block():
    idx = moving_block_indices(53, 7, np.random.default_rng(7))
    blocks = idx.reshape(-1)[:49].reshape(7, 7)
    assert np.all(np.diff(blocks, axis=1) == 1)
    assert idx.min() >= 0 and idx.max() < 53


def test_empirical_crps_and_quantile_loss_match_hand_calculation():
    assert np.isclose(_crps_sorted(np.array([0.0, 1.0]), 0.5), 0.25)
    assert np.isclose(quantile_loss(2.0, 1.0, .05), .05)
    assert np.isclose(quantile_loss(0.0, 1.0, .95), .05)


def test_holm_and_separate_bootstrap_shape_contrasts_are_deterministic():
    p = np.array([.01, .04, .03, np.nan])
    adjusted = holm_adjust(p)
    np.testing.assert_allclose(adjusted[:3], [.03, .06, .06])
    z = np.array([-2., -1., -.5, .2, .4, .8, 1.2, 2.0, -1.5, .3, .7, 1.5])
    states = np.array([0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2], dtype=np.int8)
    point_a, boot_a = _bootstrap_shape(z, states, 40, 3, 123)
    point_b, boot_b = _bootstrap_shape(z, states, 40, 3, 123)
    np.testing.assert_allclose(point_a, point_b, equal_nan=True)
    np.testing.assert_allclose(boot_a, boot_b, equal_nan=True)
    assert boot_a.shape == (40, 3, 4)



def test_sequential_and_parallel_task_results_are_identical():
    rng = np.random.default_rng(99)
    returns = rng.normal(0.0, 0.01, 180)
    frame = pd.DataFrame({"log_return": returns})
    config = {
        "minimum_prior_scale_observations": 20,
        "minimum_prequential_archive": 20,
        "minimum_state_archive": 5,
        "bootstrap_replicates": 24,
        "bootstrap_block_lengths": [20],
        "random_seed": 1234,
    }
    tasks = [("series_a", frame, "ewma_hl20"), ("series_b", frame, "ewma_hl60")]
    sequential = [_analyze_task(*task, config) for task in tasks]
    with ThreadPoolExecutor(max_workers=2) as pool:
        parallel = list(pool.map(lambda task: _analyze_task(*task, config), tasks))
    for left, right in zip(sequential, parallel):
        np.testing.assert_allclose(
            pd.DataFrame(left["tests"]).select_dtypes(include=[np.number]).to_numpy(),
            pd.DataFrame(right["tests"]).select_dtypes(include=[np.number]).to_numpy(),
            equal_nan=True,
        )
        np.testing.assert_allclose(
            pd.DataFrame(left["scores"]).select_dtypes(include=[np.number]).to_numpy(),
            pd.DataFrame(right["scores"]).select_dtypes(include=[np.number]).to_numpy(),
            equal_nan=True,
        )
