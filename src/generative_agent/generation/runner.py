"""Validate Probability Input, generate joint paths and evaluate supplied v1 portfolios.

The generator evaluates only candidates carried by the input JSON. It does not
search for weights or select a portfolio; that decision belongs to the reasoning agent.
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


ALIASES = {"gold_rub": "gold_rub", "gldrub": "gold_rub", "cny_rub": "cny_rub", "cnyrub": "cny_rub", "rgb_itr": "rgb_itr", "rgbitr": "rgb_itr", "mcftr": "mcftr", "imoex": "imoex", "rgbi": "rgbi"}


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
    scenario_ids = [str(scenario["scenario_id"]) for scenario in payload["scenarios"]]
    if len(scenario_ids) != len(set(scenario_ids)):
        messages.append("scenarios must have unique scenario_id values")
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
        # A universe series may be included for historical diagnostics only.
        # Scenario paths must cover the same forecasted subset in every scenario.
        forecasted = {sid for sid, _ in seen}
        if not forecasted.issubset(set(ids)):
            messages.append(f"scenario {scenario['scenario_id']}: paths reference series outside universe")
        expected = {(sid, h) for sid in forecasted for h in required_horizons}
        if seen != expected:
            missing, extra = expected - seen, seen - expected
            messages.append(
                f"scenario {scenario['scenario_id']}: path coverage mismatch; "
                f"missing={sorted(missing)}, extra={sorted(extra)}"
            )
        if scenario is payload["scenarios"][0]:
            forecasted_series = forecasted
        elif forecasted != forecasted_series:
            messages.append("all scenarios must forecast the same universe subset")
    if payload.get("contract_version") == "v1":
        baseline_ids = {"imoex", "mcftr", "rgbi", "rgb_itr", "cny_rub", "gold_rub"}
        if not baseline_ids.issubset(set(ids)):
            messages.append("v1 universe must include baseline series: " + ", ".join(sorted(baseline_ids)))
        fixed_baseline_ids = {"mcftr", "rgb_itr", "cny_rub", "gold_rub"}
        missing_baseline_paths = sorted(fixed_baseline_ids - set(forecasted_series))
        if missing_baseline_paths:
            messages.append(
                "v1 scenario paths must include every fixed-baseline series; missing: "
                + ", ".join(missing_baseline_paths)
            )
        variants = payload.get("portfolio_variants", [])
        variant_ids = [item["portfolio_id"] for item in variants]
        if len(variant_ids) != len(set(variant_ids)) or "baseline_25" in variant_ids:
            messages.append("portfolio_variants must have unique portfolio_id values; baseline_25 is reserved")
        for variant in variants:
            weights = variant.get("weights", {})
            unknown = sorted(set(weights) - set(ids))
            if unknown:
                messages.append(f"portfolio {variant['portfolio_id']}: weights reference unknown series {unknown}")
            not_forecasted = sorted(set(weights) - set(forecasted_series))
            if not_forecasted:
                messages.append(
                    f"portfolio {variant['portfolio_id']}: weights reference series without scenario paths "
                    f"(diagnostic-only for this forecast vintage): {not_forecasted}"
                )
            values = np.asarray(list(weights.values()), dtype=np.float64)
            if not len(values) or not np.isfinite(values).all() or np.any(values < 0):
                messages.append(f"portfolio {variant['portfolio_id']}: weights must be finite and non-negative")
            elif not np.isclose(values.sum(), 1.0, atol=1e-8):
                messages.append(f"portfolio {variant['portfolio_id']}: weights sum to {values.sum():.12g}, expected 1")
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
    coverage["joint_aligned_end"] = str(levels.index.max().date())
    coverage["calendar_days_stale_vs_as_of"] = int((cutoff - levels.index.max()).days)
    coverage["alignment_policy"] = "inner intersection of actual source dates; no fill or interpolation"
    return panel, list(levels.columns), coverage


BASELINE_WEIGHTS = {"mcftr": 0.25, "rgb_itr": 0.25, "cny_rub": 0.25, "gold_rub": 0.25}


def _portfolio_definitions(payload: dict[str, Any]) -> list[dict[str, Any]]:
    definitions = [{"portfolio_id": item["portfolio_id"], "weights": item["weights"]}
                   for item in payload.get("portfolio_variants", [])]
    if payload.get("contract_version") == "v1":
        definitions.append({"portfolio_id": "baseline_25", "weights": BASELINE_WEIGHTS})
    return definitions


def _portfolio_decision_analysis(
    paths: np.ndarray,
    scenario_labels: np.ndarray,
    series_ids: list[str],
    horizons: list[int],
    definitions: list[dict[str, Any]],
    scenarios: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Evaluate static candidates and their aggregate/scenario-conditional path risks."""
    labels = np.asarray(scenario_labels)
    if labels.shape != (paths.shape[0],):
        raise ValueError("scenario_labels must contain exactly one label per generated path")
    scenario_probabilities = {str(item["scenario_id"]): float(item["probability"]) for item in scenarios}
    expected_scenarios = {scenario_id for scenario_id, probability in scenario_probabilities.items() if probability > 0}
    observed_scenarios = set(str(value) for value in np.unique(labels))
    if observed_scenarios != expected_scenarios:
        raise ValueError(
            f"scenario labels mismatch: expected {sorted(expected_scenarios)}, "
            f"observed {sorted(observed_scenarios)}"
        )

    index = {sid: i for i, sid in enumerate(series_ids)}
    metrics: list[dict[str, Any]] = []
    aggregate_risk: list[dict[str, Any]] = []
    conditional_risk: list[dict[str, Any]] = []
    return_levels = (0.05, 0.25, 0.50, 0.75, 0.95)
    drawdown_levels = (0.05, 0.50, 0.95)
    volatility_levels = (0.50, 0.95)

    for definition in definitions:
        weights = np.zeros(len(series_ids), dtype=np.float64)
        for sid, weight in definition["weights"].items():
            weights[index[sid]] = float(weight)
        daily = np.zeros(paths.shape[:2], dtype=np.float64)
        for asset_index, weight in enumerate(weights):
            if weight:
                daily += weight * np.expm1(np.asarray(paths[:, :, asset_index], dtype=np.float64))
        if np.any(daily <= -1.0) or not np.isfinite(daily).all():
            raise ValueError(f"portfolio {definition['portfolio_id']} has invalid daily returns")

        nav = np.cumprod(1.0 + daily, axis=1)
        if not np.isfinite(nav).all() or np.any(nav <= 0):
            raise ValueError(f"portfolio {definition['portfolio_id']} has invalid NAV paths")
        running_peak = np.maximum.accumulate(np.maximum(nav, 1.0), axis=1)
        drawdowns = nav / running_peak - 1.0
        portfolio_id = str(definition["portfolio_id"])

        for horizon in horizons:
            terminal = nav[:, horizon - 1] - 1.0
            path_mdd = np.min(drawdowns[:, :horizon], axis=1)
            realized_vol = np.std(daily[:, :horizon], axis=1, ddof=1) * np.sqrt(252.0)

            ret_q = np.quantile(terminal, return_levels)
            dd_q = np.quantile(path_mdd, drawdown_levels)
            vol_q = np.quantile(realized_vol, volatility_levels)
            metrics.append({
                "horizon_sessions": int(horizon),
                "portfolio_id": portfolio_id,
                "profit": float(ret_q[2]),
                "dd": float(dd_q[1]),
                "vol": float(vol_q[0]),
                "ev": float(np.mean(terminal)),
            })
            aggregate_risk.append({
                "horizon_sessions": int(horizon),
                "portfolio_id": portfolio_id,
                "paths": int(len(terminal)),
                "ev": float(np.mean(terminal)),
                "return_q05": float(ret_q[0]),
                "return_q25": float(ret_q[1]),
                "return_q50": float(ret_q[2]),
                "return_q75": float(ret_q[3]),
                "return_q95": float(ret_q[4]),
                "mdd_q05": float(dd_q[0]),
                "mdd_q50": float(dd_q[1]),
                "mdd_q95": float(dd_q[2]),
                "vol_q50": float(vol_q[0]),
                "vol_q95": float(vol_q[1]),
            })

            for scenario_id, scenario_probability in scenario_probabilities.items():
                if scenario_probability <= 0:
                    continue
                mask = labels == scenario_id
                count = int(np.count_nonzero(mask))
                if count == 0:
                    raise ValueError(f"scenario {scenario_id} has no generated paths")
                scenario_terminal = terminal[mask]
                scenario_mdd = path_mdd[mask]
                scenario_ret_q = np.quantile(scenario_terminal, (0.05, 0.50, 0.95))
                scenario_dd_q = np.quantile(scenario_mdd, drawdown_levels)
                conditional_risk.append({
                    "horizon_sessions": int(horizon),
                    "scenario_id": scenario_id,
                    "scenario_probability": scenario_probability,
                    "portfolio_id": portfolio_id,
                    "paths": count,
                    "ev": float(np.mean(scenario_terminal)),
                    "return_q05": float(scenario_ret_q[0]),
                    "return_q50": float(scenario_ret_q[1]),
                    "return_q95": float(scenario_ret_q[2]),
                    "mdd_q05": float(scenario_dd_q[0]),
                    "mdd_q50": float(scenario_dd_q[1]),
                    "mdd_q95": float(scenario_dd_q[2]),
                })

    return metrics, aggregate_risk, conditional_risk

def _asset_distribution_summary(
    paths: np.ndarray, series_ids: list[str], horizons: list[int], forecasted_series: set[str]
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for horizon in horizons:
        cumulative = np.expm1(np.sum(np.asarray(paths[:, :horizon, :], dtype=np.float64), axis=1))
        for index, sid in enumerate(series_ids):
            values = cumulative[:, index]
            q05, q50, q95 = np.quantile(values, [0.05, 0.50, 0.95])
            rows.append({"horizon_sessions": int(horizon), "series_id": sid, "ev": float(np.mean(values)),
                         "q05": float(q05), "q50": float(q50), "q95": float(q95),
                         "distribution_type": "scenario_quantile_bridged" if sid in forecasted_series
                         else "historical_bootstrap_diagnostic_only"})
    return rows


def _scenario_asset_distribution_summary(
    paths: np.ndarray, labels: np.ndarray, series_ids: list[str], forecasted_series: set[str],
    horizons: list[int], scenarios: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Per-instrument distributions conditional on each explicitly forecasted scenario."""
    rows: list[dict[str, Any]] = []
    series_index = {sid: index for index, sid in enumerate(series_ids)}
    for scenario in scenarios:
        scenario_id = str(scenario["scenario_id"])
        mask = np.asarray(labels) == scenario_id
        if not np.any(mask):
            continue
        for horizon in horizons:
            cumulative = np.expm1(np.sum(
                np.asarray(paths[mask, :horizon, :], dtype=np.float64), axis=1
            ))
            for sid in sorted(forecasted_series):
                values = cumulative[:, series_index[sid]]
                q05, q25, q50, q75, q95 = np.quantile(values, [0.05, 0.25, 0.50, 0.75, 0.95])
                rows.append({
                    "scenario_id": scenario_id, "scenario_probability": float(scenario["probability"]),
                    "horizon_sessions": int(horizon), "series_id": sid, "paths": int(len(values)),
                    "ev": float(np.mean(values)), "q05": float(q05), "q25": float(q25),
                    "q50": float(q50), "q75": float(q75), "q95": float(q95),
                })
    return rows


def _historical_asset_summary(
    panel: np.ndarray, series_ids: list[str], horizons: list[int]
) -> list[dict[str, Any]]:
    """Rolling historical cumulative-return distributions and full-sample annualized volatility."""
    rows: list[dict[str, Any]] = []
    values = np.asarray(panel, dtype=np.float64)
    for index, sid in enumerate(series_ids):
        daily = values[:, index]
        annualized_vol = float(np.std(daily, ddof=1) * np.sqrt(252.0)) if len(daily) > 1 else float("nan")
        for horizon in horizons:
            if len(daily) < horizon:
                rows.append({"series_id": sid, "horizon_sessions": int(horizon),
                             "windows": 0, "annualized_vol": annualized_vol})
                continue
            rolling = np.convolve(daily, np.ones(horizon, dtype=np.float64), mode="valid")
            quantiles = np.quantile(np.expm1(rolling), [0.05, 0.25, 0.50, 0.75, 0.95])
            rows.append({
                "series_id": sid, "horizon_sessions": int(horizon), "windows": int(len(rolling)),
                "annualized_vol": annualized_vol, "ev": float(np.mean(np.expm1(rolling))),
                "q05": float(quantiles[0]), "q25": float(quantiles[1]), "q50": float(quantiles[2]),
                "q75": float(quantiles[3]), "q95": float(quantiles[4]),
            })
    return rows


def _dependence_summary(paths: np.ndarray, series_ids: list[str], horizons: list[int]) -> list[dict[str, Any]]:
    """Return every pair, with Pearson and rank-based Spearman dependence."""
    rows: list[dict[str, Any]] = []
    if len(series_ids) < 2:
        return rows
    for horizon in horizons:
        cumulative = np.expm1(np.sum(np.asarray(paths[:, :horizon, :], dtype=np.float64), axis=1))
        frame = pd.DataFrame(cumulative, columns=series_ids)
        pearson = frame.corr(method="pearson")
        spearman = frame.corr(method="spearman")
        for left in range(len(series_ids)):
            for right in range(left + 1, len(series_ids)):
                rows.append({
                    "horizon_sessions": int(horizon),
                    "left": series_ids[left], "right": series_ids[right],
                    "pearson": float(pearson.iat[left, right]),
                    "spearman": float(spearman.iat[left, right]),
                })
    return rows


def _markdown_report(metadata: dict[str, Any]) -> str:
    lines = ["# Generator Decision Report", "",
             f"**Forecast:** {metadata['forecast_id']}  ",
             f"**As of:** {metadata['as_of']}  ",
             f"**Base currency:** {metadata['base_currency']}  ",
             f"**Generated paths:** {metadata['n_paths']:,} through {metadata['horizon']} sessions", "",
             "## IMOEX and RGBI: visible diagnostic output",
             "Both instruments are included in every generated joint path. This section makes their output explicit. Their paths use the historical multivariate bootstrap without scenario quantile bridging; the scenario labels do not turn these rows into scenario forecasts.",
             "",
             "| Horizon | Instrument | Generated EV | Generated q05 | Generated q50 | Generated q95 | Historical windows | Historical q05 | Historical q50 | Historical q95 | Historical ann. vol |",
             "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    generated_by_key = {
        (str(item["series_id"]), int(item["horizon_sessions"])): item
        for item in metadata.get("asset_distributions", [])
    }
    historical_by_key = {
        (str(item["series_id"]), int(item["horizon_sessions"])): item
        for item in metadata.get("historical_asset_distributions", [])
    }
    diagnostic_horizons = sorted({
        int(item["horizon_sessions"])
        for item in metadata.get("asset_distributions", [])
        if str(item["series_id"]) in {"imoex", "rgbi"}
    })
    for horizon in diagnostic_horizons:
        for series_id in ("imoex", "rgbi"):
            generated = generated_by_key.get((series_id, horizon), {})
            historical = historical_by_key.get((series_id, horizon), {})
            def pct(value: Any) -> str:
                return f"{float(value):.2%}" if value is not None else "n/a"
            lines.append(
                f"| {horizon} | {series_id} | {pct(generated.get('ev'))} | "
                f"{pct(generated.get('q05'))} | {pct(generated.get('q50'))} | {pct(generated.get('q95'))} | "
                f"{historical.get('windows', 0)} | {pct(historical.get('q05'))} | "
                f"{pct(historical.get('q50'))} | {pct(historical.get('q95'))} | "
                f"{pct(historical.get('annualized_vol'))} |"
            )
    lines += ["", "## Portfolio outcomes",
             "Profit = median terminal cumulative return; DD = median pathwise maximum drawdown; "
             "Vol = median annualized realized daily volatility; EV = mean terminal cumulative return. "
             "Weights use the interim daily-rebalanced convention.", "",
             "| Horizon | Portfolio | Profit | DD | Vol | EV |", "|---:|---|---:|---:|---:|---:|"]
    metrics = metadata.get("portfolio_metrics", [])
    if metrics:
        for item in metrics:
            lines.append(f"| {item['horizon_sessions']} | {item['portfolio_id']} | {item['profit']:.2%} | "
                         f"{item['dd']:.2%} | {item['vol']:.2%} | {item['ev']:.2%} |")
    else:
        lines += ["| — | — | — | — | — | — |", "", "No portfolio candidates supplied. Use Probability Input v1."]

    lines += ["", "## Portfolio path-risk distributions",
              "Terminal cumulative-return quantiles and pathwise maximum-drawdown quantiles across the full scenario mixture. "
              "MDD quantiles are signed: q05 is the adverse 5th-percentile drawdown. "
              "Vol is annualized realized daily volatility.", "",
              "| Horizon | Portfolio | Paths | EV | Return q05 / q50 / q95 | MDD q05 / q50 / q95 | Vol q50 / q95 |",
              "|---:|---|---:|---:|---:|---:|---:|"]
    for item in metadata.get("portfolio_risk_distributions", []):
        lines.append(
            f"| {item['horizon_sessions']} | {item['portfolio_id']} | {item['paths']:,} | {item['ev']:.2%} | "
            f"{item['return_q05']:.2%} / {item['return_q50']:.2%} / {item['return_q95']:.2%} | "
            f"{item['mdd_q05']:.2%} / {item['mdd_q50']:.2%} / {item['mdd_q95']:.2%} | "
            f"{item['vol_q50']:.2%} / {item['vol_q95']:.2%} |"
        )

    lines += ["", "## Scenario-conditioned portfolio distributions",
              "Each row is conditional on paths assigned to that scenario. Scenario probability is shown for context; "
              "quantiles are conditional, not probability-weighted across scenarios. "
              "MDD quantiles are signed, so a more negative q05 indicates a worse drawdown tail.", "",
              "| Horizon | Scenario | Prob. | Portfolio | Paths | EV | Return q05 / q50 / q95 | MDD q05 / q50 / q95 |",
              "|---:|---|---:|---|---:|---:|---:|---:|"]
    for item in metadata.get("scenario_portfolio_distributions", []):
        lines.append(
            f"| {item['horizon_sessions']} | {item['scenario_id']} | {item['scenario_probability']:.1%} | "
            f"{item['portfolio_id']} | {item['paths']:,} | {item['ev']:.2%} | "
            f"{item['return_q05']:.2%} / {item['return_q50']:.2%} / {item['return_q95']:.2%} | "
            f"{item['mdd_q05']:.2%} / {item['mdd_q50']:.2%} / {item['mdd_q95']:.2%} |"
        )

    lines += ["", "## Generated asset distributions",
              "Cumulative returns across generated paths: EV and q05/q50/q95.", "",
              "| Horizon | Instrument | EV | q05 | q50 | q95 |", "|---:|---|---:|---:|---:|---:|"]
    for item in metadata.get("asset_distributions", []):
        model_label = "scenario-bridged" if item.get("distribution_type") == "scenario_quantile_bridged" else "historical bootstrap only"
        lines.append(f"| {item['horizon_sessions']} | {item['series_id']} ({model_label}) | {item['ev']:.2%} | "
                     f"{item['q05']:.2%} | {item['q50']:.2%} | {item['q95']:.2%} |")
    lines += ["", "## Scenario-conditioned instrument distributions",
              "Per-instrument generated cumulative-return distributions conditional on each scenario. "
              "Only series with explicit scenario quantile targets appear here; IMOEX and RGBI are historical diagnostics only.",
              "", "| Horizon | Scenario | Prob. | Instrument | Paths | EV | q05 | q25 | q50 | q75 | q95 |",
              "|---:|---|---:|---|---:|---:|---:|---:|---:|---:|---:|"]
    for item in metadata.get("scenario_asset_distributions", []):
        lines.append(f"| {item['horizon_sessions']} | {item['scenario_id']} | {item['scenario_probability']:.1%} | "
                     f"{item['series_id']} | {item['paths']:,} | {item['ev']:.2%} | {item['q05']:.2%} | "
                     f"{item['q25']:.2%} | {item['q50']:.2%} | {item['q75']:.2%} | {item['q95']:.2%} |")
    lines += ["", "## Historical instrument diagnostics",
              "Rolling historical cumulative-return distributions on the genuine six-series aligned panel. "
              "These are empirical backward-looking windows, not forecasts. Annualized volatility is full-sample daily volatility.",
              "", "| Horizon | Instrument | Windows | EV | q05 | q25 | q50 | q75 | q95 | Ann. vol |",
              "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for item in metadata.get("historical_asset_distributions", []):
        if item.get("windows", 0) == 0:
            lines.append(f"| {item['horizon_sessions']} | {item['series_id']} | 0 | n/a | n/a | n/a | n/a | n/a | n/a | {item.get('annualized_vol', float('nan')):.2%} |")
        else:
            lines.append(f"| {item['horizon_sessions']} | {item['series_id']} | {item['windows']} | {item['ev']:.2%} | "
                         f"{item['q05']:.2%} | {item['q25']:.2%} | {item['q50']:.2%} | {item['q75']:.2%} | "
                         f"{item['q95']:.2%} | {item['annualized_vol']:.2%} |")
    lines += ["", "## Joint dependence", "All pairwise correlations of cumulative generated returns. Pearson is sensitive to extreme values; Spearman summarizes rank dependence.", "",
              "| Horizon | Pair | Pearson | Spearman |", "|---:|---|---:|---:|"]
    for item in metadata.get("dependence_summary", []):
        lines.append(f"| {item['horizon_sessions']} | {item['left']} / {item['right']} | {item['pearson']:.3f} | {item['spearman']:.3f} |")
    lines += ["", "## Scenario mixture", "", "| Scenario | Probability | Generated paths |", "|---|---:|---:|"]
    for item in metadata.get("scenario_summary", []):
        lines.append(f"| {item['scenario_id']} | {item['probability']:.2%} | {item['paths']:,} |")
    coverage = metadata.get("data_coverage", {})
    lines += ["", "## Support and limitations", "",
              f"- Joint historical support: {coverage.get('joint_aligned_observations', 'n/a')} aligned observations; last common date {coverage.get('joint_aligned_end', 'n/a')} ({coverage.get('calendar_days_stale_vs_as_of', 'n/a')} calendar days before as_of {coverage.get('data_cutoff', 'n/a')}).",
              "- Scenario-conditioned multivariate moving-block bootstrap with marginal quantile bridge is an engineering baseline, not a validated model of future dynamics.",
              "- Quantile bridge uses scenario-wide source knots and clips observations outside source q05/q95 to target q05/q95; this avoids unbounded linear tail extrapolation but creates winsorized tail mass. See bridge diagnostics in run_log.json.",
              "- The same historical rank dependence is still used in every scenario; this is not scenario-specific dependence estimation and may contradict regime-dependent empirical correlations.",
              "- Portfolio quantiles and drawdowns are calculated pathwise from the generated joint paths under the interim daily-rebalanced accounting convention.",
              "- Scenario-conditioned statistics describe the generated conditional ensembles; they do not establish that scenario probabilities or conditional distributions are calibrated."]
    for limitation in metadata.get("input_limitations", []):
        lines.append(f"- Input limitation: {limitation}")
    lines += ["", "This report is decision evidence, not an automatic allocation recommendation.", ""]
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
    contract_version = str(payload.get("contract_version", ""))
    schema_path = root / f"schemas/probability_input/{contract_version}.schema.json"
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
    run_id = f"{forecast_id}-generator-{contract_version}-{seed}"
    output_dir = root / "outputs/generator" / run_id
    output_dir.mkdir(parents=True, exist_ok=False)
    path_file = output_dir / "joint_paths.npy"
    paths, scenario_labels, diagnostics = generate_scenario_ensemble(
        panel, ordered_ids, payload["scenarios"], n_paths, horizon, block_length, seed,
        chunk_size=chunk_size, memory_budget_mb=memory_budget_mb, output_path=path_file,
    )
    labels_file = output_dir / "scenario_labels.npy"
    np.save(labels_file, scenario_labels, allow_pickle=False)
    horizons = [int(value) for value in payload["horizons_sessions"]]
    portfolio_metrics, portfolio_risk_distributions, scenario_portfolio_distributions = _portfolio_decision_analysis(
        paths, scenario_labels, ordered_ids, horizons, _portfolio_definitions(payload), payload["scenarios"]
    )
    forecasted_series = {item["series_id"] for scenario in payload["scenarios"] for item in scenario["paths"]}
    asset_distributions = _asset_distribution_summary(paths, ordered_ids, horizons, forecasted_series)
    scenario_asset_distributions = _scenario_asset_distribution_summary(
        paths, scenario_labels, ordered_ids, forecasted_series, horizons, payload["scenarios"]
    )
    historical_asset_distributions = _historical_asset_summary(panel, ordered_ids, horizons)
    dependence_summary = _dependence_summary(paths, ordered_ids, horizons)
    scenario_summary = [{"scenario_id": str(s["scenario_id"]), "probability": float(s["probability"]),
                         "paths": int(diagnostics["scenario_path_counts"][str(s["scenario_id"])])}
                        for s in payload["scenarios"]]
    metadata = {
        "status": "GENERATED",
        "forecast_id": payload["forecast_id"],
        "as_of": payload["as_of"],
        "base_currency": payload["base_currency"],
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
        "quantile_bridge_tail_policy": diagnostics["quantile_bridge_tail_policy"],
        "quantile_bridge_diagnostics": diagnostics["quantile_bridge_diagnostics"],
        "scenario_path_counts": diagnostics["scenario_path_counts"],
        "path_file": str(path_file.relative_to(root)),
        "scenario_labels_file": str(labels_file.relative_to(root)),
        "decision_status": "PENDING_AGENT_DECISION" if contract_version == "v1" else "PORTFOLIO_INPUT_NOT_AVAILABLE",
        "portfolio_metrics": portfolio_metrics,
        "portfolio_risk_distributions": portfolio_risk_distributions,
        "scenario_portfolio_distributions": scenario_portfolio_distributions,
        "asset_distributions": asset_distributions,
        "scenario_asset_distributions": scenario_asset_distributions,
        "historical_asset_distributions": historical_asset_distributions,
        "forecasted_series": sorted(forecasted_series),
        "dependence_summary": dependence_summary,
        "scenario_summary": scenario_summary,
        "input_limitations": payload.get("empirical_context", {}).get("limitations", []),
    }
    json_report = output_dir / "run_log.json"
    report_dir = root / "docs/reports/generator"
    report_dir.mkdir(parents=True, exist_ok=True)
    markdown_report = report_dir / f"{run_id}-decision.md"
    metadata["run_log_file"] = str(json_report.relative_to(root))
    metadata["report_file"] = str(markdown_report.relative_to(root))
    log_only_fields = {"portfolio_metrics", "portfolio_risk_distributions", "scenario_portfolio_distributions",
                       "asset_distributions", "scenario_asset_distributions",
                       "dependence_summary", "scenario_summary", "input_limitations"}
    run_log = {key: value for key, value in metadata.items() if key not in log_only_fields}
    json_report.write_text(json.dumps(run_log, indent=2), encoding="utf-8")
    markdown_report.write_text(_markdown_report(metadata), encoding="utf-8")
    return metadata


def rebuild_decision_report(forecast_path: Path, run_log_path: Path, root: Path) -> dict[str, Any]:
    """Rebuild decision evidence from saved paths without reading market data or regenerating paths."""
    payload_bytes = forecast_path.read_bytes()
    payload = json.loads(payload_bytes)
    run_log = json.loads(run_log_path.read_text(encoding="utf-8"))
    digest = hashlib.sha256(payload_bytes).hexdigest()
    if digest != run_log.get("input_sha256"):
        raise ValueError("forecast JSON hash does not match the saved generator run")
    if payload.get("forecast_id") != run_log.get("forecast_id"):
        raise ValueError("forecast_id does not match the saved generator run")
    if payload.get("contract_version") != run_log.get("contract_version"):
        raise ValueError("contract_version does not match the saved generator run")

    path_file = root / run_log["path_file"]
    labels_file = root / run_log["scenario_labels_file"]
    if not path_file.exists() or not labels_file.exists():
        raise FileNotFoundError("saved joint_paths.npy or scenario_labels.npy is missing")
    paths = np.load(path_file, mmap_mode="r", allow_pickle=False)
    scenario_labels = np.load(labels_file, mmap_mode="r", allow_pickle=False)
    expected_shape = tuple(int(value) for value in run_log["path_shape"])
    if paths.shape != expected_shape or scenario_labels.shape != (expected_shape[0],):
        raise ValueError("saved path artifacts do not match the shape recorded in run_log.json")

    horizons = [int(value) for value in payload["horizons_sessions"]]
    definitions = _portfolio_definitions(payload)
    metrics, aggregate_risk, conditional_risk = _portfolio_decision_analysis(
        paths, scenario_labels, list(run_log["series_ids"]), horizons, definitions, payload["scenarios"]
    )
    scenario_summary = [
        {
            "scenario_id": str(item["scenario_id"]),
            "probability": float(item["probability"]),
            "paths": int(run_log["scenario_path_counts"][str(item["scenario_id"])]),
        }
        for item in payload["scenarios"]
    ]
    metadata = dict(run_log)
    metadata.update({
        "portfolio_metrics": metrics,
        "portfolio_risk_distributions": aggregate_risk,
        "scenario_portfolio_distributions": conditional_risk,
        "asset_distributions": _asset_distribution_summary(
            paths, list(run_log["series_ids"]), horizons, set(run_log.get("forecasted_series", run_log["series_ids"]))
        ),
        "scenario_asset_distributions": _scenario_asset_distribution_summary(
            paths, scenario_labels, list(run_log["series_ids"]),
            set(run_log.get("forecasted_series", run_log["series_ids"])), horizons, payload["scenarios"]
        ),
        "historical_asset_distributions": run_log.get("historical_asset_distributions", []),
        "dependence_summary": _dependence_summary(paths, list(run_log["series_ids"]), horizons),
        "scenario_summary": scenario_summary,
        "input_limitations": payload.get("empirical_context", {}).get("limitations", []),
    })
    report_path = root / run_log["report_file"]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(_markdown_report(metadata), encoding="utf-8")
    metadata["report_file"] = str(report_path.relative_to(root))
    return metadata
