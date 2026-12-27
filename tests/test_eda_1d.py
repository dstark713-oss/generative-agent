from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from generative_agent.research.eda_1d import (
    dependence_summary, distribution_summary, extreme_observations, load_prices,
    nonoverlap_volatility_summary, one_step_returns, temporal_stability,
)


def sample_prices() -> dict[str, pd.Series]:
    rng = np.random.default_rng(2026)
    dates = pd.bdate_range("2020-01-01", periods=520)
    values = 100 * np.exp(np.cumsum(rng.normal(0.0002, 0.012, len(dates))))
    return {"sample": pd.Series(values, index=dates, name="sample")}


def test_one_step_returns_keep_calendar_gaps():
    dates = pd.to_datetime(["2024-01-05", "2024-01-08", "2024-01-12"])
    prices = {"x": pd.Series([100.0, 110.0, 99.0], index=dates)}
    out = one_step_returns(prices)["x"]
    assert np.allclose(out.log_return.to_numpy(), [np.log(1.1), np.log(0.9)])
    assert out.elapsed_calendar_days.tolist() == [3.0, 4.0]


def test_distribution_reports_skew_tails_and_gap_diagnostics():
    out = distribution_summary(
        one_step_returns(sample_prices()), [.01, .05, .25, .5, .75, .95, .99]
    )
    row = out.iloc[0]
    assert row.n == 519
    expected = {"skew", "excess_kurtosis", "left_es05", "right_es95", "q01", "q99"}
    assert expected.issubset(out.columns)
    assert row.p95_elapsed_calendar_days == 3.0


def test_dependence_separates_signed_and_magnitude_autocorrelation():
    rng = np.random.default_rng(7)
    z = rng.normal(size=1000)
    scale = np.ones(1000)
    for i in range(1, len(scale)):
        scale[i] = 0.85 * scale[i - 1] + 0.15 * (1 + abs(z[i - 1]))
    ret = z * scale
    dates = pd.bdate_range("2020-01-01", periods=len(ret) + 1)
    prices = 100 * np.exp(np.r_[0.0, np.cumsum(ret)])
    frame = one_step_returns({"clustered": pd.Series(prices, index=dates)})
    out = dependence_summary(frame, [1, 5])
    assert "return_acf_1" in out.columns and "abs_return_acf_1" in out.columns
    assert out.iloc[0].abs_return_acf_1 > out.iloc[0].return_acf_1


def test_nonoverlap_blocks_discard_only_trailing_remainder():
    frame = one_step_returns(sample_prices())
    out = nonoverlap_volatility_summary(frame, [5, 20])
    row5 = out[out.block_observations == 5].iloc[0]
    assert row5.n_blocks == 103
    assert row5.discarded_trailing_observations == 4
    assert row5.block_alignment == "anchored_at_first_return_observation"


def test_temporal_stability_flags_small_period_support():
    dates = pd.bdate_range("2020-01-01", periods=520)
    rng = np.random.default_rng(8)
    ret = rng.normal(0, 0.01, len(dates))
    ret[250] = -0.15
    prices = pd.Series(100 * np.exp(np.cumsum(ret)), index=dates)
    returns = one_step_returns({"x": prices})
    periods, yearly = temporal_stability(
        returns,
        [
            {"label": "first", "start": "2020-01-01", "end": "2020-12-31"},
            {"label": "second", "start": "2021-01-01", "end": "2021-12-31"},
        ],
        300,
    )
    assert len(periods) == 2
    assert "support_status" in periods.columns
    assert set(yearly.year) == {2020, 2021}
    assert "full_sample_q05_crossing_share" in yearly.columns


def test_extreme_rows_do_not_claim_candle_validation():
    out = extreme_observations(one_step_returns(sample_prices()), 3)
    assert len(out) == 6
    assert {"previous_close", "close", "log_return", "source_candle_review"}.issubset(out.columns)
    assert set(out.source_candle_review) == {"not_performed_by_eda_1d"}


def test_loader_rejects_duplicate_timestamps(tmp_path, monkeypatch):
    (tmp_path / "config/instruments").mkdir(parents=True)
    (tmp_path / "data/interim").mkdir(parents=True)
    (tmp_path / "config/instruments/universe.yaml").write_text(
        "research_series:\n  - id: x\n    enabled: true\n", encoding="utf-8"
    )
    (tmp_path / "data/interim/x_candles.parquet").touch()
    monkeypatch.setattr(
        pd, "read_parquet",
        lambda _: pd.DataFrame({
            "begin": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "close": [100, 101, 102],
        }),
    )
    with pytest.raises(RuntimeError, match="duplicate timestamps"):
        load_prices(
            tmp_path,
            {"universe_path": "config/instruments/universe.yaml", "data_dir": "data/interim"},
        )


def test_runner_writes_eda_1d_outputs(tmp_path, monkeypatch):
    from generative_agent.research.eda_1d import run
    import yaml

    (tmp_path / "config/instruments").mkdir(parents=True)
    (tmp_path / "config/research").mkdir(parents=True)
    (tmp_path / "data/interim").mkdir(parents=True)
    (tmp_path / "config/instruments/universe.yaml").write_text(
        "research_series:\n  - id: x\n    enabled: true\n", encoding="utf-8"
    )
    (tmp_path / "data/interim/x_candles.parquet").touch()
    dates = pd.bdate_range("2024-01-01", periods=80)
    closes = 100 * np.exp(np.cumsum(np.random.default_rng(9).normal(0, 0.01, len(dates))))
    monkeypatch.setattr(
        pd, "read_parquet",
        lambda _: pd.DataFrame({"begin": dates, "close": closes}),
    )
    config = {
        "universe_path": "config/instruments/universe.yaml",
        "data_dir": "data/interim", "output_dir": "data/processed/eda_1d",
        "distribution_quantiles": [.01, .05, .25, .5, .75, .95, .99],
        "dependence_lags": [1, 2, 5], "nonoverlap_block_sizes": [5, 20],
        "minimum_period_observations": 20, "extreme_returns_each_tail": 3,
        "historical_periods": [
            {"label": "2024", "start": "2024-01-01", "end": "2024-12-31"}
        ],
    }
    config_path = tmp_path / "config/research/eda_1d.yaml"
    config_path.write_text(yaml.safe_dump(config), encoding="utf-8")
    report_path = tmp_path / "docs/research/EDA_1D_REPORT.md"
    paths = run(tmp_path, config_path, report_path)
    assert set(paths) == {
        "input_audit", "distribution", "dependence", "nonoverlap_volatility",
        "period_stability", "yearly_stability", "extreme_observations", "report",
    }
    assert report_path.exists()
    assert "PIT feature panel" in report_path.read_text(encoding="utf-8")
    assert (tmp_path / "data/processed/eda_1d/distribution.csv").exists()
