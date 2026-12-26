from __future__ import annotations
import numpy as np
import pandas as pd
from generative_agent.research.eda import dependencies, relative_strength, regime_comparison, returns_of, structural, univariate, volatility


def sample_prices():
    rng=np.random.default_rng(42)
    dates=pd.bdate_range("2020-01-01",periods=700)
    a=pd.Series(100*np.exp(np.cumsum(rng.normal(.0005,.01,len(dates)))),index=dates,name="a")
    b=pd.Series(100*np.exp(np.cumsum(rng.normal(.0002,.008,len(dates)))),index=dates,name="b")
    return {"a":a,"b":b}


def test_univariate_includes_momentum_and_trendiness():
    out=univariate(sample_prices(),[5,20,60,240],[.05,.5,.95])
    assert {"momentum_5d","trend_er_20d","trend_r2_240d","sign_persistence"}.issubset(out.columns)
    assert len(out)==2


def test_volatility_thresholds_are_past_only():
    vol,episodes=volatility(sample_prices(),[20,60],[.8,.9])
    assert len(vol)==4
    assert set(episodes.threshold_method)=={"expanding_past_only_shift_1"}
    assert (episodes.eligible_days>0).all()


def test_rs_exclusion_and_exact_date_alignment():
    rets=returns_of(sample_prices())
    assert relative_strength(rets,[5,20],{frozenset(("a","b"))}).empty
    out=relative_strength(rets,[5,20],set())
    assert len(out)==1
    assert int(out.iloc[0].n_common)==len(rets["a"].index.intersection(rets["b"].index))


def test_dependencies_use_inner_join_and_lag_signs():
    prices=sample_prices()
    prices["a"]=prices["a"].iloc[::2]
    rets=returns_of(prices)
    corr,lag=dependencies(rets,3)
    assert int(corr.iloc[0].n_common)==len(rets["a"].index.intersection(rets["b"].index))
    assert set(lag.lag_b_sessions)=={-3,-2,-1,0,1,2,3}


def test_high_vol_regime_comparison_and_pelt_candidates():
    prices=sample_prices()
    rets=returns_of(prices)
    regimes=regime_comparison(prices,rets)
    assert len(regimes)==1
    assert "corr_high_vol_either" in regimes.columns
    breaks=structural(rets,120)
    assert "pelt_return_mean_breaks" in breaks.columns
    assert "pelt_abs_return_breaks" in breaks.columns
