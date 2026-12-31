"""Test 2: walk-forward conditional marginal models versus the fixed Plain MBB control."""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import combinations
import math
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy.optimize import minimize
from scipy.special import gammaln
from scipy.stats import chi2, norm, t as student_t
from tqdm import tqdm

from generative_agent.research.eda_1d import load_prices
from generative_agent.research.test2_kernels import (
    egarch_nll, regression_nll, regression_parameters, regression_step,
    training_matrix_kernel, warmup,
)

SERIES = ("mcftr", "rgb_itr", "cny_rub", "gold_rub")
HORIZONS = (5, 20)
MODEL_VERSION = 3


def crps_ensemble(values: np.ndarray, observation: float) -> float:
    x = np.sort(np.asarray(values, dtype=np.float64))
    if x.size == 0 or not np.isfinite(x).all():
        raise ValueError("CRPS requires a non-empty finite ensemble")
    n = x.size
    weights = 2.0 * np.arange(1, n + 1, dtype=np.float64) - n - 1.0
    return float(np.mean(np.abs(x - observation)) - np.dot(weights, x) / (n * n))


def pinball(y: float, q: float, tau: float) -> float:
    e = y - q
    return float(max(tau * e, (tau - 1.0) * e))


def holm(p_values: list[float | None]) -> list[float | None]:
    # Missing tests occupy their predeclared family slot as p=1, but remain missing in output.
    ordered = [(i, 1.0 if p is None or not np.isfinite(p) else float(p))
               for i, p in enumerate(p_values)]
    ordered.sort(key=lambda item: item[1])
    out: list[float | None] = [None] * len(p_values)
    running = 0.0
    m = len(ordered)
    for rank, (idx, p_adj_source) in enumerate(ordered):
        running = max(running, min(1.0, (m-rank)*p_adj_source))
        if p_values[idx] is not None and np.isfinite(p_values[idx]):
            out[idx] = running
    return out


def _block_indices(n: int, block: int, rng: np.random.Generator) -> np.ndarray:
    if n < block or block < 1:
        raise ValueError("invalid moving-block bootstrap dimensions")
    starts = rng.integers(0, n - block + 1, size=math.ceil(n / block))
    return (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]


def paired_block_test(improvement: np.ndarray, block: int, reps: int, seed: int) -> dict[str, Any]:
    x = np.asarray(improvement, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(12, 4 * block):
        return {"n": n, "mean": float(x.mean()) if n else None, "ci_low": None,
                "ci_high": None, "p_raw": None}
    rng = np.random.default_rng(seed)
    draws = np.empty(reps)
    centered = x - x.mean()
    for i in range(reps):
        idx = _block_indices(n, block, rng)
        draws[i] = x[idx].mean()
    null = np.empty(reps)
    for i in range(reps):
        null[i] = centered[_block_indices(n, block, rng)].mean()
    observed = float(x.mean())
    return {"n": n, "mean": observed,
            "ci_low": float(np.quantile(draws, .025)),
            "ci_high": float(np.quantile(draws, .975)),
            "p_raw": float((1 + np.sum(null >= observed)) / (reps + 1))}


def _softplus(x: float) -> float:
    return float(np.logaddexp(0.0, x))


def _fs_moments(lam: float, nu: float) -> tuple[float, float]:
    log_eabs = (0.5 * math.log(nu) + gammaln((nu - 1) / 2)
                - 0.5 * math.log(math.pi) - gammaln(nu / 2))
    mean_abs = math.exp(float(log_eabs))
    mean = lam * mean_abs
    second = nu / (nu - 2) * (1 + lam * lam)
    return mean, math.sqrt(max(second - mean * mean, 1e-8))


def fs_logpdf(z: np.ndarray, lam: np.ndarray | float, nu: np.ndarray | float) -> np.ndarray:
    z = np.asarray(z, dtype=float)
    lam_a = np.asarray(lam, dtype=float)
    nu_a = np.asarray(nu, dtype=float)
    mean_abs = np.exp(0.5 * np.log(nu_a) + gammaln((nu_a - 1) / 2)
                      - 0.5 * np.log(np.pi) - gammaln(nu_a / 2))
    mean = lam_a * mean_abs
    second = nu_a / (nu_a - 2) * (1 + lam_a * lam_a)
    sd = np.sqrt(np.maximum(second - mean * mean, 1e-8))
    y = z * sd + mean
    scale = 1 + lam_a * np.sign(y)
    base = y / scale
    log_norm = (gammaln((nu_a + 1) / 2) - gammaln(nu_a / 2)
                - 0.5 * np.log(nu_a * np.pi))
    return log_norm - 0.5 * (nu_a + 1) * np.log1p(base * base / nu_a) - np.log(scale) + np.log(sd)


def fs_rvs(rng: np.random.Generator, lam: np.ndarray | float,
           nu: np.ndarray | float, size: int | None = None) -> np.ndarray:
    raw = rng.standard_t(nu, size=size)
    lam_a, nu_a = np.asarray(lam), np.asarray(nu)
    mean_abs = np.exp(0.5 * np.log(nu_a) + gammaln((nu_a - 1) / 2)
                      - 0.5 * np.log(np.pi) - gammaln(nu_a / 2))
    mean = lam_a * mean_abs
    sd = np.sqrt(np.maximum(nu_a / (nu_a - 2) * (1 + lam_a * lam_a) - mean * mean, 1e-8))
    return (raw * (1 + lam_a * np.sign(raw)) - mean) / sd


def fs_abs_mean(lam: float, nu: float) -> float:
    # Fixed quantile quadrature keeps the EGARCH likelihood deterministic.
    u = (np.arange(1024, dtype=float) + .5) / 1024
    raw = student_t.ppf(u, nu)
    mean, sd = _fs_moments(lam, nu)
    return float(np.mean(np.abs((raw * (1 + lam*np.sign(raw)) - mean) / sd)))


def _ewma_sigma(x: np.ndarray, half_life: int) -> float:
    lam = math.exp(math.log(.5) / half_life)
    var = float(np.mean(np.square(x[:min(len(x), 20)])))
    for value in x:
        var = lam * var + (1 - lam) * float(value * value)
    return math.sqrt(max(var, 1e-12))


def _standardized_history(x: np.ndarray) -> np.ndarray:
    values = np.asarray(x, dtype=float)
    out = np.zeros_like(values)
    init = max(float(np.mean(values[:min(20, len(values))]**2)), 1e-10)
    variance = init
    decay = math.exp(math.log(.5)/20)
    for i, value in enumerate(values):
        out[i] = value / math.sqrt(max(variance, 1e-10))
        variance = decay*variance + (1-decay)*value*value
    return out
def feature_vector(history: np.ndarray, include_tail: bool) -> np.ndarray:
    x = np.asarray(history, dtype=float)
    if len(x) < 240:
        raise ValueError("feature history requires 240 observations")
    v20, v60 = _ewma_sigma(x, 20), _ewma_sigma(x, 60)
    v20r = math.sqrt(float(np.mean(x[-20:] ** 2)))
    v60r = math.sqrt(float(np.mean(x[-60:] ** 2)))
    v240r = math.sqrt(float(np.mean(x[-240:] ** 2)))
    base = [math.log(max(v20, 1e-10)), math.log(max(v60, 1e-10)),
            math.log(max(v20r, 1e-10)), math.log(max(v60r, 1e-10)),
            math.log(max(v240r, 1e-10))]
    if not include_tail:
        return np.asarray(base, dtype=float)
    z = _standardized_history(x)[-240:]
    z60 = z[-60:]
    skew60 = float(pd.Series(z60).skew())
    skew240 = float(pd.Series(z).skew())
    down = float(np.mean(z60[z60 < 0] ** 2)) if np.any(z60 < 0) else 1e-10
    up = float(np.mean(z60[z60 > 0] ** 2)) if np.any(z60 > 0) else 1e-10
    left = float(np.mean(z < -2.0))
    right = float(np.mean(z > 2.0))
    return np.asarray(base + [skew60, skew240, math.log((down + 1e-10) / (up + 1e-10)),
                              left - right], dtype=float)


def training_matrix(history: np.ndarray, include_tail: bool) -> tuple[np.ndarray, np.ndarray]:
    x = np.asarray(history, dtype=np.float64)
    if len(x) <= 340:
        raise ValueError("insufficient effective observations after feature warm-up")
    return training_matrix_kernel(x, include_tail)


def _fit_regression(history: np.ndarray, include_tail: bool, ridge: float,
                    maxiter: int, ftol: float,
                    prepared: tuple[np.ndarray, np.ndarray] | None = None) -> dict[str, Any]:
    x, y = prepared if prepared is not None else training_matrix(history, include_tail)
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale < 1e-8] = 1.0
    xs = (x - mean) / scale
    design = np.column_stack([np.ones(len(xs)), xs])
    p = design.shape[1]
    init = np.zeros(3 * p)
    init[0] = math.log(max(float(np.std(y)), 1e-5))
    init[p] = 0.0
    init[2 * p] = math.log(math.expm1(6.0))
    def objective(theta: np.ndarray) -> float:
        return float(regression_nll(design, y, theta, ridge, p))
    fit = minimize(objective, init, method="L-BFGS-B",
                   options={"maxiter": maxiter, "ftol": ftol})
    if not np.isfinite(fit.fun) or not np.isfinite(fit.x).all():
        raise ValueError("distributional regression optimizer returned invalid parameters")
    return {"coef": fit.x, "x_mean": mean, "x_scale": scale,
            "include_tail": include_tail, "converged": bool(fit.success),
            "message": str(fit.message), "n_train": len(y), "p": p}


def _reg_params(model: dict[str, Any], features: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    p = model["p"]
    design = np.column_stack([np.ones(len(features)), (features-model["x_mean"])/model["x_scale"]])
    b = model["coef"]
    sigma = np.exp(np.clip(design @ b[:p], -12, 5))
    lam = .95 * np.tanh(design @ b[p:2*p])
    nu = 2.1 + np.logaddexp(0, np.clip(design @ b[2*p:], -8, 8))
    return sigma, lam, nu


def _fit_egarch(history: np.ndarray, leverage: bool, maxiter: int,
                ftol: float) -> dict[str, Any]:
    x = np.asarray(history, dtype=float)
    init_var = max(float(np.mean(x*x)), 1e-8)
    def objective(theta: np.ndarray) -> float:
        lam = .95 * math.tanh(float(theta[4]))
        nu = 2.1 + _softplus(float(theta[5]))
        # Keep the existing deterministic 1,024-quantile centering calculation.
        abs_mean = fs_abs_mean(lam, nu)
        return float(egarch_nll(x, theta, leverage, abs_mean))
    start = np.array([math.log(init_var)*.05, .08, .90, -.05 if leverage else 0.0,
                      0.0, math.log(math.expm1(6.0))])
    bounds = [(-12, 2), (0, 1.5), (0, .999),
              (-1.5, 1.5) if leverage else (0, 0), (-2, 2), (-2, 5)]
    fit = minimize(objective, start, method="L-BFGS-B", bounds=bounds,
                   options={"maxiter": maxiter, "ftol": ftol})
    if not np.isfinite(fit.fun) or not np.isfinite(fit.x).all():
        raise ValueError("EGARCH optimizer returned invalid parameters")
    omega, alpha, beta, gamma, eta, kappa = fit.x
    lam, nu = .95*math.tanh(eta), 2.1+_softplus(kappa)
    abs_mean = fs_abs_mean(lam, nu)
    logv = math.log(init_var)
    for value in x:
        zprev = value / math.sqrt(math.exp(np.clip(logv, -25, 10)))
        logv = omega + beta*logv + alpha*(abs(zprev)-abs_mean)
        if leverage:
            logv += gamma*zprev
    return {"theta": fit.x, "last_logv": float(logv), "leverage": leverage,
            "converged": bool(fit.success), "message": str(fit.message), "n_train": len(x)}


def _feature_matrix(histories: np.ndarray, include_tail: bool) -> np.ndarray:
    x = np.asarray(histories, dtype=float)
    n, width = x.shape
    if width < 240:
        raise ValueError("simulation histories require 240 observations")
    lam20, lam60 = math.exp(math.log(.5)/20), math.exp(math.log(.5)/60)
    v20 = np.mean(x[:, :20]**2, axis=1)
    v60 = np.mean(x[:, :20]**2, axis=1)
    for j in range(width):
        v20 = lam20*v20 + (1-lam20)*x[:, j]**2
        v60 = lam60*v60 + (1-lam60)*x[:, j]**2
    tail = x[:, -240:]
    base = [np.log(np.maximum(np.sqrt(v20), 1e-10)),
            np.log(np.maximum(np.sqrt(v60), 1e-10)),
            np.log(np.maximum(np.sqrt(np.mean(x[:, -20:]**2, axis=1)), 1e-10)),
            np.log(np.maximum(np.sqrt(np.mean(x[:, -60:]**2, axis=1)), 1e-10)),
            np.log(np.maximum(np.sqrt(np.mean(tail**2, axis=1)), 1e-10))]
    if not include_tail:
        return np.column_stack(base)
    z = np.zeros_like(x)
    decay = math.exp(math.log(.5)/20)
    variance = np.mean(x[:, :20]**2, axis=1)
    for j in range(width):
        z[:, j] = x[:, j] / np.sqrt(np.maximum(variance, 1e-10))
        variance = decay*variance + (1-decay)*x[:, j]**2
    z = z[:, -240:]
    z60 = z[:, -60:]
    m60, m240 = z60.mean(axis=1), z.mean(axis=1)
    s60 = z60.std(axis=1) + 1e-10
    s240 = z.std(axis=1) + 1e-10
    skew60 = np.sqrt(60*59)/58 * np.mean((z60-m60[:, None])**3, axis=1)/(s60**3)
    skew240 = np.sqrt(240*239)/238 * np.mean((z-m240[:, None])**3, axis=1)/(s240**3)
    down = np.sum(np.where(z60 < 0, z60*z60, 0), axis=1) / np.maximum(np.sum(z60 < 0, axis=1), 1)
    up = np.sum(np.where(z60 > 0, z60*z60, 0), axis=1) / np.maximum(np.sum(z60 > 0, axis=1), 1)
    left = np.mean(z < -2.0, axis=1)
    right = np.mean(z > 2.0, axis=1)
    return np.column_stack(base + [skew60, skew240,
        np.log((down+1e-10)/(up+1e-10)), left-right])


def _ewma_variance(history: np.ndarray, half_life: int) -> float:
    x = np.asarray(history, dtype=float)
    variance = max(float(np.mean(x[:min(20, len(x))]**2)), 1e-10)
    decay = math.exp(math.log(.5)/half_life)
    for value in x:
        variance = decay*variance + (1-decay)*float(value*value)
    return max(variance, 1e-10)

def _feature_state_init(history: np.ndarray, n_paths: int, horizon: int = 20,
                        template: dict[str, Any] | None = None) -> dict[str, Any]:
    if template is None:
        x = np.asarray(history, dtype=float)
        z = _standardized_history(x)
        raw_history = x[-240:].astype(np.float32)
        z_history = z[-240:].astype(np.float32)
        z60 = z[-60:]
        initial = {
            "var20": _ewma_variance(x, 20), "var60": _ewma_variance(x, 60),
            "rv20": float(np.sum(x[-20:]**2)), "rv60": float(np.sum(x[-60:]**2)),
            "rv240": float(np.sum(x[-240:]**2)),
            "sum240": float(z[-240:].sum()), "sum2_240": float(np.sum(z[-240:]**2)),
            "sum3_240": float(np.sum(z[-240:]**3)),
            "sum60": float(z60.sum()), "sum2_60": float(np.sum(z60**2)),
            "sum3_60": float(np.sum(z60**3)),
            "down_sum": float(np.sum(z60[z60 < 0]**2)),
            "down_count": int(np.sum(z60 < 0)),
            "up_sum": float(np.sum(z60[z60 > 0]**2)),
            "up_count": int(np.sum(z60 > 0)),
            "left_count": int(np.sum(z[-240:] < -2.0)),
            "right_count": int(np.sum(z[-240:] > 2.0)),
        }
    else:
        raw_history = template["raw_history"]
        z_history = template["z_history"]
        initial = {key: float(template[key][0]) for key in (
            "var20", "var60", "rv20", "rv60", "rv240", "sum240", "sum2_240",
            "sum3_240", "sum60", "sum2_60", "sum3_60", "down_sum", "down_count",
            "up_sum", "up_count", "left_count", "right_count")}
    return {
        # The common 240-observation warm history is stored once, not copied per path.
        "raw_history": raw_history,
        "z_history": z_history,
        "sim_raw": np.empty((n_paths, horizon), dtype=np.float32),
        "sim_z": np.empty((n_paths, horizon), dtype=np.float32),
        "step": 0,
        "var20": np.full(n_paths, initial["var20"]),
        "var60": np.full(n_paths, initial["var60"]),
        "rv20": np.full(n_paths, initial["rv20"]),
        "rv60": np.full(n_paths, initial["rv60"]),
        "rv240": np.full(n_paths, initial["rv240"]),
        "sum240": np.full(n_paths, initial["sum240"]),
        "sum2_240": np.full(n_paths, initial["sum2_240"]),
        "sum3_240": np.full(n_paths, initial["sum3_240"]),
        "sum60": np.full(n_paths, initial["sum60"]),
        "sum2_60": np.full(n_paths, initial["sum2_60"]),
        "sum3_60": np.full(n_paths, initial["sum3_60"]),
        "down_sum": np.full(n_paths, initial["down_sum"]),
        "down_count": np.full(n_paths, int(initial["down_count"]), dtype=np.int32),
        "up_sum": np.full(n_paths, initial["up_sum"]),
        "up_count": np.full(n_paths, int(initial["up_count"]), dtype=np.int32),
        "left_count": np.full(n_paths, int(initial["left_count"]), dtype=np.int32),
        "right_count": np.full(n_paths, int(initial["right_count"]), dtype=np.int32),
        "decay20": math.exp(math.log(.5)/20), "decay60": math.exp(math.log(.5)/60),
    }


def _feature_state_matrix(state: dict[str, Any], include_tail: bool) -> np.ndarray:
    v20 = np.sqrt(np.maximum(state["var20"], 1e-10))
    v60 = np.sqrt(np.maximum(state["var60"], 1e-10))
    base = [np.log(v20), np.log(v60),
            np.log(np.maximum(np.sqrt(state["rv20"]/20), 1e-10)),
            np.log(np.maximum(np.sqrt(state["rv60"]/60), 1e-10)),
            np.log(np.maximum(np.sqrt(state["rv240"]/240), 1e-10))]
    if not include_tail:
        return np.column_stack(base)
    def skew(s1: np.ndarray, s2: np.ndarray, s3: np.ndarray, count: int) -> np.ndarray:
        mean = s1/count
        m2 = np.maximum(s2/count - mean*mean, 1e-10)
        m3 = s3/count - 3*mean*s2/count + 2*mean**3
        return math.sqrt(count*(count-1))/(count-2) * m3/(m2**1.5)
    sk60 = skew(state["sum60"], state["sum2_60"], state["sum3_60"], 60)
    sk240 = skew(state["sum240"], state["sum2_240"], state["sum3_240"], 240)
    down = state["down_sum"]/np.maximum(state["down_count"], 1)
    up = state["up_sum"]/np.maximum(state["up_count"], 1)
    semi = np.log((down+1e-10)/(up+1e-10))
    tail = (state["left_count"]-state["right_count"])/240
    return np.column_stack(base + [sk60, sk240, semi, tail])


def _feature_state_update(state: dict[str, Any], draw: np.ndarray) -> None:
    step = int(state["step"])
    old240_raw = float(state["raw_history"][step]) if step < 240 else state["sim_raw"][:, step-240].astype(float)
    old240_z = float(state["z_history"][step]) if step < 240 else state["sim_z"][:, step-240].astype(float)
    old60_raw = float(state["raw_history"][180+step]) if step < 60 else state["sim_raw"][:, step-60].astype(float)
    old60_z = float(state["z_history"][180+step]) if step < 60 else state["sim_z"][:, step-60].astype(float)
    old20_raw = float(state["raw_history"][220+step]) if step < 20 else state["sim_raw"][:, step-20].astype(float)
    new_z = draw/np.sqrt(np.maximum(state["var20"], 1e-10))
    state["rv20"] += draw*draw-old20_raw*old20_raw
    state["rv60"] += draw*draw-old60_raw*old60_raw
    state["rv240"] += draw*draw-old240_raw*old240_raw
    state["sum240"] += new_z-old240_z
    state["sum2_240"] += new_z*new_z-old240_z*old240_z
    state["sum3_240"] += new_z**3-old240_z**3
    state["sum60"] += new_z-old60_z
    state["sum2_60"] += new_z*new_z-old60_z*old60_z
    state["sum3_60"] += new_z**3-old60_z**3
    state["down_sum"] += np.where(new_z < 0, new_z*new_z, 0)-np.where(old60_z < 0, old60_z*old60_z, 0)
    state["down_count"] += np.asarray(new_z < 0, dtype=np.int32)-np.asarray(old60_z < 0, dtype=np.int32)
    state["up_sum"] += np.where(new_z > 0, new_z*new_z, 0)-np.where(old60_z > 0, old60_z*old60_z, 0)
    state["up_count"] += np.asarray(new_z > 0, dtype=np.int32)-np.asarray(old60_z > 0, dtype=np.int32)
    state["left_count"] += np.asarray(new_z < -2, dtype=np.int32)-np.asarray(old240_z < -2, dtype=np.int32)
    state["right_count"] += np.asarray(new_z > 2, dtype=np.int32)-np.asarray(old240_z > 2, dtype=np.int32)
    state["sim_raw"][:, step] = draw
    state["sim_z"][:, step] = new_z
    state["step"] = step+1
    state["var20"] = state["decay20"]*state["var20"] + (1-state["decay20"])*draw*draw
    state["var60"] = state["decay60"]*state["var60"] + (1-state["decay60"])*draw*draw


def simulate_regression(model: dict[str, Any], history: np.ndarray, n_paths: int,
                        horizon: int, seed: int,
                        state_template: dict[str, Any] | None = None,
                        legacy_df_transform: bool = False) -> np.ndarray:
    rng = np.random.default_rng(seed)
    state = _feature_state_init(history, n_paths, horizon, template=state_template)
    paths = np.empty((n_paths, horizon), dtype=np.float32)
    for step in range(horizon):
        sigma, lam, nu = regression_parameters(
            state["var20"], state["var60"], state["rv20"], state["rv60"], state["rv240"],
            state["sum240"], state["sum2_240"], state["sum3_240"],
            state["sum60"], state["sum2_60"], state["sum3_60"],
            state["down_sum"], state["down_count"], state["up_sum"], state["up_count"],
            state["left_count"], state["right_count"], model["coef"],
            model["x_mean"], model["x_scale"], model["include_tail"],
            legacy_df_transform)
        raw_t = rng.standard_t(nu)
        draw = regression_step(
            raw_t, sigma, lam, nu, state["raw_history"], state["z_history"],
            state["sim_raw"], state["sim_z"], step,
            state["var20"], state["var60"], state["rv20"], state["rv60"], state["rv240"],
            state["sum240"], state["sum2_240"], state["sum3_240"],
            state["sum60"], state["sum2_60"], state["sum3_60"],
            state["down_sum"], state["down_count"], state["up_sum"], state["up_count"],
            state["left_count"], state["right_count"], state["decay20"], state["decay60"])
        paths[:, step] = draw.astype(np.float32)
    return paths


def simulate_egarch(model: dict[str, Any], history: np.ndarray, n_paths: int,
                    horizon: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    omega, alpha, beta, gamma, eta, kappa = model["theta"]
    lam, nu = .95*math.tanh(eta), 2.1+_softplus(kappa)
    abs_mean = fs_abs_mean(lam, nu)
    logv = np.full(n_paths, float(model["last_logv"]))
    paths = np.empty((n_paths, horizon), dtype=np.float32)
    for step in range(horizon):
        sigma = np.sqrt(np.exp(np.clip(logv, -25, 10)))
        z = fs_rvs(rng, lam, nu, n_paths)
        draw = sigma*z
        paths[:, step] = draw.astype(np.float32)
        logv = omega + beta*logv + alpha*(np.abs(z)-abs_mean)
        if model["leverage"]:
            logv += gamma*z
    return paths


def _coverage_diagnostic(hits: np.ndarray, nominal: float, block: int, reps: int, seed: int) -> dict[str, Any]:
    x = np.asarray(hits, dtype=float)
    x = x[np.isfinite(x)]
    n = len(x)
    if n < max(20, 4*block):
        return {"n": n, "observed": float(x.mean()) if n else None, "ci_low": None, "ci_high": None, "p_raw": None}
    rng = np.random.default_rng(seed)
    centered = x - x.mean()
    draws, null = np.empty(reps), np.empty(reps)
    for i in range(reps):
        idx = _block_indices(n, block, rng)
        draws[i] = x[idx].mean()
        null[i] = centered[idx].mean()
    deviation = abs(float(x.mean()) - nominal)
    p = (1 + np.sum(np.abs(null) >= deviation)) / (reps + 1)
    return {"n": n, "observed": float(x.mean()), "ci_low": float(np.quantile(draws, .025)), "ci_high": float(np.quantile(draws, .975)), "p_raw": float(p)}

def _pit_cvm_diagnostic(pit: np.ndarray, block: int, reps: int, seed: int) -> dict[str, Any]:
    u = np.asarray(pit, dtype=float)
    u = u[np.isfinite(u)]
    n = len(u)
    if n < max(20, 4*block) or np.any((u <= 0) | (u >= 1)):
        return {"n": n, "statistic": None, "p_raw": None}
    grid = np.linspace(.01, .99, 99)
    residual = (u[:, None] <= grid[None, :]).astype(float) - grid[None, :]
    observed = float(n*np.mean(residual.mean(axis=0)**2))
    centered = residual - residual.mean(axis=0, keepdims=True)
    rng = np.random.default_rng(seed)
    null = np.empty(reps)
    for i in range(reps):
        idx = _block_indices(n, block, rng)
        null[i] = n*np.mean(centered[idx].mean(axis=0)**2)
    return {"n": n, "statistic": observed, "p_raw": float((1 + np.sum(null >= observed))/(reps+1))}

def berkowitz_diagnostic(pit: np.ndarray, block: int, reps: int, seed: int) -> dict[str, Any]:
    u = np.asarray(pit, dtype=float)
    u = u[np.isfinite(u)]
    if len(u) < max(30, 4*block) or np.any((u <= 0) | (u >= 1)):
        return {"n": len(u), "lr_statistic": None, "lr_p": None, "bootstrap_p": None, "ljung_box_p": None}
    z = norm.ppf(u)
    lag_x, lag_y = z[:-1], z[1:]
    rho = float(np.cov(lag_x, lag_y, ddof=0)[0, 1] / max(np.var(lag_x), 1e-10))
    intercept = float(lag_y.mean() - rho*lag_x.mean())
    residual = lag_y - intercept - rho*lag_x
    variance = max(float(np.mean(residual**2)), 1e-10)
    ll1 = -.5*len(lag_y)*(math.log(2*math.pi)+math.log(variance)) - .5*np.sum(residual**2)/variance
    ll0 = -.5*len(lag_y)*(math.log(2*math.pi)+float(np.mean(lag_y*lag_y)))
    lr = max(0.0, float(2*(ll1-ll0)))
    moment = np.column_stack([lag_y, lag_y*lag_y-1, lag_x*lag_y])
    cov = np.cov(moment, rowvar=False, ddof=1) + np.eye(3)*1e-8
    inv = np.linalg.pinv(cov)
    mean_m = moment.mean(axis=0)
    observed = float(len(moment)*mean_m @ inv @ mean_m)
    centered = moment - mean_m
    rng = np.random.default_rng(seed)
    null = np.empty(reps)
    for i in range(reps):
        idx = _block_indices(len(centered), block, rng)
        m = centered[idx].mean(axis=0)
        null[i] = len(moment)*float(m @ inv @ m)
    boot_p = float((1+np.sum(null >= observed))/(reps+1))
    acf = []
    for lag in range(1, 11):
        if len(z) <= lag+2 or np.std(z[:-lag]) == 0 or np.std(z[lag:]) == 0:
            acf.append(0.0)
        else:
            acf.append(float(np.corrcoef(z[:-lag], z[lag:])[0, 1]))
    lb_values = {}
    for lag in (1, 5, 10):
        q = float(len(z)*(len(z)+2)*sum(acf[k-1]**2/(len(z)-k) for k in range(1, lag+1)))
        lb_values[lag] = (q, float(chi2.sf(q, df=lag)))
    return {"n": len(z), "lr_statistic": lr, "lr_p": float(chi2.sf(lr, 3)),
            "bootstrap_p": boot_p,
            "ljung_box_q_lag1": lb_values[1][0], "ljung_box_p_lag1": lb_values[1][1],
            "ljung_box_q_lag5": lb_values[5][0], "ljung_box_p_lag5": lb_values[5][1],
            "ljung_box_q_lag10": lb_values[10][0], "ljung_box_p": lb_values[10][1]}

def origin_design(n_obs: int, minimum_history: int, step: int) -> tuple[np.ndarray, dict[int, str]]:
    first = minimum_history + 240 - 2
    last = n_obs - 240 - 1
    eligible = np.arange(first, last + 1, step, dtype=np.int64)
    sealed_start = int(math.floor(.8 * len(eligible)))
    purge_n = int(math.ceil(240 / step))
    dev_end = sealed_start - purge_n
    if dev_end < 30:
        raise ValueError("insufficient development origins")
    split = {int(i): "development" for i in eligible[:dev_end]}
    split.update({int(i): "purged" for i in eligible[dev_end:sealed_start]})
    split.update({int(i): "sealed" for i in eligible[sealed_start:]})
    return eligible, split


def _load_panel(root: Path, data_config: Path) -> tuple[np.ndarray, pd.DatetimeIndex]:
    with data_config.open(encoding="utf-8") as handle:
        cfg = yaml.safe_load(handle)
    prices, _ = load_prices(root, cfg)
    common = pd.concat({sid: prices[sid] for sid in SERIES}, axis=1, join="inner").sort_index()
    returns = np.log(common.astype(float)).diff().dropna()
    if not np.isfinite(returns.to_numpy()).all():
        raise ValueError("non-finite common return panel")
    return returns.to_numpy(dtype=float), pd.DatetimeIndex(returns.index)


def pbo_cscv(score_matrix: np.ndarray, n_blocks: int = 10,
             in_sample_blocks: int = 5, purge: int = 3) -> dict[str, Any]:
    scores = np.asarray(score_matrix, dtype=float)
    if scores.ndim != 2:
        raise ValueError("PBO score matrix must be origins x candidates")
    n, k = scores.shape
    if k < 4 or n < n_blocks * 4 or np.any(~np.isfinite(scores)):
        return {"status": "INSUFFICIENT_SUPPORT", "pbo": None, "valid_splits": 0,
                "candidate_count": k}
    blocks = [b for b in np.array_split(np.arange(n), n_blocks) if len(b)]
    ranks, logits = [], []
    for chosen in combinations(range(n_blocks), in_sample_blocks):
        labels = np.zeros(n_blocks, dtype=bool)
        labels[list(chosen)] = True
        ins_parts, oos_parts = [], []
        for bidx, block_idx in enumerate(blocks):
            keep = np.ones(len(block_idx), dtype=bool)
            if bidx > 0 and labels[bidx] != labels[bidx-1]:
                keep[:purge] = False
            if bidx < n_blocks-1 and labels[bidx] != labels[bidx+1]:
                keep[max(0, len(block_idx)-purge):] = False
            selected = block_idx[keep]
            (ins_parts if labels[bidx] else oos_parts).append(selected)
        if not ins_parts or not oos_parts:
            continue
        ins, oos = np.concatenate(ins_parts), np.concatenate(oos_parts)
        if len(ins) < 20 or len(oos) < 20:
            continue
        winner = int(np.argmin(scores[ins].mean(axis=0)))
        oos_means = scores[oos].mean(axis=0)
        # Mid-rank percentile: 1 is best, 0 is worst.
        rank = float((np.sum(oos_means > oos_means[winner]) +
                      .5*np.sum(oos_means == oos_means[winner])) / k)
        ranks.append(rank)
        clipped = min(max(rank, 1e-6), 1-1e-6)
        logits.append(math.log(clipped/(1-clipped)))
    if not ranks:
        return {"status": "INSUFFICIENT_PURGED_SPLITS", "pbo": None,
                "valid_splits": 0, "candidate_count": k}
    return {"status": "ESTIMATED", "pbo": float(np.mean(np.asarray(ranks) < .5)),
            "valid_splits": len(ranks), "candidate_count": k,
            "median_oos_rank": float(np.median(ranks)),
            "logit_median": float(np.median(logits)),
            "oos_rank_distribution": [float(v) for v in ranks],
            "logit_distribution": [float(v) for v in logits],
            "rank_below_median_share": float(np.mean(np.asarray(ranks) < .5))}


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def run(root: Path, config_path: Path) -> Path:
    with config_path.open(encoding="utf-8") as handle:
        cfg = yaml.safe_load(handle)
    if tuple(cfg["series"]) != SERIES or tuple(cfg["horizons"]) != HORIZONS:
        raise ValueError("Test 2 universe and horizons must match the frozen method specification")
    panel, dates = _load_panel(root, root / cfg["data_config"])
    origins, split_map = origin_design(len(panel), int(cfg["minimum_history"]), int(cfg["origin_step"]))
    baseline_path = root / cfg["baseline_scores"]
    if not baseline_path.exists():
        raise FileNotFoundError(f"Required fixed Test 1 baseline scores not found: {baseline_path}")
    baseline_frame = pd.read_parquet(baseline_path)
    baseline_frame = baseline_frame[
        (baseline_frame.block_length == int(cfg["mbb_block_length"]))
        & baseline_frame.horizon.isin(HORIZONS)
        & baseline_frame.series.isin(SERIES)
    ].copy()
    baseline_frame = baseline_frame.set_index(["origin_index", "series", "horizon"])
    manifest_path = baseline_path.parent / "origin_manifest.csv"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Test 1 origin manifest not found: {manifest_path}")
    baseline_manifest = pd.read_csv(manifest_path)
    baseline_split = {int(row.origin_index): str(row.split) for row in baseline_manifest.itertuples()}
    if baseline_split != split_map:
        raise ValueError("Reconstructed Test 2 origin/split map differs from the frozen Test 1 manifest")
    with (root / cfg["data_config"]).open(encoding="utf-8") as handle:
        data_cfg = yaml.safe_load(handle)
    data_files = [root / data_cfg["data_dir"] / f"{sid}_candles.parquet" for sid in SERIES]
    input_hashes = {str(path): _sha256_file(path) for path in data_files}
    input_hashes[str(baseline_path)] = _sha256_file(baseline_path)
    input_hashes[str(manifest_path)] = _sha256_file(manifest_path)
    for provenance_path in (
        root / "config/research/plain_mbb_absolute.yaml",
        root / "src/generative_agent/research/mbb_absolute_validation.py",
        root / "src/generative_agent/research/mbb.py",
    ):
        input_hashes[str(provenance_path)] = _sha256_file(provenance_path)
    universe_path = root / data_cfg["universe_path"]
    input_hashes[str(universe_path)] = _sha256_file(universe_path)
    input_hashes[str(root / cfg["data_config"])] = _sha256_file(root / cfg["data_config"])
    input_hashes[str(config_path)] = _sha256_file(config_path)
    input_hashes[str(Path(__file__).resolve())] = _sha256_file(Path(__file__).resolve())
    kernel_path = Path(__file__).with_name("test2_kernels.py")
    input_hashes[str(kernel_path)] = _sha256_file(kernel_path)
    input_hashes[str(root / "pyproject.toml")] = _sha256_file(root / "pyproject.toml")
    signature = hashlib.sha256(json.dumps(input_hashes, sort_keys=True).encode()).hexdigest()
    out = root / cfg["output_dir"] / signature[:16]
    out.mkdir(parents=True, exist_ok=True)
    (out / "run_manifest.json").write_text(json.dumps({"signature": signature,
        "input_hashes": input_hashes, "candidate_registry": {
        "egarch_leverage_variants": cfg["egarch_leverage_variants"],
        "regression_feature_sets": cfg["regression_feature_sets"],
        "ridge_penalties": cfg["ridge_penalties"]}}, indent=2), encoding="utf-8")
    records: list[dict[str, Any]] = []
    ledger: list[dict[str, Any]] = []
    n_paths, max_h = int(cfg["paths"]), max(HORIZONS)
    warmup()
    for origin in tqdm(origins, desc="Test 2 walk-forward", unit="origin"):
        origin = int(origin)
        split = split_map[origin]
        if split == "purged":
            continue
        checkpoint_dir = out / "checkpoints"
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        checkpoint = checkpoint_dir / f"origin_{origin:06d}.json"
        if checkpoint.exists():
            try:
                cached = json.loads(checkpoint.read_text(encoding="utf-8"))
                if (cached.get("schema_version") != MODEL_VERSION or cached.get("origin") != origin
                        or not isinstance(cached.get("records"), list)
                        or not isinstance(cached.get("ledger"), list)):
                    raise ValueError("invalid origin checkpoint schema or identity")
                records.extend(cached["records"])
                ledger.extend(cached["ledger"])
                continue
            except Exception:
                checkpoint.unlink(missing_ok=True)
        record_start, ledger_start = len(records), len(ledger)
        history = panel[:origin+1]
        seed0 = int((int(cfg["seed"]) + origin*1_000_003
                     + int(cfg["mbb_block_length"])*97_409) % (2**32-1))
        for j, sid in enumerate(SERIES):
            y = panel[origin+1:origin+max_h+1, j]
            for h in HORIZONS:
                try:
                    base = baseline_frame.loc[(origin, sid, h)]
                except KeyError as exc:
                    raise ValueError(f"Missing frozen MBB baseline row: origin={origin}, series={sid}, horizon={h}") from exc
                records.append({"origin": origin, "date": str(dates[origin].date()),
                    "split": split, "series": sid, "horizon": h, "candidate": "MBB",
                    "fit_converged": True,
                    "crps": float(base.crps), "pit": float(base.pit),
                    "q05_hit": int(base.q05_hit), "q95_hit": int(base.q95_hit),
                    "q05_loss": float(base.q05_loss), "q50_loss": float(base.q50_loss),
                    "q95_loss": float(base.q95_loss)})
            series_history = history[:, j]
            candidates = []
            for leverage in cfg["egarch_leverage_variants"]:
                candidates.append((f"A-EGARCH-L{int(bool(leverage))}", "egarch", bool(leverage), 0.0))
            for feature_set in cfg["regression_feature_sets"]:
                for ridge in cfg["ridge_penalties"]:
                    candidates.append((f"B-{feature_set}-R{ridge}", "regression",
                        feature_set == "volatility_tail", float(ridge)))
            prepared_matrices = {
                feature_set == "volatility_tail": training_matrix(
                    series_history, feature_set == "volatility_tail")
                for feature_set in cfg["regression_feature_sets"]
            }
            regression_template = _feature_state_init(series_history, 1, max_h)
            for name, kind, option, ridge in candidates:
                try:
                    fit_started = time.perf_counter()
                    if kind == "egarch":
                        fitted = _fit_egarch(series_history, option, int(cfg["optimizer_maxiter"]),
                                             float(cfg["optimizer_ftol"]))
                    else:
                        fitted = _fit_regression(series_history, option, ridge,
                            int(cfg["optimizer_maxiter"]), float(cfg["optimizer_ftol"]),
                            prepared=prepared_matrices[option])
                    fit_seconds = time.perf_counter() - fit_started
                    simulation_started = time.perf_counter()
                    if kind == "egarch":
                        paths = simulate_egarch(fitted, series_history, n_paths, max_h,
                                                seed0 + j*1009 + len(name))
                    else:
                        paths = simulate_regression(fitted, series_history, n_paths, max_h,
                                                     seed0 + j*1009 + len(name),
                                                     state_template=regression_template)
                    simulation_seconds = time.perf_counter() - simulation_started
                    if kind == "egarch":
                        parameter_record = {"theta": fitted["theta"].tolist(),
                                            "last_logv": fitted["last_logv"]}
                    else:
                        parameter_record = {"coef": fitted["coef"].tolist(),
                            "x_mean": fitted["x_mean"].tolist(), "x_scale": fitted["x_scale"].tolist(),
                            "include_tail": fitted["include_tail"], "ridge": ridge}
                    ledger.append({"origin": origin, "split": split, "series": sid, "candidate": name,
                        "status": "FIT_OK" if fitted["converged"] else "OPTIMIZER_WARNING",
                        "converged": fitted["converged"], "message": fitted["message"],
                        "n_train": fitted["n_train"], "fit_seconds": fit_seconds,
                        "simulation_seconds": simulation_seconds,
                        "parameters": json.dumps(parameter_record)})
                    for h in HORIZONS:
                        ensemble = np.sum(paths[:, :h], axis=1)
                        actual = float(np.sum(y[:h]))
                        rng_pit = np.random.default_rng(seed0 + j*71 + h)
                        pit = (np.sum(ensemble < actual) + rng_pit.random()) / (len(ensemble) + 1)
                        q05, q50, q95 = np.quantile(ensemble, [.05, .50, .95])
                        records.append({"origin": origin, "date": str(dates[origin].date()),
                            "split": split, "series": sid, "horizon": h, "candidate": name,
                            "fit_converged": bool(fitted["converged"]),
                            "crps": crps_ensemble(ensemble, actual), "pit": float(pit),
                            "q05_hit": int(actual <= q05), "q95_hit": int(actual >= q95),
                            "q05_loss": pinball(actual, float(q05), .05),
                            "q50_loss": pinball(actual, float(q50), .50),
                            "q95_loss": pinball(actual, float(q95), .95)})
                except Exception as exc:
                    ledger.append({"origin": origin, "split": split, "series": sid, "candidate": name,
                        "status": "FIT_FAILED", "converged": False,
                        "message": f"{type(exc).__name__}: {exc}", "n_train": None,
                        "fit_seconds": None, "simulation_seconds": None, "parameters": None})
        checkpoint_payload = {"schema_version": MODEL_VERSION, "origin": origin,
            "records": records[record_start:], "ledger": ledger[ledger_start:]}
        temporary = checkpoint.with_suffix(".tmp")
        temporary.write_text(json.dumps(checkpoint_payload), encoding="utf-8")
        temporary.replace(checkpoint)
    frame, led = pd.DataFrame(records), pd.DataFrame(ledger)
    frame.to_csv(out / "origin_scores.csv", index=False)
    led.to_csv(out / "candidate_ledger.csv", index=False)

    summaries, pbo_rows = [], []
    dev = frame[frame.split == "development"]
    test_rows = []
    candidate_registry = [f"A-EGARCH-L{int(bool(v))}" for v in cfg["egarch_leverage_variants"]]
    candidate_registry += [f"B-{feature_set}-R{ridge}"
        for feature_set in cfg["regression_feature_sets"] for ridge in cfg["ridge_penalties"]]
    expected_dev_n = int((np.asarray(list(split_map.values())) == "development").sum())
    minimum_fit_n = int(math.ceil(expected_dev_n * float(cfg["minimum_valid_fit_share"])))
    for (sid, horizon), group in dev.groupby(["series", "horizon"], sort=True):
        base = group[group.candidate == "MBB"].set_index("origin").crps
        candidates = candidate_registry
        score_cols = []
        for candidate in candidates:
            cgroup = group[group.candidate == candidate]
            vals = cgroup.set_index("origin").crps
            common = base.index.intersection(vals.index)
            fit_coverage = len(common) / max(expected_dev_n, 1)
            convergence_share = (float(cgroup.set_index("origin").reindex(common).fit_converged.mean())
                                 if len(common) else 0.0)
            if len(common) < 30:
                test_rows.append({"series": sid, "horizon": horizon, "candidate": candidate,
                    "origins": len(common), "fit_coverage": fit_coverage,
                    "converged_share": convergence_share, "fit_gate": False,
                    "relative_crps_improvement": None, "p_raw": None,
                    "ci_low": None, "ci_high": None, "status": "INSUFFICIENT_ORIGINS"})
                continue
            score_cols.append((candidate, vals.loc[common], base.loc[common],
                               fit_coverage, convergence_share))
        pbo_cols = [item for item in score_cols
                    if len(item[1]) >= minimum_fit_n
                    and item[3] >= float(cfg["minimum_valid_fit_share"])
                    and item[4] >= float(cfg["minimum_valid_fit_share"])]
        if len(pbo_cols) >= int(cfg["pbo_minimum_candidates"]):
            common_idx = pbo_cols[0][1].index
            for item in pbo_cols[1:]:
                common_idx = common_idx.intersection(item[1].index)
            if len(common_idx) >= 40:
                matrix = np.column_stack([item[1].reindex(common_idx).to_numpy() for item in pbo_cols])
                pbo = pbo_cscv(matrix, int(cfg["pbo_blocks"]), int(cfg["pbo_in_sample_blocks"]),
                               purge=max(0, int(math.ceil(int(horizon)/int(cfg["origin_step"]))) - 1))
            else:
                pbo = {"status": "INSUFFICIENT_COMMON_ORIGINS", "pbo": None,
                       "valid_splits": 0, "candidate_count": len(pbo_cols),
                       "common_origins": len(common_idx)}
        else:
            pbo = {"status": "INSUFFICIENT_SUPPORT", "pbo": None,
                   "valid_splits": 0, "candidate_count": len(pbo_cols),
                   "nominal_candidate_count": len(candidates)}
        pbo["nominal_candidate_count"] = len(candidate_registry)
        pbo["selection_risk"] = ("WARNING" if pbo.get("pbo") is not None and pbo["pbo"] > .5
                                 else "NOT_FLAGGED" if pbo.get("pbo") is not None else "UNRESOLVED")
        pbo_rows.append({"series": sid, "horizon": horizon, **pbo})
        for candidate, vals, base_vals, fit_coverage, convergence_share in score_cols:
            common = vals.index.intersection(base_vals.index)
            imp = (base_vals.loc[common] - vals.loc[common]).to_numpy()
            candidate_scores = group[group.candidate == candidate].set_index("origin").loc[common]
            baseline_scores = group[group.candidate == "MBB"].set_index("origin").loc[common]
            qloss_improvements = {
                f"{q}_loss_improvement": float(baseline_scores[f"{q}_loss"].mean()
                    - candidate_scores[f"{q}_loss"].mean())
                for q in ("q05", "q50", "q95")
            }
            block = int(cfg["primary_origin_bootstrap_block"])
            test = paired_block_test(imp, block, int(cfg["bootstrap_replicates"]),
                int(cfg["seed"]) + horizon*101 + len(test_rows))
            sensitivity_blocks = [int(v) for v in cfg["origin_bootstrap_block_lengths"] if int(v) != block]
            sensitivity = {}
            for sens_block in sensitivity_blocks:
                sens = paired_block_test(imp, sens_block, int(cfg["bootstrap_replicates"]),
                    int(cfg["seed"]) + horizon*1009 + sens_block*17 + len(test_rows))
                sensitivity[f"block_{sens_block}_ci_low"] = sens["ci_low"]
                sensitivity[f"block_{sens_block}_ci_high"] = sens["ci_high"]
            base_mean = float(base_vals.loc[common].mean())
            relative = float(imp.mean() / base_mean)
            relative_ci_low = (test["ci_low"]/base_mean if test["ci_low"] is not None else None)
            relative_ci_high = (test["ci_high"]/base_mean if test["ci_high"] is not None else None)
            fit_gate = (len(common) >= minimum_fit_n
                        and fit_coverage >= float(cfg["minimum_valid_fit_share"])
                        and convergence_share >= float(cfg["minimum_valid_fit_share"]))
            test_rows.append({"series": sid, "horizon": horizon, "candidate": candidate,
                "origins": len(common), "fit_coverage": fit_coverage,
                "converged_share": convergence_share, "fit_gate": fit_gate,
                "relative_crps_improvement": relative,
                "relative_crps_ci_low": relative_ci_low,
                "relative_crps_ci_high": relative_ci_high,
                "status": "ESTIMATED", **qloss_improvements, **test, **sensitivity})
    adjusted = [None] * len(test_rows)
    for horizon in HORIZONS:
        idxs = [i for i, row in enumerate(test_rows) if row["horizon"] == horizon]
        vals = holm([test_rows[i]["p_raw"] for i in idxs])
        for i, value in zip(idxs, vals):
            adjusted[i] = value
    for row, p_adj in zip(test_rows, adjusted):
        row["p_holm"] = p_adj
        row["holm_family_size"] = len(candidate_registry) * len(SERIES)
        row["practical_gate"] = (row["relative_crps_improvement"] is not None
            and row["relative_crps_improvement"] >= float(cfg["practical_crps_improvement"]))
        row["statistical_gate"] = p_adj is not None and p_adj < .05
        row["uncertainty_gate"] = row.get("ci_low") is not None and row["ci_low"] > 0
        row["score_gate"] = (row["fit_gate"] and row["practical_gate"]
                             and row["statistical_gate"] and row["uncertainty_gate"])
        summaries.append(row)
    calibration_rows = []
    expected_dev_n = int((np.asarray(list(split_map.values())) == "development").sum())
    for (sid, horizon, candidate), group in dev.groupby(
            ["series", "horizon", "candidate"], sort=True):
        group = group.sort_values("origin")
        block = int(cfg["primary_origin_bootstrap_block"])
        pit_diag = _pit_cvm_diagnostic(group.pit.to_numpy(), block,
            int(cfg["bootstrap_replicates"]), int(cfg["seed"])+horizon+len(calibration_rows))
        q05_diag = _coverage_diagnostic(group.q05_hit.to_numpy(), .05, block,
            int(cfg["bootstrap_replicates"]), int(cfg["seed"])+horizon+101+len(calibration_rows))
        q95_diag = _coverage_diagnostic(group.q95_hit.to_numpy(), .05, block,
            int(cfg["bootstrap_replicates"]), int(cfg["seed"])+horizon+202+len(calibration_rows))
        berk = berkowitz_diagnostic(group.pit.to_numpy(), block,
            int(cfg["bootstrap_replicates"]), int(cfg["seed"])+horizon+303+len(calibration_rows))
        calibration_rows.append({"series": sid, "horizon": horizon, "candidate": candidate,
            "pit_cvm": pit_diag["statistic"], "pit_p_raw": pit_diag["p_raw"],
            "berkowitz_lr": berk["lr_statistic"], "berkowitz_lr_p": berk["lr_p"],
            "berkowitz_bootstrap_p_raw": berk["bootstrap_p"],
            "ljung_box_q": berk.get("ljung_box_q_lag10"), "ljung_box_p": berk.get("ljung_box_p"),
            "q05_observed": q05_diag["observed"], "q05_ci_low": q05_diag["ci_low"],
            "q05_ci_high": q05_diag["ci_high"], "q05_p_raw": q05_diag["p_raw"],
            "q05_events": int(group.q05_hit.sum()),
            "q95_observed": q95_diag["observed"], "q95_ci_low": q95_diag["ci_low"],
            "q95_ci_high": q95_diag["ci_high"], "q95_p_raw": q95_diag["p_raw"],
            "q95_events": int(group.q95_hit.sum()), "origins": len(group),
            "fit_coverage": len(group)/max(expected_dev_n, 1),
            "converged_share": float(group.fit_converged.mean())})
    calibration_registry = ["MBB"] + candidate_registry
    for sid in SERIES:
        for horizon in HORIZONS:
            for candidate in calibration_registry:
                exists = any(row["series"] == sid and row["horizon"] == horizon
                             and row["candidate"] == candidate for row in calibration_rows)
                if not exists:
                    calibration_rows.append({"series": sid, "horizon": horizon, "candidate": candidate,
                        "pit_cvm": None, "pit_p_raw": None, "berkowitz_lr": None,
                        "berkowitz_lr_p": None, "berkowitz_bootstrap_p_raw": None,
                        "ljung_box_q": None, "ljung_box_p": None,
                        "q05_observed": None, "q05_ci_low": None, "q05_ci_high": None,
                        "q05_p_raw": None, "q05_events": 0, "q95_observed": None,
                        "q95_ci_low": None, "q95_ci_high": None, "q95_p_raw": None,
                        "q95_events": 0, "origins": 0, "fit_coverage": 0.0,
                        "converged_share": 0.0})
    for raw_col, adj_col in [("pit_p_raw", "pit_p_holm"),
                             ("berkowitz_bootstrap_p_raw", "berkowitz_bootstrap_p_holm"),
                             ("q05_p_raw", "q05_p_holm"),
                             ("q95_p_raw", "q95_p_holm")]:
        adjusted_cal = holm([row[raw_col] for row in calibration_rows])
        for row, p_adj in zip(calibration_rows, adjusted_cal):
            row[adj_col] = p_adj
    for row in calibration_rows:
        row["holm_family_size"] = len(calibration_registry) * len(SERIES) * len(HORIZONS)
        min_events = int(cfg["minimum_tail_events"])
        enough = (row["q05_events"] >= min_events and row["q95_events"] >= min_events
                  and row["fit_coverage"] >= float(cfg["minimum_valid_fit_share"])
                  and row["converged_share"] >= float(cfg["minimum_valid_fit_share"])
                  and all(row[k] is not None for k in
                      ("pit_p_holm", "berkowitz_bootstrap_p_holm", "q05_p_holm", "q95_p_holm")))
        rejected = ((row["pit_p_holm"] is not None and row["pit_p_holm"] < .05)
                    or (row["berkowitz_bootstrap_p_holm"] is not None and row["berkowitz_bootstrap_p_holm"] < .05)
                    or (row["q05_p_holm"] is not None and row["q05_p_holm"] < .05
                        and abs(row["q05_observed"]-.05) > .02)
                    or (row["q95_p_holm"] is not None and row["q95_p_holm"] < .05
                        and abs(row["q95_observed"]-.05) > .02))
        coverage_ok = (row["q05_ci_low"] is not None and row["q05_ci_low"] <= .05 <= row["q05_ci_high"]
                       and row["q95_ci_low"] is not None and row["q95_ci_low"] <= .05 <= row["q95_ci_high"])
        row["ljung_box_secondary_flag"] = (row["ljung_box_p"] is not None and row["ljung_box_p"] < .01)
        row["calibration_status"] = ("REJECTED" if rejected else
            "UNRESOLVED" if not enough or not coverage_ok else "ABSOLUTELY_PASSING")
    pd.DataFrame(calibration_rows).to_csv(out / "absolute_calibration.csv", index=False)
    for row in summaries:
        match = next((x for x in calibration_rows if x["series"] == row["series"]
                      and x["horizon"] == row["horizon"] and x["candidate"] == row["candidate"]), None)
        row["calibration_status"] = match["calibration_status"] if match else "UNRESOLVED"
        pbo_match = next((x for x in pbo_rows if x["series"] == row["series"] and x["horizon"] == row["horizon"]), None)
        pbo_ok = pbo_match is not None and pbo_match.get("status") == "ESTIMATED"
        row["pbo"] = pbo_match.get("pbo") if pbo_match else None
        row["pbo_selection_risk"] = ("WARNING" if row["pbo"] is not None and row["pbo"] > .5
                                     else "NOT_FLAGGED" if row["pbo"] is not None else "UNRESOLVED")
        row["sensitivity_gate"] = all(
            row.get(f"block_{int(v)}_ci_low") is not None
            and row.get(f"block_{int(v)}_ci_low") > 0
            for v in cfg["origin_bootstrap_block_lengths"]
            if int(v) != int(cfg["primary_origin_bootstrap_block"]))
        row["go_eligible"] = bool(row["score_gate"] and row["sensitivity_gate"]
            and row["calibration_status"] == "ABSOLUTELY_PASSING" and pbo_ok)
        if row["calibration_status"] == "REJECTED":
            row["decision"] = "DEAD"
        elif (not row["fit_gate"] or row["calibration_status"] != "ABSOLUTELY_PASSING"
              or not pbo_ok or row.get("relative_crps_ci_high") is None):
            row["decision"] = "UNRESOLVED"
        elif row["relative_crps_ci_high"] < float(cfg["practical_crps_improvement"]):
            row["decision"] = "DEAD"
        else:
            row["decision"] = "GO" if row["go_eligible"] else "UNRESOLVED"
    pd.DataFrame(summaries).to_csv(out / "candidate_comparison.csv", index=False)
    pd.DataFrame(pbo_rows).to_csv(out / "pbo.csv", index=False)

    integration_cells = []
    for sid in SERIES:
        for horizon in HORIZONS:
            cell = [row for row in calibration_rows if row["series"] == sid and row["horizon"] == horizon]
            a_names = sorted({row["candidate"] for row in cell
                if row["candidate"].startswith("A-") and row["calibration_status"] == "ABSOLUTELY_PASSING"})
            b_names = sorted({row["candidate"] for row in cell
                if row["candidate"].startswith("B-") and row["calibration_status"] == "ABSOLUTELY_PASSING"})
            if a_names and b_names:
                integration_cells.append({"series": sid, "horizon": horizon,
                    "A_candidates": a_names, "B_candidates": b_names})
    integration_gate = "ELIGIBLE_FOR_SECOND_PASS" if integration_cells else "CLOSED_NO_COMPONENT_PAIR"
    (out / "integration_gate.json").write_text(json.dumps({
        "status": integration_gate, "eligible_cells": integration_cells,
        "note": "C is not run in Test 2A; eligibility is evaluated per series and horizon."
    }, indent=2), encoding="utf-8")
    pbo_summary = [{k: v for k, v in row.items()
                    if k not in ("oos_rank_distribution", "logit_distribution")}
                   for row in pbo_rows]
    performance = (led.dropna(subset=["fit_seconds", "simulation_seconds"])
        .groupby("candidate", sort=True)
        .agg(fit_median_s=("fit_seconds", "median"),
             fit_p95_s=("fit_seconds", lambda x: float(x.quantile(.95))),
             simulation_median_s=("simulation_seconds", "median"),
             simulation_p95_s=("simulation_seconds", lambda x: float(x.quantile(.95))))
        .reset_index()) if len(led) else pd.DataFrame()
    lines = ["# Test 2: Feature-Conditioned Marginal Models", "",
        "**Status:** implementation run required on owner's local frozen dataset. This report is generated by the local runner.", "",
        "## Run design", "",
        f"- Eligible origins: {len(origins)}; development: {sum(v == 'development' for v in split_map.values())}; purged: {sum(v == 'purged' for v in split_map.values())}; sealed: {sum(v == 'sealed' for v in split_map.values())}.",
        f"- Paths per origin: {n_paths}; horizons: {HORIZONS}; MBB block: {cfg['mbb_block_length']}; source run signature: {signature}.",
        "- Sealed segment is exploratory only. No independent confirmation claim is permitted.", "",
        "## Candidate versus MBB", "", pd.DataFrame(summaries).to_markdown(index=False) if summaries else "No valid comparisons.", "",
        "## PBO", "", pd.DataFrame(pbo_summary).to_markdown(index=False) if pbo_summary else "No PBO estimates.", "",
        "## Absolute marginal calibration", "", pd.DataFrame(calibration_rows).to_markdown(index=False) if calibration_rows else "No calibration estimates.", "",
        "## Runtime profile", "",
        pd.DataFrame(performance).to_markdown(index=False) if len(performance) else "No runtime telemetry.",
        "", "Times are seconds per origin × series × candidate. JIT compilation is warmed before the origin loop.", "",
        "## Candidate ledger", "",
        f"- Fit records: {len(led)}; failed fits: {int((led.status == 'FIT_FAILED').sum())}; optimizer warnings: {int((led.status == 'OPTIMIZER_WARNING').sum())}.",
        f"- Integration C gate: {integration_gate}; eligible series/horizon cells: {integration_cells}. C is not run in Test 2A.",
        "- PBO and Holm correction are selection/inference controls, not evidence of absolute calibration.",
        "- ABSOLUTELY_PASSING requires adequate tail support, coverage intervals consistent with nominal and no Holm-adjusted PIT/Berkowitz rejection. Missing support yields UNRESOLVED.",
        "- Absolute GO requires PIT, dependence-aware Berkowitz score, q05/q95 coverage, fit-coverage and PBO gates. PBO above 0.50 is flagged as selection risk, not an automatic rejection.",
        "- Integration is not attempted in Test 2A; the gate opens only for a series × horizon cell where both A and B have an ABSOLUTELY_PASSING candidate.",
        "", "## Local artifacts", "", "- run_manifest.json", "- checkpoints/origin_*.json",
        "- origin_scores.csv", "- candidate_ledger.csv", "- candidate_comparison.csv",
        "- absolute_calibration.csv", "- pbo.csv", "- integration_gate.json", ""]
    report = root / cfg["report"]
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text("\n".join(lines), encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Test 2 conditional marginal models versus Plain MBB")
    parser.add_argument("--config", type=Path, default=Path("config/research/test2.yaml"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[3]
    report = run(root, (root / args.config).resolve())
    print(f"Test 2 report written: {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
