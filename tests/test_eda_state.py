from __future__ import annotations

import numpy as np
import pandas as pd

from generative_agent.research.eda_state import (
    _dependence_table, _past_percentile, _state_tables, build_report,
)


def sample_returns() -> dict[str, pd.DataFrame]:
    rng = np.random.default_rng(42)
    dates = pd.bdate_range("2020-01-01", periods=700)
    a = rng.normal(0.0002, 0.01, len(dates))
    b = 0.4 * a + rng.normal(0.0001, 0.008, len(dates))
    return {
        "a": pd.DataFrame({"log_return": a}, index=dates),
        "b": pd.DataFrame({"log_return": b}, index=dates),
    }


def test_past_percentile_excludes_current_observation():
    history = pd.Series([1.0, 2.0, 3.0, 100.0])
    percentile, n = _past_percentile(history, 100.0)
    assert n == 3
    assert percentile == 100.0


def test_state_metrics_are_finite_and_percentiles_use_prior_values():
    state, distribution = _state_tables(
        sample_returns(), [20, 60], [5, 20], 252.0, 60
    )
    assert len(state) == 2
    assert {"rv_20_ann", "rv_60_ann", "rv_20_past_pct",
            "return_5s", "return_20s_past_pct", "state_support"}.issubset(state.columns)
    assert state["rv_20_ann"].notna().all()
    assert state["rv_20_reference_n"].min() >= 60
    assert len(distribution) == 2


def test_pairwise_dependence_uses_pair_specific_overlap():
    data = sample_returns()
    data["b"] = data["b"].iloc[::2]
    out = _dependence_table(data, window=60, min_pair_n=20)
    assert len(out) == 1
    expected = len(data["a"].index.intersection(data["b"].index))
    assert int(out.iloc[0].full_overlap_n) == expected
    assert int(out.iloc[0].current_window_observations) == 60


def test_report_states_generator_boundary_and_no_forecast_claim():
    audit = pd.DataFrame({"series": ["a"], "valid_closes": [700]})
    state = pd.DataFrame({"series": ["a"], "state_support": ["usable"]})
    distribution = pd.DataFrame({"series": ["a"], "n": [699]})
    dependence = pd.DataFrame()
    config = {
        "dependence_window": 60,
        "minimum_reference_observations": 60,
        "minimum_pair_observations": 40,
    }
    report = build_report(audit, state, distribution, dependence, config, "2026-12-28T00:00:00Z")
    assert "not a forecast" in report
    assert "generator receives only the Probability Input JSON" in report
