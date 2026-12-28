"""One-off sensitivity study for the 2026-12-28 BEAR_CORE allocation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

FORECAST_DEFAULT = Path("inputs/probability/ru-macro-2026-12-28-v1.json")
RUN_DIR_DEFAULT = Path("outputs/generator/ru-macro-2026-12-28-v1-generator-v1-20261228")
OUTPUT_DIR_DEFAULT = Path("docs/reports/sensitivity")
BEAR_PROBABILITIES = np.arange(0.15, 0.5001, 0.05)
BEAR_CNY_MEDIANS = np.arange(0.10, 0.3501, 0.05)
BASE_CNY_MEDIANS = np.asarray([-0.05, 0.00, 0.05, 0.07, 0.10], dtype=float)
PORTFOLIO_IDS = ("bear_core", "baseline_25", "current_8_92", "base_core", "bear_pure_fx")


def weighted_quantile(values: np.ndarray, weights: np.ndarray, q: float) -> float:
    values = np.asarray(values, dtype=np.float64)
    weights = np.asarray(weights, dtype=np.float64)
    if values.ndim != 1 or weights.shape != values.shape:
        raise ValueError("weighted_quantile expects matching one-dimensional arrays")
    if not np.isfinite(values).all() or not np.isfinite(weights).all():
        raise ValueError("weighted quantile inputs must be finite")
    if np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError("weights must be non-negative with positive sum")
    order = np.argsort(values, kind="mergesort")
    cumulative = np.cumsum(weights[order], dtype=np.float64)
    index = min(int(np.searchsorted(cumulative, q * cumulative[-1], side="left")), len(values) - 1)
    return float(values[order[index]])


def load_inputs(root: Path, forecast_path: Path, run_dir: Path):
    payload_bytes = forecast_path.read_bytes()
    payload = json.loads(payload_bytes)
    series_ids = [str(x["series_id"]) for x in payload["universe"]]
    horizon = max(int(x) for x in payload["horizons_sessions"])
    if horizon != 240 or "cny_rub" not in series_ids:
        raise ValueError("This one-off study requires cny_rub and a 240-session horizon")
    paths = np.load(run_dir / "joint_paths.npy", mmap_mode="r", allow_pickle=False)
    labels = np.load(run_dir / "scenario_labels.npy", allow_pickle=False)
    if paths.ndim != 3 or paths.shape[1] < horizon or paths.shape[2] != len(series_ids):
        raise ValueError(f"Unexpected joint path shape: {paths.shape}")
    if labels.shape != (paths.shape[0],) or not np.isfinite(paths[:, :horizon, :]).all():
        raise ValueError("Saved path arrays have invalid shape or non-finite values")
    scenario_ids = {str(x["scenario_id"]) for x in payload["scenarios"]}
    if scenario_ids != {"base", "bear", "bull"} or {str(x) for x in np.unique(labels)} != scenario_ids:
        raise ValueError("Expected saved BASE, BEAR and BULL scenario ensembles")

    definitions = {
        str(x["portfolio_id"]).lower(): {str(k): float(v) for k, v in x["weights"].items()}
        for x in payload.get("portfolio_variants", [])
    }
    definitions["baseline_25"] = {
        "mcftr": 0.25, "rgb_itr": 0.25, "cny_rub": 0.25, "gold_rub": 0.25
    }
    missing = [pid for pid in PORTFOLIO_IDS if pid not in definitions]
    if missing:
        raise ValueError(f"Missing portfolio definitions: {missing}")
    for pid, weights in definitions.items():
        if set(weights) - set(series_ids) or not np.isclose(sum(weights.values()), 1.0, atol=1e-8):
            raise ValueError(f"Invalid weights for {pid}")
    digest = hashlib.sha256(payload_bytes).hexdigest()
    counts = {sid: int(np.count_nonzero(labels == sid)) for sid in ("base", "bear", "bull")}
    print(f"Input SHA256: {digest}")
    print(f"Paths: {paths.shape}; scenario counts: {counts}")
    return payload, paths, labels, series_ids, definitions, digest


def shift_for_target_log_median(scenario_paths, cny_index: int, target_log: float, horizon: int) -> float:
    current_log_median = float(np.median(np.sum(
        np.asarray(scenario_paths[:, :horizon, cny_index], dtype=np.float64), axis=1
    )))
    return float(target_log - current_log_median)


def evaluate_scenario(scenario_paths, shift_total_log, series_ids, definitions, horizon):
    values = np.asarray(scenario_paths[:, :horizon, :], dtype=np.float64)
    cny_index = series_ids.index("cny_rub")
    cny_daily = np.expm1(values[:, :, cny_index] + shift_total_log / horizon)
    result = {}
    for pid in PORTFOLIO_IDS:
        weights = definitions[pid]
        daily = np.zeros(values.shape[:2], dtype=np.float64)
        for i, sid in enumerate(series_ids):
            weight = weights.get(sid, 0.0)
            if weight:
                daily += weight * (cny_daily if i == cny_index else np.expm1(values[:, :, i]))
        if not np.isfinite(daily).all() or np.any(daily <= -1):
            raise ValueError(f"Invalid daily returns for {pid}")
        nav = np.cumprod(1.0 + daily, axis=1)
        peaks = np.maximum.accumulate(np.maximum(nav, 1.0), axis=1)
        mdd = np.min(nav / peaks - 1.0, axis=1)
        result[pid] = (nav[:, -1] - 1.0, mdd)
    return result


def summarize(conditional, probabilities, pid):
    terminal, drawdowns, sample_weights = [], [], []
    ev = 0.0
    for sid in ("base", "bear", "bull"):
        ret, mdd = conditional[sid][pid]
        p = probabilities[sid]
        ev += p * float(np.mean(ret))
        terminal.append(ret)
        drawdowns.append(mdd)
        sample_weights.append(np.full(len(ret), p / len(ret), dtype=np.float64))
    ret = np.concatenate(terminal)
    mdd = np.concatenate(drawdowns)
    weights = np.concatenate(sample_weights)
    base_ret, base_mdd = conditional["base"][pid]
    bear_ret, bear_mdd = conditional["bear"][pid]
    return {
        "ev": ev,
        "return_q05": weighted_quantile(ret, weights, 0.05),
        "return_q50": weighted_quantile(ret, weights, 0.50),
        "mdd_q05": weighted_quantile(mdd, weights, 0.05),
        "mdd_q50": weighted_quantile(mdd, weights, 0.50),
        "base_return_q05": float(np.quantile(base_ret, 0.05)),
        "base_mdd_q05": float(np.quantile(base_mdd, 0.05)),
        "bear_return_q05": float(np.quantile(bear_ret, 0.05)),
        "bear_mdd_q05": float(np.quantile(bear_mdd, 0.05)),
    }


def run_study(paths, labels, series_ids, definitions):
    masks = {sid: labels == sid for sid in ("base", "bear", "bull")}
    parts = {sid: paths[mask] for sid, mask in masks.items()}
    if any(len(x) == 0 for x in parts.values()):
        raise ValueError("At least one scenario has no paths")

    # Cache conditional distributions: scenario probabilities only reweight them.
    base_cache = {}
    for target in BASE_CNY_MEDIANS:
        shift = shift_for_target_log_median(parts["base"], series_ids.index("cny_rub"), float(target), 240)
        base_cache[float(target)] = evaluate_scenario(parts["base"], shift, series_ids, definitions, 240)

    bear_cache = {}
    for target in BEAR_CNY_MEDIANS:
        shift = shift_for_target_log_median(parts["bear"], series_ids.index("cny_rub"), float(target), 240)
        bear_cache[float(target)] = evaluate_scenario(parts["bear"], shift, series_ids, definitions, 240)

    bull = evaluate_scenario(parts["bull"], 0.0, series_ids, definitions, 240)
    rows = []
    for base_median in BASE_CNY_MEDIANS:
        for bear_median in BEAR_CNY_MEDIANS:
            conditional = {
                "base": base_cache[float(base_median)],
                "bear": bear_cache[float(bear_median)],
                "bull": bull,
            }
            for bear_p in BEAR_PROBABILITIES:
                remaining = 1.0 - float(bear_p)
                # Preserve the original BASE:BULL ratio of 45:15 = 3:1.
                probs = {"base": remaining * 0.75, "bear": float(bear_p), "bull": remaining * 0.25}
                cell = []
                for pid in PORTFOLIO_IDS:
                    metrics = summarize(conditional, probs, pid)
                    cell.append({
                        "bear_probability": float(bear_p),
                        "base_probability": probs["base"],
                        "bull_probability": probs["bull"],
                        "base_cny_log_median_240": float(base_median),
                        "bear_cny_log_median_240": float(bear_median),
                        "portfolio_id": pid,
                        **metrics,
                        "mdd_q05_within_25pct": metrics["mdd_q05"] >= -0.25,
                    })
                ranked = sorted(cell, key=lambda x: x["ev"], reverse=True)
                winner = ranked[0]["portfolio_id"]
                bear_rank = next(i + 1 for i, row in enumerate(ranked) if row["portfolio_id"] == "bear_core")
                for row in cell:
                    row["ev_winner"] = winner
                    row["bear_core_ev_rank"] = bear_rank
                    rows.append(row)
    return rows


def write_outputs(rows, output_dir: Path, input_sha: str):
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "bear_core_sensitivity_2026-12-28.csv"
    md_path = output_dir / "bear_core_sensitivity_2026-12-28.md"
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    bear_rows = [x for x in rows if x["portfolio_id"] == "bear_core"]
    cells = len(bear_rows)
    wins = sum(x["ev_winner"] == "bear_core" for x in bear_rows)
    risk_pass = sum(bool(x["mdd_q05_within_25pct"]) for x in bear_rows)
    both = sum(x["ev_winner"] == "bear_core" and x["mdd_q05_within_25pct"] for x in bear_rows)
    worst_ev = min(bear_rows, key=lambda x: x["ev"])
    best_ev = max(bear_rows, key=lambda x: x["ev"])
    worst_mdd = min(bear_rows, key=lambda x: x["mdd_q05"])
    lines = [
        "# BEAR_CORE sensitivity analysis", "",
        f"- Input SHA256: {input_sha}",
        f"- Grid cells: {cells}; portfolios per cell: {len(PORTFOLIO_IDS)}",
        "- Horizon: 240 sessions; saved joint paths reused, no path regeneration.",
        "- BEAR probability: 15%–50% in 5pp steps. Remaining probability is split BASE:BULL = 3:1.",
        "- BASE CNY/RUB 240-session cumulative log-return median: −5% to +10%; BEAR: +10% to +35%, in 5pp steps.",
        "- Original input medians are BASE +7% log (about +7.25% simple) and BEAR +30% log (about +34.99% simple).",
        "- BULL CNY/RUB distribution unchanged.",
        "- CNY shifts are constant daily log-return offsets within BASE/BEAR, moving the 240-session cumulative log-return median while preserving path ranks, dispersion and dependence structure.",
        "- Portfolio accounting follows the generator's interim daily-rebalanced convention.",
        "- q05 MDD is the adverse 5th percentile of pathwise maximum drawdown, not terminal-return q05.",
        "- CSV also reports BASE- and BEAR-conditional q05 terminal return and q05 MDD; these are conditional tails, not mixture tails.", "",
        "## BEAR_CORE robustness", "",
        f"- Highest-EV candidate in {wins}/{cells} cells ({wins / cells:.1%}).",
        f"- Aggregate q05 MDD no worse than −25% in {risk_pass}/{cells} cells ({risk_pass / cells:.1%}).",
        f"- Both highest EV and q05 MDD ≥ −25% in {both}/{cells} cells ({both / cells:.1%}).",
        f"- Lowest EV: {worst_ev['ev']:.2%} at BEAR p={worst_ev['bear_probability']:.0%}, BASE CNY log median={worst_ev['base_cny_log_median_240']:.0%}, BEAR CNY log median={worst_ev['bear_cny_log_median_240']:.0%}.",
        f"- Highest EV: {best_ev['ev']:.2%}.",
        f"- Worst q05 MDD: {worst_mdd['mdd_q05']:.2%} at BEAR p={worst_mdd['bear_probability']:.0%}, BASE CNY log median={worst_mdd['base_cny_log_median_240']:.0%}, BEAR CNY log median={worst_mdd['bear_cny_log_median_240']:.0%}.", "",
        "## Interpretation boundary", "",
        "This is a sensitivity analysis of the current generated path ensemble, not a new calibrated forecast. Probability changes reweight existing conditional ensembles. CNY/RUB median changes translate cumulative log-return paths. The study does not create new dependence structures, volatility regimes, structural breaks or path dynamics. It tests robustness to selected assumptions, not all possible worlds.",
        "The CSV contains one row per portfolio per grid cell. Compare EV winner, BEAR_CORE rank and q05 MDD together; highest EV with a breached risk reference is not automatically an acceptable allocation.", ""
    ]
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return csv_path, md_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast", type=Path, default=FORECAST_DEFAULT)
    parser.add_argument("--run-dir", type=Path, default=RUN_DIR_DEFAULT)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR_DEFAULT)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    forecast = args.forecast if args.forecast.is_absolute() else root / args.forecast
    run_dir = args.run_dir if args.run_dir.is_absolute() else root / args.run_dir
    output_dir = args.output_dir if args.output_dir.is_absolute() else root / args.output_dir
    _, paths, labels, series_ids, definitions, input_sha = load_inputs(root, forecast, run_dir)
    rows = run_study(paths, labels, series_ids, definitions)
    csv_path, md_path = write_outputs(rows, output_dir, input_sha)
    print(f"Grid rows: {len(rows)}")
    print(f"CSV: {csv_path.relative_to(root)}")
    print(f"Report: {md_path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
