"""Numba kernels for deterministic, pathwise Test 2 calculations."""
from __future__ import annotations

import math

import numpy as np
from numba import get_num_threads, njit, prange, set_num_threads

# Cap native parallel work. The research runner never uses more than four cores.
set_num_threads(min(4, get_num_threads()))


@njit(cache=True)
def training_matrix_kernel(x: np.ndarray, include_tail: bool):
    n = len(x)
    width = 9 if include_tail else 5
    z = np.empty(n, dtype=np.float64)
    v20 = np.empty(n, dtype=np.float64)
    v60 = np.empty(n, dtype=np.float64)
    init = 0.0
    for i in range(min(20, n)):
        init += x[i] * x[i]
    init = max(init / min(20, n), 1e-10)
    a20, a60 = init, init
    d20, d60 = math.exp(math.log(.5) / 20.0), math.exp(math.log(.5) / 60.0)
    for i in range(n):
        z[i] = x[i] / math.sqrt(max(a20, 1e-10))
        a20 = d20 * a20 + (1.0 - d20) * x[i] * x[i]
        a60 = d60 * a60 + (1.0 - d60) * x[i] * x[i]
        v20[i], v60[i] = a20, a60
    cs = np.empty(n + 1, dtype=np.float64)
    cs[0] = 0.0
    for i in range(n):
        cs[i + 1] = cs[i] + x[i] * x[i]
    rows = np.empty((n - 240, width), dtype=np.float64)
    for i in range(240, n):
        r = i - 240
        rows[r, 0] = math.log(max(math.sqrt(v20[i - 1]), 1e-10))
        rows[r, 1] = math.log(max(math.sqrt(v60[i - 1]), 1e-10))
        rows[r, 2] = math.log(max(math.sqrt((cs[i] - cs[i - 20]) / 20.0), 1e-10))
        rows[r, 3] = math.log(max(math.sqrt((cs[i] - cs[i - 60]) / 60.0), 1e-10))
        rows[r, 4] = math.log(max(math.sqrt((cs[i] - cs[i - 240]) / 240.0), 1e-10))
        if include_tail:
            for start, count, col in ((i - 60, 60, 5), (i - 240, 240, 6)):
                mean = 0.0
                for j in range(start, i):
                    mean += z[j]
                mean /= count
                m2, m3 = 0.0, 0.0
                for j in range(start, i):
                    delta = z[j] - mean
                    m2 += delta * delta
                    m3 += delta * delta * delta
                m2 /= count
                m3 /= count
                sd = math.sqrt(m2) + 1e-10
                correction = math.sqrt(count * (count - 1.0)) / (count - 2.0)
                rows[r, col] = correction * m3 / (sd * sd * sd)
            down, up, nd, nu = 0.0, 0.0, 0, 0
            left, right = 0, 0
            for j in range(i - 60, i):
                if z[j] < 0.0:
                    down += z[j] * z[j]
                    nd += 1
                elif z[j] > 0.0:
                    up += z[j] * z[j]
                    nu += 1
            for j in range(i - 240, i):
                if z[j] < -2.0:
                    left += 1
                elif z[j] > 2.0:
                    right += 1
            down = down / nd if nd else 1e-10
            up = up / nu if nu else 1e-10
            rows[r, 7] = math.log((down + 1e-10) / (up + 1e-10))
            rows[r, 8] = (left - right) / 240.0
    return rows, x[240:].copy()


@njit(cache=True)
def _fs_logpdf_scalar(z: float, lam: float, nu: float) -> float:
    mean_abs = math.exp(0.5 * math.log(nu) + math.lgamma((nu - 1.0) / 2.0)
                        - 0.5 * math.log(math.pi) - math.lgamma(nu / 2.0))
    mean = lam * mean_abs
    second = nu / (nu - 2.0) * (1.0 + lam * lam)
    sd = math.sqrt(max(second - mean * mean, 1e-8))
    y = z * sd + mean
    sign = 1.0 if y > 0.0 else (-1.0 if y < 0.0 else 0.0)
    scale = 1.0 + lam * sign
    base = y / scale
    log_norm = (math.lgamma((nu + 1.0) / 2.0) - math.lgamma(nu / 2.0)
                - 0.5 * math.log(nu * math.pi))
    return (log_norm - 0.5 * (nu + 1.0) * math.log1p(base * base / nu)
            - math.log(scale) + math.log(sd))


@njit(cache=True)
def egarch_nll(x: np.ndarray, theta: np.ndarray, leverage: bool, abs_mean: float) -> float:
    omega, alpha, beta, gamma, eta, kappa = theta
    lam = 0.95 * math.tanh(eta)
    nu = 2.1 + max(kappa, 0.0) + math.log1p(math.exp(-abs(kappa)))
    init_var = max(np.mean(x * x), 1e-8)
    logv = math.log(init_var)
    total = 0.0
    for i in range(len(x)):
        sigma = math.sqrt(math.exp(min(10.0, max(-25.0, logv))))
        z = x[i] / sigma
        total -= _fs_logpdf_scalar(z, lam, nu) - math.log(sigma)
        if i < len(x) - 1:
            logv = omega + beta * logv + alpha * (abs(z) - abs_mean)
            if leverage:
                logv += gamma * z
    return total / len(x)


@njit(cache=True)
def regression_nll(design: np.ndarray, y: np.ndarray, theta: np.ndarray,
                   ridge: float, p: int, legacy_df_transform: bool = False) -> float:
    total = 0.0
    for i in range(len(y)):
        eta_s, eta_l, eta_n = 0.0, 0.0, 0.0
        for j in range(p):
            eta_s += design[i, j] * theta[j]
            eta_l += design[i, j] * theta[p + j]
            eta_n += design[i, j] * theta[2 * p + j]
        sigma = math.exp(min(5.0, max(-12.0, eta_s)))
        lam = 0.95 * math.tanh(eta_l)
        en = min(8.0, max(-8.0, eta_n))
        if legacy_df_transform:
            nu = 2.1 + en + math.log1p(math.exp(-abs(en)))
        else:
            nu = 2.1 + max(en, 0.0) + math.log1p(math.exp(-abs(en)))
        total -= _fs_logpdf_scalar(y[i] / sigma, lam, nu) - math.log(sigma)
    penalty = 0.0
    for j in range(1, p):
        penalty += theta[j] ** 2 + theta[p + j] ** 2 + theta[2 * p + j] ** 2
    return total / len(y) + ridge * penalty


@njit(parallel=True, cache=True)
def regression_parameters(
    var20, var60, rv20, rv60, rv240, sum240, sum2_240, sum3_240,
    sum60, sum2_60, sum3_60, down_sum, down_count, up_sum, up_count,
    left_count, right_count, coef, x_mean, x_scale, include_tail: bool,
    legacy_df_transform: bool = False,
):
    n = len(var20)
    p = len(coef) // 3
    sigma = np.empty(n, dtype=np.float64)
    lam = np.empty(n, dtype=np.float64)
    nu = np.empty(n, dtype=np.float64)
    for i in prange(n):
        f = np.empty(9 if include_tail else 5, dtype=np.float64)
        f[0] = math.log(math.sqrt(max(var20[i], 1e-10)))
        f[1] = math.log(math.sqrt(max(var60[i], 1e-10)))
        f[2] = math.log(max(math.sqrt(rv20[i] / 20.0), 1e-10))
        f[3] = math.log(max(math.sqrt(rv60[i] / 60.0), 1e-10))
        f[4] = math.log(max(math.sqrt(rv240[i] / 240.0), 1e-10))
        if include_tail:
            m60 = sum60[i] / 60.0
            m2240 = max(sum2_240[i] / 240.0 - (sum240[i] / 240.0) ** 2, 1e-10)
            m3240 = (sum3_240[i] / 240.0 - 3.0 * (sum240[i] / 240.0) *
                     (sum2_240[i] / 240.0) + 2.0 * (sum240[i] / 240.0) ** 3)
            m260 = max(sum2_60[i] / 60.0 - m60 * m60, 1e-10)
            m360 = (sum3_60[i] / 60.0 - 3.0 * m60 * (sum2_60[i] / 60.0)
                    + 2.0 * m60 ** 3)
            f[5] = math.sqrt(60.0 * 59.0) / 58.0 * m360 / (m260 ** 1.5)
            f[6] = math.sqrt(240.0 * 239.0) / 238.0 * m3240 / (m2240 ** 1.5)
            down = down_sum[i] / max(down_count[i], 1)
            up = up_sum[i] / max(up_count[i], 1)
            f[7] = math.log((down + 1e-10) / (up + 1e-10))
            f[8] = (left_count[i] - right_count[i]) / 240.0
        es, el, en = 0.0, 0.0, 0.0
        for j in range(p):
            v = 1.0 if j == 0 else (f[j - 1] - x_mean[j - 1]) / x_scale[j - 1]
            es += v * coef[j]
            el += v * coef[p + j]
            en += v * coef[2 * p + j]
        sigma[i] = math.exp(min(5.0, max(-12.0, es)))
        lam[i] = 0.95 * math.tanh(el)
        en = min(8.0, max(-8.0, en))
        if legacy_df_transform:
            nu[i] = 2.1 + en + math.log1p(math.exp(-abs(en)))
        else:
            nu[i] = 2.1 + max(en, 0.0) + math.log1p(math.exp(-abs(en)))
    return sigma, lam, nu


@njit(parallel=True, cache=True)
def regression_step(
    raw_t, sigma, lam, nu, raw_history, z_history, sim_raw, sim_z, step: int,
    var20, var60, rv20, rv60, rv240, sum240, sum2_240, sum3_240,
    sum60, sum2_60, sum3_60, down_sum, down_count, up_sum, up_count,
    left_count, right_count, decay20: float, decay60: float,
):
    n = len(raw_t)
    draw = np.empty(n, dtype=np.float64)
    for i in prange(n):
        v = nu[i]
        mean_abs = math.exp(0.5 * math.log(v) + math.lgamma((v - 1.0) / 2.0)
                            - 0.5 * math.log(math.pi) - math.lgamma(v / 2.0))
        mean = lam[i] * mean_abs
        sd = math.sqrt(max(v / (v - 2.0) * (1.0 + lam[i] * lam[i]) - mean * mean, 1e-8))
        raw = raw_t[i]
        sign = 1.0 if raw > 0.0 else (-1.0 if raw < 0.0 else 0.0)
        value = sigma[i] * (raw * (1.0 + lam[i] * sign) - mean) / sd
        draw[i] = value
        new_z = value / math.sqrt(max(var20[i], 1e-10))
        if step < 240:
            old240_raw, old240_z = raw_history[step], z_history[step]
        else:
            old240_raw, old240_z = sim_raw[i, step - 240], sim_z[i, step - 240]
        if step < 60:
            old60_raw, old60_z = raw_history[180 + step], z_history[180 + step]
        else:
            old60_raw, old60_z = sim_raw[i, step - 60], sim_z[i, step - 60]
        if step < 20:
            old20_raw = raw_history[220 + step]
        else:
            old20_raw = sim_raw[i, step - 20]
        rv20[i] += value * value - old20_raw * old20_raw
        rv60[i] += value * value - old60_raw * old60_raw
        rv240[i] += value * value - old240_raw * old240_raw
        sum240[i] += new_z - old240_z
        sum2_240[i] += new_z * new_z - old240_z * old240_z
        sum3_240[i] += new_z ** 3 - old240_z ** 3
        sum60[i] += new_z - old60_z
        sum2_60[i] += new_z * new_z - old60_z * old60_z
        sum3_60[i] += new_z ** 3 - old60_z ** 3
        down_sum[i] += (new_z * new_z if new_z < 0.0 else 0.0) - (old60_z * old60_z if old60_z < 0.0 else 0.0)
        down_count[i] += (1 if new_z < 0.0 else 0) - (1 if old60_z < 0.0 else 0)
        up_sum[i] += (new_z * new_z if new_z > 0.0 else 0.0) - (old60_z * old60_z if old60_z > 0.0 else 0.0)
        up_count[i] += (1 if new_z > 0.0 else 0) - (1 if old60_z > 0.0 else 0)
        left_count[i] += (1 if new_z < -2.0 else 0) - (1 if old240_z < -2.0 else 0)
        right_count[i] += (1 if new_z > 2.0 else 0) - (1 if old240_z > 2.0 else 0)
        sim_raw[i, step] = value
        sim_z[i, step] = new_z
        var20[i] = decay20 * var20[i] + (1.0 - decay20) * value * value
        var60[i] = decay60 * var60[i] + (1.0 - decay60) * value * value
    return draw


def warmup() -> None:
    """Compile all hot kernels before the walk-forward timer starts."""
    x = np.full(400, 0.01, dtype=np.float64)
    training_matrix_kernel(x, True)
    theta = np.array([-4.0, 0.08, 0.90, 0.0, 0.0, 1.5], dtype=np.float64)
    egarch_nll(x, theta, False, 0.75)
    design = np.ones((80, 6), dtype=np.float64)
    y = np.full(80, 0.01, dtype=np.float64)
    regression_nll(design, y, np.zeros(18, dtype=np.float64), 0.3, 6)
    n = 2
    v = np.ones(n, dtype=np.float64) * 1e-4
    s = np.zeros(n, dtype=np.float64)
    counts = np.zeros(n, dtype=np.int32)
    coef = np.zeros(18, dtype=np.float64)
    mean = np.zeros(5, dtype=np.float64)
    scale = np.ones(5, dtype=np.float64)
    sigma, lam, nu = regression_parameters(
        v, v, v, v, v, s, s, s, s, s, s, s, counts, s, counts,
        counts, counts, coef, mean, scale, False)
    raw_hist = np.full(240, 0.01, dtype=np.float32)
    z_hist = np.full(240, 1.0, dtype=np.float32)
    sim_raw = np.empty((n, 20), dtype=np.float32)
    sim_z = np.empty((n, 20), dtype=np.float32)
    regression_step(
        np.ones(n), sigma, lam, nu, raw_hist, z_hist, sim_raw, sim_z, 0,
        v.copy(), v.copy(), v.copy(), v.copy(), v.copy(),
        s.copy(), s.copy(), s.copy(), s.copy(), s.copy(), s.copy(),
        s.copy(), counts.copy(), s.copy(), counts.copy(), counts.copy(), counts.copy(),
        0.96, 0.99)
