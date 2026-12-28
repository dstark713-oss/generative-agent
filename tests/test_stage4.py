from __future__ import annotations

import numpy as np

from generative_agent.research.stage4 import (
    _support_grade, bootstrap_shape_equivalence, causal_rank_states,
    prequential_scores, shape_contrasts, standardized_next_returns,
    stress_episodes,
)
from generative_agent.research.scale_shape import moving_block_indices


def test_causal_rank_and_four_state_labels_exclude_current_and_future():
    scale = np.linspace(1.0, 4.0, 80)
    ranks, labels = causal_rank_states(scale, (0.5, 0.8, 0.95), 20)
    changed = scale.copy()
    changed[45:] *= 100.0
    ranks_changed, labels_changed = causal_rank_states(changed, (0.5, 0.8, 0.95), 20)
    np.testing.assert_allclose(ranks[:45], ranks_changed[:45], equal_nan=True)
    np.testing.assert_array_equal(labels[:45], labels_changed[:45])
    assert labels[19] == -1
    assert labels[20] == 3


def test_standardized_target_uses_next_return_and_origin_scale():
    returns = np.array([.01, .02, -.03, .04, .05])
    sigma = np.array([.1, .2, .3, .4, .5])
    z = standardized_next_returns(returns, sigma)
    assert np.isclose(z[1], returns[2] / sigma[1])
    changed = returns.copy()
    changed[4] = 100.0
    altered = standardized_next_returns(changed, sigma)
    assert np.isclose(z[1], altered[1])
    assert np.isnan(z[-1])


def test_episode_requires_twenty_consecutive_below_threshold_observations():
    ranks = np.array([.7, .81, .9, .7, .82] + [.7] * 20 + [.81] + [.7] * 20)
    ids, episodes = stress_episodes(ranks, .8, 20)
    assert len(episodes) == 2
    assert episodes[0]["start"] == 1
    assert episodes[0]["high_rank_observations"] == 3
    assert ids[4] == ids[1]


def test_moving_blocks_preserve_contiguous_source_observations():
    indices = moving_block_indices(120, 10, np.random.default_rng(42))
    blocks = indices.reshape(-1, 10)
    assert np.all(np.diff(blocks, axis=1) == 1)


def test_support_grade_bands_are_exact():
    assert [_support_grade(n) for n in (0, 19, 20, 39, 40, 99, 100)] == [
        "D", "D", "C", "C", "B", "B", "A",
    ]


def test_shape_contrasts_keep_four_state_definitions_separate():
    z = np.array([-2., -1., -.5, .2, .4, .8, 1.2, 2., -3., -2.5, 2.5, 3.])
    states = np.repeat(np.arange(4), 3)
    result = shape_contrasts(z, states)
    assert set(result) == {"high-normal", "extreme-normal", "low-normal"}
    assert result["high-normal"].shape == (4,)


def test_bootstrap_equivalence_screen_is_seed_deterministic():
    rng = np.random.default_rng(7)
    z = rng.normal(size=160)
    states = np.tile(np.repeat(np.arange(4), 10), 4)
    a = bootstrap_shape_equivalence(z, states, 30, 10, 123)
    b = bootstrap_shape_equivalence(z, states, 30, 10, 123)
    assert a == b


def test_prequential_archives_are_point_in_time_and_scores_have_raw_and_standardized_units():
    z = np.tile(np.array([.1, -.2, .3, -.4, .2, .1, -.1, .4, -.3, .2, .1, -.2]), 10)
    states = np.tile(np.array([0, 0, 1, 1, 2, 2, 3, 3, 0, 1, 2, 3], dtype=np.int8), 10)
    sigma = np.full(len(z), 2.0)
    rows, ci = prequential_scores(z, states, sigma, 3, 2, 20, 123)
    assert rows
    eligible = [r for r in rows if r["conditional_available"]]
    assert eligible
    row = eligible[0]
    assert np.isclose(row["scale_only_crps_raw"], 2 * row["scale_only_crps_standardized"])
    assert {r["block_length"] for r in ci} == {10, 20, 40}
    changed = z.copy()
    changed[70:] *= 50
    altered, _ = prequential_scores(changed, states, sigma, 3, 2, 20, 123)
    baseline_early = [r for r in rows if r["origin_index"] < 70]
    altered_early = [r for r in altered if r["origin_index"] < 70]
    assert baseline_early == altered_early
