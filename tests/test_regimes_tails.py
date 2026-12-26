from __future__ import annotations

import numpy as np
import pandas as pd

from generative_agent.research.regimes_tails import (
    conditional_return_tails, duration_tables, joint_tail_tables, spell_records,
    transition_tables, volatility_states, wilson_interval,
)


def test_transition_counts_and_probabilities_sum_to_one():
    states = {"x": pd.Series(["low", "low", "normal", "normal", "high", "high", "low"])}
    counts, probabilities = transition_tables(states, [1], .95)
    assert int(counts.query("from_state == 'low'").transition_count.sum()) == 2
    for _, group in probabilities.groupby(["series", "lag_sessions", "from_state"]):
        if group.origin_count.iloc[0]:
            assert np.isclose(group.probability.sum(), 1.0)


def test_spell_records_mark_both_boundary_censors():
    spells = spell_records(pd.Series(["low", "low", "normal", "normal", "low"]))
    assert spells[0]["left_censored"] is True
    assert spells[-1]["right_censored"] is True
    assert [x["duration"] for x in spells] == [2, 2, 1]


def test_duration_summary_excludes_censored_spells_from_completed_stats():
    seq = pd.Series(["low", "low", "normal", "normal", "high", "high", "low"])
    summary, survival = duration_tables({"x": seq})
    low = summary.query("state == 'low'").iloc[0]
    assert low.left_censored_count == 1
    assert low.right_censored_count == 1
    assert low.completed_spell_count == 0
    assert not survival.empty


def test_volatility_states_are_four_ordered_quantile_buckets():
    rng = np.random.default_rng(7)
    dates = pd.bdate_range("2020-01-01", periods=900)
    returns = rng.normal(0, .01, len(dates))
    returns[300:450] *= 3
    price = pd.Series(100 * np.exp(np.cumsum(returns)), index=dates, name="x")
    states, boundaries, latest = volatility_states({"x": price}, 20, [.5, .8, .95])
    assert set(states["x"].unique()).issubset({"low", "normal", "high", "extreme"})
    assert len(boundaries) == len(latest) == 1
    assert np.isfinite(boundaries.q50_rv.iloc[0])


def test_conditional_tail_probabilities_and_quantiles_are_reported():
    rng = np.random.default_rng(12)
    dates = pd.bdate_range("2018-01-01", periods=1000)
    returns = rng.standard_t(4, len(dates)) * .01
    price = pd.Series(100 * np.exp(np.cumsum(returns)), index=dates, name="x")
    states, _, _ = volatility_states({"x": price}, 20, [.5, .8, .95])
    result = conditional_return_tails(
        {"x": price}, states, [5], [.05, .5, .95], .05, .95, 20,
    )
    assert set(result.state).issubset({"low", "normal", "high", "extreme"})
    assert {"left_tail_probability", "right_tail_probability", "left_tail_ci_lower",
            "left_tail_expected_shortfall", "q05", "q50", "q95"}.issubset(result.columns)
    assert ((result.left_tail_probability >= 0) & (result.left_tail_probability <= 1)).all()


def test_joint_tail_uses_exact_date_alignment_and_flags_sparse_support():
    rng = np.random.default_rng(33)
    dates = pd.bdate_range("2020-01-01", periods=500)
    ra = rng.normal(0, .01, len(dates))
    rb = .5 * ra + rng.normal(0, .01, len(dates))
    pa = pd.Series(100 * np.exp(np.cumsum(ra)), index=dates, name="a")
    keep = np.ones(len(dates), dtype=bool)\n    keep[[3, 10]] = False\n    pb = pd.Series(100 * np.exp(np.cumsum(rb))[keep], index=dates[keep], name="b")
    prices = {"a": pa, "b": pb}
    states, _, _ = volatility_states(prices, 20, [.5, .8, .95])
    out = joint_tail_tables(prices, states, [5], set(), .05, .95, 30)
    assert not out.empty
    assert set(out.support_status).issubset({"sparse", "usable"})
    assert {"joint_left_tail_probability", "p_b_left_given_a_left",
            "joint_right_tail_probability"}.issubset(out.columns)


def test_wilson_interval_is_bounded_and_contains_observed_rate():
    lo, hi = wilson_interval(5, 20, .95)
    assert 0 <= lo <= .25 <= hi <= 1
