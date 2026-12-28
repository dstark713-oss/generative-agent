from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from generative_agent.research.pit_panel import (
    _nonoverlap_rv, build_pit_panel, build_series_predictors, build_series_targets,
)


def sample_frame(n: int = 700, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2020-01-01", periods=n)
    returns = rng.normal(0.0002, 0.01, n)
    gaps = pd.Series(dates).diff().dt.total_seconds().to_numpy() / 86400.0
    gaps[0] = 1.0
    return pd.DataFrame(
        {"log_return": returns, "elapsed_calendar_days": gaps},
        index=dates,
    )


def test_forward_targets_start_after_cutoff_and_use_exact_future_window():
    frame = sample_frame(20)
    out = build_series_targets("x", frame, [1, 5])
    row = out[(out.timestamp == frame.index[3]) & (out.horizon_observations == 5)].iloc[0]
    expected = frame.log_return.iloc[4:9].to_numpy()
    assert row.target_end_timestamp == frame.index[8]
    assert row.forward_return == pytest_approx(float(expected.sum()))
    assert row.forward_rv == pytest_approx(float(np.sqrt(np.mean(expected ** 2))))
    assert row.target_end_timestamp > row.timestamp
    assert len(out[out.horizon_observations == 5]) == len(frame) - 5


def test_predictors_are_causal_and_do_not_change_when_future_returns_change():
    frame = sample_frame(80)
    cutoff = frame.index[39]
    original = build_series_predictors("x", frame, [5, 20], [5], [5], 2)
    changed = frame.copy()
    changed.loc[changed.index > cutoff, "log_return"] *= 50.0
    altered = build_series_predictors("x", changed, [5, 20], [5], [5], 2)
    columns = ["last_return", "rv_5", "rv_20", "nonoverlap_rv_5", "ewma_variance_hl_5"]
    left = original.loc[original.timestamp == cutoff, columns].to_numpy(dtype=float)
    right = altered.loc[altered.timestamp == cutoff, columns].to_numpy(dtype=float)
    np.testing.assert_allclose(left, right, equal_nan=True)


def test_nonoverlap_rv_is_only_populated_at_complete_block_ends():
    values = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0])
    out = _nonoverlap_rv(values, 3)
    assert out.notna().tolist() == [False, False, True, False, False, True, False]
    assert out.iloc[2] == pytest_approx(np.sqrt((1 + 4 + 9) / 3))
    assert out.iloc[5] == pytest_approx(np.sqrt((16 + 25 + 36) / 3))


def test_panel_keeps_native_series_clocks_and_reports_coverage():
    a = sample_frame(100, 1)
    b = sample_frame(80, 2).iloc[::2].copy()
    b["elapsed_calendar_days"] = (
        b.index.to_series().diff().dt.total_seconds() / 86400.0
    )
    b.iloc[0, b.columns.get_loc("elapsed_calendar_days")] = 1.0
    predictors, targets, audit = build_pit_panel(
        {"a": a, "b": b}, [5, 20], [5], [5], 2, [1, 5, 20],
    )
    assert len(predictors[predictors.series == "a"]) == len(a)
    assert len(predictors[predictors.series == "b"]) == len(b)
    assert set(audit.series) == {"a", "b"}
    assert {"target_1_valid_n", "target_20_coverage",
            "all_candidate_features_valid_n"}.issubset(audit.columns)
    assert set(targets.horizon_observations) == {1, 5, 20}
    assert audit.loc[audit.series == "b", "max_elapsed_calendar_days"].iloc[0] > 3.0


def test_target_horizons_must_be_unique_and_positive():
    frame = sample_frame(30)
    with pytest.raises(ValueError, match="unique"):
        build_pit_panel({"x": frame}, [5], [5], [5], 2, [5, 5])
    with pytest.raises(ValueError, match="positive"):
        build_pit_panel({"x": frame}, [5], [5], [5], 2, [0, 5])


def pytest_approx(value: float):
    return pytest.approx(value)
