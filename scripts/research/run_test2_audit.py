from __future__ import annotations
import argparse, json, math
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd

KEYS = ["origin", "series", "candidate"]
N_FAMILY = 32
EXPECTED_RUN_SIGNATURE = "f8449739b4a1cf717f259b219004d5ced1f74caa852f0dfe8c91967541dd4289"

def require_columns(frame, required, label):
    missing = sorted(set(required) - set(frame.columns))
    if missing:
        raise ValueError(f"{label} missing columns: {', '.join(missing)}")

def holm_adjust(values, family_size=N_FAMILY):
    valid = [(i, float(v)) for i, v in enumerate(values) if v is not None and np.isfinite(v)]
    out = [None] * len(values)
    running = 0.0
    for rank, (idx, p) in enumerate(sorted(valid, key=lambda x: x[1])):
        running = max(running, min(1.0, (family_size-rank)*p))
        out[idx] = running
    return out

def block_sample(x, block, rng):
    n = len(x)
    starts = rng.integers(0, n, size=math.ceil(n/block))
    idx = np.concatenate([(s + np.arange(block)) % n for s in starts])[:n]
    return x[idx]

def block_inference(values, block, reps=2000, seed=20261231):
    x = np.asarray(values, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(20, 4*block):
        return {"n": n, "mean": float(x.mean()) if n else None, "ci_low": None,
                "ci_high": None, "p": None, "lag1": None, "effective_n": None, "mde80": None}
    rng = np.random.default_rng(seed + block*1009 + n)
    observed = float(x.mean())
    boot = np.array([block_sample(x, block, rng).mean() for _ in range(reps)])
    centered = x - observed
    null = np.array([block_sample(centered, block, rng).mean() for _ in range(reps)])
    p = (1 + np.sum(null >= observed)) / (reps + 1)
    lo, hi = np.quantile(boot, [.025, .975])
    rho = float(np.corrcoef(x[:-1], x[1:])[0, 1]) if n > 2 and np.std(x) else 0.0
    rho = float(np.clip(rho, -.99, .99)) if np.isfinite(rho) else 0.0
    neff = float(np.clip(n*(1-rho)/(1+rho), 1, n))
    alpha = .05 / N_FAMILY
    critical = float(np.quantile(null, 1-alpha))
    shifts = np.linspace(0, max(4*np.std(null), abs(observed)*3, 1e-12), 160)
    mde = next((float(d) for d in shifts if np.mean(null+d > critical) >= .80), None)
    return {"n": n, "mean": observed, "ci_low": float(lo), "ci_high": float(hi),
            "p": float(p), "lag1": rho, "effective_n": neff, "mde80": mde}

def parse_params(value):
    try:
        x = json.loads(value) if isinstance(value, str) else {}
        return x if isinstance(x, dict) else {}
    except (ValueError, TypeError):
        return {}

def parameter_summary(ledger):
    rows = []
    for _, r in ledger.iterrows():
        p = parse_params(r.get("parameters"))
        if "theta" in p:
            names = ["omega", "alpha", "beta", "gamma", "eta", "kappa"]
            for name, value in zip(names, p["theta"]):
                rows.append([r.candidate, r.series, name, float(value)])
        elif "coef" in p:
            vals = p["coef"]; width = len(vals)//3
            names = ["intercept"] + [f"x{i}" for i in range(1, width)]
            for block, part in zip(["scale", "skew", "tail"],
                                   [vals[:width], vals[width:2*width], vals[2*width:3*width]]):
                for name, value in zip(names, part):
                    rows.append([r.candidate, r.series, block+"_"+name, float(value)])
    if not rows:
        return pd.DataFrame()
    frame = pd.DataFrame(rows, columns=["candidate","series","parameter","value"])
    return frame.groupby(["candidate","series","parameter"]).value.agg(
        n="count", median="median", mean="mean", std="std", minimum="min", maximum="max").reset_index()

def score_audit(scores, ledger, reps):
    dev = scores[scores.split == "development"].copy()
    fits = ledger[KEYS+["converged"]].drop_duplicates(KEYS)
    dev = dev.merge(fits, on=KEYS, how="left", validate="many_to_one")
    dev["converged"] = np.where(dev.candidate.eq("MBB"), True, dev.converged.fillna(False)).astype(bool)
    mbb = dev[dev.candidate == "MBB"]
    rows = []
    for (series,horizon,candidate), g in dev[dev.candidate != "MBB"].groupby(
            ["series","horizon","candidate"], sort=True):
        base = mbb[(mbb.series == series)&(mbb.horizon == horizon)][
            ["origin","crps","q05_loss","q50_loss","q95_loss"]]
        pair = g.merge(base, on="origin", suffixes=("_model","_mbb"), validate="one_to_one")
        for subset, d in [("all_scored",pair),("converged_only",pair[pair.converged])]:
            if d.empty: continue
            bmean = float(d.crps_mbb.mean())
            diff = (d.crps_mbb-d.crps_model).to_numpy(float)
            a, b = block_inference(diff,4,reps), block_inference(diff,8,reps,20261232)
            rows.append({"series":series,"horizon":int(horizon),"candidate":candidate,"subset":subset,
                "origins":len(d),"converged_share":float(d.converged.mean()),
                "relative_crps_improvement":float(diff.mean()/bmean) if bmean else None,
                "q05_loss_improvement":float((d.q05_loss_mbb-d.q05_loss_model).mean()),
                "q50_loss_improvement":float((d.q50_loss_mbb-d.q50_loss_model).mean()),
                "q95_loss_improvement":float((d.q95_loss_mbb-d.q95_loss_model).mean()),
                "block4_p":a["p"],"block4_ci_low":a["ci_low"],"block4_ci_high":a["ci_high"],
                "effective_n":a["effective_n"],"mde80_abs":a["mde80"],
                "block8_p":b["p"],"block8_ci_low":b["ci_low"],"block8_ci_high":b["ci_high"]})
    detail = pd.DataFrame(rows)
    primary = detail[detail.subset == "all_scored"].copy()
    if len(primary):
        primary["holm_p"] = np.nan
        for h in primary.horizon.unique():
            mask = primary.horizon == h
            primary.loc[mask,"holm_p"] = holm_adjust(primary.loc[mask,"block4_p"].tolist(),32)
    return detail, primary

def paired_model_comparisons(scores, ledger, reps):
    dev = scores[scores.split == "development"].merge(
        ledger[KEYS+["converged"]].drop_duplicates(KEYS), on=KEYS, how="left", validate="many_to_one")
    rows=[]
    for sid in sorted(dev.series.unique()):
        for h in sorted(dev.horizon.unique()):
            cell=dev[(dev.series==sid)&(dev.horizon==h)]
            pairs=[]
            for ridge in ["0.03","0.3","3.0"]:
                pairs.append(("B_tail_vs_volatility",f"B-volatility-R{ridge}",f"B-volatility_tail-R{ridge}",ridge))
            pairs.append(("A_leverage_vs_no_leverage","A-EGARCH-L0","A-EGARCH-L1",""))
            for label,left,right,ridge in pairs:
                a=cell[cell.candidate==left][["origin","crps","converged"]]
                b=cell[cell.candidate==right][["origin","crps","converged"]]
                p=a.merge(b,on="origin",suffixes=("_left","_right"))
                if p.empty: continue
                p=p[p.converged_left.fillna(False)&p.converged_right.fillna(False)]
                if p.empty: continue
                inf=block_inference((p.crps_left-p.crps_right).to_numpy(float),4,reps,20261301)
                rows.append({"comparison":label,"series":sid,"horizon":int(h),"ridge":ridge,
                    "common_converged_origins":len(p),"mean_crps_advantage":inf["mean"],
                    "block4_p":inf["p"],"ci_low":inf["ci_low"],"ci_high":inf["ci_high"]})
    return pd.DataFrame(rows)

def build_report(run_dir: Path, output: Path, reps=2000):
    lp,sp,mp=run_dir/"candidate_ledger.csv",run_dir/"origin_scores.csv",run_dir/"run_manifest.json"
    for p in (lp,sp,mp):
        if not p.exists(): raise FileNotFoundError(p)
    ledger=pd.read_csv(lp); scores=pd.read_csv(sp); manifest=json.loads(mp.read_text(encoding="utf-8"))
    require_columns(ledger,{"origin","split","series","candidate","status","converged","message","parameters"},"candidate_ledger")
    require_columns(scores,{"origin","split","series","horizon","candidate","fit_converged","crps",
        "q05_loss","q50_loss","q95_loss","pit","q05_hit","q95_hit"},"origin_scores")
    if ledger.duplicated(KEYS).any(): raise ValueError("Duplicate origin × series × candidate fit rows")
    if not manifest.get("signature"): raise ValueError("Missing run signature in manifest")
    if manifest["signature"] != EXPECTED_RUN_SIGNATURE:
        raise ValueError("Run signature does not match the frozen first Test 2A WF; refusing to audit a different run")
    total=len(ledger); conv=int(ledger.converged.fillna(False).astype(bool).sum())
    statuses=ledger.status.value_counts(dropna=False)
    messages=ledger.loc[~ledger.converged.fillna(False).astype(bool),"message"].fillna("<missing>").astype(str).value_counts().head(15)
    devledger=ledger[ledger.split=="development"]
    devscores=scores[(scores.split=="development")&(scores.candidate!="MBB")]
    joined=devscores.merge(ledger[KEYS+["converged"]],on=KEYS,how="left",validate="many_to_one")
    warning_rows=int((~joined.converged.fillna(False).astype(bool)).sum())
    detail,primary=score_audit(scores,ledger,reps)
    comparisons=paired_model_comparisons(scores,ledger,reps)
    params=parameter_summary(ledger)
    status_table=ledger.groupby(["candidate","series","status"]).size().unstack(fill_value=0).reset_index()
    def md(frame):
        return frame.to_markdown(index=False,floatfmt=".4f") if len(frame) else "No supported rows."
    lines=[
    "# Test 2A — Comprehensive Audit Report","",
    "**Status:** generated from machine-readable run artifacts; see explicit evidence limitations below.",
    f"**Run signature:** {manifest['signature']}",
    f"**Replicates:** {reps}; circular moving-block bootstrap; deterministic seeds.","",
    "## 1. Fit reliability","",
    f"- Fit attempts: **{total:,}**; converged: **{conv:,} ({conv/max(total,1):.1%})**.",
    f"- Development non-MBB forecast rows: **{len(joined):,}**; rows attached to non-converged fits: **{warning_rows:,} ({warning_rows/max(len(joined),1):.1%})**.",
    "- Fit count is origin × series × candidate. H5 and H20 share one fit and are not double-counted.",
    "- Status totals: "+", ".join(f"{k}={int(v)}" for k,v in statuses.items())+".",
    "### Failure messages","",
    *[f"- {str(k)[:180]}: {int(v)}" for k,v in messages.items()],
    "### Status by candidate and series","",md(status_table),"",
    "## 2. Forecast accuracy and non-converged-score sensitivity","",
    "Positive CRPS improvement means better than MBB. The primary table uses the original all-scored population. The detail table separately reports converged-only sensitivity.",
    "### All-scored comparisons","",md(primary),"",
    "### All-scored and converged-only, including quantile losses","",md(detail),"",
    "Holm correction uses the registered 32 candidate × series slots per horizon. MDE80 is an empirical block-bootstrap approximation at conservative alpha=0.05/32, conditional on observed dependence.","",
    "## 3. Within-family model comparisons","",
    "B tail-feature increment is compared with volatility-only at the same ridge penalty. A leverage is compared with no leverage. Both use common origins where both fits converged.","",
    md(comparisons),"",
    "## 4. Parameter stability","",
    "Parameter summaries across origins are diagnostic only. Dispersion or boundary concentration is not proof of non-identification. Original ledger lacks gradient, Hessian, objective-profile and covariance telemetry.","",
    md(params),"",
    "## 5. Conceptual diagnosis and evidence limits","",
    "- A varies conditional scale but holds standardized skewness and tail thickness constant within each fitted origin. The model cannot express time-varying standardized shape. Current persisted scores cannot establish whether this restriction caused the forecast failure because realized outcomes and forecast quantile values were not stored.",
    "- B tail-feature ablation tests the incremental value of the tail/asymmetry feature group over volatility-only on common converged origins. Coefficient stability is summarized, but this is not feature-level attribution.",
    "- Individual feature predictive information is not identified: the run did not persist per-origin feature matrices or a feature-to-future-target diagnostic panel. Do not infer it from fitted coefficients alone.",
    "- q05/q50/q95 pinball losses, PIT and tail hits support aggregate marginal diagnostics. Missing realized outcomes and predicted quantile values prevent direct location/scale/shape error decomposition.",
    "- Horizon-aggregated scores cannot isolate daily recursive-state transition errors or simulated-path residual dependence.","",
    "## 6. Significance and effective support","",
    "Paired moving-block inference reports temporal dependence, approximate effective sample size, uncertainty and detectable-effect scale. Statistical significance, practical improvement, absolute calibration and convergence remain separate gates. H5/H20 are not independent replications.","",
    "## 7. Data boundary and next step","",
    "- Inputs: candidate_ledger.csv, origin_scores.csv and run_manifest.json from the exact first-WF run. No raw market data is loaded.",
    "- The script writes only this Markdown report. Machine-readable input files remain local and are not committed.",
    "- Missing feature/forecast telemetry is recorded as a limitation, not replaced with proxies. Any added instrumentation for a future run requires separate approval.",
    "- No data, candidate, threshold, model or methodology changes are made by this audit.","",
    "## 8. Fine-tuning readiness","",
    "Fine-tuning proposals must map to findings above, state expected forecast impact and reference tests, and remain within one bounded cycle before the planned second WF.",
    "Roadmap: first WF → comprehensive audit → one bounded fine-tuning cycle → second WF → GO / DEAD / UNRESOLVED.",""]
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text("\n".join(lines),encoding="utf-8")
    return output

def main():
    parser=argparse.ArgumentParser(description="Generate Test 2A audit report from local machine-readable artifacts.")
    parser.add_argument("--run-dir",type=Path,required=True)
    parser.add_argument("--output",type=Path,default=Path("docs/research/TEST_2_AUDIT_REPORT.md"))
    parser.add_argument("--replicates",type=int,default=2000)
    args=parser.parse_args()
    path=build_report(args.run_dir.resolve(),args.output.resolve(),args.replicates)
    print(f"Test 2A audit report written: {path}")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
