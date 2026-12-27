"""Compare supplied daily portfolio history with MOEX benchmarks."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BENCHMARK_FILES = {"MCFTR":"mcftr_candles.parquet","RGBITR":"rgb_itr_candles.parquet","GLDRUB_TOM":"gold_rub_candles.parquet","CNYRUB_TOM":"cny_rub_candles.parquet"}

def _read_price_returns(path: Path) -> pd.Series:
    frame = pd.read_parquet(path); date_col = "begin" if "begin" in frame.columns else "date"
    if date_col not in frame or "close" not in frame: raise ValueError(f"{path}: expected begin/date and close columns")
    frame[date_col] = pd.to_datetime(frame[date_col],errors="coerce",utc=True).dt.tz_convert(None).dt.normalize()
    frame["close"] = pd.to_numeric(frame["close"],errors="coerce"); frame=frame.dropna(subset=[date_col,"close"]).sort_values(date_col).drop_duplicates(date_col,keep="last")
    if (frame["close"]<=0).any(): raise ValueError(f"{path}: close prices must be positive")
    return frame.set_index(date_col)["close"].pct_change().rename(path.stem)

def _read_portfolio(path: Path) -> pd.Series:
    frame=pd.read_csv(path); date_col="date" if "date" in frame else "begin" if "begin" in frame else None
    if date_col is None: raise ValueError("Portfolio CSV must contain date (or begin) plus nav or return")
    value_col=next((c for c in ("nav","portfolio_nav","return","daily_return") if c in frame),None)
    if value_col is None: raise ValueError("Portfolio CSV needs nav/portfolio_nav or return/daily_return")
    frame[date_col]=pd.to_datetime(frame[date_col],errors="coerce",utc=True).dt.tz_convert(None).dt.normalize(); frame[value_col]=pd.to_numeric(frame[value_col],errors="coerce")
    frame=frame.dropna(subset=[date_col,value_col]).sort_values(date_col).drop_duplicates(date_col,keep="last")
    if value_col in ("nav","portfolio_nav"):
        if (frame[value_col]<=0).any(): raise ValueError("Portfolio NAV must be positive")
        values=frame.set_index(date_col)[value_col].pct_change()
    else: values=frame.set_index(date_col)[value_col]
    if (values.dropna() < -1).any(): raise ValueError("Daily simple returns cannot be below -100%")
    return values.rename("Portfolio")

def _metrics(returns: pd.Series) -> dict[str,Any]:
    r=returns.dropna().astype(float)
    if len(r)<2: raise ValueError("At least two daily return observations are required")
    equity=(1+r).cumprod(); years=len(r)/252.0
    cagr=float(equity.iloc[-1]**(1/years)-1) if equity.iloc[-1]>0 else -1.0
    std=float(r.std(ddof=1)); sharpe=float(r.mean()/std*np.sqrt(252)) if std>0 else None
    drawdown=equity/equity.cummax()-1
    return {"observations":int(len(r)),"start":str(r.index.min().date()),"end":str(r.index.max().date()),"cagr":cagr,"annualized_volatility":std*np.sqrt(252),"sharpe_rf0":sharpe,"mdd":float(drawdown.min()),"total_return":float(equity.iloc[-1]-1)}

def analyze_portfolio(portfolio_path: Path,data_dir: Path,output_dir: Path) -> dict[str,Any]:
    series={"Portfolio":_read_portfolio(portfolio_path)}
    for label,filename in BENCHMARK_FILES.items():
        path=data_dir/filename
        if not path.exists(): raise FileNotFoundError(f"Required benchmark data missing: {path}")
        series[label]=_read_price_returns(path)
    returns=pd.concat(series.values(),axis=1,join="inner").dropna()
    if returns.empty: raise ValueError("No common dates across portfolio and all four benchmark series")
    returns["EqualWeight_MCFTR_RGBITR_GLDRUB_CNYRUB"]=returns[["MCFTR","RGBITR","GLDRUB_TOM","CNYRUB_TOM"]].mean(axis=1)
    metrics={name:_metrics(returns[name]) for name in returns.columns}; equity=(1+returns).cumprod(); drawdowns=equity/equity.cummax()-1
    output_dir.mkdir(parents=True,exist_ok=True); returns.to_csv(output_dir/"daily_returns.csv",index_label="date"); equity.to_csv(output_dir/"equity_curves.csv",index_label="date")
    summary={"portfolio_input":str(portfolio_path),"common_start":str(returns.index.min().date()),"common_end":str(returns.index.max().date()),"observations":int(len(returns)),"annualization_sessions":252,"risk_free_rate":0,"equal_weight_convention":"25% each, rebalanced daily on common observed dates","missing_data_policy":"strict common-date intersection; no forward-fill or interpolation","metrics":metrics}
    (output_dir/"portfolio_report.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    fig,ax=plt.subplots(figsize=(12,6)); (equity*100).plot(ax=ax); ax.set_title("Portfolio and benchmark equity curves (start = 100)"); ax.set_ylabel("Index"); ax.grid(True,alpha=.25); fig.tight_layout(); fig.savefig(output_dir/"equity_curves.png",dpi=160); plt.close(fig)
    fig,ax=plt.subplots(figsize=(12,5)); (drawdowns*100).plot(ax=ax); ax.set_title("Drawdown comparison"); ax.set_ylabel("Drawdown, %"); ax.grid(True,alpha=.25); fig.tight_layout(); fig.savefig(output_dir/"drawdowns.png",dpi=160); plt.close(fig)
    return summary
