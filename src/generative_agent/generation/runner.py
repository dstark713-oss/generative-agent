"""Validated Probability Input -> bounded joint path generation.

Portfolio selection remains fail-closed until its local objective/constraint
resolver is configured. A generated ensemble alone is never a recommendation.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from jsonschema import Draft202012Validator, FormatChecker

from generative_agent.generation.joint_paths import generate_scenario_ensemble


ALIASES = {"gold_rub": "gold_rub", "cny_rub": "cny_rub", "rgb_itr": "rgb_itr"}


def validate_probability_input(payload: dict[str, Any], schema_path: Path) -> list[str]:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(payload),
        key=lambda error: list(error.absolute_path),
    )
    messages = [f"{list(error.absolute_path)}: {error.message}" for error in errors]
    if messages:
        return messages
    probabilities = np.asarray([s["probability"] for s in payload["scenarios"]], dtype=float)
    if not np.isfinite(probabilities).all() or np.any(probabilities < 0):
        messages.append("scenario probabilities must be finite and non-negative")
    elif not np.isclose(probabilities.sum(), 1.0, atol=1e-8):
        messages.append(f"scenario probabilities sum to {probabilities.sum():.12g}, expected 1")
    ids = [item["series_id"] for item in payload["universe"]]
    if len(ids) != len(set(ids)):
        messages.append("universe contains duplicate series_id values")
    required_horizons = [int(x) for x in payload["horizons_sessions"]]
    if sorted(required_horizons) != required_horizons or len(set(required_horizons)) != len(required_horizons):
        messages.append("horizons_sessions must be strictly increasing and unique")
    if not required_horizons or required_horizons[-1] > 240:
        messages.append("horizons_sessions must be non-empty and end at or before 240")
    for scenario in payload["scenarios"]:
        if not scenario["scenario_id"] or len(scenario["scenario_id"]) > 128:
            messages.append("scenario_id must contain 1 to 128 characters")
        seen = set()
        for item in scenario["paths"]:
            key = (item["series_id"], int(item["horizon_sessions"]))
            if key in seen:
                messages.append(f"scenario {scenario['scenario_id']}: duplicate path {key}")
            seen.add(key)
            q = np.asarray([item["return_quantiles"][k] for k in ("q05", "q25", "q50", "q75", "q95")], dtype=float)
            if not np.isfinite(q).all() or np.any(np.diff(q) < 0):
                messages.append(f"scenario {scenario['scenario_id']}: invalid quantile ordering for {key}")
        expected = {(sid, h) for sid in ids for h in required_horizons}
        if seen != expected:
            missing, extra = expected - seen, seen - expected
            messages.append(
                f"scenario {scenario['scenario_id']}: path coverage mismatch; "
                f"missing={sorted(missing)}, extra={sorted(extra)}"
            )
    return messages


def _load_joint_panel(series_ids: list[str], data_dir: Path, as_of: str) -> tuple[np.ndarray, list[str], dict[str, Any]]:
    cutoff = pd.Timestamp(as_of)
    if cutoff.tzinfo is not None:
        cutoff = cutoff.tz_convert(None)
    cutoff = cutoff.normalize()
    columns = []
    coverage: dict[str, Any] = {"data_cutoff": str(cutoff.date())}
    for sid in series_ids:
        file_id = ALIASES.get(sid.lower(), sid.lower())
        path = data_dir / f"{file_id}_candles.parquet"
        if not path.exists():
            raise FileNotFoundError(f"Missing internal runtime series for {sid}: {path}")
        frame = pd.read_parquet(path)
        if not {"begin", "close"}.issubset(frame.columns):
            raise ValueError(f"{path}: expected begin and close columns")
        dates = pd.to_datetime(frame["begin"], errors="coerce", utc=True).dt.tz_convert(None).dt.normalize()
        close = pd.to_numeric(frame["close"], errors="coerce")
        if dates.dropna().duplicated().any():
            raise ValueError(f"{path}: duplicate timestamps; refusing silent deduplication")
        valid = dates.notna() & close.notna() & np.isfinite(close) & (close > 0)
        clean = pd.Series(close.loc[valid].to_numpy(dtype=np.float64), index=dates.loc[valid], name=sid).sort_index()
        clean = clean.loc[clean.index <= cutoff]
        if len(clean) < 3:
            raise ValueError(f"{path}: fewer than three valid closes")
        columns.append(clean)
        coverage[sid] = {"start": str(clean.index.min().date()), "end": str(clean.index.max().date()), "observations": int(len(clean))}
    # Joint vectors exist only on dates genuinely observed for every selected
    # series. No interpolation, forward fill, synthetic sessions or calendar repair.
    levels = pd.concat(columns, axis=1, join="inner").dropna()
    if len(levels) < 3:
        raise ValueError("Selected universe has fewer than three genuinely aligned observations")
    panel = np.diff(np.log(levels.to_numpy(dtype=np.float64)), axis=0)
    if not np.isfinite(panel).all():
        raise ValueError("Aligned joint return panel contains non-finite values")
    coverage["joint_aligned_observations"] = int(len(levels))
    coverage["alignment_policy"] = "inner intersection of actual source dates; no fill or interpolation"
    return panel, list(levels.columns), coverage


def _markdown_report(metadata: dict[str, Any]) -> str:
    lines = [
        "# Joint Future Generator — Run Report", "",
        f"**Status:** {metadata['status']}  ",
        f"**Forecast ID:** {metadata['forecast_id']}  ",
        f"**Run ID:** {metadata['run_id']}  ",
        f"**Created (UTC):** {metadata['created_at']}  ",
        f"**Input SHA-256:** `{metadata['input_sha256']}`", "",
        "## Generation",
        f"- Engine: `{metadata.get('path_engine', 'not started')}`",
        f"- Paths: {metadata.get('n_paths', 'n/a')}",
        f"- Horizon: {metadata.get('horizon', 'n/a')} sessions",
        f"- Shape: {metadata.get('path_shape', 'n/a')}",
        f"- Memory estimate: {metadata.get('memory_estimate_mib', 'n/a')} MiB",
        f"- Memory budget: {metadata.get('memory_budget_mib', 'n/a')} MiB",
        f"- Seed: {metadata.get('seed', 'n/a')}", "",
        "## Internal data coverage",
    ]
    for sid, item in metadata.get("data_coverage", {}).items():
        if isinstance(item, dict):
            lines.append(f"- **{sid}:** {item}")
    lines += [
        "",
        "## Portfolio decision",
        "**ABSTAIN.** This run generated paths only. Portfolio search is not enabled until "
        "the internal portfolio state, investable universe, objective and hard-constraint "
        "resolver are available and validated. No allocation recommendation is inferred "
        "from the path ensemble alone.",
        "",
        "## Limitations",
        "- Scenario-conditioned moving-block bootstrap plus marginal quantile bridge is an engineering baseline, not a validated model of future dynamics.",
        "- Joint blocks use only actual common observation dates across the selected universe; this can reduce usable history and does not create missing sessions.",
        "- Quantile bridging can distort dependence. Inspect the numeric diagnostics before decision use.",
        "- Scenario probabilities and forecast quantiles are supplied by the reasoning layer; the generator does not infer them from EDA.",
        "- Runtime arrays remain local under outputs/ and are not committed.",
        "",
    ]
    return "\n".join(lines)


def run_generator(
    forecast_path: Path,
    root: Path,
    *,
    n_paths: int = 20_000,
    block_length: int = 5,
    seed: int = 20261228,
    chunk_size: int = 128,
    memory_budget_mb: int = 2048,
) -> dict[str, Any]:
    payload_bytes = forecast_path.read_bytes()
    payload = json.loads(payload_bytes)
    schema_path = root / "schemas/probability_input/v0.schema.json"
    errors = validate_probability_input(payload, schema_path)
    if errors:
        raise ValueError("Probability Input validation failed:\n- " + "\n- ".join(errors))
    series_ids = [str(item["series_id"]) for item in payload["universe"]]
    panel, ordered_ids, coverage = _load_joint_panel(series_ids, root / "data/interim", payload["as_of"])
    horizon = max(int(x) for x in payload["horizons_sessions"])
    if block_length > horizon:
        raise ValueError("block_length cannot exceed forecast horizon")
    forecast_id = str(payload["forecast_id"])
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,128}", forecast_id):
        raise ValueError("forecast_id may contain only letters, digits, dot, underscore and hyphen")
    run_id = f"{forecast_id}-generator-v0-{seed}"
    output_dir = root / "outputs/generator" / run_id
    output_dir.mkdir(parents=True, exist_ok=False)
    path_file = output_dir / "joint_paths.npy"
    paths, scenario_labels, diagnostics = generate_scenario_ensemble(
        panel, ordered_ids, payload["scenarios"], n_paths, horizon, block_length, seed,
        chunk_size=chunk_size, memory_budget_mb=memory_budget_mb, output_path=path_file,
    )
    labels_file = output_dir / "scenario_labels.npy"
    np.save(labels_file, scenario_labels, allow_pickle=False)
    metadata = {
        "status": "ABSTAIN",
        "forecast_id": payload["forecast_id"],
        "run_id": run_id,
        "created_at": pd.Timestamp.now(tz="UTC").isoformat(),
        "input_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        "contract_version": payload["contract_version"],
        "series_ids": ordered_ids,
        "data_coverage": coverage,
        "n_paths": int(n_paths),
        "horizon": int(horizon),
        "path_shape": diagnostics["path_shape"],
        "path_engine": diagnostics["path_engine"],
        "block_length": int(block_length),
        "seed": int(seed),
        "memory_estimate_mib": diagnostics["memory_estimate_mib"],
        "memory_budget_mib": int(memory_budget_mb),
        "scenario_path_counts": diagnostics["scenario_path_counts"],
        "path_file": str(path_file.relative_to(root)),
        "scenario_labels_file": str(labels_file.relative_to(root)),
        "decision_status": "ABSTAIN",
        "decision_reason": "portfolio search and owner constraint resolver are not yet wired",
    }
    json_report = output_dir / "run_report.json"
    report_dir = root / "docs/reports/generator"
    report_dir.mkdir(parents=True, exist_ok=True)
    markdown_report = report_dir / f"{run_id}.md"
    metadata["report_file"] = str(markdown_report.relative_to(root))
    json_report.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    markdown_report.write_text(_markdown_report(metadata), encoding="utf-8")
    return metadata
