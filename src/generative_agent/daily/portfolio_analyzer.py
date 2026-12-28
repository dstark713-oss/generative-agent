"""Independent-history portfolio and benchmark analysis."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BENCHMARK_FILES={"MCFTR":"mcftr_candles.parquet","RGBITR":"rgb_itr_candles.parquet","GLDRUB_TOM":"gold_rub_candles.parquet","CNYRUB_TOM":"cny_rub_candles.parquet"}

def _read_price_returns(path:Path)->pd.Series:
    frame=pd.read_parquet(path); col="begin" if "begin" in frame else "date"
    if col not in frame or "close" not in frame: raise ValueError(f"{path}: expected begin/date and close")
    frame[col]=pd.to_datetime(frame[col],errors="coerce",utc=True).dt.tz_convert(None).dt.normalize()
    frame["close"]=pd.to_numeric(frame["close"],errors="coerce")
    frame=frame.dropna(subset=[col,"close"]).sort_values(col).drop_duplicates(col,keep="last")
    if (frame.close<=0).any(): raise ValueError(f"{path}: close prices must be positive")
    return frame.set_index(col).close.pct_change().dropna().rename(path.stem)

def _read_portfolio_nav(path:Path)->pd.Series:
    frame=pd.read_csv(path)
    if not {"date","nav"}.issubset(frame.columns): raise ValueError("Ledger NAV must contain date,nav")
    frame["date"]=pd.to_datetime(frame.date,errors="coerce").dt.normalize(); frame["nav"]=pd.to_numeric(frame.nav,errors="coerce")
    frame=frame.dropna(subset=["date","nav"]).sort_values("date").drop_duplicates("date",keep="last")
    if (frame.nav<=0).any(): raise ValueError("Portfolio NAV must be positive")
    flow=pd.to_numeric(frame.get("external_cash_flow",0.0),errors="coerce")
    if not isinstance(flow,pd.Series): flow=pd.Series(float(flow),index=frame.index)
    # External flows are booked at the valuation close. Remove them from the
    # ending NAV before measuring the investment return for that interval.
    returns=(frame.nav-flow)/frame.nav.shift(1)-1
    return returns.iloc[1:].set_axis(frame.date.iloc[1:]).rename("Portfolio")

def _metrics(returns:pd.Series)->dict[str,Any]:
    r=returns.dropna().astype(float)
    if len(r)<2: raise ValueError("At least two return observations are required")
    equity=(1+r).cumprod(); years=len(r)/252.0; std=float(r.std(ddof=1)); dd=equity/equity.cummax()-1
    return {"observations":len(r),"start":str(r.index.min().date()),"end":str(r.index.max().date()),"cagr":float(equity.iloc[-1]**(1/years)-1) if equity.iloc[-1]>0 else -1.0,"annualized_volatility":std*np.sqrt(252),"sharpe_rf0":float(r.mean()/std*np.sqrt(252)) if std>0 else None,"mdd":float(dd.min()),"total_return":float(equity.iloc[-1]-1)}

def analyze_portfolio(portfolio_nav_path:Path,data_dir:Path,output_dir:Path)->dict[str,Any]:
    portfolio=_read_portfolio_nav(portfolio_nav_path); benchmarks={}
    aliases={"gold_rub":"GLDRUB_TOM","cny_rub":"CNYRUB_TOM","rgb_itr":"RGBITR"}
    for path in sorted(data_dir.glob("*_candles.parquet")):
        series_id=path.name.removesuffix("_candles.parquet")
        label=aliases.get(series_id.lower(),series_id.upper())
        benchmarks[label]=_read_price_returns(path)
    if not benchmarks: raise FileNotFoundError("No benchmark parquet series found")
    independent={"Portfolio":_metrics(portfolio)}; comparison={}
    for label,series in benchmarks.items():
        independent[label]=_metrics(series)
        paired=pd.concat([portfolio,series],axis=1,join="inner").dropna()
        comparison[label]=({"status":"comparable","overlap_observations":len(paired),"portfolio":_metrics(paired.iloc[:,0]),"benchmark":_metrics(paired.iloc[:,1])} if len(paired)>=2 else {"status":"insufficient_overlap","overlap_observations":len(paired)})
    legs=("MCFTR","RGBITR","GLDRUB_TOM","CNYRUB_TOM")
    if all(k in benchmarks for k in legs):
        common=pd.concat([benchmarks[k] for k in legs],axis=1,join="inner").dropna()
        if len(common)>=2:
            ew=common.mean(axis=1)
            independent["EqualWeight_4Series"]= _metrics(ew)
            paired=pd.concat([portfolio,ew],axis=1,join="inner").dropna()
            comparison["EqualWeight_4Series"]=({"status":"comparable","overlap_observations":len(paired),"portfolio":_metrics(paired.iloc[:,0]),"benchmark":_metrics(paired.iloc[:,1])} if len(paired)>=2 else {"status":"insufficient_overlap","overlap_observations":len(paired)})
    summary={"annualization_sessions":252,"risk_free_rate":0,"independent_native_history_metrics":independent,"portfolio_window_comparisons":comparison,"equal_weight_convention":"25% each, daily rebalanced on dates common to its four constituents only","missing_data_policy":"native histories remain independent; pairwise comparisons intersect only portfolio and one benchmark; no fill or interpolation","portfolio_nav_source":str(portfolio_nav_path)}
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/"portfolio_report.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    fig,ax=plt.subplots(figsize=(12,6)); (1+portfolio).cumprod().mul(100).plot(ax=ax,label="Portfolio")
    for label,s in benchmarks.items():
        p=pd.concat([portfolio,s],axis=1,join="inner").dropna()
        if not p.empty: (1+p.iloc[:,1]).cumprod().mul(100).plot(ax=ax,label=label)
    ax.set_title("Portfolio and benchmarks on independent overlap windows"); ax.set_ylabel("Growth of 100"); ax.legend(); ax.grid(True,alpha=.25)
    fig.tight_layout(); fig.savefig(output_dir/"equity_curves.png",dpi=160); plt.close(fig)
    return summary
