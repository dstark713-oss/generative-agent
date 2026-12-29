from __future__ import annotations

import pandas as pd

from generative_agent.research.futures_behavior import enrich, _window_rows, _daily_relationships


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame({
        "TRADEDATE": pd.date_range("2026-01-01", periods=6, freq="B"),
        "SECID": ["IMOEXF"] * 5,
        "OPEN": [100, 101, 102, 101, 103, 104],
        "HIGH": [101, 102, 103, 102, 104, 105],
        "LOW": [99, 100, 101, 100, 102, 103],
        "CLOSE": [100, 101, 102, 101, 103, 104],
        "VOLUME": [10, 12, 14, 11, 15, 16],
        "OPENPOSITION": [1000, 1010, 1005, 1020, 1030, 1040],
    })


def test_enrich_calculates_observed_price_volume_oi_changes() -> None:
    result = enrich(sample_frame())
    assert result.loc[1, "price_change"] > 0
    assert result.loc[1, "oi_change"] == 10
    assert result.loc[2, "oi_change"] == -5
    assert result.loc[4, "volume_to_oi"] > 0


def test_window_summary_is_descriptive_and_keeps_support() -> None:
    result = _window_rows("IMOEXF", enrich(sample_frame()))
    assert result[0]["window_sessions"] == 5
    assert result[0]["support"] == "reported"
    assert result[1]["support"] == "insufficient"
    assert result[0]["volume_sum_contracts"] == 68


def test_relationship_counts_cover_all_observations_with_changes() -> None:
    result = _daily_relationships("IMOEXF", enrich(sample_frame()))
    assert result["n"] == 5
    assert sum(result[key] for key in (
        "price_up_oi_up_n", "price_up_oi_down_n",
        "price_down_oi_up_n", "price_down_oi_down_n",
    )) == 5
