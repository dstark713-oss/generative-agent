"""Absolute walk-forward validation for unconditional multivariate MBB."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import math
import shutil
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.stats import beta, chi2, norm
from tqdm import tqdm

from generative_agent.research.eda_1d import load_prices
from generative_agent.research.mbb import generate_unconditional_mbb

SERIES = ("mcftr", "rgb_itr", "cny_rub", "gold_rub")
HORIZONS = (5, 20, 60, 120, 240)
PRIMARY_HORIZONS = (5, 20)
ORIGIN_SCORING_VERSION = 1
CHECKPOINT_SCHEMA_VERSION = 1


def crps_ensemble(values: np.ndarray, observation: float) -> float:
    x = np.sort(np.asarray(values, dtype=np.float64))
    if x.ndim != 1 or x.size == 0 or not np.isfinite(x).all():
        raise ValueError("CRPS requires a non-empty finite ensemble")
    n = x.size
    first = float(np.mean(np.abs(x - observation)))
    weights = 2.0 * np.arange(1, n + 1, dtype=np.float64) - n - 1.0
    return first - float(np.dot(weights, x) / (n * n))


def pinball_loss(observation: float, quantile: float, probability: float) -> float:
    error = observation - quantile
    return float(max(probability * error, (probability - 1.0) * error))


def _block_indices(n: int, block: int, rng: np.random.Generator) -> np.ndarray:
    if block <= 0 or n < block:
        raise ValueError("Bootstrap block must be positive and no longer than sample")
    count = int(math.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=count)
    return (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]


def block_bootstrap_mean_ci(
    values: np.ndarray, block: int, reps: int, seed: int,
) -> dict[str, float | int | None]:
    x = np.asarray(values, dtype=np.float64)
    x = x[np.isfinite(x)]
    n = int(x.size)
    if n < max(12, 4 * block) or reps < 100:
        return {"n": n, "block_length": block, "mean": float(np.mean(x)) if n else None,
                "ci95_low": None, "ci95_high": None}
    rng = np.random.default_rng(seed)
    draws = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        draws[i] = float(np.mean(x[_block_indices(n, block, rng)]))
    return {
        "n": n, "block_length": block, "mean": float(np.mean(x)),
        "ci95_low": float(np.quantile(draws, .025)),
        "ci95_high": float(np.quantile(draws, .975)),
    }


def _centered_block_p(
    influence: np.ndarray, observed: float, block: int, reps: int, seed: int,
) -> float | None:
    x = np.asarray(influence, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    x = x[np.isfinite(x).all(axis=1)]
    n = len(x)
    if n < max(12, 4 * block) or reps < 100:
        return None
    centered = x - x.mean(axis=0, keepdims=True)
    rng = np.random.default_rng(seed)
    null = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        null[i] = float(np.mean(centered[_block_indices(n, block, rng)], axis=0)[0])
    return float((1 + np.count_nonzero(np.abs(null) >= abs(observed))) / (reps + 1))


def pit_cvm_block_test(
    pit: np.ndarray, block: int, reps: int, seed: int,
) -> dict[str, float | int | None]:
    u = np.asarray(pit, dtype=np.float64)
    u = u[np.isfinite(u)]
    if u.size < max(12, 4 * block) or np.any((u <= 0) | (u >= 1)):
        return {"n": int(u.size), "statistic": None, "p_value": None}
    grid = np.linspace(.01, .99, 99)
    indicators = (u[:, None] <= grid[None, :]).astype(np.float64)
    residual = indicators - grid[None, :]
    observed_process = residual.mean(axis=0)
    statistic = float(u.size * np.mean(observed_process ** 2))
    centered = residual - residual.mean(axis=0, keepdims=True)
    rng = np.random.default_rng(seed)
    null = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        idx = _block_indices(len(u), block, rng)
        boot_process = centered[idx].mean(axis=0)
        null[i] = float(len(u) * np.mean(boot_process ** 2))
    p = float((1 + np.count_nonzero(null >= statistic)) / (reps + 1))
    return {"n": int(u.size), "statistic": statistic, "p_value": p}


def exact_binomial_interval(successes: int, trials: int, alpha: float = .05) -> tuple[float, float]:
    if trials <= 0 or not 0 <= successes <= trials:
        raise ValueError("Invalid binomial counts")
    low = 0.0 if successes == 0 else float(beta.ppf(alpha / 2, successes, trials - successes + 1))
    high = 1.0 if successes == trials else float(beta.ppf(1 - alpha / 2, successes + 1, trials - successes))
    return low, high



def block_bootstrap_conditional_mean_ci(
    values: np.ndarray, hits: np.ndarray, block: int, reps: int, seed: int,
) -> dict[str, float | int | None]:
    x = np.asarray(values, dtype=np.float64)
    mask = np.asarray(hits, dtype=bool)
    valid = np.isfinite(x) & mask
    n_events = int(valid.sum())
    if n_events < 12 or x.size < max(12, 4 * block):
        return {"events": n_events, "mean": float(x[valid].mean()) if n_events else None,
                "ci95_low": None, "ci95_high": None}
    observed = float(x[valid].mean())
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(reps):
        idx = _block_indices(len(x), block, rng)
        selected = np.isfinite(x[idx]) & mask[idx]
        if selected.sum() >= 2:
            draws.append(float(x[idx][selected].mean()))
    if len(draws) < max(100, reps // 2):
        return {"events": n_events, "mean": observed, "ci95_low": None, "ci95_high": None}
    return {"events": n_events, "mean": observed,
            "ci95_low": float(np.quantile(draws, .025)),
            "ci95_high": float(np.quantile(draws, .975))}


def quantile_coverage_test(
    hits: np.ndarray, nominal: float, block: int, reps: int, seed: int,
) -> dict[str, float | int | str | None]:
    raw = np.asarray(hits, dtype=np.float64)
    if raw.ndim != 1:
        raise ValueError("hits must be a one-dimensional binary array")
    h = raw[np.isfinite(raw)]
    if np.any((h != 0.0) & (h != 1.0)):
        raise ValueError("hits must contain only zero/one values")
    if not 0.0 < nominal < 1.0:
        raise ValueError("nominal coverage must be strictly between zero and one")
    n = len(h)
    if n == 0:
        return {"n": 0, "observed": None, "exact_ci95_low": None,
                "exact_ci95_high": None, "ci95_low": None, "ci95_high": None,
                "p_value": None, "status": "INSUFFICIENT_SUPPORT"}
    observed = float(h.mean())
    exact_low, exact_high = exact_binomial_interval(int(h.sum()), n)
    if n < max(12, 4 * block) or reps < 100:
        return {"n": n, "observed": observed, "exact_ci95_low": exact_low,
                "exact_ci95_high": exact_high, "ci95_low": None, "ci95_high": None,
                "p_value": None, "status": "INSUFFICIENT_SUPPORT"}

    rng = np.random.default_rng(seed)
    draws = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        draws[i] = float(h[_block_indices(n, block, rng)].mean())

    # Under H0, recenter at the empirical hit rate, not at the nominal rate.
    centered = h - observed
    if np.all(centered == 0.0):
        # A constant sequence has no empirical block-bootstrap variation.
        # Withhold inference rather than report the artificial minimum p-value.
        return {"n": n, "observed": observed, "exact_ci95_low": exact_low,
                "exact_ci95_high": exact_high, "ci95_low": None, "ci95_high": None,
                "p_value": None, "status": "DEGENERATE_NULL_SUPPORT"}

    null = np.empty(reps, dtype=np.float64)
    for i in range(reps):
        null[i] = float(centered[_block_indices(n, block, rng)].mean())
    return {
        "n": n, "observed": observed, "exact_ci95_low": exact_low,
        "exact_ci95_high": exact_high,
        "ci95_low": float(np.quantile(draws, .025)),
        "ci95_high": float(np.quantile(draws, .975)),
        "p_value": float((1 + np.count_nonzero(np.abs(null) >= abs(observed - nominal))) / (reps + 1)),
        "status": "ESTIMATED",
    }

def berkowitz_diagnostics(
    transformed_pit: np.ndarray, block: int, reps: int, seed: int,
) -> dict[str, float | int | None]:
    z = np.asarray(transformed_pit, dtype=np.float64)
    z = z[np.isfinite(z)]
    n = len(z)
    if n < max(20, 4 * block):
        return {"n": n, "lr_statistic": None, "asymptotic_p_value": None,
                "block_bootstrap_p_value": None}
    z0, z1 = z[:-1], z[1:]
    design = np.column_stack([np.ones(len(z0)), z0])
    intercept, phi = np.linalg.lstsq(design, z1, rcond=None)[0]
    residual = z1 - design @ np.array([intercept, phi])
    variance = max(float(np.mean(residual ** 2)), np.finfo(float).tiny)
    log_alt = -.5 * (math.log(2 * math.pi) + math.log(variance) + 1.0) * len(residual)
    log_alt += -.5 * (math.log(2 * math.pi) + z[0] ** 2)
    log_null = -.5 * (math.log(2 * math.pi) + float(np.mean(z ** 2))) * n
    lr = max(0.0, float(2 * (log_alt - log_null)))
    asymptotic_p = float(chi2.sf(lr, 3))

    moments = np.column_stack([z[1:], .5 * (z[1:] ** 2 - 1.0), z[1:] * z[:-1]])
    centered = moments - moments.mean(axis=0, keepdims=True)
    rng = np.random.default_rng(seed)
    boot_means = np.empty((reps, 3), dtype=np.float64)
    for i in range(reps):
        boot_means[i] = centered[_block_indices(len(centered), block, rng)].mean(axis=0)
    covariance = np.cov(boot_means, rowvar=False)
    inverse = np.linalg.pinv(covariance, rcond=1e-10)
    observed_mean = moments.mean(axis=0)
    statistic = float(observed_mean @ inverse @ observed_mean)
    null_stats = np.einsum("bi,ij,bj->b", boot_means, inverse, boot_means)
    bootstrap_p = float((1 + np.count_nonzero(null_stats >= statistic)) / (reps + 1))
    return {
        "n": n, "lr_statistic": lr, "asymptotic_p_value": asymptotic_p,
        "block_bootstrap_score_statistic": statistic,
        "block_bootstrap_p_value": bootstrap_p,
        "ar1_intercept": float(intercept), "ar1_phi": float(phi),
        "ar1_innovation_variance": variance,
    }


def ljung_box_diagnostics(values: np.ndarray, lags: tuple[int, ...] = (1, 5, 10)) -> dict[str, Any]:
    x = np.asarray(values, dtype=np.float64)
    x = x[np.isfinite(x)]
    n = len(x)
    result: dict[str, Any] = {"n": n}
    if n < max(lags) + 10:
        for lag in lags:
            result[f"q_{lag}"] = None
            result[f"p_{lag}"] = None
        return result
    centered = x - x.mean()
    denominator = float(np.dot(centered, centered))
    for lag in lags:
        acf = np.asarray([
            np.dot(centered[:-k], centered[k:]) / denominator for k in range(1, lag + 1)
        ])
        q = float(n * (n + 2) * np.sum(acf ** 2 / (n - np.arange(1, lag + 1))))
        result[f"q_{lag}"] = q
        result[f"p_{lag}"] = float(chi2.sf(q, lag))
    return result



def logistic_calibration(
    events: np.ndarray, probabilities: np.ndarray, block: int, reps: int, seed: int,
) -> dict[str, Any]:
    """Estimate calibration intercept/slope with origin-block-bootstrap intervals."""
    y = np.asarray(events, dtype=np.float64)
    p = np.asarray(probabilities, dtype=np.float64)
    valid = np.isfinite(y) & np.isfinite(p)
    y, p = y[valid], p[valid]
    n = len(y)
    if n < max(30, 4 * block) or np.unique(y).size < 2 or np.std(p) < 1e-6:
        return {"n": n, "status": "INSUFFICIENT_SUPPORT",
                "intercept": None, "slope": None}
    x = np.log(np.clip(p, 1e-5, 1 - 1e-5) / np.clip(1 - p, 1e-5, 1))

    def fit(indices: np.ndarray) -> np.ndarray | None:
        yy, xx = y[indices], x[indices]
        if np.unique(yy).size < 2 or np.std(xx) < 1e-6:
            return None
        design = np.column_stack([np.ones(len(xx)), xx])
        def objective(params: np.ndarray) -> float:
            eta = design @ params
            return float(np.sum(np.logaddexp(0.0, eta) - yy * eta) + 1e-7 * np.dot(params, params))
        def gradient(params: np.ndarray) -> np.ndarray:
            eta = design @ params
            fitted = 1.0 / (1.0 + np.exp(-np.clip(eta, -40, 40)))
            return design.T @ (fitted - yy) + 2e-7 * params
        result = minimize(objective, np.array([0.0, 1.0]), jac=gradient,
                          method="BFGS", options={"maxiter": 1000, "gtol": 1e-7})
        if not np.isfinite(result.x).all():
            return None
        return result.x if result.success or np.linalg.norm(gradient(result.x)) < 1e-4 else None

    all_indices = np.arange(n)
    estimate = fit(all_indices)
    if estimate is None:
        return {"n": n, "status": "FIT_FAILED", "intercept": None, "slope": None}
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(reps):
        params = fit(_block_indices(n, block, rng))
        if params is not None:
            draws.append(params)
    if len(draws) < max(100, reps // 2):
        return {"n": n, "status": "BOOTSTRAP_SUPPORT_LIMITED",
                "intercept": float(estimate[0]), "slope": float(estimate[1])}
    values = np.asarray(draws)
    return {
        "n": n, "status": "ESTIMATED",
        "intercept": float(estimate[0]), "slope": float(estimate[1]),
        "intercept_ci95_low": float(np.quantile(values[:, 0], .025)),
        "intercept_ci95_high": float(np.quantile(values[:, 0], .975)),
        "slope_ci95_low": float(np.quantile(values[:, 1], .025)),
        "slope_ci95_high": float(np.quantile(values[:, 1], .975)),
    }



def _bernoulli_loglik(success: int, trials: int, probability: float) -> float:
    """Binomial log-likelihood with exact, well-defined MLE boundaries."""
    if trials == 0:
        return 0.0
    if success < 0 or success > trials:
        raise ValueError("success count must be between zero and trials")
    if probability <= 0.0:
        return 0.0 if success == 0 else -math.inf
    if probability >= 1.0:
        return 0.0 if success == trials else -math.inf
    failures = trials - success
    value = 0.0
    if success:
        value += success * math.log(probability)
    if failures:
        value += failures * math.log1p(-probability)
    return value


def kupiec_pof(hits: np.ndarray, nominal: float = .05) -> dict[str, float | int | None]:
    h = np.asarray(hits, dtype=bool)
    n, exceptions = int(h.size), int(h.sum())
    if n == 0:
        return {"n": 0, "exceptions": 0, "lr_uc": None, "p_value": None}
    if not 0.0 < nominal < 1.0:
        raise ValueError("nominal exception probability must be strictly between zero and one")
    p0 = float(nominal)
    phat = exceptions / n
    ll0 = _bernoulli_loglik(exceptions, n, p0)
    ll1 = _bernoulli_loglik(exceptions, n, phat)
    lr = max(0.0, -2 * (ll0 - ll1))
    return {"n": n, "exceptions": exceptions, "lr_uc": lr, "p_value": float(chi2.sf(lr, 1))}


def christoffersen_tests(hits: np.ndarray, nominal: float = .05) -> dict[str, float | int | None]:
    h = np.asarray(hits, dtype=bool)
    if h.size < 3:
        return {"lr_ind": None, "lr_ind_p_value": None, "lr_cc": None, "lr_cc_p_value": None}
    previous, current = h[:-1], h[1:]
    n00 = int(np.sum((~previous) & (~current)))
    n01 = int(np.sum((~previous) & current))
    n10 = int(np.sum(previous & (~current)))
    n11 = int(np.sum(previous & current))
    p01_total = n00 + n01
    p11_total = n10 + n11
    total = p01_total + p11_total
    p01 = n01 / p01_total if p01_total else 0.0
    p11 = n11 / p11_total if p11_total else 0.0
    pooled = (n01 + n11) / total if total else 0.0

    ll_ind_null = _bernoulli_loglik(n01 + n11, total, pooled)
    ll_ind_alt = _bernoulli_loglik(n01, p01_total, p01) + _bernoulli_loglik(n11, p11_total, p11)
    lr_ind = max(0.0, -2 * (ll_ind_null - ll_ind_alt))
    uc = kupiec_pof(h, nominal)
    lr_uc = float(uc["lr_uc"] or 0.0)
    lr_cc = lr_uc + lr_ind
    return {
        "n00": n00, "n01": n01, "n10": n10, "n11": n11,
        "lr_ind": lr_ind, "lr_ind_p_value": float(chi2.sf(lr_ind, 1)),
        "lr_cc": lr_cc, "lr_cc_p_value": float(chi2.sf(lr_cc, 2)),
    }


def acerbi_szekely_es_test(
    actual_returns: np.ndarray, var_q05: np.ndarray, es_q05: np.ndarray,
    min_exceptions: int = 30,
) -> dict[str, Any]:
    y = -np.asarray(actual_returns, dtype=np.float64)
    var = -np.asarray(var_q05, dtype=np.float64)
    es = -np.asarray(es_q05, dtype=np.float64)
    hit = y > var
    count = int(hit.sum())
    if count < min_exceptions or np.any(es <= var):
        return {"status": "INSUFFICIENT_SUPPORT", "exceptions": count, "statistic": None}
    contribution = np.where(hit, (y - var) / (es - var), 0.0)
    statistic = float(1.0 - contribution.sum() / (len(y) * .05))
    return {"status": "DIAGNOSTIC_ONLY", "exceptions": count, "statistic": statistic}


def fissler_ziegel_score(
    loss: float, var_forecast: float, es_forecast: float, alpha: float = .05,
) -> float:
    """FZ0 joint VaR/ES score for positive losses and upper-tail forecasts."""
    if es_forecast <= 0 or alpha <= 0 or alpha >= 1:
        raise ValueError("ES must be positive and alpha must be in (0, 1)")
    exceedance = max(loss - var_forecast, 0.0)
    return float(exceedance / (alpha * es_forecast) + var_forecast / es_forecast
                 + math.log(es_forecast) - 1.0)

def energy_score(ensemble: np.ndarray, observation: np.ndarray, seed: int) -> float:
    x = np.asarray(ensemble, dtype=np.float64)
    y = np.asarray(observation, dtype=np.float64)
    first = float(np.mean(np.linalg.norm(x - y[None, :], axis=1)))
    rng = np.random.default_rng(seed)
    pair = [float(np.mean(np.linalg.norm(x - x[rng.permutation(len(x))], axis=1))) for _ in range(8)]
    return first - .5 * float(np.mean(pair))


def variogram_score(ensemble: np.ndarray, observation: np.ndarray, power: float = .5) -> float:
    x = np.asarray(ensemble, dtype=np.float64)
    y = np.asarray(observation, dtype=np.float64)
    terms = []
    for i in range(x.shape[1]):
        for j in range(i + 1, x.shape[1]):
            observed = abs(float(y[i] - y[j])) ** power
            expected = float(np.mean(np.abs(x[:, i] - x[:, j]) ** power))
            terms.append((observed - expected) ** 2)
    return float(np.mean(terms))



def _correlation(left: np.ndarray, right: np.ndarray) -> float | None:
    x = np.asarray(left, dtype=np.float64)
    y = np.asarray(right, dtype=np.float64)
    if x.size < 3 or np.std(x) <= np.finfo(float).eps or np.std(y) <= np.finfo(float).eps:
        return None
    return float(np.corrcoef(x, y)[0, 1])


def _rank_correlation(left: np.ndarray, right: np.ndarray) -> float | None:
    x = pd.Series(np.asarray(left, dtype=np.float64)).rank(method="average").to_numpy()
    y = pd.Series(np.asarray(right, dtype=np.float64)).rank(method="average").to_numpy()
    return _correlation(x, y)


def _dependence_summary(
    frame: pd.DataFrame, block: int, reps: int, seed: int,
) -> pd.DataFrame:
    rows = []
    for (horizon, series_a, series_b), group in frame.groupby(
        ["horizon", "series_a", "series_b"], sort=True,
    ):
        group = group.sort_values("origin_index")
        a = group.actual_a.to_numpy(dtype=np.float64)
        b = group.actual_b.to_numpy(dtype=np.float64)
        forecast_p = group.forecast_pearson.to_numpy(dtype=np.float64)
        forecast_s = group.forecast_spearman.to_numpy(dtype=np.float64)
        realized_p = _correlation(a, b)
        realized_s = _rank_correlation(a, b)
        if len(group) < max(12, 4 * block) or realized_p is None or realized_s is None:
            p_ci = s_ci = (None, None)
        else:
            rng = np.random.default_rng(seed + int(horizon))
            p_draws = np.empty(reps)
            s_draws = np.empty(reps)
            for i in range(reps):
                idx = _block_indices(len(group), block, rng)
                p_draws[i] = float(np.mean(forecast_p[idx]) - (_correlation(a[idx], b[idx]) or 0.0))
                s_draws[i] = float(np.mean(forecast_s[idx]) - (_rank_correlation(a[idx], b[idx]) or 0.0))
            p_ci = (float(np.quantile(p_draws, .025)), float(np.quantile(p_draws, .975)))
            s_ci = (float(np.quantile(s_draws, .025)), float(np.quantile(s_draws, .975)))
        rows.append({
            "split": str(group.split.iloc[0]), "block_length": int(group.block_length.iloc[0]),
            "origin_block": block, "horizon": int(horizon), "series_a": series_a, "series_b": series_b,
            "origins": len(group), "forecast_pearson_mean": float(np.mean(forecast_p)),
            "realized_pearson": realized_p,
            "pearson_error": (float(np.mean(forecast_p)) - realized_p) if realized_p is not None else None,
            "pearson_error_ci95_low": p_ci[0], "pearson_error_ci95_high": p_ci[1],
            "forecast_spearman_mean": float(np.mean(forecast_s)),
            "realized_spearman": realized_s,
            "spearman_error": (float(np.mean(forecast_s)) - realized_s) if realized_s is not None else None,
            "spearman_error_ci95_low": s_ci[0], "spearman_error_ci95_high": s_ci[1],
        })
    return pd.DataFrame(rows)


def _max_drawdown(paths: np.ndarray) -> np.ndarray:
    cumulative = np.cumsum(np.asarray(paths, dtype=np.float64), axis=1)
    with_zero = np.concatenate([np.zeros((len(paths), 1)), cumulative], axis=1)
    peaks = np.maximum.accumulate(with_zero, axis=1)[:, 1:]
    return np.min(cumulative - peaks, axis=1)



def _max_drawdown_checkpoints(
    cumulative_paths: np.ndarray, horizons: tuple[int, ...],
) -> dict[tuple[int, int], np.ndarray]:
    """Compute each asset's pathwise maximum drawdown once for all checkpoints."""
    result: dict[tuple[int, int], np.ndarray] = {}
    for asset in range(cumulative_paths.shape[2]):
        cumulative = cumulative_paths[:, :, asset]
        with_zero = np.concatenate([np.zeros((len(cumulative), 1)), cumulative], axis=1)
        peaks = np.maximum.accumulate(with_zero, axis=1)[:, 1:]
        drawdown = cumulative - peaks
        for horizon in horizons:
            result[(horizon, asset)] = np.min(drawdown[:, :horizon], axis=1)
    return result


def _pit(values: np.ndarray, observation: float, uniform: float) -> float:
    less = int(np.count_nonzero(values < observation))
    equal = int(np.count_nonzero(values == observation))
    return float((less + uniform * (equal + 1)) / (len(values) + 1))


def _holm(values: list[float | None]) -> list[float]:
    """Holm-adjust finite p-values; represent unavailable values as NaN."""
    valid = sorted([(i, p) for i, p in enumerate(values) if p is not None and np.isfinite(p)],
                   key=lambda item: item[1])
    result: list[float] = [float("nan")] * len(values)
    running = 0.0
    for rank, (index, p) in enumerate(valid):
        running = max(running, (len(valid) - rank) * float(p))
        result[index] = min(1.0, running)
    return result


def _read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as handle:
        value = yaml.safe_load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Invalid YAML: {path}")
    return value


def _sha256_file(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _load_common_panel(root: Path, config_path: Path) -> tuple[np.ndarray, pd.DatetimeIndex, dict[str, str]]:
    config = _read_yaml(config_path)
    prices, _ = load_prices(root, config)
    missing = [sid for sid in SERIES if sid not in prices]
    if missing:
        raise ValueError(f"Configured market universe is missing required series: {missing}")
    common = pd.concat([prices[sid].rename(sid) for sid in SERIES], axis=1, join="inner").sort_index().dropna()
    returns = np.log(common.astype(np.float64)).diff().dropna()
    if returns.empty or not np.isfinite(returns.to_numpy()).all():
        raise ValueError("Common-clock return panel is empty or non-finite")
    hashes = {
        str((root / config["data_dir"] / f"{sid}_candles.parquet").relative_to(root)):
        _sha256_file(root / config["data_dir"] / f"{sid}_candles.parquet")
        for sid in SERIES
    }
    return returns.to_numpy(dtype=np.float64), pd.DatetimeIndex(returns.index), hashes


def _origin_design(
    n_obs: int, minimum_history: int, origin_step: int,
) -> tuple[np.ndarray, dict[int, str], pd.DataFrame]:
    first = max(minimum_history + h - 2 for h in HORIZONS)
    last = n_obs - max(HORIZONS) - 1
    eligible = np.arange(first, last + 1, origin_step, dtype=np.int64)
    if eligible.size < 30:
        raise ValueError(f"Only {eligible.size} eligible origins; at least 30 are required")
    sealed_start = int(math.floor(.8 * eligible.size))
    purge_n = int(math.ceil(max(HORIZONS) / origin_step))
    dev_end = sealed_start - purge_n
    if dev_end < 20:
        raise ValueError("Insufficient development origins after the fixed purge")
    development, purged, sealed = eligible[:dev_end], eligible[dev_end:sealed_start], eligible[sealed_start:]
    split_map = {int(i): "development" for i in development}
    split_map.update({int(i): "purged" for i in purged})
    split_map.update({int(i): "sealed" for i in sealed})
    rows = [{
        "origin_index": int(i), "split": split_map[int(i)],
        "training_observations": int(i + 1),
    } for i in eligible]
    return eligible, split_map, pd.DataFrame(rows)


def _format_table(frame: pd.DataFrame) -> str:
    if frame.empty:
        return "_No supported results._"
    view = frame.copy()
    for col in view.select_dtypes(include=["float", "float64", "float32"]).columns:
        view[col] = view[col].map(lambda x: "" if pd.isna(x) else f"{x:.5g}")
    headers = [str(x) for x in view.columns]
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in view.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(x).replace("|", "\\|") for x in row) + " |")
    return "\n".join(lines)


def _test_score_group(
    group: pd.DataFrame, block: int, reps: int, seed: int,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for sid, part in group.groupby("series", sort=True):
        pit = part.sort_values("origin_index").pit.to_numpy(dtype=np.float64)
        cvm = pit_cvm_block_test(pit, block, reps, seed + 11)
        z = norm.ppf(np.clip(pit, 1e-8, 1 - 1e-8))
        berk = berkowitz_diagnostics(z, block, reps, seed + 23)
        lb = ljung_box_diagnostics(z)
        for test, stat, p in [
            ("PIT_CvM_block", cvm.get("statistic"), cvm.get("p_value")),
            ("Berkowitz_LR_asymptotic", berk.get("lr_statistic"), berk.get("asymptotic_p_value")),
            ("Berkowitz_score_block", berk.get("block_bootstrap_score_statistic"), berk.get("block_bootstrap_p_value")),
        ]:
            rows.append({"block_length": int(part.block_length.iloc[0]), "origin_block": block,
                         "split": str(part.split.iloc[0]), "series": sid,
                         "horizon": int(part.horizon.iloc[0]), "test": test,
                         "n": len(pit), "statistic": stat, "p_value": p})
        for lag in (1, 5, 10):
            rows.append({"block_length": int(part.block_length.iloc[0]), "origin_block": block,
                         "split": str(part.split.iloc[0]), "series": sid,
                         "horizon": int(part.horizon.iloc[0]),
                         "test": f"Ljung_Box_lag{lag}", "n": len(pit),
                         "statistic": lb.get(f"q_{lag}"), "p_value": lb.get(f"p_{lag}")})
        for side, column in [("q05", "q05_hit"), ("q95", "q95_hit")]:
            coverage = quantile_coverage_test(part.sort_values("origin_index")[column].to_numpy(),
                                              .05, block, reps, seed + (31 if side == "q05" else 37))
            rows.append({"block_length": int(part.block_length.iloc[0]), "origin_block": block,
                         "split": str(part.split.iloc[0]), "series": sid,
                         "horizon": int(part.horizon.iloc[0]),
                         "test": f"{side}_coverage_block", "n": coverage["n"],
                         "statistic": (coverage["observed"] - .05) if coverage["observed"] is not None else None,
                         "p_value": coverage["p_value"], "status": coverage.get("status"),
                         "ci95_low": coverage.get("ci95_low"), "ci95_high": coverage.get("ci95_high"),
                         "exact_ci95_low": coverage.get("exact_ci95_low"),
                         "exact_ci95_high": coverage.get("exact_ci95_high")})
    return rows



def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(payload, sort_keys=True, indent=2, allow_nan=False), encoding="utf-8")
    temporary.replace(path)


def _checkpoint_path(cache_root: Path, block_length: int, origin: int) -> Path:
    return cache_root / f"block_{block_length}" / f"origin_{origin:06d}"


def _load_origin_checkpoint(
    path: Path, signature: str, block_length: int, origin: int,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame] | None:
    if not path.is_dir():
        return None
    try:
        metadata = json.loads((path / "metadata.json").read_text(encoding="utf-8"))
        if (metadata.get("signature") != signature
                or metadata.get("block_length") != block_length
                or metadata.get("origin_index") != origin
                or metadata.get("status") != "complete"):
            return None
        expected_hashes = metadata.get("files_sha256", {})
        for filename in ("marginal.parquet", "joint.parquet", "dependence.parquet"):
            if expected_hashes.get(filename) != _sha256_file(path / filename):
                return None
        marginal = pd.read_parquet(path / "marginal.parquet")
        joint = pd.read_parquet(path / "joint.parquet")
        dependence = pd.read_parquet(path / "dependence.parquet")
        if (len(marginal) != metadata.get("marginal_rows")
                or len(joint) != metadata.get("joint_rows")
                or len(dependence) != metadata.get("dependence_rows")):
            return None
        if (not marginal.empty and not (marginal.origin_index == origin).all()
                or not joint.empty and not (joint.origin_index == origin).all()
                or not dependence.empty and not (dependence.origin_index == origin).all()):
            return None
        return marginal, joint, dependence
    except Exception:
        # A truncated or otherwise unreadable checkpoint is recomputed, not fatal.
        return None


def _save_origin_checkpoint(
    path: Path, signature: str, block_length: int, origin: int,
    marginal_rows: list[dict[str, Any]], joint_rows: list[dict[str, Any]],
    dependence_rows: list[dict[str, Any]],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir()
    pd.DataFrame(marginal_rows).to_parquet(temporary / "marginal.parquet", index=False)
    pd.DataFrame(joint_rows).to_parquet(temporary / "joint.parquet", index=False)
    pd.DataFrame(dependence_rows).to_parquet(temporary / "dependence.parquet", index=False)
    file_hashes = {
        filename: _sha256_file(temporary / filename)
        for filename in ("marginal.parquet", "joint.parquet", "dependence.parquet")
    }
    _atomic_json(temporary / "metadata.json", {
        "status": "complete", "signature": signature,
        "block_length": block_length, "origin_index": origin,
        "marginal_rows": len(marginal_rows), "joint_rows": len(joint_rows),
        "dependence_rows": len(dependence_rows), "files_sha256": file_hashes,
    })
    if path.exists():
        shutil.rmtree(path)
    temporary.replace(path)


def run(
    root: Path, data_config: Path, report_path: Path, output_dir: Path, *,
    n_paths: int = 20_000, block_lengths: tuple[int, ...] = (5,),
    seed: int = 20261230, origin_step: int = 5, minimum_history: int = 756,
    bootstrap_reps: int = 1_000, chunk_size: int = 256,
    memory_budget_mb: int = 1_024, history_window: int | None = None,
    run_config_sha256: str | None = None,
) -> dict[str, Path]:
    root = root.resolve()
    data_config = (root / data_config).resolve() if not data_config.is_absolute() else data_config.resolve()
    report_path = (root / report_path).resolve() if not report_path.is_absolute() else report_path.resolve()
    output_dir = (root / output_dir).resolve() if not output_dir.is_absolute() else output_dir.resolve()
    if min(n_paths, origin_step, minimum_history, bootstrap_reps, chunk_size, memory_budget_mb) <= 0:
        raise ValueError("Run parameters must be positive")
    if history_window is not None and history_window < minimum_history:
        raise ValueError("history_window must be at least minimum_history")
    if not block_lengths or any(b <= 0 or b > max(HORIZONS) for b in block_lengths):
        raise ValueError("block lengths must be positive and no longer than the maximum evaluated horizon")
    panel, dates, hashes = _load_common_panel(root, data_config)
    eligible, split_map, origin_frame = _origin_design(len(panel), minimum_history, origin_step)
    origin_frame["origin_date"] = [str(dates[int(i)].date()) for i in origin_frame.origin_index]
    origin_frame["target_end_240"] = [str(dates[int(i) + 240].date()) for i in origin_frame.origin_index]
    score_rows: list[dict[str, Any]] = []
    joint_rows: list[dict[str, Any]] = []
    dependence_rows: list[dict[str, Any]] = []
    runtime_path = output_dir / "_mbb_paths_runtime.npy"
    output_dir.mkdir(parents=True, exist_ok=True)

    module_hash = _sha256_file(Path(__file__))
    mbb_hash = _sha256_file(root / "src/generative_agent/research/mbb.py")
    data_config_hash = _sha256_file(data_config)
    cache_parameters = {
        "n_paths": n_paths, "block_lengths": list(block_lengths), "seed": seed,
        "origin_step": origin_step, "minimum_history": minimum_history,
        "history_window": history_window if history_window is not None else "expanding",
        "chunk_size": chunk_size, "memory_budget_mb": memory_budget_mb,
        "horizons": list(HORIZONS), "series": list(SERIES),
        "data_config_sha256": data_config_hash, "dataset_sha256": hashes,
        "mbb_module_sha256": mbb_hash,
        "origin_scoring_version": ORIGIN_SCORING_VERSION,
        "checkpoint_schema_version": CHECKPOINT_SCHEMA_VERSION,
        "origin_indices": eligible.tolist(),
    }
    signature = sha256(json.dumps(cache_parameters, sort_keys=True).encode("utf-8")).hexdigest()
    cache_root = output_dir / "checkpoints" / signature
    _atomic_json(cache_root / "run_manifest.json", {
        "signature": signature, "parameters": cache_parameters,
        "expected_origins_per_block": len(eligible),
    })
    print(f"Checkpoint cache: {cache_root}")

    for block_length in block_lengths:
        for origin in tqdm(eligible, desc=f"Plain MBB block={block_length}", unit="origin"):
            origin = int(origin)
            checkpoint = _checkpoint_path(cache_root, block_length, origin)
            cached = _load_origin_checkpoint(checkpoint, signature, block_length, origin)
            if cached is not None:
                cached_marginal, cached_joint, cached_dependence = cached
                score_rows.extend(cached_marginal.to_dict("records"))
                joint_rows.extend(cached_joint.to_dict("records"))
                dependence_rows.extend(cached_dependence.to_dict("records"))
                continue

            split = split_map[origin]
            origin_score_rows: list[dict[str, Any]] = []
            origin_joint_rows: list[dict[str, Any]] = []
            origin_dependence_rows: list[dict[str, Any]] = []
            history_start = 0 if history_window is None else max(0, origin + 1 - history_window)
            history = panel[history_start:origin + 1]
            origin_seed = int((seed + origin * 1_000_003 + block_length * 97_409) % (2**32 - 1))
            paths = generate_unconditional_mbb(
                history, n_paths, max(HORIZONS), block_length, origin_seed,
                chunk_size=chunk_size, memory_budget_mb=memory_budget_mb,
                output_path=runtime_path,
            )
            cumulative = np.cumsum(paths, axis=1, dtype=np.float64)
            drawdown_cache = _max_drawdown_checkpoints(cumulative, HORIZONS)
            actual_daily = panel[origin + 1:origin + max(HORIZONS) + 1]
            pit_rng = np.random.default_rng(origin_seed + 91_827)
            pit_uniforms = pit_rng.random((len(HORIZONS), len(SERIES)))
            for h_index, horizon in enumerate(HORIZONS):
                forecast = cumulative[:, horizon - 1, :]
                actual = np.sum(actual_daily[:horizon], axis=0, dtype=np.float64)
                scales = np.std(history, axis=0, ddof=1) * math.sqrt(horizon)
                if not np.isfinite(scales).all() or np.any(scales <= np.finfo(float).eps):
                    raise ValueError(f"Invalid training scale at origin={origin}")
                standardized = forecast / scales[None, :]
                standardized_actual = actual / scales
                # A past-only empirical threshold for a joint downside event.
                hist_cum = np.vstack([np.zeros((1, history.shape[1])), np.cumsum(history, axis=0)])
                archive = hist_cum[horizon:] - hist_cum[:-horizon]
                archive_score = np.mean(archive / scales[None, :], axis=1)
                joint_threshold = float(np.quantile(archive_score, .05))
                joint_probability = float(np.mean(np.mean(standardized, axis=1) <= joint_threshold))
                joint_event = float(np.mean(standardized_actual) <= joint_threshold)
                origin_joint_rows.append({
                    "block_length": block_length, "split": split, "origin_index": origin,
                    "origin_date": str(dates[origin].date()), "horizon": horizon,
                    "energy_score": energy_score(standardized, standardized_actual, origin_seed + horizon),
                    "variogram_score": variogram_score(standardized, standardized_actual),
                    "joint_tail_probability": joint_probability, "joint_tail_event": joint_event,
                    "joint_tail_brier": (joint_probability - joint_event) ** 2,
                })
                if horizon in PRIMARY_HORIZONS:
                    for i in range(len(SERIES)):
                        for j in range(i + 1, len(SERIES)):
                            origin_dependence_rows.append({
                                "block_length": block_length, "split": split,
                                "origin_index": origin, "origin_date": str(dates[origin].date()),
                                "horizon": horizon, "series_a": SERIES[i], "series_b": SERIES[j],
                                "forecast_pearson": _correlation(standardized[:, i], standardized[:, j]),
                                "forecast_spearman": _rank_correlation(standardized[:, i], standardized[:, j]),
                                "actual_a": float(actual[i]),
                                "actual_b": float(actual[j]),
                            })
                for asset, sid in enumerate(SERIES):
                    values = np.asarray(forecast[:, asset], dtype=np.float64)
                    y = float(actual[asset])
                    levels = np.quantile(values, [.01, .05, .50, .95, .99])
                    q01, q05, q50, q95, q99 = (float(v) for v in levels)
                    pit = _pit(values, y, float(pit_uniforms[h_index, asset]))
                    drawdowns = drawdown_cache[(horizon, asset)]
                    actual_dd = float(_max_drawdown(actual_daily[None, :horizon, asset])[0])
                    dd_q05, dd_q50, dd_q95 = (float(v) for v in np.quantile(drawdowns, [.05, .50, .95]))
                    dd_prob_10 = float(np.mean(drawdowns <= -.10))
                    dd_prob_20 = float(np.mean(drawdowns <= -.20))
                    actual_dd_10, actual_dd_20 = float(actual_dd <= -.10), float(actual_dd <= -.20)
                    lower_tail = values[values <= q05]
                    es05 = float(lower_tail.mean()) if lower_tail.size else q05
                    fz05 = fissler_ziegel_score(-y, -q05, -es05) if -es05 > 0 else float("nan")
                    origin_score_rows.append({
                        "block_length": block_length, "split": split, "origin_index": origin,
                        "origin_date": str(dates[origin].date()), "series": sid, "horizon": horizon,
                        "crps": crps_ensemble(values, y),
                        "q01_loss": pinball_loss(y, q01, .01), "q05_loss": pinball_loss(y, q05, .05),
                        "q50_loss": pinball_loss(y, q50, .50), "q95_loss": pinball_loss(y, q95, .95),
                        "q99_loss": pinball_loss(y, q99, .99),
                        "q01_hit": float(y <= q01), "q05_hit": float(y <= q05),
                        "q95_hit": float(y >= q95), "q99_hit": float(y >= q99),
                        "pit": pit, "actual": y, "forecast_q01": q01, "forecast_q05": q05,
                        "forecast_q50": q50, "forecast_q95": q95, "forecast_q99": q99,
                        "forecast_es05": es05,
                        "fz05_score": fz05,
                        "drawdown_crps": crps_ensemble(drawdowns, actual_dd),
                        "drawdown_q05_loss": pinball_loss(actual_dd, dd_q05, .05),
                        "drawdown_q50_loss": pinball_loss(actual_dd, dd_q50, .50),
                        "drawdown_q95_loss": pinball_loss(actual_dd, dd_q95, .95),
                        "drawdown_q05": dd_q05, "drawdown_q50": dd_q50, "drawdown_q95": dd_q95,
                        "drawdown_prob_le_minus10": dd_prob_10, "drawdown_event_le_minus10": actual_dd_10,
                        "drawdown_brier_minus10": (dd_prob_10 - actual_dd_10) ** 2,
                        "drawdown_prob_le_minus20": dd_prob_20, "drawdown_event_le_minus20": actual_dd_20,
                        "drawdown_brier_minus20": (dd_prob_20 - actual_dd_20) ** 2,
                    })
            del cumulative
            if isinstance(paths, np.memmap):
                paths.flush()
                mmap_obj = paths._mmap
                del paths
                mmap_obj.close()
            else:
                del paths
            if runtime_path.exists():
                runtime_path.unlink()

            _save_origin_checkpoint(
                checkpoint, signature, block_length, origin,
                origin_score_rows, origin_joint_rows, origin_dependence_rows,
            )
            score_rows.extend(origin_score_rows)
            joint_rows.extend(origin_joint_rows)
            dependence_rows.extend(origin_dependence_rows)

    scores = pd.DataFrame(score_rows)
    joint = pd.DataFrame(joint_rows)
    dependence = pd.DataFrame(dependence_rows)
    test_rows: list[dict[str, Any]] = []
    summary_rows: list[dict[str, Any]] = []
    joint_summary_rows: list[dict[str, Any]] = []
    tail_rows: list[dict[str, Any]] = []
    dependence_summaries: list[pd.DataFrame] = []
    event_calibration_rows: list[dict[str, Any]] = []
    for block_length in block_lengths:
        for split in ("development", "sealed"):
            subset = scores[(scores.block_length == block_length) & (scores.split == split)]
            for (horizon, sid), group in subset.groupby(["horizon", "series"], sort=True):
                group = group.sort_values("origin_index")
                origin_block = max(4, int(math.ceil(int(horizon) / origin_step)))
                seed_base = seed + block_length * 100_003 + int(horizon) * 101 + SERIES.index(sid) * 1_009
                crps_ci = block_bootstrap_mean_ci(group.crps.to_numpy(), origin_block, bootstrap_reps, seed_base)
                q05_ci = block_bootstrap_mean_ci(group.q05_loss.to_numpy(), origin_block, bootstrap_reps, seed_base + 1)
                q50_ci = block_bootstrap_mean_ci(group.q50_loss.to_numpy(), origin_block, bootstrap_reps, seed_base + 2)
                q95_ci = block_bootstrap_mean_ci(group.q95_loss.to_numpy(), origin_block, bootstrap_reps, seed_base + 3)
                fz_ci = block_bootstrap_mean_ci(group.fz05_score.to_numpy(), origin_block, bootstrap_reps, seed_base + 4)
                dd_crps_ci = block_bootstrap_mean_ci(group.drawdown_crps.to_numpy(), origin_block, bootstrap_reps, seed_base + 5)
                dd_q05_ci = block_bootstrap_mean_ci(group.drawdown_q05_loss.to_numpy(), origin_block, bootstrap_reps, seed_base + 6)
                dd_q50_ci = block_bootstrap_mean_ci(group.drawdown_q50_loss.to_numpy(), origin_block, bootstrap_reps, seed_base + 7)
                dd_q95_ci = block_bootstrap_mean_ci(group.drawdown_q95_loss.to_numpy(), origin_block, bootstrap_reps, seed_base + 8)
                summary_rows.append({
                    "block_length": block_length, "split": split, "horizon": int(horizon),
                    "series": sid, "origins": len(group), "crps_mean": crps_ci["mean"],
                    "crps_ci95_low": crps_ci["ci95_low"], "crps_ci95_high": crps_ci["ci95_high"],
                    "q05_loss_mean": q05_ci["mean"], "q05_loss_ci95_low": q05_ci["ci95_low"],
                    "q05_loss_ci95_high": q05_ci["ci95_high"],
                    "q50_loss_mean": q50_ci["mean"], "q50_loss_ci95_low": q50_ci["ci95_low"],
                    "q50_loss_ci95_high": q50_ci["ci95_high"],
                    "q95_loss_mean": q95_ci["mean"], "q95_loss_ci95_low": q95_ci["ci95_low"],
                    "q95_loss_ci95_high": q95_ci["ci95_high"],
                    "fz05_score_mean": fz_ci["mean"], "fz05_ci95_low": fz_ci["ci95_low"],
                    "fz05_ci95_high": fz_ci["ci95_high"],
                    "drawdown_crps_mean": dd_crps_ci["mean"],
                    "drawdown_crps_ci95_low": dd_crps_ci["ci95_low"],
                    "drawdown_crps_ci95_high": dd_crps_ci["ci95_high"],
                    "drawdown_q05_loss_mean": dd_q05_ci["mean"],
                    "drawdown_q05_loss_ci95_low": dd_q05_ci["ci95_low"],
                    "drawdown_q05_loss_ci95_high": dd_q05_ci["ci95_high"],
                    "drawdown_q50_loss_mean": dd_q50_ci["mean"],
                    "drawdown_q50_loss_ci95_low": dd_q50_ci["ci95_low"],
                    "drawdown_q50_loss_ci95_high": dd_q50_ci["ci95_high"],
                    "drawdown_q95_loss_mean": dd_q95_ci["mean"],
                    "drawdown_q95_loss_ci95_low": dd_q95_ci["ci95_low"],
                    "drawdown_q95_loss_ci95_high": dd_q95_ci["ci95_high"],
                    "drawdown_brier_10_mean": float(group.drawdown_brier_minus10.mean()),
                    "drawdown_brier_20_mean": float(group.drawdown_brier_minus20.mean()),
                    "origin_block": origin_block,
                })
                if int(horizon) in PRIMARY_HORIZONS:
                    test_rows.extend(_test_score_group(group, origin_block, bootstrap_reps, seed_base))
                for side, col, nominal in [
                    ("q05", "q05_hit", .05), ("q95", "q95_hit", .05),
                    ("q01", "q01_hit", .01), ("q99", "q99_hit", .01),
                ]:
                    hits = group[col].to_numpy(dtype=bool)
                    coverage = quantile_coverage_test(hits, nominal, origin_block, bootstrap_reps, seed_base + len(side))
                    kupiec = kupiec_pof(hits, nominal)
                    christ = christoffersen_tests(hits, nominal)
                    if side == "q05":
                        severity_values = group.forecast_q05.to_numpy() - group.actual.to_numpy()
                    elif side == "q95":
                        severity_values = group.actual.to_numpy() - group.forecast_q95.to_numpy()
                    else:
                        severity_values = np.full(len(group), np.nan)
                    severity_ci = block_bootstrap_conditional_mean_ci(
                        severity_values, hits, origin_block, bootstrap_reps, seed_base + 19,
                    )
                    es = acerbi_szekely_es_test(group.actual.to_numpy(), group.forecast_q05.to_numpy(),
                                                group.forecast_es05.to_numpy()) if side == "q05" else {
                                                    "status": "NOT_APPLICABLE", "exceptions": int(hits.sum())}
                    tail_rows.append({
                        "block_length": block_length, "origin_block": origin_block,
                        "split": split, "horizon": int(horizon),
                        "series": sid, "tail": side, "exceptions": int(hits.sum()),
                        "observed_rate": float(hits.mean()), "exact_ci95_low": coverage.get("exact_ci95_low"),
                        "exact_ci95_high": coverage.get("exact_ci95_high"),
                        "block_ci95_low": coverage.get("ci95_low"), "block_ci95_high": coverage.get("ci95_high"),
                        "block_p_value": coverage.get("p_value"), "coverage_status": coverage.get("status"),
                        "kupiec_lr_uc": kupiec.get("lr_uc"), "kupiec_p_value": kupiec.get("p_value"),
                        "christoffersen_lr_ind": christ.get("lr_ind"),
                        "christoffersen_p_ind": christ.get("lr_ind_p_value"),
                        "christoffersen_lr_cc": christ.get("lr_cc"),
                        "christoffersen_p_cc": christ.get("lr_cc_p_value"),
                        "tail_severity_mean": severity_ci.get("mean"),
                        "tail_severity_ci95_low": severity_ci.get("ci95_low"),
                        "tail_severity_ci95_high": severity_ci.get("ci95_high"),
                        "es_backtest_status": es.get("status"), "es_exceptions": es.get("exceptions"),
                        "es_statistic": es.get("statistic"),
                    })
                for threshold, prob_col, event_col in [
                    ("mdd_le_minus10", "drawdown_prob_le_minus10", "drawdown_event_le_minus10"),
                    ("mdd_le_minus20", "drawdown_prob_le_minus20", "drawdown_event_le_minus20"),
                ]:
                    calibrated = logistic_calibration(
                        group[event_col].to_numpy(), group[prob_col].to_numpy(),
                        origin_block, bootstrap_reps, seed_base + 71,
                    )
                    event_calibration_rows.append({
                        "block_length": block_length, "origin_block": origin_block,
                        "split": split, "horizon": int(horizon),
                        "series": sid, "event": threshold, **calibrated,
                    })
            dsub = dependence[(dependence.block_length == block_length) & (dependence.split == split)]
            if not dsub.empty:
                dependence_summaries.append(_dependence_summary(
                    dsub, max(4, int(math.ceil(20 / origin_step))), bootstrap_reps,
                    seed + block_length * 100_003 + (10_000 if split == "sealed" else 0),
                ))
            jsub = joint[(joint.block_length == block_length) & (joint.split == split)]
            for horizon, group in jsub.groupby("horizon", sort=True):
                block = max(4, int(math.ceil(int(horizon) / origin_step)))
                calibrated = logistic_calibration(
                    group.sort_values("origin_index").joint_tail_event.to_numpy(),
                    group.sort_values("origin_index").joint_tail_probability.to_numpy(),
                    block, bootstrap_reps, seed + block_length * 100_003 + int(horizon) * 317,
                )
                event_calibration_rows.append({
                    "block_length": block_length, "origin_block": block,
                    "split": split, "horizon": int(horizon),
                    "event": "joint_standardized_5pct_downside", **calibrated,
                })
                block = max(4, int(math.ceil(int(horizon) / origin_step)))
                for metric in ("energy_score", "variogram_score", "joint_tail_brier"):
                    ci = block_bootstrap_mean_ci(group[metric].to_numpy(), block, bootstrap_reps,
                                                 seed + block_length * 100_003 + int(horizon) * 313)
                    joint_summary_rows.append({
                        "block_length": block_length, "split": split, "horizon": int(horizon),
                        "metric": metric, "origin_block": block, **ci,
                    })

    test_frame = pd.DataFrame(test_rows)
    if not test_frame.empty:
        # Predeclared test families are corrected within each split and block length.
        for family in ("PIT_CvM_block", "Berkowitz_score_block", "q05_coverage_block", "q95_coverage_block"):
            for block_length in block_lengths:
                for split in ("development", "sealed"):
                    mask = ((test_frame.test == family) & (test_frame.block_length == block_length)
                            & (test_frame.split == split))
                    if mask.any():
                        test_frame.loc[mask, "p_holm"] = _holm(test_frame.loc[mask, "p_value"].tolist())
    summary = pd.DataFrame(summary_rows)
    joint_summary = pd.DataFrame(joint_summary_rows)
    tails = pd.DataFrame(tail_rows)
    dependence_summary = pd.concat(dependence_summaries, ignore_index=True) if dependence_summaries else pd.DataFrame()
    event_calibration = pd.DataFrame(event_calibration_rows)

    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = {
        "marginal_scores": output_dir / "marginal_scores.parquet",
        "joint_scores": output_dir / "joint_scores.parquet",
        "origin_manifest": output_dir / "origin_manifest.csv",
        "statistical_tests": output_dir / "statistical_tests.csv",
        "tail_tests": output_dir / "tail_tests.csv",
        "dependence_scores": output_dir / "dependence_scores.parquet",
        "dependence_summary": output_dir / "dependence_summary.csv",
        "event_calibration": output_dir / "event_calibration.csv",
    }
    scores.to_parquet(outputs["marginal_scores"], index=False)
    joint.to_parquet(outputs["joint_scores"], index=False)
    origin_frame.to_csv(outputs["origin_manifest"], index=False)
    test_frame.to_csv(outputs["statistical_tests"], index=False)
    tails.to_csv(outputs["tail_tests"], index=False)
    dependence.to_parquet(outputs["dependence_scores"], index=False)
    dependence_summary.to_csv(outputs["dependence_summary"], index=False)
    event_calibration.to_csv(outputs["event_calibration"], index=False)

    config_hash = _sha256_file(data_config)
    run_meta = pd.DataFrame([{
        "n_paths": n_paths, "block_lengths": list(block_lengths), "seed": seed,
        "origin_step": origin_step, "minimum_history": minimum_history,
        "history_window": history_window if history_window is not None else "expanding",
        "origin_bootstrap_block_by_horizon": {str(h): max(4, int(math.ceil(h / origin_step))) for h in HORIZONS},
        "bootstrap_replicates": bootstrap_reps, "horizons": list(HORIZONS),
        "series": list(SERIES), "eligible_origins": len(eligible),
        "development_origins": int((origin_frame.split == "development").sum()),
        "purged_origins": int((origin_frame.split == "purged").sum()),
        "sealed_origins": int((origin_frame.split == "sealed").sum()),
        "data_config_sha256": config_hash, "validation_module_sha256": module_hash,
        "checkpoint_signature": signature, "checkpoint_cache": str(cache_root),
        "mbb_module_sha256": mbb_hash, "dataset_sha256": str(hashes),
        "experiment_config_sha256": run_config_sha256,
        "cli_sha256": _sha256_file(root / "scripts/research/run_plain_mbb_absolute.py"),
    }])
    calendar_gaps = dates.to_series().diff().dt.total_seconds().div(86400).dropna()
    lines = [
        "# Plain MBB Absolute Validation", "",
        f"**Run timestamp UTC:** {pd.Timestamp.now(tz='UTC').isoformat()}  ",
        "**Inference target:** absolute marginal/joint calibration and predictive score of unconditional MBB.  ",
        "**Data:** existing frozen local Parquet files, read-only.", "",
        "## Frozen run configuration", "", _format_table(run_meta), "",
        "## Data panel and origin design", "",
        f"- Common return observations: **{len(panel):,}**; {dates.min().date()} to {dates.max().date()}.",
        f"- Common-clock calendar gap median {calendar_gaps.median():.2f} days; p95 {calendar_gaps.quantile(.95):.2f}; max {calendar_gaps.max():.2f}.",
        "- The established Test 1 loader, common panel and origin construction are reused. No new data audit or data mutation was performed.",
        "- Forecast target is strictly t+1 through t+h; MBB history ends at t.",
        "- The 2025-01-30 to 2026-01-19 segment was previously inspected in Test 1. It is exploratory here, not an untouched confirmation sample.",
        "- All reported historical p-values and intervals are exploratory; genuinely confirmatory evidence requires future observations unavailable during this study.", "",
        "## Absolute proper-score results", "",
        "CRPS is reported as a score with origin-block-bootstrap 95% intervals. It is not treated as a null-hypothesis test and has no universal absolute pass threshold.",
        "", _format_table(summary), "",
        "## Primary calibration tests", "",
        "PIT CvM uses a centered empirical-process moving-block bootstrap. Quantile-coverage null draws are centered at the observed hit rate and tested against the nominal deviation. Constant all-zero/all-one hit sequences have no empirical block-bootstrap variation: their dependent-bootstrap p-value and interval are withheld, while exact binomial intervals remain a descriptive iid reference. Berkowitz LR is reported with its asymptotic p-value; a dependence-aware block-bootstrap score test for its three PIT moment restrictions is reported separately. Holm adjustment is applied within each predeclared family, split and MBB block length.",
        "", _format_table(test_frame[test_frame.horizon.isin(PRIMARY_HORIZONS)]), "",
        "## Tail and VaR diagnostics", "",
        "Kupiec and Christoffersen LR tests are secondary because forecast targets overlap. Exact binomial intervals and origin-block intervals are reported alongside counts. Coverage bootstrap status is explicit; degenerate hit sequences do not receive artificial minimum p-values. ES is explicitly marked insufficient when fewer than 30 exceptions are observed.",
        "", _format_table(tails[tails.horizon.isin(PRIMARY_HORIZONS)]), "",
        "## Joint distribution", "",
        "Energy Score and Variogram Score are proper joint scores with origin-block intervals. Joint-tail Brier uses a past-only 5% threshold on the standardized equal-weight four-series cumulative return. MBB generation and origin-resampling block lengths are shown separately.",
        "", _format_table(joint_summary), "",
        "## Cross-series dependence", "",
        "Forecast Pearson/Spearman dependence is compared with realized cross-origin dependence. Intervals use the origin-resampling block length shown separately from the MBB generation block length.",
        "", _format_table(dependence_summary), "",
        "## Event calibration", "",
        "Calibration intercept/slope and origin-block-bootstrap intervals are reported for joint downside and fixed-threshold drawdown events. Rows with insufficient event support are labeled accordingly.",
        "", _format_table(event_calibration), "",
        "## Drawdown distribution and risk events", "",
        "Per-series maximum-drawdown CRPS and q05/q50/q95 quantile losses are included in the proper-score table. Drawdown-event Brier scores use fixed -10% and -20% thresholds declared before the run. The FZ0 score jointly evaluates q05 VaR and ES forecasts; lower is better and the score is comparative, not a universal threshold.",
        "", "## Interpretation limits", "",
        "- Failure to reject a calibration null is not proof of calibration.",
        "- q01/q99 and ES conclusions are support-limited when exception counts are small.",
        "- 60/120/240 horizons are exploratory; origin counts and effective support are weaker.",
        "- The sealed period is not independent confirmation because Test 1 results were already inspected.",
        "- Block-length sensitivity is a robustness check, not a way to choose the best result after viewing the report.",
        "- No model is declared operationally adequate by synthetic tests or a single favorable score.", "",
        "## Local artifacts", "",
        "- Per-origin score Parquet and manifests are stored under data/processed/plain_mbb_absolute/ and must remain local-only.",
        "- Completed origins are atomically checkpointed under the signature-keyed checkpoints directory. A restart validates the data/code/config signature and skips completed origins; incompatible runs use a separate cache namespace.",
        "- This Markdown report is the only intended committed output.", "",
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    outputs["report"] = report_path
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Absolute walk-forward validation for plain MBB")
    parser.add_argument("--config", type=Path, default=Path("config/research/plain_mbb_absolute.yaml"))
    parser.add_argument("--data-config", type=Path, default=None)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--paths", type=int, default=None)
    parser.add_argument("--block-length", type=int, default=None)
    parser.add_argument("--block-lengths", type=str, default=None,
                        help="Comma-separated sensitivity set, e.g. 3,5,10,20")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--origin-step", type=int, default=None)
    parser.add_argument("--minimum-history", type=int, default=None)
    parser.add_argument("--history-window", type=int, default=None,
                        help="Optional rolling training window, e.g. 756 or 1260; default expanding")
    parser.add_argument("--bootstrap-reps", type=int, default=None)
    parser.add_argument("--chunk-size", type=int, default=None)
    parser.add_argument("--memory-budget-mb", type=int, default=None)
    args = parser.parse_args()
    root = Path.cwd().resolve()
    config_path = (root / args.config).resolve()
    cfg = _read_yaml(config_path)
    if tuple(cfg.get("horizons", HORIZONS)) != HORIZONS:
        raise ValueError(f"Configured horizons must remain {HORIZONS}")
    if tuple(cfg.get("primary_horizons", PRIMARY_HORIZONS)) != PRIMARY_HORIZONS:
        raise ValueError(f"Configured primary horizons must remain {PRIMARY_HORIZONS}")
    if tuple(cfg.get("series", SERIES)) != SERIES:
        raise ValueError(f"Configured series must remain {SERIES}")
    data_config = args.data_config or Path(cfg["data_config"])
    report = args.report or Path(cfg["report"])
    output = args.output_dir or Path(cfg["output_dir"])
    if args.block_lengths:
        blocks = tuple(int(v.strip()) for v in args.block_lengths.split(","))
    else:
        blocks = (args.block_length if args.block_length is not None else int(cfg["block_length"]),)
    outputs = run(
        root, data_config, report, output,
        n_paths=args.paths or int(cfg["paths"]), block_lengths=blocks,
        seed=args.seed if args.seed is not None else int(cfg["seed"]),
        origin_step=args.origin_step or int(cfg["origin_step"]),
        minimum_history=args.minimum_history or int(cfg["minimum_history"]),
        bootstrap_reps=args.bootstrap_reps or int(cfg["bootstrap_replicates"]),
        chunk_size=args.chunk_size or int(cfg["chunk_size"]),
        memory_budget_mb=args.memory_budget_mb or int(cfg["memory_budget_mb"]),
        history_window=args.history_window if args.history_window is not None else cfg.get("history_window"),
        run_config_sha256=_sha256_file(config_path),
    )
    for name, path in outputs.items():
        print(f"{name}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
