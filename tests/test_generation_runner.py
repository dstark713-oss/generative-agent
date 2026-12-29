from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

from generative_agent.generation.runner import rebuild_decision_report, run_generator, validate_probability_input


ROOT = Path(__file__).resolve().parents[1]
BASELINE_IDS = ("mcftr", "rgb_itr", "cny_rub", "gold_rub")
DIAGNOSTIC_IDS = ("imoex", "rgbi")


def _payload() -> dict:
    paths = [{"series_id": sid, "horizon_sessions": horizon,
              "return_quantiles": {"q05": -0.10, "q25": -0.04, "q50": 0.0, "q75": 0.04, "q95": 0.10}}
             for sid in BASELINE_IDS for horizon in (5, 20)]
    return {
        "contract_version": "v1", "forecast_id": "synthetic-runner-test",
        "created_at": "2026-12-28T00:00:00Z", "as_of": "2026-12-27T23:59:00Z",
        "base_currency": "RUB", "horizons_sessions": [5, 20],
        "universe": ([{"series_id": sid, "role": "synthetic forecasted"} for sid in BASELINE_IDS]
                     + [{"series_id": sid, "role": "historical diagnostic only"} for sid in DIAGNOSTIC_IDS]),
        "methodology": {"forecast_method": "synthetic test", "evidence_sources": ["synthetic"],
                        "uncertainty": {"aleatory": "test", "epistemic": "test"}},
        "scenarios": [
            {"scenario_id": "base", "description": "base", "probability": 0.7, "paths": paths},
            {"scenario_id": "stress", "description": "stress", "probability": 0.3, "paths": paths},
            {"scenario_id": "zero_weight", "description": "zero probability", "probability": 0.0, "paths": paths}],
        "portfolio_variants": [
            {"portfolio_id": "equal", "weights": {sid: 0.25 for sid in BASELINE_IDS}},
            {"portfolio_id": "gold_tilt", "weights": {"mcftr": 0.2, "rgb_itr": 0.2, "cny_rub": 0.2, "gold_rub": 0.4}}],
        "probability_checks": {"scenario_probability_sum": 1.0}}


def test_probability_input_v1_validates_against_repository_schema():
    assert validate_probability_input(_payload(), ROOT / "schemas/probability_input/v1.schema.json") == []


def test_probability_input_v1_rejects_unknown_portfolio_series():
    data = _payload()
    data["portfolio_variants"][0]["weights"]["unknown"] = 0.1
    errors = validate_probability_input(data, ROOT / "schemas/probability_input/v1.schema.json")
    assert any("unknown series" in message for message in errors)


def test_probability_input_v1_rejects_diagnostic_only_series_in_portfolio_weights():
    data = _payload()
    data["portfolio_variants"][0]["weights"] = {
        "mcftr": 0.20, "rgb_itr": 0.20, "cny_rub": 0.20, "gold_rub": 0.30, "imoex": 0.10
    }
    errors = validate_probability_input(data, ROOT / "schemas/probability_input/v1.schema.json")
    assert any("without scenario paths" in message and "imoex" in message for message in errors)


def test_probability_input_v1_requires_scenario_paths_for_fixed_baseline():
    data = _payload()
    for scenario in data["scenarios"]:
        scenario["paths"] = [item for item in scenario["paths"] if item["series_id"] != "gold_rub"]
    errors = validate_probability_input(data, ROOT / "schemas/probability_input/v1.schema.json")
    assert any("fixed-baseline series" in message and "gold_rub" in message for message in errors)


def test_probability_input_v1_rejects_duplicate_scenario_ids():
    data = _payload()
    data["scenarios"][1]["scenario_id"] = "base"
    errors = validate_probability_input(data, ROOT / "schemas/probability_input/v1.schema.json")
    assert any("unique scenario_id" in message for message in errors)


def test_runner_generates_decision_report_and_separate_run_log(tmp_path):
    data_dir = tmp_path / "data/interim"
    data_dir.mkdir(parents=True)
    dates = pd.bdate_range("2024-01-01", periods=180)
    rng = np.random.default_rng(42)
    for index, sid in enumerate(BASELINE_IDS + DIAGNOSTIC_IDS):
        daily = rng.normal(0.0002 * (index + 1), 0.008 + index * 0.001, len(dates))
        closes = (100 + 10 * index) * np.exp(np.cumsum(daily))
        pd.DataFrame({"begin": dates, "close": closes}).to_parquet(data_dir / f"{sid}_candles.parquet", index=False)
    payload = _payload()
    payload["as_of"] = dates[-10].strftime("%Y-%m-%dT23:59:00Z")
    forecast = tmp_path / "forecast.json"
    forecast.write_text(json.dumps(payload), encoding="utf-8")
    (tmp_path / "schemas/probability_input").mkdir(parents=True)
    (tmp_path / "schemas/probability_input/v1.schema.json").write_text(
        (ROOT / "schemas/probability_input/v1.schema.json").read_text(encoding="utf-8"), encoding="utf-8")
    result = run_generator(forecast, tmp_path, n_paths=120, block_length=5, seed=7,
                           chunk_size=20, memory_budget_mb=32)

    # Repeat the exact same input and configuration in an isolated output root.
    # This avoids the runner's intentional run_id collision protection while
    # testing end-to-end determinism rather than only the path-engine primitive.
    repeat_root = tmp_path / "repeat"
    repeat_root.mkdir()
    shutil.copytree(data_dir, repeat_root / "data/interim")
    shutil.copytree(tmp_path / "schemas", repeat_root / "schemas")
    repeat_forecast = repeat_root / "forecast.json"
    shutil.copy2(forecast, repeat_forecast)
    repeat_result = run_generator(
        repeat_forecast, repeat_root, n_paths=120, block_length=5, seed=7,
        chunk_size=20, memory_budget_mb=32,
    )

    assert result["status"] == "GENERATED"
    assert result["decision_status"] == "PENDING_AGENT_DECISION"
    assert result["data_coverage"]["mcftr"]["end"] == dates[-10].date().isoformat()
    paths = np.load(tmp_path / result["path_file"], mmap_mode="r")
    labels = np.load(tmp_path / result["scenario_labels_file"], allow_pickle=False)
    repeat_paths = np.load(repeat_root / repeat_result["path_file"], mmap_mode="r")
    repeat_labels = np.load(repeat_root / repeat_result["scenario_labels_file"], allow_pickle=False)
    assert paths.shape == (120, 20, 6) and paths.dtype == np.float32 and np.isfinite(paths).all()
    assert repeat_paths.shape == paths.shape and repeat_paths.dtype == paths.dtype
    assert np.isfinite(repeat_paths).all()
    assert np.array_equal(paths, repeat_paths)
    assert np.array_equal(labels, repeat_labels)
    assert result["scenario_path_counts"] == repeat_result["scenario_path_counts"]
    assert result["quantile_bridge_tail_policy"] == repeat_result["quantile_bridge_tail_policy"]
    assert result["quantile_bridge_diagnostics"] == repeat_result["quantile_bridge_diagnostics"]
    assert result["quantile_bridge_tail_policy"] == (
        "winsorized_at_target_q05_q95_no_linear_extrapolation"
    )
    bridge_diagnostics = result["quantile_bridge_diagnostics"]
    assert len(bridge_diagnostics) == 2 * len(BASELINE_IDS) * 2
    for item in bridge_diagnostics:
        assert np.isfinite(item["source_q05"]) and np.isfinite(item["source_q95"])
        assert item["source_q05"] <= item["source_q95"]
        assert item["paths_below_source_q05"] >= 0
        assert item["paths_above_source_q95"] >= 0
        assert 0.0 <= item["fraction_outside_outer_knots"] <= 1.0
    assert result["forecasted_series"] == sorted(BASELINE_IDS)
    assert result["data_coverage"]["joint_aligned_end"] == dates[-10].date().isoformat()
    assert result["data_coverage"]["calendar_days_stale_vs_as_of"] == 0
    assert len(result["dependence_summary"]) == 15 * 2
    assert all("pearson" in row and "spearman" in row for row in result["dependence_summary"])
    assert len(result["historical_asset_distributions"]) == 6 * 2
    assert len(result["scenario_asset_distributions"]) == 2 * 2 * 4
    assert {row["series_id"] for row in result["scenario_asset_distributions"]} == set(BASELINE_IDS)
    diagnostic_rows = [row for row in result["asset_distributions"] if row["series_id"] in DIAGNOSTIC_IDS]
    assert len(diagnostic_rows) == 4
    assert all(row["distribution_type"] == "historical_bootstrap_diagnostic_only" for row in diagnostic_rows)
    assert np.count_nonzero(labels == "base") == 84
    assert np.count_nonzero(labels == "stress") == 36
    report_path, log_path = tmp_path / result["report_file"], tmp_path / result["run_log_file"]
    assert report_path.exists() and log_path.exists()
    report = report_path.read_text(encoding="utf-8")
    assert "# Generator Decision Report" in report
    assert "## IMOEX and RGBI: visible diagnostic output" in report
    assert report.index("## IMOEX and RGBI: visible diagnostic output") < report.index("## Portfolio outcomes")
    assert "| 20 | imoex |" in report and "| 20 | rgbi |" in report
    assert "scenario labels do not turn these rows into scenario forecasts" in report
    assert "baseline_25" in report and "gold_tilt" in report
    assert "## Portfolio path-risk distributions" in report
    assert "## Scenario-conditioned portfolio distributions" in report
    assert "## Scenario-conditioned instrument distributions" in report
    assert "## Historical instrument diagnostics" in report
    assert "| Horizon | Pair | Pearson | Spearman |" in report
    assert "last common date" in report
    assert "imoex" in report and "rgbi" in report
    assert "Return q05 / q50 / q95" in report
    assert "MDD q05 / q50 / q95" in report
    assert len(result["portfolio_risk_distributions"]) == 3 * 2
    assert len(result["scenario_portfolio_distributions"]) == 3 * 2 * 2
    for item in result["portfolio_risk_distributions"]:
        assert item["return_q05"] <= item["return_q50"] <= item["return_q95"]
        assert item["mdd_q05"] <= item["mdd_q50"] <= item["mdd_q95"]
    for item in result["scenario_asset_distributions"]:
        assert item["q05"] <= item["q25"] <= item["q50"] <= item["q75"] <= item["q95"]
    for item in result["scenario_portfolio_distributions"]:
        assert item["return_q05"] <= item["return_q50"] <= item["return_q95"]
        assert item["mdd_q05"] <= item["mdd_q50"] <= item["mdd_q95"]
    scenario_counts = {
        (item["scenario_id"], item["portfolio_id"], item["horizon_sessions"]): item["paths"]
        for item in result["scenario_portfolio_distributions"]
    }
    assert scenario_counts[("base", "equal", 20)] == 84
    assert scenario_counts[("stress", "equal", 20)] == 36
    assert not any(item["scenario_id"] == "zero_weight" for item in result["scenario_portfolio_distributions"])
    assert "Memory estimate" not in report

    # Report-only rebuild must work after market data is unavailable.
    shutil.rmtree(data_dir)
    rebuilt = rebuild_decision_report(forecast, log_path, tmp_path)
    assert rebuilt["report_file"] == result["report_file"]
    assert rebuilt["portfolio_risk_distributions"] == result["portfolio_risk_distributions"]
    assert rebuilt["scenario_portfolio_distributions"] == result["scenario_portfolio_distributions"]
    rebuilt_report = report_path.read_text(encoding="utf-8")
    assert "## Scenario-conditioned portfolio distributions" in rebuilt_report
    assert "## Scenario-conditioned instrument distributions" in rebuilt_report
    assert "## Historical instrument diagnostics" in rebuilt_report
