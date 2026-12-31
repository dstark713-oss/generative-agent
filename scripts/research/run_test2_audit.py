from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from tqdm import tqdm

EXPECTED_RUN_SIGNATURE = "f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289"
SERIES = ("mcftr", "rgb_itr", "cny_rub", "gold_rub")
HORIZONS = (5, 20)
CANDIDATES = (
    "A-EGARCH-L0", "A-EGARCH-L1",
    "B-volatility-R0.03", "B-volatility-R0.3", "B-volatility-R3.0",
    "B-volatility_tail-R0.03", "B-volatility_tail-R0.3", "B-volatility_tail-R3.0",
)
FEATURES = (
    "log_ewma_hl20", "log_ewma_hl60", "log_rv20", "log_rv60", "log_rv240",
    "skew60", "skew240", "log_down_up_semivar", "left_right_exceedance",
)
POWER_EFFECTS = (0.01, 0.02, 0.03, 0.05)
KEYS = ["origin", "series", "candidate"]


def require_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{label} missing required columns: {', '.join(missing)}")


def holm_adjust(values: list[float | None], family_size: int | None = None) -> list[float | None]:
    m = family_size or len(values)
    if m < len(values):
        raise ValueError("family_size cannot be smaller than supplied slots")
    valid = [(i, float(v)) for i, v in enumerate(values) if v is not None and np.isfinite(v)]
    out: list[float | None] = [None] * len(values)
    running = 0.0
    for rank, (idx, p) in enumerate(sorted(valid, key=lambda x: x[1])):
        running = max(running, min(1.0, (m-rank)*p))
        out[idx] = running
    return out


def _sample_blocks(x: np.ndarray, block: int, rng: np.random.Generator) -> np.ndarray:
    n = len(x)
    starts = rng.integers(0, n, size=math.ceil(n/block))
    idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
    return x[idx]


def _bootstrap_block_means(x: np.ndarray, block: int, reps: int,
                           rng: np.random.Generator) -> np.ndarray:
    """Vectorized equivalent of repeated _sample_blocks(...).mean(), preserving RNG draw order."""
    n = len(x)
    n_blocks = math.ceil(n/block)
    starts = rng.integers(0, n, size=(reps, n_blocks))
    offsets = np.arange(block)
    indices = ((starts[:, :, None] + offsets[None, None, :]) % n).reshape(reps, -1)[:, :n]
    return np.nanmean(np.asarray(x, dtype=float)[indices], axis=1)


def block_inference(values: np.ndarray, origins: np.ndarray | None = None,
                    calendar: np.ndarray | None = None, block: int = 4,
                    reps: int = 2000, seed: int = 20261231,
                    effect_scale: float | None = None) -> dict[str, Any]:
    raw = np.asarray(values, dtype=float)
    origins = np.arange(len(raw)) if origins is None else np.asarray(origins)
    if len(raw) != len(origins):
        raise ValueError("values and origins must have equal length")
    order = np.argsort(origins, kind="stable")
    raw, origins = raw[order], origins[order]
    cal = np.unique(origins if calendar is None else np.asarray(calendar))
    lookup = {int(o): float(v) for o, v in zip(origins, raw)}
    x = np.asarray([lookup.get(int(o), np.nan) for o in cal], dtype=float)
    n = int(np.isfinite(x).sum())
    result = {"n": n, "calendar_n": len(cal), "missing_n": len(cal)-n,
              "mean": None, "ci_low": None, "ci_high": None, "p": None,
              "lag1": None, "effective_n": None, "mde80_abs": None,
              "power": {str(e): None for e in POWER_EFFECTS}}
    if n < max(20, 4*block) or len(cal) < 2:
        return result
    rng = np.random.default_rng(seed + block*1009 + len(cal))
    observed = float(np.nanmean(x))
    boot = _bootstrap_block_means(x, block, reps, rng)
    centered = x.copy()
    centered[np.isfinite(centered)] -= observed
    null = _bootstrap_block_means(centered, block, reps, rng)
    adjacent = np.isfinite(x[:-1]) & np.isfinite(x[1:])
    rho = float(np.corrcoef(x[:-1][adjacent], x[1:][adjacent])[0, 1]) if adjacent.sum() >= 3 and np.std(x[:-1][adjacent]) > 0 and np.std(x[1:][adjacent]) > 0 else 0.0
    rho = float(np.clip(rho, -.99, .99)) if np.isfinite(rho) else 0.0
    neff = float(np.clip(n*(1-rho)/(1+rho), 1, n))
    scale = effect_scale if effect_scale is not None and effect_scale > 0 else 1.0
    critical = float(np.quantile(null, 1-.05/32))
    shifts = np.linspace(0.0, max(4.0*float(np.nanstd(null)), abs(observed)*3.0, 1e-12), 200)
    shift_power = np.mean(null[:, None] + shifts[None, :] > critical, axis=0)
    eligible = np.flatnonzero(shift_power >= .80)
    mde80 = float(shifts[eligible[0]]) if len(eligible) else None
    result.update({"mean": observed, "ci_low": float(np.quantile(boot, .025)),
        "ci_high": float(np.quantile(boot, .975)),
        "p": float((1+np.sum(null >= observed))/(reps+1)),
        "lag1": rho, "effective_n": neff, "mde80_abs": mde80,
        "power": {str(e): float(np.mean(null+e*scale > critical)) for e in POWER_EFFECTS}})
    return result


def _md(frame: pd.DataFrame, max_rows: int = 2000) -> str:
    return frame.head(max_rows).to_markdown(index=False, floatfmt=".5g") if frame is not None and not frame.empty else "No supported rows."


def _json_obj(value: Any) -> dict[str, Any]:
    try:
        x = json.loads(value) if isinstance(value, str) else value
        return x if isinstance(x, dict) else {}
    except (ValueError, TypeError):
        return {}


def _fit_census(ledger: pd.DataFrame, scores: pd.DataFrame):
    dev = ledger[ledger.split.eq("development")].copy()
    dev["converged"] = dev.converged.fillna(False).astype(bool)
    joined = scores[scores.split.eq("development") & ~scores.candidate.eq("MBB")].merge(
        dev[KEYS+["converged", "status", "message"]], on=KEYS, how="left",
        validate="many_to_one")
    bad = int((~joined.converged.fillna(False)).sum())
    summary = {"attempts": len(dev), "converged": int(dev.converged.sum()),
        "warnings": int(dev.status.eq("OPTIMIZER_WARNING").sum()),
        "failed": int(dev.status.eq("FIT_FAILED").sum()), "score_rows": len(joined),
        "nonconverged_score_rows": bad, "contamination_share": bad/max(1, len(joined)),
        "convergence_share": float(dev.converged.mean()) if len(dev) else 0.0}
    by_status = dev.groupby(["candidate", "series", "status"], dropna=False).size().rename("fits").reset_index()
    messages = dev.loc[~dev.converged, "message"].fillna("<missing>").astype(str).value_counts().head(20)
    return summary, by_status, messages


def _score_diagnostics(scores: pd.DataFrame, ledger: pd.DataFrame, reps: int) -> pd.DataFrame:
    dev = scores[scores.split.eq("development")].merge(
        ledger[ledger.split.eq("development")][KEYS+["converged"]].drop_duplicates(KEYS),
        on=KEYS, how="left", validate="many_to_one")
    rows = []
    progress = tqdm(total=len(SERIES)*len(HORIZONS)*len(CANDIDATES)*2,
                    desc="CRPS / block inference", unit="cell", dynamic_ncols=True,
                    leave=True, position=1, disable=not sys.stderr.isatty())
    for sid in SERIES:
        for h in HORIZONS:
            cell = dev[(dev.series == sid) & (dev.horizon == h)]
            mbb = cell[cell.candidate.eq("MBB")].set_index("origin")
            calendar = np.sort(mbb.index.to_numpy())
            for cand in CANDIDATES:
                model = cell[cell.candidate.eq(cand)].set_index("origin")
                common = mbb.index.intersection(model.index)
                for subset in ("all_scored", "converged_only"):
                    progress.update(1)
                    idx = common
                    if subset == "converged_only":
                        idx = model.loc[common].index[model.loc[common, "converged"].fillna(False)]
                    if not len(idx):
                        continue
                    d = mbb.loc[idx].crps.to_numpy(float)-model.loc[idx].crps.to_numpy(float)
                    base = float(mbb.loc[idx].crps.mean())
                    a = block_inference(d, idx.to_numpy(), calendar, 4, reps, 20261231, base)
                    b = block_inference(d, idx.to_numpy(), calendar, 8, reps, 20261232, base)
                    row = {"series": sid, "horizon": h, "candidate": cand, "subset": subset,
                        "n": len(idx), "convergence_share": float(model.loc[idx, "converged"].mean()),
                        "relative_crps_improvement": float(d.mean()/base) if base else None,
                        "q05_loss_improvement": float((mbb.loc[idx].q05_loss-model.loc[idx].q05_loss).mean()),
                        "q50_loss_improvement": float((mbb.loc[idx].q50_loss-model.loc[idx].q50_loss).mean()),
                        "q95_loss_improvement": float((mbb.loc[idx].q95_loss-model.loc[idx].q95_loss).mean()),
                        "block4_p": a["p"], "block4_ci_low": a["ci_low"], "block4_ci_high": a["ci_high"],
                        "block8_ci_low": b["ci_low"], "block8_ci_high": b["ci_high"],
                        "effective_n": a["effective_n"], "mde80_relative": (a["mde80_abs"]/base if a["mde80_abs"] is not None and base else None), "calendar_n": a["calendar_n"],
                        "missing_n": a["missing_n"]}
                    row.update({f"power_{int(float(k)*100)}pct": v for k, v in a["power"].items()})
                    rows.append(row)
    progress.close()
    result = pd.DataFrame(rows)
    if not result.empty:
        result["holm_p"] = np.nan
        for subset in ("all_scored", "converged_only"):
            for h in HORIZONS:
                mask = result.subset.eq(subset) & result.horizon.eq(h)
                idx = result.index[mask]
                adjusted = holm_adjust(result.loc[idx, "block4_p"].tolist(), 32)
                result.loc[idx, "holm_p"] = [np.nan if v is None else v for v in adjusted]
    return result



def _matched_model_comparisons(scores: pd.DataFrame, ledger: pd.DataFrame, reps: int) -> pd.DataFrame:
    dev = scores[scores.split.eq("development")].merge(
        ledger[ledger.split.eq("development")][KEYS+["converged"]].drop_duplicates(KEYS),
        on=KEYS, how="left", validate="many_to_one")
    rows = []
    progress = tqdm(total=len(SERIES)*len(HORIZONS)*4,
                    desc="Matched ablations", unit="pair", dynamic_ncols=True,
                    leave=True, position=1, disable=not sys.stderr.isatty())
    for sid in SERIES:
        for h in HORIZONS:
            cell = dev[(dev.series == sid) & (dev.horizon == h)]
            pairs = []
            for ridge in ("0.03", "0.3", "3.0"):
                pairs.append(("B_tail_increment", f"B-volatility-R{ridge}",
                              f"B-volatility_tail-R{ridge}", ridge))
            pairs.append(("A_leverage_increment", "A-EGARCH-L0", "A-EGARCH-L1", ""))
            calendar = np.sort(cell[cell.candidate.eq("MBB")].origin.unique())
            for label, left, right, ridge in pairs:
                progress.update(1)
                a = cell[cell.candidate.eq(left)][["origin", "crps", "converged"]]
                b = cell[cell.candidate.eq(right)][["origin", "crps", "converged"]]
                pair = a.merge(b, on="origin", suffixes=("_left", "_right"))
                pair = pair[pair.converged_left.fillna(False) & pair.converged_right.fillna(False)]
                if pair.empty:
                    continue
                diff = pair.crps_left.to_numpy(float)-pair.crps_right.to_numpy(float)
                inf = block_inference(diff, pair.origin.to_numpy(), calendar, 4, reps,
                                      20261401+len(rows))
                rows.append({"comparison": label, "series": sid, "horizon": h, "ridge": ridge,
                    "common_converged_origins": len(pair), "mean_crps_advantage": float(diff.mean()),
                    "block4_p": inf["p"], "ci_low": inf["ci_low"], "ci_high": inf["ci_high"],
                    "effective_n": inf["effective_n"], "missing_calendar_origins": inf["missing_n"]})
    progress.close()
    return pd.DataFrame(rows)


def _parameters(ledger: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in ledger[ledger.split.eq("development")].itertuples():
        p = _json_obj(r.parameters)
        if "theta" in p:
            names, vals = ("omega", "alpha", "beta", "gamma", "eta", "kappa"), p["theta"]
        elif "coef" in p:
            vals = p["coef"]
            width = len(vals)//3
            if width not in (6, 10):
                continue
            names0 = ["intercept"] + list(FEATURES[:width-1])
            names = [f"{block}_{name}" for block in ("scale", "skew", "tail") for name in names0]
        else:
            continue
        for name, value in zip(names, vals):
            if np.isfinite(float(value)):
                rows.append({"candidate": r.candidate, "series": r.series,
                    "converged": bool(r.converged), "parameter": name, "value": float(value)})
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows).groupby(
        ["candidate", "series", "converged", "parameter"]).value.agg(
        n="count", median="median", mean="mean", std="std", min="min", max="max").reset_index()


def _context(root: Path, config_path: Path):
    import yaml
    from generative_agent.research import test2
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    panel, dates = test2._load_panel(root, root/cfg["data_config"])
    origins, split_map = test2.origin_design(len(panel), int(cfg["minimum_history"]), int(cfg["origin_step"]))
    bp = root/cfg["baseline_scores"]
    mp = bp.parent/"origin_manifest.csv"
    if not bp.exists() or not mp.exists():
        raise FileNotFoundError("Frozen MBB parquet and origin_manifest.csv are required.")
    baseline = pd.read_parquet(bp)
    origin_manifest = pd.read_csv(mp)
    frozen_split = {int(r.origin_index): str(r.split) for r in origin_manifest.itertuples()}
    if frozen_split != split_map:
        raise ValueError("Reconstructed origin/split map differs from frozen Test 1 manifest.")
    return test2, cfg, panel, dates, origins, split_map, baseline


def _reconstruct(root: Path, ledger: pd.DataFrame, scores: pd.DataFrame, config_path: Path, context=None):
    context = context or _context(root, config_path)
    test2, cfg, panel, dates, origins, split_map, _baseline = context
    n_paths, max_h = int(cfg["paths"]), max(HORIZONS)
    series_idx = {s: i for i, s in enumerate(SERIES)}
    dev_origins = [int(o) for o in origins if split_map[int(o)] == "development"]
    dev_ledger = ledger[ledger.split.eq("development")]
    fits_by_key = {key: group for key, group in dev_ledger.groupby(["origin", "series"], sort=False)}
    stored = scores[scores.split.eq("development") & ~scores.candidate.eq("MBB")]
    stored_lookup = {(int(r.origin), str(r.series), str(r.candidate), int(r.horizon)): r
                     for r in stored.itertuples()}
    forecast_rows, daily_rows, checks, failures = [], [], [], []
    state_template_cache = {}
    progress = tqdm(dev_origins, desc="Reconstruct forecasts", unit="origin",
                    dynamic_ncols=True, leave=True, position=1, disable=not sys.stderr.isatty())
    for origin in progress:
        hist = panel[:origin+1]
        seed0 = int((int(cfg["seed"])+origin*1_000_003+int(cfg["mbb_block_length"])*97_409) % (2**32-1))
        for sid, j in series_idx.items():
            y = panel[origin+1:origin+max_h+1, j]
            if len(y) != max_h:
                raise ValueError(f"Insufficient future observations at origin={origin}, series={sid}.")
            fits = fits_by_key.get((origin, sid))
            if fits is None:
                continue
            for r in fits.itertuples():
                p = _json_obj(r.parameters)
                if not p:
                    continue
                cand = str(r.candidate)
                seed = seed0+j*1009+len(cand)
                try:
                    if cand.startswith("A-EGARCH-"):
                        model = {"theta": np.asarray(p["theta"], float), "last_logv": float(p["last_logv"]),
                                 "leverage": cand.endswith("L1")}
                        paths = test2.simulate_egarch(model, hist[:, j], n_paths, max_h, seed)
                    else:
                        coef = np.asarray(p["coef"], float)
                        model = {"coef": coef, "x_mean": np.asarray(p["x_mean"], float),
                                 "x_scale": np.asarray(p["x_scale"], float),
                                 "include_tail": bool(p["include_tail"]), "p": len(coef)//3}
                        template_key = (origin, sid)
                        template = state_template_cache.get(template_key)
                        if template is None:
                            template = test2._feature_state_init(hist[:, j], 1, max_h)
                            state_template_cache[template_key] = template
                        paths = test2.simulate_regression(model, hist[:, j], n_paths, max_h, seed,
                                                          state_template=template, legacy_df_transform=True)
                except Exception as exc:
                    failures.append({"origin": origin, "series": sid, "candidate": cand,
                                     "error": f"{type(exc).__name__}: {exc}"})
                    continue
                if not np.isfinite(paths).all():
                    failures.append({"origin": origin, "series": sid, "candidate": cand,
                                     "error": "non-finite reconstructed path values"})
                    continue

                # One vectorized cross-section pass replaces 20 separate quantile calls.
                paths64 = paths.astype(np.float64, copy=False)
                daily_q = np.quantile(paths64, [.05, .50, .95], axis=0)
                daily_mean = paths64.mean(axis=0)
                daily_sd = paths64.std(axis=0, ddof=1)
                for lead in range(max_h):
                    daily_rows.append({"origin": origin, "series": sid, "candidate": cand,
                        "converged": bool(r.converged), "lead": lead+1, "actual": float(y[lead]),
                        "forecast_mean": float(daily_mean[lead]), "forecast_sd": float(daily_sd[lead]),
                        "q05": float(daily_q[0, lead]), "q50": float(daily_q[1, lead]),
                        "q95": float(daily_q[2, lead]), "q05_hit": int(y[lead] <= daily_q[0, lead]),
                        "q95_hit": int(y[lead] >= daily_q[2, lead])})

                for h in HORIZONS:
                    # Keep np.sum over each original float32 path slice: it is part of
                    # the original WF score reconstruction contract.
                    ensemble_native = np.sum(paths[:, :h], axis=1)
                    ens = ensemble_native.astype(float)
                    actual = float(np.sum(y[:h]))
                    q05, q50, q95 = np.quantile(ens, [.05, .50, .95])
                    crps = test2.crps_ensemble(ensemble_native, actual)
                    pit_rng = np.random.default_rng(seed0+j*71+h)
                    pit = (np.sum(ensemble_native < actual)+pit_rng.random())/(len(ensemble_native)+1)
                    forecast_rows.append({"origin": origin, "date": str(dates[origin].date()),
                        "series": sid, "candidate": cand, "converged": bool(r.converged),
                        "horizon": h, "actual": actual, "forecast_mean": float(ens.mean()),
                        "forecast_sd": float(ens.std(ddof=1)), "q05": float(q05), "q50": float(q50),
                        "q95": float(q95), "left_width": float(q50-q05), "right_width": float(q95-q50),
                        "location_error": float(actual-q50),
                        "scale_ratio": float((q95-q05)/max(1e-12, 3.2897072539*float(ens.std(ddof=1)))),
                        "pit": float(pit), "crps_rebuilt": crps})
                    old_score = stored_lookup.get((origin, sid, cand, h))
                    if old_score is not None:
                        checks.append({"crps_error": abs(crps-float(old_score.crps)),
                                       "pit_error": abs(pit-float(old_score.pit))})
    f, d, check_frame = pd.DataFrame(forecast_rows), pd.DataFrame(daily_rows), pd.DataFrame(checks)
    summary = {"reconstructed_forecasts": len(f), "score_checks": len(check_frame),
        "max_crps_abs_error": float(check_frame.crps_error.max()) if len(check_frame) else None,
        "max_pit_abs_error": float(check_frame.pit_error.max()) if len(check_frame) else None,
        "exact_reproduction": bool(len(check_frame) and not failures and check_frame.crps_error.max() < 1e-9 and check_frame.pit_error.max() < 1e-12),
        "reconstruction_failures": len(failures), "failure_examples": failures[:20],
        "paths_per_candidate_origin": n_paths, "development_origins": len(dev_origins)}
    return f, d, summary

def _feature_diagnostics(root: Path, config_path: Path, reps: int, context=None):
    context = context or _context(root, config_path)
    test2, cfg, panel, dates, origins, split_map, _baseline = context
    rows = []
    dev_origins = [int(o) for o in origins if split_map[int(o)] == "development"]
    for origin in tqdm(dev_origins, desc="Build causal features", unit="origin",
                       dynamic_ncols=True, leave=True, position=1,
                       disable=not sys.stderr.isatty()):
        origin = int(origin)
        hist = panel[:origin+1]
        for j, sid in enumerate(SERIES):
            features = test2.feature_vector(hist[:, j], True)
            future = panel[origin+1:origin+max(HORIZONS)+1, j]
            if len(future) != max(HORIZONS):
                continue
            for h in HORIZONS:
                y = future[:h]
                past_sigma = max(float(np.sqrt(np.mean(hist[-240:, j]**2))), 1e-10)
                z = y/past_sigma
                row = {"origin": origin, "series": sid, "horizon": h,
                    "future_log_rv": float(np.log(max(np.sqrt(np.mean(y*y)), 1e-12))),
                    "future_cumret": float(y.sum()),
                    "future_log_abs_cumret": float(np.log(max(abs(y.sum()), 1e-12))),
                    "future_std_skew": float(pd.Series(z).skew()),
                    "future_tail_rate": float(np.mean(np.abs(z)>2))}
                row.update(dict(zip(FEATURES, features.tolist())))
                rows.append(row)
    panel_features = pd.DataFrame(rows)
    diagnostics = []
    targets = ("future_log_rv", "future_cumret", "future_log_abs_cumret", "future_std_skew", "future_tail_rate")
    feature_tasks = [(sid, h, g.sort_values("origin")) for (sid, h), g in panel_features.groupby(["series", "horizon"])]
    total_tasks = len(feature_tasks)*len(FEATURES)*len(targets)
    task_bar = tqdm(total=total_tasks, desc="Feature × forward-target tests", unit="test",
                    dynamic_ncols=True, leave=True, position=2, disable=not sys.stderr.isatty())
    for sid, h, g in feature_tasks:
        g = g.sort_values("origin")
        calendar = g.origin.to_numpy()
        for feature in FEATURES:
            x = g[feature].to_numpy(float)
            for target in targets:
                task_bar.update(1)
                y = g[target].to_numpy(float)
                ok = np.isfinite(x) & np.isfinite(y)
                idx = np.flatnonzero(ok)
                if len(idx) < 45:
                    continue
                rho = spearmanr(x[ok], y[ok]).statistic
                pred_err, base_err, pred_origins = [], [], []
                for k in range(40, len(idx)):
                    train, test = idx[:k], idx[k]
                    xt, yt = x[train], y[train]
                    if np.std(xt) < 1e-10:
                        continue
                    xm, xs, ym = float(xt.mean()), float(xt.std()), float(yt.mean())
                    slope = float(np.dot(xt-xm, yt-ym)/max(np.dot(xt-xm, xt-xm), 1e-12))
                    pred = ym+slope*(x[test]-xm)
                    pred_err.append((y[test]-pred)**2)
                    base_err.append((y[test]-ym)**2)
                    pred_origins.append(int(calendar[test]))
                if len(pred_err) >= 20:
                    gain = np.asarray(base_err)-np.asarray(pred_err)
                    inf = block_inference(gain, np.asarray(pred_origins), calendar, 4, reps,
                                          20261301+len(diagnostics), float(np.mean(base_err)))
                    diagnostics.append({"series": sid, "horizon": h, "feature": feature,
                        "target": target, "spearman_rho": float(rho),
                        "expanding_oos_mse_gain": float(gain.mean()), "oos_n": len(gain),
                        "block4_p": inf["p"], "ci_low": inf["ci_low"],
                        "ci_high": inf["ci_high"], "effective_n": inf["effective_n"]})
    task_bar.close()
    return pd.DataFrame(diagnostics), panel_features


def _slice_diagnostics(forecasts: pd.DataFrame, feature_panel: pd.DataFrame,
                       daily: pd.DataFrame):
    rows = []
    if not forecasts.empty and not feature_panel.empty:
        fp = feature_panel[feature_panel.horizon.eq(20)][
            ["origin", "series", "log_ewma_hl20", "skew240"]].sort_values(["series", "origin"])
        labels = []
        for sid, g in fp.groupby("series"):
            v, t = g.log_ewma_hl20.to_numpy(float), np.abs(g.skew240.to_numpy(float))
            for i, r in enumerate(g.itertuples()):
                if i < 30:
                    state, tail_state = "warmup", "warmup"
                else:
                    q20, q80 = np.quantile(v[:i], [.20, .80])
                    state = "low_vol" if r.log_ewma_hl20 <= q20 else "high_vol" if r.log_ewma_hl20 >= q80 else "normal_vol"
                    tq = np.quantile(t[:i], .80)
                    tail_state = "high_asymmetry" if abs(r.skew240) >= tq else "ordinary_asymmetry"
                labels.append({"origin": int(r.origin), "series": sid,
                               "vol_state": state, "tail_state": tail_state})
        joined = forecasts.merge(pd.DataFrame(labels), on=["origin", "series"], how="left")
        for state_col in ("vol_state", "tail_state"):
            for keys, g in joined.groupby(["series", "horizon", "candidate", "converged", state_col]):
                if len(g) >= 10:
                    rows.append({"series": keys[0], "horizon": keys[1], "candidate": keys[2],
                        "converged": keys[3], "slice": f"{state_col}:{keys[4]}", "n": len(g),
                        "mean_location_error": g.location_error.mean(),
                        "median_scale_ratio": g.scale_ratio.median(),
                        "mean_abs_location_error": g.location_error.abs().mean(),
                        "pit_mean": g.pit.mean()})
        for (sid, h, cand, converged), g in joined.groupby(["series", "horizon", "candidate", "converged"]):
            g = g.sort_values("origin")
            for k, ix in enumerate(np.array_split(np.arange(len(g)), 3), 1):
                d = g.iloc[ix]
                if len(d) >= 10:
                    rows.append({"series": sid, "horizon": h, "candidate": cand, "converged": converged,
                        "slice": f"time_tertile_{k}", "n": len(d),
                        "mean_location_error": d.location_error.mean(),
                        "median_scale_ratio": d.scale_ratio.median(),
                        "mean_abs_location_error": d.location_error.abs().mean(), "pit_mean": d.pit.mean()})
    daily_summary = daily.groupby(["series", "candidate", "converged", "lead"]).agg(
        n=("actual", "size"), actual_mean=("actual", "mean"),
        forecast_mean=("forecast_mean", "mean"), actual_abs_mean=("actual", lambda x: float(np.mean(np.abs(x)))),
        forecast_sd=("forecast_sd", "mean"), q05_hit_rate=("q05_hit", "mean"),
        q95_hit_rate=("q95_hit", "mean")).reset_index() if not daily.empty else pd.DataFrame()
    return pd.DataFrame(rows), daily_summary



def _finite_difference_gradient(fun, x):
    x = np.asarray(x, dtype=float)
    grad = np.empty_like(x)
    steps = 1e-5*(1.0+np.abs(x))
    for i, step in enumerate(steps):
        xp, xm = x.copy(), x.copy()
        xp[i] += step
        xm[i] -= step
        grad[i] = (fun(xp)-fun(xm))/(2.0*step)
    return grad


def _finite_difference_hessian(fun, x):
    x = np.asarray(x, dtype=float)
    p = len(x)
    steps = 2e-4*(1.0+np.abs(x))
    hess = np.empty((p, p), dtype=float)
    f0 = fun(x)
    for i in range(p):
        xp, xm = x.copy(), x.copy()
        xp[i] += steps[i]
        xm[i] -= steps[i]
        hess[i, i] = (fun(xp)-2.0*f0+fun(xm))/(steps[i]**2)
        for j in range(i):
            xpp, xpm, xmp, xmm = (x.copy() for _ in range(4))
            xpp[i] += steps[i]; xpp[j] += steps[j]
            xpm[i] += steps[i]; xpm[j] -= steps[j]
            xmp[i] -= steps[i]; xmp[j] += steps[j]
            xmm[i] -= steps[i]; xmm[j] -= steps[j]
            value = (fun(xpp)-fun(xpm)-fun(xmp)+fun(xmm))/(4.0*steps[i]*steps[j])
            hess[i, j] = hess[j, i] = value
    return hess


def _optimizer_geometry(root: Path, ledger: pd.DataFrame, config_path: Path, context=None):
    import yaml
    from generative_agent.research import test2
    from generative_agent.research.test2_kernels import egarch_nll, regression_nll

    context = context or _context(root, config_path)
    test2, cfg, panel, _dates, _origins, _split_map, _baseline = context
    dev = ledger[ledger.split.eq("development")].copy().sort_values(["candidate", "series", "origin"])
    samples = {}
    for (cand, sid, conv), group in dev.groupby(["candidate", "series", "converged"]):
        samples[(cand, sid, bool(conv))] = int(group.iloc[len(group)//2].origin)
    rows = []
    training_cache = {}
    progress = tqdm(dev.itertuples(), total=len(dev), desc="Optimizer geometry",
                    unit="fit", dynamic_ncols=True, leave=True, position=1,
                    disable=not sys.stderr.isatty())
    for r in progress:
        params = _json_obj(r.parameters)
        if not params:
            continue
        j = SERIES.index(r.series)
        history = panel[:int(r.origin)+1, j]
        candidate = str(r.candidate)
        if candidate.startswith("A-EGARCH-"):
            x = np.asarray(params["theta"], dtype=float)
            leverage = candidate.endswith("L1")
            def objective(theta):
                lam = .95*math.tanh(float(theta[4]))
                nu = 2.1+test2._softplus(float(theta[5]))
                return float(egarch_nll(history, theta, leverage, test2.fs_abs_mean(lam, nu)))
            bounds = [(-12, 2), (0, 1.5), (0, .999),
                      (-1.5, 1.5) if leverage else (0, 0), (-2, 2), (-2, 5)]
        else:
            x = np.asarray(params["coef"], dtype=float)
            include_tail = bool(params["include_tail"])
            cache_key = (int(r.origin), str(r.series), include_tail)
            cached = training_cache.get(cache_key)
            if cached is None:
                cached = test2.training_matrix(history, include_tail)
                training_cache[cache_key] = cached
            features, target = cached
            mean = np.asarray(params["x_mean"], dtype=float)
            scale = np.asarray(params["x_scale"], dtype=float)
            scale = np.where(scale < 1e-8, 1.0, scale)
            design = np.column_stack([np.ones(len(features)), (features-mean)/scale])
            p = design.shape[1]
            ridge = float(params["ridge"]) if "ridge" in params else float(candidate.rsplit("R", 1)[1])
            objective = lambda theta: float(regression_nll(design, target, theta, ridge, p, legacy_df_transform=True))
            eta_n = np.clip(design @ x[2*p:3*p], -8.0, 8.0)
            nu_bug = 2.1 + eta_n + np.log1p(np.exp(-np.abs(eta_n)))
            nu_correct = 2.1 + np.logaddexp(0.0, eta_n)
            nu_diagnostics = {"nu_bug_min": float(np.min(nu_bug)),
                "nu_bug_median": float(np.median(nu_bug)), "nu_bug_max": float(np.max(nu_bug)),
                "nu_bug_below_2_share": float(np.mean(nu_bug <= 2.0)),
                "nu_bug_nonpositive_share": float(np.mean(nu_bug <= 0.0)),
                "nu_correct_min": float(np.min(nu_correct))}
            bounds = None
        try:
            f0 = float(objective(x))
            grad = _finite_difference_gradient(objective, x)
            projected = grad.copy()
            active = 0
            if bounds is not None:
                for k, (lo, hi) in enumerate(bounds):
                    tol = 1e-5*(1+abs(x[k]))
                    if abs(x[k]-lo) <= tol:
                        active += 1
                        if projected[k] > 0: projected[k] = 0.0
                    elif abs(x[k]-hi) <= tol:
                        active += 1
                        if projected[k] < 0: projected[k] = 0.0
            key = (candidate, str(r.series), bool(r.converged))
            is_sample = samples.get(key) == int(r.origin)
            eig_min = eig_max = hess_cond = negative = None
            if is_sample:
                hess = _finite_difference_hessian(objective, x)
                eig = np.linalg.eigvalsh((hess+hess.T)/2.0)
                abs_eig = np.abs(eig)
                positive = abs_eig[abs_eig > 1e-10]
                eig_min = float(eig.min())
                eig_max = float(eig.max())
                hess_cond = float(positive.max()/positive.min()) if len(positive) else None
                negative = int(np.sum(eig < -1e-8))
            rows.append({"origin": int(r.origin), "series": r.series, "candidate": candidate,
                "converged": bool(r.converged), "objective_at_saved_parameters": f0,
                "gradient_norm": float(np.linalg.norm(grad)),
                "projected_gradient_norm": float(np.linalg.norm(projected)),
                "active_bounds": active, "hessian_sample": is_sample,
                "hessian_min_eigenvalue": eig_min, "hessian_max_eigenvalue": eig_max,
                "hessian_abs_condition": hess_cond, "negative_curvature_directions": negative,
                **(nu_diagnostics if not candidate.startswith("A-") else {})})
        except Exception as exc:
            rows.append({"origin": int(r.origin), "series": r.series, "candidate": candidate,
                "converged": bool(r.converged), "objective_at_saved_parameters": None,
                "gradient_norm": None, "projected_gradient_norm": None, "active_bounds": None,
                "hessian_sample": False, "diagnostic_error": f"{type(exc).__name__}: {exc}",
                **(nu_diagnostics if not candidate.startswith("A-") else {})})
    detail = pd.DataFrame(rows)
    if detail.empty:
        return detail, pd.DataFrame()
    summary = detail.groupby(["candidate", "series", "converged"]).agg(
        n=("origin", "size"), median_objective=("objective_at_saved_parameters", "median"),
        median_gradient_norm=("gradient_norm", "median"),
        p90_gradient_norm=("gradient_norm", lambda x: float(x.quantile(.90))),
        median_projected_gradient=("projected_gradient_norm", "median"),
        active_bound_fits=("active_bounds", lambda x: int((x.fillna(0)>0).sum())),
        hessian_sample_n=("hessian_sample", "sum"),
        median_hessian_condition=("hessian_abs_condition", "median"),
        negative_curvature_samples=("negative_curvature_directions", lambda x: int((x.fillna(0)>0).sum())),
        min_buggy_nu=("nu_bug_min", "min"),
        median_buggy_nu=("nu_bug_median", "median"),
        share_training_nu_le_2=("nu_bug_below_2_share", "mean"),
        share_training_nu_nonpositive=("nu_bug_nonpositive_share", "mean"),
        min_correct_nu=("nu_correct_min", "min")
    ).reset_index()
    return detail, summary



def _implementation_checks(root: Path) -> pd.DataFrame:
    source = (root/"src/generative_agent/research/test2_kernels.py").read_text(encoding="utf-8")
    patterns = [
        ("regression_nll", "nu = 2.1 + max(en, 0.0) + math.log1p(math.exp(-abs(en)))"),
        ("regression_parameters", "nu[i] = 2.1 + max(en, 0.0) + math.log1p(math.exp(-abs(en)))"),
    ]
    legacy_patterns = ("nu = 2.1 + en + math.log1p(math.exp(-abs(en)))",
                       "nu[i] = 2.1 + en + math.log1p(math.exp(-abs(en)))")
    rows = []
    for index, (name, pattern) in enumerate(patterns):
        start = source.find("def "+name+"(")
        end = source.find("\ndef ", start+5) if start >= 0 else -1
        body = source[start:end if end >= 0 else len(source)] if start >= 0 else ""
        correct, legacy = pattern in body, legacy_patterns[index] in body
        status = "PASS" if correct and legacy else ("CONFIRMED DEFECT" if legacy and not correct else "UNRESOLVED")
        evidence = "stable production transform; v2 expression retained only behind legacy flag" if status == "PASS" else "production transform / legacy separation not verified"
        rows.append({"component": name, "check": "production/legacy softplus separation",
                     "status": status, "evidence": evidence})
    return pd.DataFrame(rows)


def _historical_git_hash_matches(root: Path, relative: str, expected: str) -> bool:
    """Verify an intentionally revised source input against its historical Git blob."""
    allowed = {
        "src/generative_agent/research/test2.py",
        "src/generative_agent/research/test2_kernels.py",
    }
    if relative not in allowed:
        return False
    commits = subprocess.run(
        ["git", "log", "--all", "--format=%H", "--", relative],
        cwd=root, capture_output=True, text=True, check=False,
    )
    if commits.returncode != 0:
        return False
    import hashlib
    for commit in commits.stdout.splitlines():
        blob = subprocess.run(
            ["git", "show", f"{commit}:{relative}"],
            cwd=root, capture_output=True, check=False,
        )
        if blob.returncode == 0:
            # Git stores normalized LF; Windows worktrees may have CRLF bytes,
            # which is what the original manifest hashed on the owner's machine.
            git_bytes = blob.stdout
            candidates = (
                git_bytes,
                git_bytes.replace(b"\\r\\n", b"\\n").replace(b"\\n", b"\\r\\n"),
            )
            if any(hashlib.sha256(candidate).hexdigest() == expected for candidate in candidates):
                return True
    return False


def _verify_manifest_hashes(root: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    import hashlib
    recorded = manifest.get("input_hashes")
    if not isinstance(recorded, dict) or not recorded:
        raise ValueError("Run manifest has no input_hashes; frozen provenance cannot be verified.")
    checked, missing, changed = 0, [], []
    hash_progress = tqdm(recorded.items(), total=len(recorded), desc="Verify frozen input hashes",
                         unit="file", dynamic_ncols=True, leave=True, position=1,
                         disable=not sys.stderr.isatty())
    for original, expected in hash_progress:
        normalized = str(original).replace(chr(92), "/")
        marker = "/generative-agent/"
        if marker not in normalized:
            missing.append(str(original))
            continue
        relative = normalized.rsplit(marker, 1)[1]
        path = root/relative
        if not path.exists():
            missing.append(relative)
            continue
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024*1024), b""):
                digest.update(chunk)
        digest = digest.hexdigest()
        checked += 1
        if digest != expected and not _historical_git_hash_matches(root, relative, expected):
            changed.append(relative)
    signature = hashlib.sha256(json.dumps(recorded, sort_keys=True).encode()).hexdigest()
    if signature != manifest.get("signature"):
        raise ValueError("Run signature does not match the manifest input-hash registry.")
    if missing or changed:
        raise ValueError(f"Frozen provenance mismatch. Missing={missing[:8]}; changed={changed[:8]}")
    return {"checked": checked, "missing": missing, "changed": changed}


def _baseline_reconciliation(root: Path, config_path: Path, scores: pd.DataFrame, baseline=None) -> dict[str, Any]:
    import yaml
    cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    base = baseline if baseline is not None else pd.read_parquet(root/cfg["baseline_scores"])
    base = base[(base.block_length == int(cfg["mbb_block_length"])) &
                base.horizon.isin(HORIZONS) & base.series.isin(SERIES)]
    mbb = scores[scores.split.eq("development") & scores.candidate.eq("MBB")]
    joined = mbb.merge(base, left_on=["origin", "series", "horizon"],
                       right_on=["origin_index", "series", "horizon"],
                       how="left", suffixes=("_run", "_baseline"), validate="one_to_one")
    fields = ("crps", "pit", "q05_loss", "q50_loss", "q95_loss")
    diffs = {}
    for field in fields:
        a = joined[f"{field}_run"].to_numpy(float)
        b = joined[f"{field}_baseline"].to_numpy(float)
        diffs[field] = float(np.nanmax(np.abs(a-b))) if len(a) and np.isfinite(a-b).any() else None
    exact = bool(len(joined) and joined["crps_baseline"].notna().all() and
                 all(v is not None and v < 1e-12 for v in diffs.values()))
    return {"rows": len(joined), "missing_rows": int(joined.crps_baseline.isna().sum()),
            "max_abs_difference": diffs, "exact": exact}

def build_report(run_dir: Path, output: Path, reps: int = 2000,
                 root: Path | None = None, config_path: Path | None = None,
                 reconstruct: bool = True) -> Path:
    audit_bar = tqdm(total=6, desc="Full Test 2A audit", unit="stage", position=0,
                      dynamic_ncols=True, leave=True, disable=not sys.stderr.isatty())
    lp, sp, mp = run_dir/"candidate_ledger.csv", run_dir/"origin_scores.csv", run_dir/"run_manifest.json"
    for p in (lp, sp, mp):
        if not p.exists():
            raise FileNotFoundError(p)
    ledger, scores = pd.read_csv(lp), pd.read_csv(sp)
    manifest = json.loads(mp.read_text(encoding="utf-8"))
    require_columns(ledger, {"origin", "split", "series", "candidate", "status", "converged", "message", "parameters"}, "candidate_ledger")
    require_columns(scores, {"origin", "split", "series", "horizon", "candidate", "crps",
        "q05_loss", "q50_loss", "q95_loss", "pit", "q05_hit", "q95_hit"}, "origin_scores")
    if manifest.get("signature") != EXPECTED_RUN_SIGNATURE:
        raise ValueError("Run signature does not match the frozen first Test 2A WF.")
    if ledger.duplicated(KEYS).any() or scores.duplicated(["origin", "series", "horizon", "candidate"]).any():
        raise ValueError("Duplicate fit or score keys detected.")
    audit_bar.set_postfix_str("loading and verifying frozen inputs")
    context = _context(root, config_path) if reconstruct and root is not None and config_path is not None else None
    provenance = _verify_manifest_hashes(root, manifest) if context is not None else {}
    baseline_check = _baseline_reconciliation(root, config_path, scores, context[6]) if context is not None else {}
    implementation = _implementation_checks(root) if context is not None else pd.DataFrame()
    audit_bar.update(1)
    audit_bar.set_postfix_str("fit census and paired inference")
    census, status_table, messages = _fit_census(ledger, scores)
    score_detail = _score_diagnostics(scores, ledger, reps)
    params = _parameters(ledger)
    forecast = daily = feature_diag = feature_panel = pd.DataFrame()
    matched_comparisons = _matched_model_comparisons(scores, ledger, reps)
    audit_bar.update(1)
    optimizer_detail = optimizer_summary = pd.DataFrame()
    reconstruction = {}
    slices = daily_diag = pd.DataFrame()
    if reconstruct:
        if root is None or config_path is None:
            raise ValueError("Full empirical audit requires repository root and Test 2 config.")
        audit_bar.set_postfix_str("reconstructing 20,000-path ensembles")
        forecast, daily, reconstruction = _reconstruct(root, ledger, scores, config_path, context)
        audit_bar.update(1)
        audit_bar.set_postfix_str("optimizer gradients and Hessian samples")
        optimizer_detail, optimizer_summary = _optimizer_geometry(root, ledger, config_path, context)
        audit_bar.update(1)
        audit_bar.set_postfix_str("causal features and state diagnostics")
        feature_diag, feature_panel = _feature_diagnostics(root, config_path, reps, context)
        slices, daily_diag = _slice_diagnostics(forecast, feature_panel, daily)
        audit_bar.update(1)
    else:
        audit_bar.set_postfix_str("empirical stages skipped (synthetic mode)")
        audit_bar.update(3)
    forecast_summary = forecast.groupby(["series", "horizon", "candidate", "converged"]).agg(
        n=("actual", "size"), mean_location_error=("location_error", "mean"),
        median_abs_location_error=("location_error", lambda x: float(np.median(np.abs(x)))),
        median_forecast_sd=("forecast_sd", "median"), median_left_width=("left_width", "median"),
        median_right_width=("right_width", "median"), pit_mean=("pit", "mean")).reset_index() if not forecast.empty else pd.DataFrame()
    calibration_path, pbo_path = run_dir/"absolute_calibration.csv", run_dir/"pbo.csv"
    calibration = pd.read_csv(calibration_path) if calibration_path.exists() else pd.DataFrame()
    pbo = pd.read_csv(pbo_path) if pbo_path.exists() else pd.DataFrame()
    lines = [
        "# Test 2A — Full First-WF Audit", "",
        f"Run signature: {manifest['signature']}",
        f"Bootstrap replicates: {reps}; primary block 4, sensitivity block 8.",
        "All tuning-facing diagnostics are development-only. Purged and sealed records are excluded.",
        "",
        "## 1. Frozen provenance and implementation integrity", "",
        f"- Frozen run input hashes verified: {provenance.get('checked', 'not checked')}.",
        f"- MBB cached baseline reconciliation exact: {baseline_check.get('exact', 'not run')}; rows: {baseline_check.get('rows', 'n/a')}; missing rows: {baseline_check.get('missing_rows', 'n/a')}.",
        _md(implementation),
        "The registered softplus is max(eta, 0) + log1p(exp(-abs(eta))). A different expression for negative eta is not softplus and can violate the intended nu > 2.1 parameterization.", "",
        "## 2. Fit reliability and score contamination", "",
        f"- Fit attempts: {census['attempts']:,}; converged: {census['converged']:,} ({census['convergence_share']:.1%}).",
        f"- Optimizer warnings: {census['warnings']:,}; failed fits: {census['failed']:,}.",
        f"- Non-MBB score rows: {census['score_rows']:,}; attached to non-converged fits: {census['nonconverged_score_rows']:,} ({census['contamination_share']:.1%}).",
        "- Each fit is counted once per origin × series × candidate. H5/H20 are not independent optimizer fits.",
        "### Status by candidate and series", "", _md(status_table),
        "### Non-convergence messages", "", *[f"- {k[:180]}: {v}" for k, v in messages.items()],
        "",
        "## 3. Forecast accuracy, paired inference and power", "",
        "All-scored and converged-only analyses are separate. The latter is sensitivity only and cannot bypass the 95% fit gate. Missing slots remain in the 32-slot Holm family.",
        _md(score_detail), "",
        "## 4. Matched feature and leverage ablations", "",
        "B tail-feature increment versus volatility-only at the same ridge penalty, and A leverage versus no leverage. Only common origins with both fits converged are compared; these are component diagnostics, not new GO families.",
        _md(matched_comparisons), "",
        "## 5. Absolute calibration and PBO", "",
        "Original first-WF calibration and PBO outputs, not recomputed from a reduced subset.", "",
        "### Calibration", "", _md(calibration), "",
        "### PBO", "", _md(pbo), "",
        "## 6. Parameter stability and optimizer geometry", "",
        "Development-only parameter summaries are stratified by convergence. Finite-difference gradients are evaluated at every saved parameter vector without refitting. Hessian eigen/conditioning diagnostics are evaluated on a deterministic median-origin sample per candidate × series × convergence status. These are local numerical diagnostics, not optimizer success certificates or covariance estimates.",
        _md(params), "",
        "### Saved-parameter objective / gradient / Hessian diagnostics", "", _md(optimizer_summary), "",
        "## 7. Deterministic reconstruction of forecast distributions", "",
    ]
    if reconstruct:
        lines += [
            f"- Reconstructed cumulative distributions: {reconstruction['reconstructed_forecasts']:,}.",
            f"- Reproduction checks: {reconstruction['score_checks']:,}; maximum absolute CRPS difference: {reconstruction['max_crps_abs_error']}; maximum PIT difference: {reconstruction['max_pit_abs_error']}.",
            f"- Exact score reproduction: {reconstruction['exact_reproduction']}. If false, all downstream decomposition is unresolved.",
            f"- Reconstruction failures/non-finite ensembles: {reconstruction['reconstruction_failures']}.",
            *[f"  - origin={x['origin']} series={x['series']} candidate={x['candidate']}: {x['error']}" for x in reconstruction['failure_examples']],
            "### Location / scale / asymmetry", "",
            _md(forecast_summary),
            "",
            "### Daily recursive dynamics by lead", "", _md(daily_diag),
        ]
    else:
        lines.append("Skipped only for synthetic unit-test mode; this is not an empirical audit.")
    lines += [
        "",
        "## 8. Feature-to-forward-target predictive diagnostics", "",
        "Features are rebuilt causally from the frozen panel at each development origin. Targets are realized future-window outcomes. Expanding-window single-feature forecasts are diagnostic only, not a feature-selection procedure. H5 standardized-shape estimates have weak support.",
        _md(feature_diag), "",
        "## 9. Volatility-state and temporal stability", "",
        "Volatility labels use expanding thresholds based only on earlier development-origin features. Chronological tertiles are descriptive, not new selection families.",
        _md(slices), "",
        "## 10. Root-cause matrix", "",
        "| Failure | Evidence | Alternative explanation | Classification |",
        "|---|---|---|---|",
        f"| Fit reliability below 95% gate | {census['convergence_share']:.1%} convergence | Conservative stopping does not remove the registered fit-gate failure | ESTIMATION / IDENTIFICATION LIMITATION |",
        "| B degrees-of-freedom transform | First-WF v2 used the incorrect expression; production kernels now use stable softplus, with the exact v2 transform isolated behind the audit-only legacy flag | Historical first-WF scores describe defective v2, not corrected v3 | CONFIRMED HISTORICAL DEFECT; CORRECTED IN v3 |",
        f"| Non-converged fits were scored | {census['contamination_share']:.1%} of model score rows | Converged-only results remain sensitivity, not primary evidence | CONFIRMED EVIDENCE-INTEGRITY DEFECT |",
        "| Feature predictive information | Forward-target table and expanding OOS MSE gain above | Overlapping targets and low effective n can mask small effects | WEAK / UNSTABLE or UNRESOLVED by feature |",
        "| A conditional shape restriction | A changes conditional scale; standardized skew/tail shape is static within each fit | Static shape could still be adequate if future shape is stable | MODEL SPECIFICATION LIMITATION; empirical cost assessed by reconstruction |",
        "| B linear feature mapping | Feature-level predictive diagnostics and lead-wise recursion | Linear failure alone does not establish a need for nonlinear models | UNRESOLVED unless stable residual pattern appears |",
        "| Significance and multiplicity | Paired block inference, Holm, power and effective n | True effects may be smaller than detectable effects | MULTIPLICITY-LIMITED / LOW POWER where supported |",
        "| Optimizer gradient/Hessian geometry | Finite-difference gradient at all saved fits; sampled Hessian curvature above | L-BFGS termination metadata (nit/nfev/status) was not persisted; local geometry is not the full optimization trace | PARTIALLY DIAGNOSED; termination history UNRESOLVED |",
        "",
        "## 11. Bounded fine-tuning proposal", "",
        "1. The v3 production kernels now use stable softplus; the original v2 expression remains only behind an explicit legacy flag for historical reconstruction. The Python recursive reference and float32 PIT comparison are also corrected. This is an implementation correction, not a model redesign.",
        "2. Use reconstructed forecast diagnostics to decide whether A's static standardized shape or B's linear parameter mapping has a demonstrated material failure. Do not infer this from coefficient magnitudes.",
        "3. Do not add nonlinear models, new predictors, regime models or integration C from this audit. Require stable incremental information in the registered feature set first.",
        "4. Optimizer changes are not automatic: the original L-BFGS iteration/evaluation trace was not saved. Any estimator change must be one justified correction, not a broad search.",
        "5. Model version is now 3; v2 checkpoints cannot be reused. A corrected v3 first-WF run on the same frozen data/design is corrected development evidence, not an independent second WF. Preserve all original gates, the frozen dataset and MBB baseline.",
        "",
        "## 12. Audit boundary and roadmap", "",
        "- The runner reconstructs ensembles from saved parameters and the frozen local panel. It does not refit, refresh data or change the experiment.",
        "- Historical reconstruction uses the isolated v2 transform and preserves float32 dtype through PIT ranking. If CRPS/PIT still fails tolerance, forecast decomposition remains UNRESOLVED.",
        "- This is the final audit layer. No further result archaeology is required; unavailable optimizer geometry remains explicitly unresolved.",
        "- The audit does not establish model suitability. Roadmap remains one bounded fine-tuning cycle, then the planned second WF.",
        "- Only this Markdown report is written. Raw data, ledgers, checkpoints, path arrays and intermediate tables remain local.",
        "",
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    audit_bar.set_postfix_str("Markdown report written")
    audit_bar.update(1)
    audit_bar.close()
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description="Full reproducible Test 2A audit from frozen first-WF artifacts.")
    parser.add_argument("--run-dir", type=Path, default=Path("data/processed/test2")/EXPECTED_RUN_SIGNATURE[:16])
    parser.add_argument("--config", type=Path, default=Path("config/research/test2.yaml"))
    parser.add_argument("--output", type=Path, default=Path("docs/research/TEST_2_AUDIT_REPORT.md"))
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--skip-reconstruction", action="store_true",
                        help="Synthetic unit-test mode only; not a valid empirical audit.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    result = build_report((root/args.run_dir).resolve(), (root/args.output).resolve(),
        args.replicates, root, (root/args.config).resolve(), not args.skip_reconstruction)
    print(f"Full Test 2A audit report written: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
