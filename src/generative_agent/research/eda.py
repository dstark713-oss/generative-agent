"""Historical EDA for configured market reference series; not a forecasting model."""
from __future__ import annotations

from pathlib import Path
from typing import Any
import math

import numpy as np
import pandas as pd
import yaml
import ruptures as rpt


def read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        value = yaml.safe_load(f)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def load_prices(root: Path, config: dict[str, Any]) -> tuple[dict[str, pd.Series], list[dict]]:
    universe = read_yaml(root / config["universe_path"])
    prices: dict[str, pd.Series] = {}
    specs = []
    failures = []
    for spec in universe["research_series"]:
        if not spec.get("enabled", True):
            continue
        sid = spec["id"]
        path = root / config["data_dir"] / f"{sid}_candles.parquet"
        specs.append(spec)
        try:
            if not path.exists():
                raise FileNotFoundError(path)
            frame = pd.read_parquet(path)
            if not {"begin", "close"}.issubset(frame.columns):
                raise ValueError("required columns begin/close are missing")
            dates = pd.to_datetime(frame["begin"], errors="coerce")
            close = pd.to_numeric(frame["close"], errors="coerce")
            series = pd.Series(close.to_numpy(), index=dates, name=sid)
            series = series[~series.index.isna()].sort_index()
            if series.index.has_duplicates:
                raise ValueError("duplicate timestamps; refusing silent deduplication")
            series = series.replace([np.inf, -np.inf], np.nan).dropna()
            series = series[series > 0]
            if series.empty:
                raise ValueError("no positive close observations")
            prices[sid] = series
        except Exception as exc:
            failures.append(f"{sid}: {type(exc).__name__}: {exc}")
    if failures:
        raise RuntimeError("Incomplete configured universe:\n" + "\n".join(failures))
    return prices, specs


def returns_of(prices: dict[str, pd.Series]) -> dict[str, pd.Series]:
    return {k: np.log(v).diff().dropna().rename(k) for k, v in prices.items()}


def acf(x: np.ndarray, lag: int = 1) -> float:
    if len(x) <= lag + 2 or np.std(x) == 0:
        return float("nan")
    return float(np.corrcoef(x[:-lag], x[lag:])[0, 1])


def slope(x: np.ndarray) -> float:
    return float(np.polyfit(np.arange(len(x)), x, 1)[0]) if len(x) >= 3 else float("nan")


def streak(signs: np.ndarray, target: int) -> int:
    best = run = 0
    for v in signs:
        run = run + 1 if v == target else 0
        best = max(best, run)
    return best


def univariate(prices: dict[str, pd.Series], horizons: list[int], quantiles: list[float]) -> pd.DataFrame:
    rows = []
    for sid, price in prices.items():
        ret = np.log(price).diff().dropna()
        x = ret.to_numpy(dtype=float)
        sd = float(np.std(x, ddof=1)) if len(x) > 1 else float("nan")
        z = (x - np.mean(x)) / np.std(x) if len(x) and np.std(x) else np.array([])
        signs = np.sign(x)
        row: dict[str, Any] = {
            "series": sid, "n_returns": len(x), "date_start": str(ret.index.min().date()),
            "date_end": str(ret.index.max().date()), "mean_daily": float(np.mean(x)),
            "median_daily": float(np.median(x)), "std_daily": sd,
            "skew": float(np.mean(z**3)) if len(z) >= 3 else float("nan"),
            "excess_kurtosis": float(np.mean(z**4)-3) if len(z) >= 4 else float("nan"),
            "positive_share": float(np.mean(x > 0)), "negative_share": float(np.mean(x < 0)),
            "acf_1": acf(x, 1), "acf_5": acf(x, 5),
            "sign_persistence": float(np.mean(signs[1:] == signs[:-1])) if len(signs) > 1 else float("nan"),
            "positive_longest_streak": streak(signs, 1), "negative_longest_streak": streak(signs, -1),
        }
        for q in quantiles:
            row[f"q{int(q*100):02d}"] = float(np.quantile(x, q))
        for h in horizons:
            row[f"momentum_{h}d"] = float(ret.tail(h).sum()) if len(ret) >= h else float("nan")
            denom = ret.tail(h).std(ddof=1) * math.sqrt(h) if len(ret) >= h else float("nan")
            row[f"momentum_vol_adj_{h}d"] = float(ret.tail(h).sum()/denom) if denom and np.isfinite(denom) else float("nan")
            p = np.log(price).tail(h+1).to_numpy()
            if len(p) >= max(5, h//2):
                diffs = np.diff(p)
                direction = np.sign(p[-1]-p[0])
                row[f"trend_er_{h}d"] = float(abs(p[-1]-p[0])/np.abs(diffs).sum()) if np.abs(diffs).sum() else float("nan")
                row[f"trend_slope_{h}d"] = slope(p)
                row[f"trend_r2_{h}d"] = float(np.corrcoef(np.arange(len(p)), p)[0,1]**2) if np.std(p) else float("nan")
                row[f"trend_directional_consistency_{h}d"] = float(np.mean(np.sign(diffs)==direction)) if direction else float("nan")
            else:
                for metric in ("trend_er", "trend_slope", "trend_r2", "trend_directional_consistency"):
                    row[f"{metric}_{h}d"] = float("nan")
        for h in horizons:
            previous = ret.iloc[-2*h:-h] if len(ret) >= 2*h else pd.Series(dtype=float)
            row[f"momentum_acceleration_{h}d"] = float(ret.tail(h).sum()-previous.sum()) if len(previous)==h else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


def run_lengths(mask: np.ndarray) -> list[int]:
    out, run = [], 0
    for active in mask:
        if active:
            run += 1
        elif run:
            out.append(run)
            run = 0
    if run:
        out.append(run)
    return out


def volatility(prices: dict[str, pd.Series], windows: list[int], qs: list[float]) -> tuple[pd.DataFrame, pd.DataFrame]:
    summary, episodes = [], []
    for sid, price in prices.items():
        ret = np.log(price).diff()
        for w in windows:
            rv = ret.rolling(w, min_periods=max(5, w//2)).std(ddof=1) * math.sqrt(252)
            valid = rv.dropna()
            rv_delta = np.sign(valid.diff().dropna().to_numpy())
            log_rv = np.log(valid.clip(lower=1e-12))
            half = max(3, len(log_rv)//2)
            rv_acceleration = slope(np.diff(log_rv.tail(2*half).to_numpy())) if len(log_rv)>=2*half else float("nan")
            summary.append({
                "series": sid, "window": w, "n": len(valid),
                "rv_latest_annualized": float(valid.iloc[-1]) if len(valid) else float("nan"),
                "rv_median_annualized": float(valid.median()) if len(valid) else float("nan"),
                "rv_p90_annualized": float(valid.quantile(.9)) if len(valid) else float("nan"),
                "volatility_of_volatility": float(valid.std(ddof=1)) if len(valid)>1 else float("nan"),
                "log_rv_slope": slope(np.log(valid.tail(w).clip(lower=1e-12)).to_numpy()) if len(valid)>=5 else float("nan"),
                "rv_autocorr_1": acf(valid.to_numpy(), 1),
                "log_rv_acceleration": rv_acceleration,
                "longest_rising_vol_streak": streak(rv_delta, 1),
                "longest_falling_vol_streak": streak(rv_delta, -1),
            })
            for q in qs:
                # The threshold is based only on observations strictly before the tested observation.
                threshold = rv.expanding(min_periods=max(60, w)).quantile(q).shift(1)
                eligible = threshold.notna()
                active = (rv > threshold).fillna(False)
                lengths = run_lengths(active.to_numpy())
                episodes.append({
                    "series": sid, "window": w, "threshold_quantile": q,
                    "threshold_method": "expanding_past_only_shift_1",
                    "eligible_days": int(eligible.sum()),
                    "high_vol_share": float(active[eligible].mean()) if eligible.any() else float("nan"),
                    "episode_count": len(lengths),
                    "mean_episode_days": float(np.mean(lengths)) if lengths else float("nan"),
                    "max_episode_days": max(lengths) if lengths else 0,
                })
    return pd.DataFrame(summary), pd.DataFrame(episodes)


def relative_strength(returns: dict[str, pd.Series], horizons: list[int], excluded: set[frozenset[str]]) -> pd.DataFrame:
    rows, ids = [], list(returns)
    for i, a in enumerate(ids):
        for b in ids[i+1:]:
            if frozenset((a,b)) in excluded:
                continue
            pair = pd.concat([returns[a].rename("a"), returns[b].rename("b")], axis=1, join="inner").dropna()
            if pair.empty:
                continue
            rs = pair.a-pair.b
            row = {"asset_a":a,"asset_b":b,"n_common":len(rs),
                   "date_start":str(rs.index.min().date()),"date_end":str(rs.index.max().date()),
                   "rs_mean_daily":float(rs.mean()),"rs_vol_daily":float(rs.std(ddof=1)),
                   "rs_positive_share":float((rs>0).mean()),
                   "rs_persistence":float((np.sign(rs.to_numpy()[1:])==np.sign(rs.to_numpy()[:-1])).mean()) if len(rs)>1 else float("nan"),
                   "rs_volatility_20d":float(rs.tail(20).std(ddof=1)) if len(rs)>=20 else float("nan"),
                   "rs_reversal_20d":float(np.sign(rs.tail(20).sum()) != np.sign(rs.iloc[-40:-20].sum())) if len(rs)>=40 else float("nan")}
            for h in horizons:
                row[f"rs_{h}d"] = float(rs.tail(h).sum()) if len(rs)>=h else float("nan")
                previous = rs.iloc[-2*h:-h] if len(rs)>=2*h else pd.Series(dtype=float)
                row[f"rs_acceleration_{h}d"] = float(rs.tail(h).sum()-previous.sum()) if len(previous)==h else float("nan")
            rows.append(row)
    return pd.DataFrame(rows)


def dependencies(returns: dict[str, pd.Series], lag_max: int) -> tuple[pd.DataFrame,pd.DataFrame]:
    corr_rows, lag_rows, ids = [], [], list(returns)
    for i,a in enumerate(ids):
        for b in ids[i+1:]:
            pair = pd.concat([returns[a].rename("a"),returns[b].rename("b")],axis=1,join="inner").dropna()
            if len(pair)<30:
                continue
            x,y = pair.a.to_numpy(),pair.b.to_numpy()
            cutoff=np.quantile(x,.2)
            downside=y[x<=cutoff]
            corr_rows.append({"asset_a":a,"asset_b":b,"n_common":len(pair),
                "pearson":float(np.corrcoef(x,y)[0,1]),
                "spearman":float(np.corrcoef(pair.a.rank(method="average").to_numpy(),pair.b.rank(method="average").to_numpy())[0,1]),
                "downside_corr":float(np.corrcoef(x[x<=cutoff],downside)[0,1]) if len(downside)>3 and np.std(downside)>0 else float("nan"),
                "joint_negative_share":float(np.mean((x<0)&(y<0))),
                "joint_bottom_decile_share":float(np.mean((x<=np.quantile(x,.1))&(y<=np.quantile(y,.1))))})
            for lag in range(-lag_max,lag_max+1):
                xx,yy=(x[-lag:],y[:lag]) if lag<0 else ((x[:-lag],y[lag:]) if lag>0 else (x,y))
                value=float(np.corrcoef(xx,yy)[0,1]) if len(xx)>3 and np.std(xx)>0 and np.std(yy)>0 else float("nan")
                lag_rows.append({"asset_a":a,"asset_b":b,"lag_b_sessions":lag,"correlation":value,"n":len(xx)})
    return pd.DataFrame(corr_rows),pd.DataFrame(lag_rows)


def pelt_break_dates(series: pd.Series, min_segment: int) -> list[str]:
    values = series.to_numpy(dtype=float)
    values = values[np.isfinite(values)]
    if len(values) < 2 * min_segment:
        return []
    variance = float(np.var(values))
    if variance <= 0:
        return []
    penalty = 3.0 * math.log(len(values)) * variance
    endpoints = rpt.Pelt(model="l2", min_size=min_segment, jump=5).fit(values.reshape(-1, 1)).predict(pen=penalty)
    return [str(series.index[min(point, len(series)) - 1].date()) for point in endpoints[:-1]]


def structural(returns: dict[str,pd.Series],window:int)->pd.DataFrame:
    rows=[]
    for sid,r in returns.items():
        mean=r.rolling(window,min_periods=max(30,window//2)).mean()
        vol=r.rolling(window,min_periods=max(30,window//2)).std(ddof=1)
        x=r.to_numpy()
        z=(x-x.mean())/x.std(ddof=1) if len(x)>2 and x.std(ddof=1)>0 else np.array([])
        cusum=float(np.max(np.abs(np.cumsum(z)))/math.sqrt(len(z))) if len(z) else float("nan")
        mean_breaks=pelt_break_dates(r, max(30, window//4))
        vol_breaks=pelt_break_dates(r.abs(), max(30, window//4))
        rows.append({"series":sid,"window":window,"n":len(r),"rolling_mean_latest":float(mean.dropna().iloc[-1]) if mean.notna().any() else float("nan"),
            "rolling_vol_latest":float(vol.dropna().iloc[-1]) if vol.notna().any() else float("nan"),
            "rolling_mean_range":float(mean.max()-mean.min()) if mean.notna().any() else float("nan"),
            "rolling_vol_range":float(vol.max()-vol.min()) if vol.notna().any() else float("nan"),
            "cusum_mean_screen":cusum,"pelt_return_mean_breaks":"; ".join(mean_breaks),
            "pelt_abs_return_breaks":"; ".join(vol_breaks)})
    return pd.DataFrame(rows)


def high_volatility_flags(prices: dict[str, pd.Series], window: int = 20, quantile: float = .90) -> dict[str, pd.Series]:
    flags = {}
    for sid, price in prices.items():
        ret = np.log(price).diff()
        rv = ret.rolling(window, min_periods=max(5, window//2)).std(ddof=1) * math.sqrt(252)
        threshold = rv.expanding(min_periods=60).quantile(quantile).shift(1)
        flags[sid] = (rv > threshold).fillna(False).rename(sid)
    return flags


def regime_comparison(prices: dict[str, pd.Series], returns: dict[str, pd.Series]) -> pd.DataFrame:
    flags = high_volatility_flags(prices)
    rows, ids = [], list(returns)
    for i, a in enumerate(ids):
        for b in ids[i+1:]:
            pair = pd.concat([returns[a].rename("a"), returns[b].rename("b"),
                              flags[a].rename("flag_a"), flags[b].rename("flag_b")],
                             axis=1, join="inner").dropna()
            if len(pair) < 60:
                continue
            stress = pair.flag_a.astype(bool) | pair.flag_b.astype(bool)
            normal = ~stress
            def corr(mask: pd.Series) -> float:
                sample = pair.loc[mask, ["a", "b"]]
                return float(np.corrcoef(sample.a, sample.b)[0, 1]) if len(sample) > 3 and sample.a.std() > 0 and sample.b.std() > 0 else float("nan")
            stressed = pair.loc[stress]
            calm = pair.loc[normal]
            rows.append({
                "asset_a": a, "asset_b": b, "n_common": len(pair),
                "high_vol_either_days": int(stress.sum()), "normal_days": int(normal.sum()),
                "corr_high_vol_either": corr(stress), "corr_normal": corr(normal),
                "corr_difference": corr(stress)-corr(normal) if stress.sum()>3 and normal.sum()>3 else float("nan"),
                "joint_negative_high_vol": float(((stressed.a<0)&(stressed.b<0)).mean()) if len(stressed) else float("nan"),
                "joint_negative_normal": float(((calm.a<0)&(calm.b<0)).mean()) if len(calm) else float("nan"),
                "rs_mean_high_vol": float((stressed.a-stressed.b).mean()) if len(stressed) else float("nan"),
                "rs_mean_normal": float((calm.a-calm.b).mean()) if len(calm) else float("nan"),
            })
    return pd.DataFrame(rows)


def features(prices:dict[str,pd.Series],returns:dict[str,pd.Series],windows:list[int])->pd.DataFrame:
    cols={}
    for sid,p in prices.items():
        cols[f"{sid}__close"]=p
        cols[f"{sid}__log_return"]=returns[sid]
        for w in windows:
            cols[f"{sid}__momentum_{w}d"]=returns[sid].rolling(w,min_periods=w).sum()
            cols[f"{sid}__realized_vol_{w}d"]=returns[sid].rolling(w,min_periods=max(5,w//2)).std(ddof=1)*math.sqrt(252)
    return pd.concat(cols,axis=1).sort_index()


def md_table(frame:pd.DataFrame)->str:
    if frame.empty:
        return "_No observations available._"
    view=frame.head(40).copy()
    for col in view.select_dtypes(include="number"):
        view[col]=view[col].map(lambda v:"" if pd.isna(v) else f"{v:.5g}")
    columns=[str(c) for c in view.columns]
    lines=["| "+" | ".join(columns)+" |","| "+" | ".join("---" for _ in columns)+" |"]
    for values in view.itertuples(index=False,name=None):
        cells=[str(v).replace("|","\\|").replace("\\n"," ") for v in values]
        lines.append("| "+" | ".join(cells)+" |")
    return "\n".join(lines)


def generate_report(specs:list[dict],prices:dict[str,pd.Series],tables:dict[str,pd.DataFrame],config:dict)->str:
    coverage=pd.DataFrame([{"series":k,"observations":len(v),"first_date":str(v.index.min().date()),"last_date":str(v.index.max().date())} for k,v in prices.items()])
    corr=tables["dependencies"]
    lag=tables["lead_lag"]
    if not lag.empty:
        idx=lag.groupby(["asset_a","asset_b"])["correlation"].apply(lambda s:s.abs().idxmax()).to_numpy()
        lag=lag.loc[idx]
    return f"""# Exploratory Data Analysis: Market Reference Series

> Generated {pd.Timestamp.now(tz="UTC").isoformat()}. Historical description only, not a forecast or trading signal.

## 1. Scope

EDA reads the already downloaded local Parquet candles. It does not call MOEX, rerun Data Audit, repair source data, or mutate source files. A complete run requires every enabled series in the configured research universe.

Series: {", ".join(s["id"] for s in specs)}. Horizons: {config["horizons"]} trading observations.

## 2. Data coverage

{md_table(coverage)}

Univariate metrics retain each series' own observed timestamps. Cross-market metrics use exact timestamp intersections. No forward fill, calendar interpolation, or synthetic observations are introduced.

## 3. Univariate distributions, momentum and trendiness

Daily close-to-close log return is ln(P[t]/P[t-1]). Moments and quantiles are empirical. Momentum is the sum of the last h log returns. Volatility-adjusted momentum divides this sum by the sample standard deviation over that window times sqrt(h); it is descriptive, not a forecast Sharpe ratio.

Trendiness includes the efficiency ratio abs(net log-price move)/sum(abs(daily log-price moves)), OLS slope and R-squared on log price, and directional consistency. Sign persistence and longest positive/negative streaks describe observed return sequences.

{md_table(tables["univariate"])}

## 4. Volatility dynamics and high-volatility episodes

Realized volatility is rolling sample standard deviation of daily log returns, annualized by sqrt(252). Persistence uses lag-1 autocorrelation of rolling volatility. Volatility-of-volatility and log-volatility slope provide complementary measures.

High-volatility thresholds are expanding quantiles of prior observations shifted by one observation. Today's value cannot influence its own threshold. The first eligible threshold requires at least max(60, window) observations. Episodes are descriptive, not a regime classifier.

{md_table(tables["volatility"])}

### High-volatility episodes

{md_table(tables["high_volatility_episodes"])}

## 5. Relative strength

Pairwise relative strength is the difference between aligned log returns, equivalent to the log change in relative wealth. Positive values favour asset A. Price-return and total-return versions of the same index family are excluded from cross-market ranking: IMOEX/MCFTR and RGBI/RGBITR. Their differences are methodology comparisons, not independent markets.

{md_table(tables["relative_strength"])}

## 6. Cross-market dependencies

Pearson and Spearman correlations use exact common dates. Downside correlation conditions on A being at or below its own 20th percentile. Joint-negative share counts simultaneous negative returns; joint-bottom-decile share counts observations where both series are in their own bottom deciles. These are sample summaries, not formal asymptotic tail-dependence coefficients.

Lead-lag convention: positive lag compares A at t with B at t+lag. It does not establish causality or tradable predictability. Selecting the largest absolute lag correlation creates a multiple-comparison problem.

### Pairwise dependence

{md_table(corr)}

### Maximum absolute lead-lag correlations (exploratory)

{md_table(lag)}

## 7. High-volatility regime dependence

For each pair, the stress subset is defined when either series is flagged high-volatility by its own trailing 90th-percentile 20-observation realized-volatility threshold. Correlation, joint-negative frequency and relative-strength mean are compared between stress and non-stress observations. These conditional samples can be small and the comparison is descriptive, not causal.

{md_table(tables["regime_comparison"])}

## 8. Structural stability and candidate change points

Rolling mean/volatility ranges and a standardized cumulative-sum statistic screen parameter instability. PELT is applied to returns (mean changes) and absolute returns (volatility-level changes), with a minimum segment length and a BIC-like variance-scaled penalty. Returned dates are candidate statistical change points, not economic regime boundaries. They require penalty/minimum-segment sensitivity, dependence-aware inference and economic validation.

{md_table(tables["structural"])}

## 9. Interpretation constraints

- This is not a repeat of Data Audit. Load-time checks reject missing columns, duplicate timestamps, and non-positive closes.
- IMOEX/MCFTR and RGBI/RGBITR are related index constructions, not independent markets.
- GLDRUB_TOM combines gold and RUB effects; it is not pure gold.
- Gold/CNY volume data are unavailable; index volumes are not comparable with traded-security volume. No volume indicators are calculated.
- MCFTR/RGBITR are treated as close-only. No intraday range estimator is inferred from repeated OHLC fields.
- Weekend/irregular timestamps are preserved; no exchange calendar is imposed.
- Correlation and lead-lag are descriptive, not causal.
- Rolling windows overlap, reducing effective sample size. Tail estimates can be noisy.
- This pass does not apply block-bootstrap confidence intervals or multiple-testing corrections.
- Historical EDA does not define future scenario probabilities. Those belong to the separate LLM scenario and forecast-contract layer.

## 10. Research gaps

1. Add an authoritative session calendar before interpreting gaps or cross-market timing.
2. Decompose RUB gold into global gold and FX contributions using independent series.
3. Evaluate dependence stability with block bootstrap and rolling-window sensitivity.
4. Test candidate structural breaks with explicitly specified procedures and corrected inference.
5. Keep price-return/total-return comparisons separate from cross-asset RS rankings.
6. Use EDA as empirical context and calibration evidence, not as a substitute for forward scenario reasoning.

## 11. Reproducibility

Run from the repository root:

    python scripts/research/run_eda.py

The command regenerates this report, a local Parquet feature panel, and CSV tables under data/processed/eda/. Local data outputs are git-ignored and are not committed.
"""


def run(root:Path,config_path:Path|None=None,report_path:Path|None=None)->dict[str,Path]:
    config=read_yaml(config_path or root/"config/research/eda.yaml")
    prices,specs=load_prices(root,config)
    rets=returns_of(prices)
    horizons=list(config["horizons"])
    tables={}
    tables["univariate"]=univariate(prices,horizons,list(config["distribution_quantiles"]))
    tables["volatility"],tables["high_volatility_episodes"]=volatility(prices,list(config["volatility_windows"]),list(config["high_vol_quantiles"]))
    excluded={frozenset(x) for x in config["excluded_rs_pairs"]}
    tables["relative_strength"]=relative_strength(rets,horizons,excluded)
    tables["dependencies"],tables["lead_lag"]=dependencies(rets,int(config["lead_lag_max_sessions"]))
    tables["structural"]=structural(rets,int(config["structural_window"]))
    tables["regime_comparison"]=regime_comparison(prices,rets)
    out=root/config["output_dir"]
    out.mkdir(parents=True,exist_ok=True)
    outputs={}
    for name,frame in tables.items():
        path=out/f"{name}.csv"
        frame.to_csv(path,index=False)
        outputs[name]=path
    feature_path=out/"feature_panel.parquet"
    features(prices,rets,horizons).to_parquet(feature_path)
    report_path=report_path or root/"docs/research/EDA_REPORT.md"
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text(generate_report(specs,prices,tables,config),encoding="utf-8")
    return {"report":report_path,"features":feature_path,**outputs}
