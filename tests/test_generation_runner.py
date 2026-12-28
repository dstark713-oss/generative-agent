from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from generative_agent.generation.runner import run_generator, validate_probability_input


ROOT = Path(__file__).resolve().parents[1]


def _payload() -> dict:
    paths = [
        {
            "series_id": sid,
            "horizon_sessions": horizon,
            "return_quantiles": {
                "q05": -0.10, "q25": -0.04, "q50": 0.0, "q75": 0.04, "q95": 0.10,
            },
        }
        for sid in ("a", "b")
        for horizon in (5, 20)
    ]
    return {
        "contract_version": "v0",
        "forecast_id": "synthetic-runner-test",
        "created_at": "2026-12-28T00:00:00Z",
        "as_of": "2026-12-27T23:59:00Z",
        "base_currency": "RUB",
        "horizons_sessions": [5, 20],
        "universe": [
            {"series_id": "a", "role": "synthetic"},
            {"series_id": "b", "role": "synthetic"},
        ],
        "methodology": {
            "forecast_method": "synthetic test",
            "evidence_sources": ["synthetic"],
            "uncertainty": {"aleatory": "test", "epistemic": "test"},
        },
        "scenarios": [
            {"scenario_id": "base", "description": "base", "probability": 0.7, "paths": paths},
            {"scenario_id": "stress", "description": "stress", "probability": 0.3, "paths": paths},
        ],
        "probability_checks": {"scenario_probability_sum": 1.0},
    }


def test_probability_input_validates_against_repository_schema():
    assert validate_probability_input(
        _payload(), ROOT / "schemas/probability_input/v0.schema.json"
    ) == []


def test_probability_input_rejects_missing_asset_horizon_pair():
    data = _payload()
    data["scenarios"][0]["paths"].pop()
    errors = validate_probability_input(data, ROOT / "schemas/probability_input/v0.schema.json")
    assert any("coverage mismatch" in message for message in errors)


def test_runner_applies_as_of_and_writes_reproducible_artifacts(tmp_path):
    data_dir = tmp_path / "data/interim"
    data_dir.mkdir(parents=True)
    dates = pd.bdate_range("2024-01-01", periods=180)
    rng = np.random.default_rng(42)
    a = 100 * np.exp(np.cumsum(rng.normal(0.0002, 0.01, len(dates))))
    b = 80 * np.exp(np.cumsum(0.5 * rng.normal(0.0002, 0.01, len(dates))
                             + rng.normal(0.0, 0.008, len(dates))))
    for sid, closes in (("a", a), ("b", b)):
        pd.DataFrame({"begin": dates, "close": closes}).to_parquet(
            data_dir / f"{sid}_candles.parquet", index=False
        )
    payload = _payload()
    payload["as_of"] = dates[-10].strftime("%Y-%m-%dT23:59:00Z")
    forecast = tmp_path / "forecast.json"
    forecast.write_text(json.dumps(payload), encoding="utf-8")
    (tmp_path / "schemas/probability_input").mkdir(parents=True)
    (tmp_path / "schemas/probability_input/v0.schema.json").write_text(
        (ROOT / "schemas/probability_input/v0.schema.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    result = run_generator(
        forecast, tmp_path, n_paths=120, block_length=5, seed=7,
        chunk_size=20, memory_budget_mb=32,
    )
    assert result["status"] == "ABSTAIN"
    assert result["data_coverage"]["a"]["end"] == dates[-10].date().isoformat()
    paths = np.load(tmp_path / result["path_file"], mmap_mode="r")
    labels = np.load(tmp_path / result["scenario_labels_file"], allow_pickle=False)
    assert paths.shape == (120, 20, 2)
    assert paths.dtype == np.float32
    assert np.isfinite(paths).all()
    assert np.count_nonzero(labels == "base") == 84
    assert np.count_nonzero(labels == "stress") == 36
    assert (tmp_path / result["report_file"]).exists()
