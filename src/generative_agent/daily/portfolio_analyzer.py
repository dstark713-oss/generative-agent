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

def _read_price_levels(path:Path)->pd.Series:
    frame=pd.read_parquet(path); col="begin" if "begin" in frame else "date"
    if col not in frame or "close" not in frame: raise ValueError(f"{path}: expected begin/date and close")
    frame[col]=pd.to_datetime(frame[col],errors="coerce",utc=True).dt.tz_convert(None).dt.normalize()
    frame["close"]=pd.to_numeric(frame["close"],errors="coerce")
    frame=frame.dropna(subset=[col,"close"]).sort_values(col).drop_duplicates(col,keep="last")
    if (frame.close<=0).any(): raise ValueError(f"{path}: close prices must be positive")
    return frame.set_index(col).close.rename(path.stem)

def _read_price_returns(path:Path)->pd.Series:
    return _read_price_levels(path).pct_change().dropna()

def _read_portfolio_nav(path:Path)->pd.Series:
    frame=pd.read_csv(path)
    if not {"date","nav"}.issubset(frame.columns): raise ValueError("Ledger NAV must contain date,nav")
    frame["date"]=pd.to_datetime(frame.date,errors="coerce").dt.normalize(); frame["nav"]=pd.to_numeric(frame.nav,errors="coerce")
    frame=frame.dropna(subset=["date","nav"]).sort_values("date").drop_duplicates("date",keep="last")
    if (frame.nav<=0).any(): raise ValueError("Portfolio NAV must be positive")
    flow=pd.to_numeric(frame.get("external_cash_flow",0.0),errors="coerce")
    if not isinstance(flow,pd.Series): flow=pd.Series(float(flow),index=frame.index)
    flow=flow.fillna(0.0)
    # External flows are booked at the valuation close. Remove them from the
    # ending NAV before measuring the investment return for that interval.
    returns=(frame.nav-flow)/frame.nav.shift(1)-1
    return returns.iloc[1:].set_axis(frame.date.iloc[1:]).rename("Portfolio")

def _read_portfolio_twr_index(path:Path)->pd.Series:
    frame=pd.read_csv(path)
    if not {"date","nav"}.issubset(frame.columns): raise ValueError("Ledger NAV must contain date,nav")
    frame["date"]=pd.to_datetime(frame.date,errors="coerce").dt.normalize(); frame["nav"]=pd.to_numeric(frame.nav,errors="coerce")
    frame=frame.dropna(subset=["date","nav"]).sort_values("date").drop_duplicates("date",keep="last")
    if (frame.nav<=0).any(): raise ValueError("Portfolio NAV must be positive")
    flow=pd.to_numeric(frame.get("external_cash_flow",0.0),errors="coerce")
    if not isinstance(flow,pd.Series): flow=pd.Series(float(flow),index=frame.index)
    daily=(frame.nav-flow)/frame.nav.shift(1)-1
    index=pd.Series(index=frame.date,dtype=float)
    if len(frame): index.iloc[0]=100.0
    for i in range(1,len(frame)): index.iloc[i]=index.iloc[i-1]*(1+float(daily.iloc[i]))
    return index.rename("Portfolio_TWR")

def _metrics(returns:pd.Series)->dict[str,Any]:
    r=returns.dropna().astype(float)
    if len(r)<2: raise ValueError("At least two return observations are required")
    equity=(1+r).cumprod(); years=len(r)/252.0; std=float(r.std(ddof=1)); dd=equity/equity.cummax()-1
    return {"observations":len(r),"start":str(r.index.min().date()),"end":str(r.index.max().date()),"cagr":float(equity.iloc[-1]**(1/years)-1) if equity.iloc[-1]>0 else -1.0,"annualized_volatility":std*np.sqrt(252),"sharpe_rf0":float(r.mean()/std*np.sqrt(252)) if std>0 else None,"mdd":float(dd.min()),"total_return":float(equity.iloc[-1]-1)}

def analyze_portfolio(portfolio_nav_path:Path,data_dir:Path,output_dir:Path)->dict[str,Any]:
    portfolio=_read_portfolio_nav(portfolio_nav_path)
    portfolio_index=_read_portfolio_twr_index(portfolio_nav_path)
    benchmarks={}; benchmark_levels={}
    aliases={"gold_rub":"GLDRUB_TOM","cny_rub":"CNYRUB_TOM","rgb_itr":"RGBITR"}
    for path in sorted(data_dir.glob("*_candles.parquet")):
        series_id=path.name.removesuffix("_candles.parquet")
        label=aliases.get(series_id.lower(),series_id.upper())
        levels=_read_price_levels(path)
        benchmark_levels[label]=levels
        benchmarks[label]=levels.pct_change().dropna()
    if not benchmarks: raise FileNotFoundError("No benchmark parquet series found")
    independent={"Portfolio":_metrics(portfolio)}; comparison={}
    for label,series in benchmarks.items():
        if len(series)<2:
            independent[label]={"status":"insufficient_native_history","observations":len(series)}
            comparison[label]={"status":"insufficient_overlap","overlap_observations":0}
            continue
        independent[label]=_metrics(series)
        paired_levels=pd.concat([portfolio_index,benchmark_levels[label]],axis=1,join="inner").dropna()
        paired=paired_levels.pct_change().dropna()
        comparison[label]=({"status":"comparable","overlap_observations":len(paired),"portfolio":_metrics(paired.iloc[:,0]),"benchmark":_metrics(paired.iloc[:,1])} if len(paired)>=2 else {"status":"insufficient_overlap","overlap_observations":len(paired)})
    legs=("MCFTR","RGBITR","CNYRUB_TOM","GLDRUB_TOM")
    if all(k in benchmark_levels for k in legs):
        common_levels=pd.concat([benchmark_levels[k] for k in legs],axis=1,join="inner").dropna()
        common_returns=common_levels.pct_change().dropna()
        if len(common_returns)>=2:
            ew=common_returns.mean(axis=1)
            independent["EqualWeight_4Series"]=_metrics(ew)
            ew_index=(1+ew).cumprod().rename("EqualWeight_4Series")
            paired_levels=pd.concat([portfolio_index,ew_index],axis=1,join="inner").dropna()
            paired=paired_levels.pct_change().dropna()
            comparison["EqualWeight_4Series"]=({"status":"comparable","overlap_observations":len(paired),"portfolio":_metrics(paired.iloc[:,0]),"benchmark":_metrics(paired.iloc[:,1])} if len(paired)>=2 else {"status":"insufficient_overlap","overlap_observations":len(paired)})
    nav_frame=pd.read_csv(portfolio_nav_path)
    stale_counts={}
    max_stale={}
    if "stale_price_age_days" in nav_frame:
        for raw in nav_frame["stale_price_age_days"].dropna():
            try:
                ages=json.loads(raw) if isinstance(raw,str) else {}
            except json.JSONDecodeError:
                ages={}
            for sid,age in ages.items():
                max_stale[sid]=max(max_stale.get(sid,0),int(age))
                if int(age)>0: stale_counts[sid]=stale_counts.get(sid,0)+1
    summary={"annualization_sessions":252,"risk_free_rate":0,"stale_price_diagnostics":{"stale_observations_by_asset":stale_counts,"max_stale_age_days_by_asset":max_stale},"independent_native_history_metrics":independent,"portfolio_window_comparisons":comparison,"equal_weight_convention":"25% each in MCFTR, RGBITR, CNY/RUB and RUB gold; daily rebalanced on dates common to all four constituents","missing_data_policy":"native histories remain independent; pairwise comparisons intersect only portfolio and one benchmark; no fill or interpolation","portfolio_nav_source":str(portfolio_nav_path)}
    output_dir.mkdir(parents=True,exist_ok=True)
    (output_dir/"portfolio_report.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    fig,ax=plt.subplots(figsize=(12,6)); portfolio_index.plot(ax=ax,label="Portfolio")
    for label,levels in benchmark_levels.items():
        paired_levels=pd.concat([portfolio_index,levels],axis=1,join="inner").dropna()
        if not paired_levels.empty:
            portfolio_normalized=paired_levels.iloc[:,0]/paired_levels.iloc[0,0]*100
            benchmark_normalized=paired_levels.iloc[:,1]/paired_levels.iloc[0,1]*100
            portfolio_normalized.plot(ax=ax,label=f"Portfolio vs {label}")
            benchmark_normalized.plot(ax=ax,label=label)
    ax.set_title("Portfolio and benchmarks on independent overlap windows"); ax.set_ylabel("Growth of 100"); ax.legend(); ax.grid(True,alpha=.25)
    fig.tight_layout(); fig.savefig(output_dir/"equity_curves.png",dpi=160); plt.close(fig)
    return summary
