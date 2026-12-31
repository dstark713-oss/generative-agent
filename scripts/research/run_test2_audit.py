from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

KEYS = ["origin", "series", "candidate"]
N_FAMILY = 32
EXPECTED_RUN_SIGNATURE = "f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289"
VOL_FEATURES = ["ewma_hl20", "ewma_hl60", "rv20", "rv60", "rv240"]
TAIL_FEATURES = ["skew60", "skew240", "down_up_semivar_log", "left_right_exceedance"]
POWER_EFFECTS = (0.01, 0.02, 0.03, 0.05)


def require_columns(frame, required, label):
    missing = sorted(set(required) - set(frame.columns))
    if missing:
        raise ValueError(f"{label} missing columns: {', '.join(missing)}")


def holm_adjust(values, family_size=N_FAMILY):
    valid = [(i, float(v)) for i, v in enumerate(values) if v is not None and np.isfinite(v)]
    out = [None] * len(values)
    running = 0.0
    for rank, (idx, p) in enumerate(sorted(valid, key=lambda x: x[1])):
        running = max(running, min(1.0, (family_size - rank) * p))
        out[idx] = running
    return out


def _calendar_vector(values, origins, calendar):
    lookup = {str(o): float(v) for o, v in zip(origins, values)}
    return np.asarray([lookup.get(str(o), np.nan) for o in calendar], dtype=float)


def _sample_blocks(x, block, rng):
    n = len(x)
    starts = rng.integers(0, n, size=math.ceil(n / block))
    idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
    return x[idx]


def block_inference(values, block, reps=2000, seed=20261231, origins=None, baseline_mean=None, calendar_origins=None):
    raw = np.asarray(values, dtype=float)
    if origins is None:
        origins = np.arange(len(raw))
    origins = np.asarray(origins)
    if len(origins) != len(raw):
        raise ValueError("origins and values must have equal length")
    order = np.argsort(origins, kind="stable")
    raw, origins = raw[order], origins[order]
    calendar = np.unique(origins if calendar_origins is None else np.asarray(calendar_origins))
    x = _calendar_vector(raw, origins, calendar)
    valid = np.isfinite(x)
    n = int(valid.sum())
    if n < max(20, 4 * block):
        return {"n": n, "calendar_n": len(calendar), "missing_n": len(calendar)-n,
                "mean": float(np.nanmean(x)) if n else None, "ci_low": None,
                "ci_high": None, "p": None, "lag1": None, "effective_n": None,
                "mde80_abs": None, "power": {str(e): None for e in POWER_EFFECTS}}
    rng = np.random.default_rng(seed + block * 1009 + len(calendar))
    observed = float(np.nanmean(x))
    boot = np.asarray([np.nanmean(_sample_blocks(x, block, rng)) for _ in range(reps)])
    centered = x.copy()
    centered[valid] -= observed
    null = np.asarray([np.nanmean(_sample_blocks(centered, block, rng)) for _ in range(reps)])
    p = (1 + np.sum(null >= observed)) / (reps + 1)
    lo, hi = np.quantile(boot, [.025, .975])
    adjacent = valid[:-1] & valid[1:]
    if adjacent.sum() >= 3 and np.std(x[:-1][adjacent]) and np.std(x[1:][adjacent]):
        rho = float(np.corrcoef(x[:-1][adjacent], x[1:][adjacent])[0, 1])
    else:
        rho = 0.0
    rho = float(np.clip(rho, -.99, .99)) if np.isfinite(rho) else 0.0
    neff = float(np.clip(n * (1-rho)/(1+rho), 1, n))
    critical = float(np.quantile(null, 1 - .05 / N_FAMILY))
    scale = float(baseline_mean) if baseline_mean is not None and baseline_mean > 0 else 1.0
    power = {}
    for effect in POWER_EFFECTS:
        shift = effect * scale
        power[str(effect)] = float(np.mean(null + shift > critical))
    shifts = np.linspace(0, max(4*np.nanstd(null), abs(observed)*3, 1e-12), 200)
    mde = next((float(d) for d in shifts if np.mean(null+d > critical) >= .80), None)
    return {"n": n, "calendar_n": len(calendar), "missing_n": len(calendar)-n,
            "mean": observed, "ci_low": float(lo), "ci_high": float(hi),
            "p": float(p), "lag1": rho, "effective_n": neff,
            "mde80_abs": mde, "power": power}


def parse_params(value):
    try:
        x = json.loads(value) if isinstance(value, str) else {}
        return x if isinstance(x, dict) else {}
    except (ValueError, TypeError):
        return {}


def parameter_summary(ledger):
    dev = ledger[ledger.split.eq("development")].copy()
    rows = []
    for _, r in dev.iterrows():
        p = parse_params(r.get("parameters"))
        converged = bool(r.get("converged", False))
        if "theta" in p:
            for name, value in zip(["omega", "alpha", "beta", "gamma", "eta", "kappa"], p["theta"]):
                rows.append([r.candidate, r.series, converged, name, float(value)])
        elif "coef" in p:
            vals = p["coef"]
            width = len(vals) // 3
            if width not in (6, 10):
                continue
            names = ["intercept"] + VOL_FEATURES + (TAIL_FEATURES if width == 10 else [])
            for block, part in zip(["scale", "skew", "tail"],
                                   [vals[:width], vals[width:2*width], vals[2*width:3*width]]):
                for name, value in zip(names, part):
                    rows.append([r.candidate, r.series, converged, block+"_"+name, float(value)])
    if not rows:
        return pd.DataFrame()
    frame = pd.DataFrame(rows, columns=["candidate", "series", "converged", "parameter", "value"])
    return frame.groupby(["candidate", "series", "converged", "parameter"]).value.agg(
        n="count", median="median", mean="mean", std="std", minimum="min", maximum="max").reset_index()


def score_audit(scores, ledger, reps):
    dev = scores[scores.split.eq("development")].copy()
    fits = ledger[ledger.split.eq("development")][KEYS+["converged"]].drop_duplicates(KEYS)
    dev = dev.merge(fits, on=KEYS, how="left", validate="many_to_one")
    dev["converged"] = np.where(dev.candidate.eq("MBB"), True, dev.converged.fillna(False)).astype(bool)
    mbb = dev[dev.candidate.eq("MBB")]
    rows = []
    for (series, horizon, candidate), g in dev[~dev.candidate.eq("MBB")].groupby(
            ["series", "horizon", "candidate"], sort=True):
        base = mbb[(mbb.series == series) & (mbb.horizon == horizon)][
            ["origin", "crps", "q05_loss", "q50_loss", "q95_loss"]]
        pair = g.merge(base, on="origin", suffixes=("_model", "_mbb"), validate="one_to_one")
        calendar_origins = dev[dev.series.eq(series) & dev.horizon.eq(horizon)].origin.unique()
        for subset, d in [("all_scored", pair), ("converged_only", pair[pair.converged])]:
            if d.empty:
                continue
            bmean = float(d.crps_mbb.mean())
            diff = (d.crps_mbb-d.crps_model).to_numpy(float)
            a = block_inference(diff, 4, reps, origins=d.origin.to_numpy(), baseline_mean=bmean, calendar_origins=calendar_origins)
            b = block_inference(diff, 8, reps, 20261232, origins=d.origin.to_numpy(), baseline_mean=bmean, calendar_origins=calendar_origins)
            rows.append({"series": series, "horizon": int(horizon), "candidate": candidate,
                "subset": subset, "origins": len(d), "converged_share": float(d.converged.mean()),
                "relative_crps_improvement": float(diff.mean()/bmean) if bmean else None,
                "q05_loss_improvement": float((d.q05_loss_mbb-d.q05_loss_model).mean()),
                "q50_loss_improvement": float((d.q50_loss_mbb-d.q50_loss_model).mean()),
                "q95_loss_improvement": float((d.q95_loss_mbb-d.q95_loss_model).mean()),
                "block4_p": a["p"], "block4_ci_low": a["ci_low"], "block4_ci_high": a["ci_high"],
                "calendar_origins": a["calendar_n"], "missing_origins": a["missing_n"],
                "effective_n": a["effective_n"], "mde80_abs": a["mde80_abs"],
                "power_1pct": a["power"]["0.01"], "power_2pct": a["power"]["0.02"],
                "power_3pct": a["power"]["0.03"], "power_5pct": a["power"]["0.05"],
                "block8_p": b["p"], "block8_ci_low": b["ci_low"], "block8_ci_high": b["ci_high"]})
    detail = pd.DataFrame(rows)
    if len(detail):
        detail["holm_p"] = np.nan
        for subset in ["all_scored", "converged_only"]:
            for h in sorted(detail.horizon.unique()):
                mask = detail.subset.eq(subset) & detail.horizon.eq(h)
                idx = detail.index[mask]
                adjusted = holm_adjust(detail.loc[idx, "block4_p"].tolist(), N_FAMILY)
                detail.loc[idx, "holm_p"] = [np.nan if v is None else v for v in adjusted]
    return detail


def paired_model_comparisons(scores, ledger, reps):
    dev = scores[scores.split.eq("development")].merge(
        ledger[ledger.split.eq("development")][KEYS+["converged"]].drop_duplicates(KEYS),
        on=KEYS, how="left", validate="many_to_one")
    rows = []
    for sid in sorted(dev.series.unique()):
        for h in sorted(dev.horizon.unique()):
            cell = dev[(dev.series == sid) & (dev.horizon == h)]
            pairs = []
            for ridge in ["0.03", "0.3", "3.0"]:
                pairs.append(("B_tail_vs_volatility", f"B-volatility-R{ridge}", f"B-volatility_tail-R{ridge}", ridge))
            pairs.append(("A_leverage_vs_no_leverage", "A-EGARCH-L0", "A-EGARCH-L1", ""))
            for label, left, right, ridge in pairs:
                a = cell[cell.candidate == left][["origin", "crps", "converged"]]
                b = cell[cell.candidate == right][["origin", "crps", "converged"]]
                p = a.merge(b, on="origin", suffixes=("_left", "_right"))
                p = p[p.converged_left.fillna(False) & p.converged_right.fillna(False)]
                if p.empty:
                    continue
                inf = block_inference((p.crps_left-p.crps_right).to_numpy(float), 4, reps,
                                      origins=p.origin.to_numpy(), calendar_origins=cell.origin.unique())
                rows.append({"comparison": label, "series": sid, "horizon": int(h), "ridge": ridge,
                    "common_converged_origins": len(p), "mean_crps_advantage": inf["mean"],
                    "block4_p": inf["p"], "ci_low": inf["ci_low"], "ci_high": inf["ci_high"],
                    "calendar_origins": inf["calendar_n"], "missing_origins": inf["missing_n"]})
    return pd.DataFrame(rows)


def build_report(run_dir: Path, output: Path, reps=2000):
    lp, sp, mp = run_dir/"candidate_ledger.csv", run_dir/"origin_scores.csv", run_dir/"run_manifest.json"
    for p in (lp, sp, mp):
        if not p.exists():
            raise FileNotFoundError(p)
    ledger = pd.read_csv(lp)
    scores = pd.read_csv(sp)
    manifest = json.loads(mp.read_text(encoding="utf-8"))
    require_columns(ledger, {"origin", "split", "series", "candidate", "status", "converged", "message", "parameters"}, "candidate_ledger")
    require_columns(scores, {"origin", "split", "series", "horizon", "candidate", "crps",
        "q05_loss", "q50_loss", "q95_loss", "pit", "q05_hit", "q95_hit"}, "origin_scores")
    if ledger.duplicated(KEYS).any():
        raise ValueError("Duplicate origin × series × candidate fit rows")
    if manifest.get("signature") != EXPECTED_RUN_SIGNATURE:
        raise ValueError("Run signature does not match the frozen first Test 2A WF")
    devledger = ledger[ledger.split.eq("development")]
    total, conv = len(devledger), int(devledger.converged.fillna(False).astype(bool).sum())
    statuses = devledger.status.value_counts(dropna=False)
    messages = devledger.loc[~devledger.converged.fillna(False).astype(bool), "message"].fillna("<missing>").astype(str).value_counts().head(15)
    devscores = scores[(scores.split.eq("development")) & (~scores.candidate.eq("MBB"))]
    joined = devscores.merge(devledger[KEYS+["converged"]], on=KEYS, how="left", validate="many_to_one")
    warning_rows = int((~joined.converged.fillna(False).astype(bool)).sum())
    detail = score_audit(scores, ledger, reps)
    comparisons = paired_model_comparisons(scores, ledger, reps)
    params = parameter_summary(ledger)
    status_table = devledger.groupby(["candidate", "series", "status"]).size().unstack(fill_value=0).reset_index()
    def md(frame):
        return frame.to_markdown(index=False, floatfmt=".4f") if len(frame) else "No supported rows."
    all_rows = detail[detail.subset.eq("all_scored")] if len(detail) else detail
    conv_rows = detail[detail.subset.eq("converged_only")] if len(detail) else detail
    lines = [
        "# Test 2A — Comprehensive Audit Report",
        "",
        "**Status:** regenerated with development-only diagnostics, gap-preserving origin bootstrap and converged-only Holm correction.",
        f"**Run signature:** {manifest['signature']}",
        f"**Replicates:** {reps}; circular moving-block bootstrap over the complete development-origin calendar.",
        "",
        "## 1. Development fit reliability",
        "",
        f"- Development fit attempts: **{total:,}**; converged: **{conv:,} ({conv/max(total,1):.1%})**.",
        f"- Development non-MBB forecast rows: **{len(joined):,}**; attached to non-converged fits: **{warning_rows:,} ({warning_rows/max(len(joined),1):.1%})**.",
        "- Sealed and purged fits are excluded from all diagnostic summaries and inference.",
        "- Status totals: " + ", ".join(f"{k}={int(v)}" for k,v in statuses.items()) + ".",
        "### Failure messages", "", *[f"- {str(k)[:180]}: {int(v)}" for k,v in messages.items()],
        "### Status by candidate and series", "", md(status_table), "",
        "## 2. Forecast accuracy and non-converged-score sensitivity", "",
        "All-scored rows are descriptive only when attached to non-converged fits. Converged-only sensitivity rows are a sensitivity analysis, not a substitute for the frozen 95% fit gate.",
        "### All-scored", "", md(all_rows), "",
        "### Converged-only", "", md(conv_rows), "",
        "Holm adjustment is computed separately for all-scored and converged-only families, with 32 registered slots per horizon. Missing tests remain missing and cannot pass.",
        "Power columns estimate rejection probability for relative CRPS effects of 1%, 2%, 3% and 5%, using the paired loss-difference bootstrap null and the observed MBB CRPS as the effect scale. These are design diagnostics, not new decision thresholds.",
        "",
        "## 3. Within-family model comparisons", "",
        "B tail-feature increment versus volatility-only at matched ridge penalty, and A leverage versus no leverage. Only common origins with both fits converged are included; the original origin calendar and gaps are retained.",
        "", md(comparisons), "",
        "## 4. Parameter stability — development only", "",
        "Parameter summaries are stratified by convergence status. B coefficients are mapped to the registered feature names. They are descriptive and do not establish identification. Gradient, Hessian, objective-profile and covariance telemetry were not persisted.",
        "", md(params), "",
        "## 5. Conceptual diagnosis and evidence limits", "",
        "- A changes conditional scale but holds standardized skewness and tail thickness constant within each fitted origin. The current score artifact cannot establish whether this restriction caused forecast failure.",
        "- B tail-feature ablation tests the incremental value of the registered tail/asymmetry group over volatility-only on common converged origins; it is not individual-feature attribution.",
        "- Individual feature predictive information is unresolved: the run did not persist per-origin feature matrices or a feature-to-future-target diagnostic panel.",
        "- Aggregate quantile losses, PIT and tail hits do not identify separate location, scale, asymmetry and tail-thickness errors. Realized outcomes and forecast quantile values were not persisted.",
        "- Horizon-aggregated scores cannot isolate daily recursive-state transition errors or simulated-path residual dependence.",
        "- Regime/state-conditioned forecast performance is unresolved because origin-level causal state/features were not persisted.",
        "",
        "## 6. Inference integrity and effective support", "",
        "Bootstrap resampling retains the complete ordered development-origin calendar and its missing-origin mask. Missing origins are not compressed into adjacent observations. Lag-1 correlation uses only genuinely adjacent observed pairs. Effective sample size remains an approximation.",
        "Power is conditional on the observed paired loss-difference structure and the registered 32-slot Holm family. It does not repair optimizer failure, calibration failure or limited tail support.",
        "",
        "## 7. Data boundary and next step", "",
        "- Inputs: local candidate_ledger.csv, origin_scores.csv and run_manifest.json for the exact first-WF run. No raw market data is loaded.",
        "- The runner writes only this Markdown report. Machine-readable inputs remain local and are not committed.",
        "- Missing feature, forecast-quantile, gradient/Hessian and daily path telemetry is recorded as unresolved, not replaced with proxies.",
        "- No dataset, candidate, threshold, model or methodology changes are made by this audit.",
        "",
        "## 8. Fine-tuning readiness", "",
        "This report can close only the analysis supported by the persisted artifacts. Any remaining conceptual attribution requires a separately approved diagnostic-instrumentation run; it must not be fabricated from aggregate scores. Fine-tuning proposals must map to supported findings and remain within one bounded cycle.",
        "Roadmap: first WF → comprehensive audit → one bounded fine-tuning cycle → second WF → GO / DEAD / UNRESOLVED.",
        ""
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines), encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser(description="Generate Test 2A audit report from local machine-readable artifacts.")
    default_run_dir = Path("data/processed/test2") / EXPECTED_RUN_SIGNATURE[:16]
    parser.add_argument("--run-dir", type=Path, default=default_run_dir,
                        help=f"Local first-WF artifacts directory (default: {default_run_dir})")
    parser.add_argument("--output", type=Path, default=Path("docs/research/TEST_2_AUDIT_REPORT.md"))
    parser.add_argument("--replicates", type=int, default=2000)
    args = parser.parse_args()
    path = build_report(args.run_dir.resolve(), args.output.resolve(), args.replicates)
    print(f"Test 2A audit report written: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
