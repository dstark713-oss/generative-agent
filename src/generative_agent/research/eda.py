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
            rv = ret.rolling(w, min_periods=max(5, w // 2)).std(ddof=1) * math.sqrt(252)
            valid = rv.dropna()
            log_rv = np.log(valid.clip(lower=1e-12))
            prior, latest = log_rv.iloc[-2 * w:-w], log_rv.iloc[-w:]
            acceleration = slope(latest.to_numpy()) - slope(prior.to_numpy()) if len(prior) == w and len(latest) == w else float("nan")
            nonoverlap_rv = valid.iloc[::w]
            delta = np.sign(valid.diff().dropna().to_numpy())
            summary.append({
                "series": sid, "window": w, "n": len(valid),
                "rv_latest_annualized": float(valid.iloc[-1]) if len(valid) else float("nan"),
                "rv_median_annualized": float(valid.median()) if len(valid) else float("nan"),
                "rv_p90_annualized": float(valid.quantile(.9)) if len(valid) else float("nan"),
                "volatility_of_volatility": float(valid.std(ddof=1)) if len(valid) > 1 else float("nan"),
                "log_rv_slope_latest_window": slope(latest.to_numpy()) if len(latest) >= 5 else float("nan"),
                "abs_return_acf_1": acf(ret.abs().dropna().to_numpy(), 1),
                "squared_return_acf_1": acf(ret.pow(2).dropna().to_numpy(), 1),
                "nonoverlap_rv_n": len(nonoverlap_rv),
                "nonoverlap_rv_acf_1": acf(nonoverlap_rv.to_numpy(), 1),
                "log_rv_slope_acceleration": acceleration,
                "longest_rising_vol_streak": streak(delta, 1),
                "longest_falling_vol_streak": streak(delta, -1),
            })
            for q in qs:
                threshold = rv.expanding(min_periods=max(60, w)).quantile(q).shift(1)
                eligible = threshold.notna()
                active = (rv > threshold) & eligible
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


def historical_momentum(returns: dict[str, pd.Series], horizons: list[int], quantiles: list[float]) -> pd.DataFrame:
    """Summarize the full historical distribution of trailing cumulative returns."""
    rows = []
    for sid, ret in returns.items():
        for h in horizons:
            values = ret.rolling(h, min_periods=h).sum().dropna()
            if values.empty:
                continue
            row: dict[str, Any] = {
                "series": sid, "horizon": h, "n_observations": len(values),
                "mean": float(values.mean()), "median": float(values.median()),
                "positive_share": float((values > 0).mean()),
                "negative_share": float((values < 0).mean()),
                "min": float(values.min()), "max": float(values.max()),
            }
            for q in quantiles:
                row[f"q{int(q * 100):02d}"] = float(values.quantile(q))
            rows.append(row)
    return pd.DataFrame(rows)


def historical_relative_strength(
    returns: dict[str, pd.Series], horizons: list[int], excluded: set[frozenset[str]],
) -> pd.DataFrame:
    """Summarize historical rolling relative-return distributions and leadership spells."""
    rows = []
    ids = list(returns)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if frozenset((a, b)) in excluded:
                continue
            pair = pd.concat([returns[a].rename("a"), returns[b].rename("b")], axis=1, join="inner").dropna()
            if pair.empty:
                continue
            rs = pair.a - pair.b
            positive_runs = run_lengths((rs > 0).to_numpy())
            negative_runs = run_lengths((rs < 0).to_numpy())
            daily = {
                "asset_a": a, "asset_b": b, "n_common": len(rs),
                "rs_positive_share": float((rs > 0).mean()),
                "rs_negative_share": float((rs < 0).mean()),
                "daily_rs_sign_persistence": float(np.mean(np.sign(rs.to_numpy()[1:]) == np.sign(rs.to_numpy()[:-1]))) if len(rs) > 1 else float("nan"),
                "positive_leadership_episode_count": len(positive_runs),
                "negative_leadership_episode_count": len(negative_runs),
                "positive_leadership_median_days": float(np.median(positive_runs)) if positive_runs else 0.0,
                "negative_leadership_median_days": float(np.median(negative_runs)) if negative_runs else 0.0,
                "positive_leadership_max_days": max(positive_runs, default=0),
                "negative_leadership_max_days": max(negative_runs, default=0),
            }
            for h in horizons:
                values = rs.rolling(h, min_periods=h).sum().dropna()
                if values.empty:
                    continue
                row = dict(daily)
                row.update({
                    "horizon": h, "n_horizon_observations": len(values),
                    "rs_mean": float(values.mean()), "rs_median": float(values.median()),
                    "rs_positive_share": float((values > 0).mean()),
                    "rs_negative_share": float((values < 0).mean()),
                    "rs_q05": float(values.quantile(.05)), "rs_q25": float(values.quantile(.25)),
                    "rs_q75": float(values.quantile(.75)), "rs_q95": float(values.quantile(.95)),
                    "rs_min": float(values.min()), "rs_max": float(values.max()),
                })
                rows.append(row)
    return pd.DataFrame(rows)


def conditional_forward_outcomes(
    returns: dict[str, pd.Series], horizons: list[int],
    excluded: set[frozenset[str]],
) -> pd.DataFrame:
    """Describe forward outcomes conditional on trailing MOM or RS quintiles.

    Quintiles are retrospective full-sample descriptive buckets, not point-in-time
    trading signals. Forward windows overlap; counts are not independent samples.
    """
    rows = []

    def add_condition(kind: str, label: str, signal: pd.Series, forward: pd.Series, h: int) -> None:
        sample = pd.concat([signal.rename("signal"), forward.rename("forward")], axis=1).dropna()
        if len(sample) < 10:
            return
        buckets = np.ceil(sample.signal.rank(method="first", pct=True) * 5).clip(1, 5).astype(int)
        sample = sample.assign(signal_quintile=buckets)
        for bucket, group in sample.groupby("signal_quintile", sort=True):
            outcomes = group.forward
            rows.append({
                "signal_type": kind, "series_or_pair": label, "horizon": h,
                "signal_quintile": int(bucket), "n": len(group),
                "signal_median": float(group.signal.median()),
                "forward_mean": float(outcomes.mean()),
                "forward_median": float(outcomes.median()),
                "forward_positive_share": float((outcomes > 0).mean()),
                "forward_q05": float(outcomes.quantile(.05)),
                "forward_q95": float(outcomes.quantile(.95)),
            })

    for sid, ret in returns.items():
        for h in horizons:
            signal = ret.rolling(h, min_periods=h).sum()
            forward = ret.shift(-1).rolling(h, min_periods=h).sum().shift(-(h - 1))
            add_condition("momentum", sid, signal, forward, h)

    ids = list(returns)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if frozenset((a, b)) in excluded:
                continue
            pair = pd.concat([returns[a].rename("a"), returns[b].rename("b")], axis=1, join="inner").dropna()
            rs = pair.a - pair.b
            label = f"{a}_vs_{b}"
            for h in horizons:
                signal = rs.rolling(h, min_periods=h).sum()
                forward = rs.shift(-1).rolling(h, min_periods=h).sum().shift(-(h - 1))
                add_condition("relative_strength", label, signal, forward, h)
    return pd.DataFrame(rows)


def subperiod_distributions(returns: dict[str, pd.Series], horizons: list[int], excluded: set[frozenset[str]]) -> pd.DataFrame:
    """Compare trailing MOM and pairwise RS distributions across fixed historical eras."""
    periods = [
        ("2003-2007", "2003-01-01", "2007-12-31"),
        ("2008-2013", "2008-01-01", "2013-12-31"),
        ("2014-2019", "2014-01-01", "2019-12-31"),
        ("2020-2021", "2020-01-01", "2021-12-31"),
        ("2022-2026", "2022-01-01", "2026-12-31"),
    ]
    rows: list[dict[str, Any]] = []
    def append_distribution(kind: str, label: str, values: pd.Series, h: int) -> None:
        for period, start, end in periods:
            sample = values.loc[(values.index >= start) & (values.index <= end)].dropna()
            if sample.empty:
                continue
            rows.append({
                "signal_type": kind, "series_or_pair": label, "horizon": h, "subperiod": period,
                "date_start": str(sample.index.min().date()), "date_end": str(sample.index.max().date()),
                "n": len(sample), "mean": float(sample.mean()), "median": float(sample.median()),
                "std": float(sample.std(ddof=1)) if len(sample) > 1 else float("nan"),
                "positive_share": float((sample > 0).mean()), "negative_share": float((sample < 0).mean()),
                "q05": float(sample.quantile(.05)), "q95": float(sample.quantile(.95)),
            })
    for sid, ret in returns.items():
        for h in horizons:
            append_distribution("momentum", sid, ret.rolling(h, min_periods=h).sum(), h)
    ids = list(returns)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if frozenset((a, b)) in excluded:
                continue
            pair = pd.concat([returns[a].rename("a"), returns[b].rename("b")], axis=1, join="inner").dropna()
            rs = pair.a - pair.b
            for h in horizons:
                append_distribution("relative_strength", f"{a}_vs_{b}", rs.rolling(h, min_periods=h).sum(), h)
    return pd.DataFrame(rows)


def conditional_forward_by_volatility(
    prices: dict[str, pd.Series], returns: dict[str, pd.Series], horizons: list[int],
    excluded: set[frozenset[str]], vol_window: int = 20, vol_quantile: float = .90,
) -> pd.DataFrame:
    """Compare forward MOM/RS outcomes by past-only high-volatility versus normal regimes."""
    flags = high_volatility_flags(prices, window=vol_window, quantile=vol_quantile)
    rows: list[dict[str, Any]] = []
    def add(kind: str, label: str, signal: pd.Series, forward: pd.Series, regime: pd.Series, h: int) -> None:
        sample = pd.concat([signal.rename("signal"), forward.rename("forward"), regime.rename("high_vol")], axis=1).dropna()
        for high, regime_name in ((False, "normal_vol"), (True, "high_vol")):
            subset = sample[sample.high_vol.astype(bool) == high].copy()
            if len(subset) < 10:
                continue
            subset["quintile"] = np.ceil(subset.signal.rank(method="first", pct=True) * 5).clip(1, 5).astype(int)
            for bucket, group in subset.groupby("quintile", sort=True):
                outcome = group.forward
                rows.append({
                    "signal_type": kind, "series_or_pair": label, "horizon": h,
                    "volatility_regime": regime_name, "signal_quintile": int(bucket),
                    "n": len(group), "regime_n": len(subset), "signal_median": float(group.signal.median()),
                    "forward_mean": float(outcome.mean()), "forward_median": float(outcome.median()),
                    "forward_positive_share": float((outcome > 0).mean()),
                    "forward_q05": float(outcome.quantile(.05)), "forward_q95": float(outcome.quantile(.95)),
                    "vol_window": vol_window, "vol_threshold_quantile": vol_quantile,
                })
    for sid, ret in returns.items():
        aligned = pd.concat([ret.rename("ret"), flags[sid].rename("high_vol")], axis=1).dropna()
        for h in horizons:
            signal = aligned.ret.rolling(h, min_periods=h).sum()
            forward = aligned.ret.shift(-1).rolling(h, min_periods=h).sum().shift(-(h - 1))
            add("momentum", sid, signal, forward, aligned.high_vol, h)
    ids = list(returns)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if frozenset((a, b)) in excluded:
                continue
            pair = pd.concat([
                returns[a].rename("a"), returns[b].rename("b"),
                flags[a].rename("flag_a"), flags[b].rename("flag_b"),
            ], axis=1, join="inner").dropna()
            rs = pair.a - pair.b
            high_vol = pair.flag_a.astype(bool) | pair.flag_b.astype(bool)
            for h in horizons:
                signal = rs.rolling(h, min_periods=h).sum()
                forward = rs.shift(-1).rolling(h, min_periods=h).sum().shift(-(h - 1))
                add("relative_strength", f"{a}_vs_{b}", signal, forward, high_vol, h)
    return pd.DataFrame(rows)


def conditional_spread_summary(conditional: pd.DataFrame) -> pd.DataFrame:
    """Summarize Q5 minus Q1 forward-mean spreads within each volatility regime."""
    if conditional.empty:
        return pd.DataFrame()
    rows = []
    keys = ["signal_type", "series_or_pair", "horizon", "volatility_regime"]
    for key, group in conditional.groupby(keys):
        low, high = group[group.signal_quintile == 1], group[group.signal_quintile == 5]
        if low.empty or high.empty:
            continue
        q1, q5 = low.iloc[0], high.iloc[0]
        rows.append({
            **dict(zip(keys, key)), "q1_n": int(q1.n), "q5_n": int(q5.n),
            "q1_forward_mean": float(q1.forward_mean), "q5_forward_mean": float(q5.forward_mean),
            "q5_minus_q1_forward_mean": float(q5.forward_mean - q1.forward_mean),
            "q1_positive_share": float(q1.forward_positive_share),
            "q5_positive_share": float(q5.forward_positive_share),
        })
    return pd.DataFrame(rows)




def statistical_synthesis(subperiods: pd.DataFrame, spreads: pd.DataFrame) -> pd.DataFrame:
    """Join subperiod stability evidence with volatility-conditioned MOM/RS contrasts."""
    if subperiods.empty:
        return pd.DataFrame()
    rows = []
    keys = ["signal_type", "series_or_pair", "horizon"]
    for key, group in subperiods.groupby(keys):
        positive_medians = int((group["median"] > 0).sum())
        negative_medians = int((group["median"] < 0).sum())
        row: dict[str, Any] = {
            **dict(zip(keys, key)),
            "subperiod_count": len(group),
            "positive_median_subperiods": positive_medians,
            "negative_median_subperiods": negative_medians,
            "median_positive_share_across_subperiods": float(group["positive_share"].median()),
            "positive_share_min": float(group["positive_share"].min()),
            "positive_share_max": float(group["positive_share"].max()),
            "subperiod_median_min": float(group["median"].min()),
            "subperiod_median_max": float(group["median"].max()),
        }
        if not spreads.empty:
            selected = spreads[
                (spreads.signal_type == key[0]) &
                (spreads.series_or_pair == key[1]) &
                (spreads.horizon == key[2])
            ]
            for regime in ("normal_vol", "high_vol"):
                values = selected.loc[
                    selected.volatility_regime == regime, "q5_minus_q1_forward_mean"
                ]
                row[f"{regime}_q5_minus_q1"] = float(values.iloc[0]) if not values.empty else float("nan")
            normal, high = row.get("normal_vol_q5_minus_q1", float("nan")), row.get("high_vol_q5_minus_q1", float("nan"))
            row["same_spread_direction_across_volatility"] = (
                bool(np.sign(normal) == np.sign(high)) if np.isfinite(normal) and np.isfinite(high) else None
            )
            row["spread_regime_difference_high_minus_normal"] = (
                float(high - normal) if np.isfinite(normal) and np.isfinite(high) else float("nan")
            )
        rows.append(row)
    return pd.DataFrame(rows)



def _lag_correlations(x: np.ndarray, y: np.ndarray, lag_max: int) -> list[tuple[int, float, int]]:
    rows = []
    for lag in range(-lag_max, lag_max + 1):
        if lag < 0:
            xx, yy = x[-lag:], y[:lag]
        elif lag > 0:
            xx, yy = x[:-lag], y[lag:]
        else:
            xx, yy = x, y
        value = float(np.corrcoef(xx, yy)[0, 1]) if len(xx) > 3 and np.std(xx) > 0 and np.std(yy) > 0 else float("nan")
        rows.append((lag, value, len(xx)))
    return rows


def dependencies(returns: dict[str, pd.Series], lag_max: int, bootstrap_reps: int = 199, seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    corr_rows, lag_rows, lag_summary, ids = [], [], [], list(returns)
    rng = np.random.default_rng(seed)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            pair = pd.concat([returns[a].rename("a"), returns[b].rename("b")], axis=1, join="inner").dropna()
            if len(pair) < max(30, 2 * lag_max + 10):
                continue
            x, y = pair.a.to_numpy(), pair.b.to_numpy()
            mask_a, mask_b = x <= np.quantile(x, .2), y <= np.quantile(y, .2)
            corr_a = float(np.corrcoef(x[mask_a], y[mask_a])[0, 1]) if mask_a.sum() > 3 and np.std(y[mask_a]) > 0 else float("nan")
            corr_b = float(np.corrcoef(x[mask_b], y[mask_b])[0, 1]) if mask_b.sum() > 3 and np.std(x[mask_b]) > 0 else float("nan")
            corr_rows.append({
                "asset_a": a, "asset_b": b, "n_common": len(pair),
                "pearson": float(np.corrcoef(x, y)[0, 1]),
                "spearman": float(np.corrcoef(pair.a.rank(method="average"), pair.b.rank(method="average"))[0, 1]),
                "downside_corr_a_tail": corr_a, "downside_corr_b_tail": corr_b,
                "downside_corr_mean": float(np.nanmean([corr_a, corr_b])) if np.isfinite([corr_a, corr_b]).any() else float("nan"),
                "joint_negative_share": float(np.mean((x < 0) & (y < 0))),
                "joint_bottom_decile_share": float(np.mean((x <= np.quantile(x, .1)) & (y <= np.quantile(y, .1)))),
            })
            observed = _lag_correlations(x, y, lag_max)
            for lag, value, n in observed:
                lag_rows.append({"asset_a": a, "asset_b": b, "lag_b_sessions": lag, "correlation": value, "n": n})
            finite = [(lag, value) for lag, value, _ in observed if np.isfinite(value)]
            if finite:
                best_lag, best_corr = max(finite, key=lambda item: abs(item[1]))
                null_max = []
                low, high = lag_max + 1, len(y) - lag_max - 1
                if bootstrap_reps > 0 and high > low:
                    for _ in range(bootstrap_reps):
                        shifted = np.roll(y, int(rng.integers(low, high)))
                        values = [abs(v) for _, v, _ in _lag_correlations(x, shifted, lag_max) if np.isfinite(v)]
                        if values:
                            null_max.append(max(values))
                p_value = (1 + sum(v >= abs(best_corr) for v in null_max)) / (1 + len(null_max)) if null_max else float("nan")
                lag_summary.append({
                    "asset_a": a, "asset_b": b, "max_abs_lag": best_lag,
                    "correlation_at_max_abs_lag": best_corr,
                    "max_stat_circular_shift_pvalue": p_value,
                    "null_repetitions": len(null_max), "n_common": len(pair),
                })
    return pd.DataFrame(corr_rows), pd.DataFrame(lag_rows), pd.DataFrame(lag_summary)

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
        rv = ret.rolling(window, min_periods=max(5, window // 2)).std(ddof=1) * math.sqrt(252)
        threshold = rv.expanding(min_periods=max(60, window)).quantile(quantile).shift(1)
        flags[sid] = ((rv > threshold) & threshold.notna()).rename(sid)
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


def extreme_returns(prices: dict[str, pd.Series], n_each_tail: int = 10) -> pd.DataFrame:
    rows = []
    for sid, price in prices.items():
        frame = pd.DataFrame({
            "date": price.index, "previous_close": price.shift(1).to_numpy(),
            "close": price.to_numpy(), "log_return": np.log(price).diff().to_numpy(),
        }).dropna(subset=["log_return"])
        selected = pd.concat([
            frame.nlargest(n_each_tail, "log_return").assign(tail="positive"),
            frame.nsmallest(n_each_tail, "log_return").assign(tail="negative"),
        ]).drop_duplicates(subset=["date"]).sort_values("log_return")
        for rank, row in enumerate(selected.itertuples(index=False), 1):
            rows.append({
                "series": sid, "tail": row.tail, "rank_within_selected": rank,
                "date": str(pd.Timestamp(row.date).date()),
                "previous_close": float(row.previous_close), "close": float(row.close),
                "log_return": float(row.log_return),
                "simple_return_pct": float(np.expm1(row.log_return) * 100),
                "source_candle_review": "pending",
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
    view=frame.copy()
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
    lag=tables["lead_lag_summary"]
    uni=tables["univariate"]
    distribution_cols=["series","n_returns","date_start","date_end","mean_daily","median_daily","std_daily","skew","excess_kurtosis","positive_share","negative_share"]+[c for c in uni if c.startswith("q")]
    momentum_cols=["series"]+[c for c in uni if c.startswith("momentum_")]
    trend_cols=["series"]+[c for c in uni if c.startswith("trend_")]+["acf_1","acf_5","sign_persistence","positive_longest_streak","negative_longest_streak"]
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

### Return distributions\n\n{md_table(uni[[c for c in distribution_cols if c in uni]])}\n\n### Momentum\n\n{md_table(uni[[c for c in momentum_cols if c in uni]])}\n\n### Trendiness and directional persistence\n\n{md_table(uni[[c for c in trend_cols if c in uni]])}

## 4. Volatility dynamics and high-volatility episodes

Realized volatility is rolling sample standard deviation of daily log returns, annualized by sqrt(252). Persistence uses lag-1 autocorrelation of absolute and squared daily returns, plus lag-1 autocorrelation of non-overlapping realized-volatility blocks. This avoids mechanical inflation from adjacent rolling windows sharing observations. Volatility-of-volatility, latest-window log-volatility slope and its change versus the preceding window provide complementary measures.

High-volatility thresholds are expanding historical quantiles of prior observations, shifted by one observation. This is an expanding-memory threshold, not a finite rolling lookback. Today's value cannot influence its own threshold. The first eligible threshold requires at least max(60, window) realized-volatility observations. Episodes are descriptive, not a regime classifier.

{md_table(tables["volatility"])}

### High-volatility episodes

{md_table(tables["high_volatility_episodes"])}

## 5. Relative strength

Pairwise relative strength is the difference between aligned log returns, equivalent to the log change in relative wealth. Positive values favour asset A. Price-return and total-return versions of the same index family are excluded from cross-market ranking: IMOEX/MCFTR and RGBI/RGBITR. Their differences are methodology comparisons, not independent markets.

{md_table(tables["relative_strength"])}

### Historical RS distributions and leadership duration

The following table summarizes rolling cumulative relative returns over the full aligned history. Leadership episode lengths are based on the sign of daily relative returns; horizon-level RS distributions are overlapping observations.

{md_table(tables["historical_relative_strength"])}

### Historical momentum distributions

These are empirical distributions of rolling cumulative returns across the full available history, not forecasts.

{md_table(tables["historical_momentum"])}

### Forward outcomes conditional on prior momentum and relative strength

Trailing MOM/RS signals are grouped into retrospective full-sample quintiles. The table describes the subsequent same-horizon return/relative return distribution. It is an exploratory conditional association, not a causal effect or a point-in-time backtest. Forward windows overlap, so observations are dependent.

{md_table(tables["conditional_forward"])}

### Historical subperiod comparison

Fixed calendar eras expose changes that full-sample aggregation can hide. Shorter-history series naturally represent fewer eras. The table reports sample sizes, central tendency, positive frequency and 5th/95th percentiles for trailing cumulative MOM and RS. These are descriptive distributions; overlapping windows and unequal market histories limit direct comparisons.

{md_table(tables["subperiod_distributions"])}

### Conditional MOM/RS outcomes by volatility regime

Each asset uses an expanding, past-only 90th-percentile 20-observation realized-volatility threshold. For pairwise RS, either member entering high volatility classifies the pair observation as high-volatility. Signal quintiles are formed separately within each regime. Q5-minus-Q1 spreads are descriptive contrasts, not causal effects or independent-sample estimates.

{md_table(tables["conditional_forward_by_volatility"])}

#### Q5 minus Q1 conditional forward-mean spread

{md_table(tables["conditional_volatility_spreads"])}

### Statistical synthesis: historical stability and volatility dependence

This table joins two evidence layers for each series/pair and horizon: the sign and range of subperiod median MOM/RS distributions, and the Q5-minus-Q1 forward-mean contrast within normal/high-volatility regimes. It is an evidence map, not a model score. A relationship that changes sign across eras or volatility regimes should be treated as state-dependent rather than universal.

{md_table(tables["statistical_synthesis"])}

## 6. Cross-market dependencies

Pearson and Spearman correlations use exact common dates. Downside correlation is calculated in both directions: conditioning on A being at or below its own 20th percentile and then on B being at or below its own 20th percentile. Both directional values are retained, alongside their mean. Joint-negative share counts simultaneous negative returns; joint-bottom-decile share counts observations where both series are in their own bottom deciles. These are sample summaries, not formal asymptotic tail-dependence coefficients.

Lead-lag convention: positive lag compares A at t with B at t+lag. It does not establish causality or tradable predictability. The maximum absolute lag is accompanied by a circular-shift randomization p-value based on the maximum statistic over the full lag grid. Circular shifts preserve each marginal series' serial ordering except at the wrap boundary. This is a screening test, not a causal test; the p-value is conditional on the circular-shift null.

### Pairwise dependence

{md_table(corr)}

### Maximum absolute lead-lag correlations (exploratory)

{md_table(lag)}

## 7. High-volatility regime dependence

For each pair, the stress subset is defined when either series is flagged high-volatility by its own expanding, past-only 90th-percentile 20-observation realized-volatility threshold. Correlation, joint-negative frequency and relative-strength mean are compared between stress and non-stress observations. These conditional samples can be small and the comparison is descriptive, not causal.

{md_table(tables["regime_comparison"])}

## 8. Structural stability and candidate change points

Rolling mean/volatility ranges and a standardized cumulative-sum statistic screen parameter instability. PELT is applied to returns (mean changes) and absolute returns (volatility-level changes), with a minimum segment length and a BIC-like variance-scaled penalty. Returned dates are candidate statistical change points, not economic regime boundaries. They require penalty/minimum-segment sensitivity, dependence-aware inference and economic validation.

{md_table(tables["structural"])}

## 9. Extreme daily returns for source-candle review

The table lists the largest absolute daily close-to-close log returns for each series, with previous and current closes for manual comparison against source candles. These are review candidates, not automatically classified as errors or genuine market events.

{md_table(tables["extreme_returns"])}

## 10. Interpretation constraints

- This is not a repeat of Data Audit. Load-time checks reject missing columns, duplicate timestamps, and non-positive closes.
- IMOEX/MCFTR and RGBI/RGBITR are related index constructions, not independent markets.
- GLDRUB_TOM combines gold and RUB effects; it is not pure gold.
- Gold/CNY volume data are unavailable; index volumes are not comparable with traded-security volume. No volume indicators are calculated.
- MCFTR/RGBITR are treated as close-only. No intraday range estimator is inferred from repeated OHLC fields.
- Weekend/irregular timestamps are preserved; no exchange calendar is imposed.
- Correlation and lead-lag are descriptive, not causal.
- Rolling windows overlap, reducing effective sample size. Tail estimates can be noisy.
- Lead-lag p-values use a circular-shift max-statistic screen; dependence-aware confidence intervals for all correlations remain a separate validation layer.\n- Extreme-event date clusters received a bounded news-context review recorded in the experimental log. Exact source candles, close-to-close calculations and vendor methodology were not independently certified; reopen only where a specific result materially depends on exact candle validity.
- Historical EDA does not define future scenario probabilities. Those belong to the separate LLM scenario and forecast-contract layer.

## 11. Statistical interpretation and research gaps

The subperiod and volatility-conditional tables are the primary historical comparison layer. Interpret a relationship as more credible when its direction and rough magnitude recur across multiple eras and both volatility regimes, rather than appearing only in one crisis or one full-sample bucket. Treat a sign reversal across eras/regimes as evidence of state dependence, not as a universal momentum or reversal rule. Always read observation counts alongside effect sizes.

The Q5-minus-Q1 spread summarizes whether stronger trailing MOM/RS was followed by stronger or weaker same-horizon outcomes. It is not a causal estimate: forward windows overlap, regime membership is estimated from past realized volatility, and full-sample retrospective quintiles in the original conditional table are not point-in-time signals. The volatility-conditioned table forms quintiles within each regime but still has overlapping outcomes and selection effects.

1. Add an authoritative session calendar before interpreting gaps or cross-market timing.
2. Decompose RUB gold into global gold and FX contributions using independent series.
3. Evaluate dependence stability with block bootstrap and rolling-window sensitivity.
4. Test candidate structural breaks with explicitly specified procedures and corrected inference.
5. Keep price-return/total-return comparisons separate from cross-asset RS rankings.
6. Use EDA as empirical context and calibration evidence, not as a substitute for forward scenario reasoning.

## 12. Reproducibility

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
    tables["historical_momentum"]=historical_momentum(rets,horizons,list(config["distribution_quantiles"]))
    tables["historical_relative_strength"]=historical_relative_strength(rets,horizons,excluded)
    tables["conditional_forward"]=conditional_forward_outcomes(rets,horizons,excluded)
    tables["subperiod_distributions"]=subperiod_distributions(rets,horizons,excluded)
    tables["conditional_forward_by_volatility"]=conditional_forward_by_volatility(
        prices,rets,horizons,excluded,
        int(config.get("conditional_volatility_window",20)),
        float(config.get("conditional_volatility_quantile",.90)),
    )
    tables["conditional_volatility_spreads"]=conditional_spread_summary(tables["conditional_forward_by_volatility"])
    tables["statistical_synthesis"]=statistical_synthesis(tables["subperiod_distributions"],tables["conditional_volatility_spreads"])
    tables["dependencies"],tables["lead_lag"],tables["lead_lag_summary"]=dependencies(
        rets, int(config["lead_lag_max_sessions"]),
        int(config.get("lead_lag_randomization_reps", 199)),
        int(config.get("random_seed", 42)),
    )
    tables["structural"]=structural(rets,int(config["structural_window"]))
    tables["extreme_returns"]=extreme_returns(prices,int(config.get("extreme_returns_each_tail",10)))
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
