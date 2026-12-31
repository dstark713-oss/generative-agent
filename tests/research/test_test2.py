from __future__ import annotations

import numpy as np

from generative_agent.research.test2 import (
    _fs_moments,
    crps_ensemble,
    feature_vector,
    fs_logpdf,
    fs_abs_mean,
    fs_rvs,
    _feature_state_init,
    _feature_state_matrix,
    _feature_state_update,
    _reg_params,
    simulate_regression,
    holm,
    pbo_cscv,
    pinball,
    training_matrix,
)


def test_crps_and_pinball_hand_calculation() -> None:
    assert crps_ensemble(np.array([0.0, 2.0]), 1.0) == 0.5
    assert pinball(2.0, 1.0, .5) == 0.5
    assert pinball(0.0, 1.0, .05) == 0.95


def test_fs_skew_t_sampler_is_standardized_and_skewed() -> None:
    rng = np.random.default_rng(20261231)
    sample = fs_rvs(rng, .25, 7.0, 100_000)
    assert abs(float(sample.mean())) < .025
    assert .97 < float(sample.std()) < 1.03
    assert float(np.mean(sample**3)) > 0.1
    mean, sd = _fs_moments(.25, 7.0)
    assert mean > 0
    assert sd > 0
    assert np.isfinite(fs_logpdf(sample[:100], .25, 7.0)).all()


def test_feature_vector_is_finite_and_changes_only_with_supplied_history() -> None:
    rng = np.random.default_rng(17)
    history = rng.standard_t(6, size=400) * .01
    volatility = feature_vector(history, False)
    shape = feature_vector(history, True)
    assert volatility.shape == (5,)
    assert shape.shape == (9,)
    assert np.isfinite(volatility).all()
    assert np.isfinite(shape).all()
    # The feature builder has no access to a future target or global data object.
    assert np.array_equal(feature_vector(history.copy(), True), shape)


def test_holm_step_down_is_monotone_and_preserves_missing() -> None:
    adjusted = holm([.01, .04, .03, None])
    assert adjusted[:3] == [.04, .09, .09]
    assert adjusted[3] is None
    with_missing = holm([.01, None, .03])
    assert with_missing == [.03, None, .06]


def test_pbo_cscv_is_deterministic_and_reports_candidate_count() -> None:
    rng = np.random.default_rng(123)
    base = rng.normal(size=200)
    scores = np.column_stack([
        base + rng.normal(0, .05, 200),
        base + rng.normal(0, .10, 200),
        base + rng.normal(0, .15, 200),
        base + rng.normal(0, .20, 200),
    ])
    first = pbo_cscv(scores, n_blocks=10, in_sample_blocks=5, purge=2)
    second = pbo_cscv(scores, n_blocks=10, in_sample_blocks=5, purge=2)
    assert first == second
    assert first["status"] == "ESTIMATED"
    assert first["candidate_count"] == 4
    assert first["valid_splits"] == 252
    assert 0.0 <= first["pbo"] <= 1.0


def test_pbo_refuses_too_few_candidates() -> None:
    result = pbo_cscv(np.ones((100, 3)))
    assert result["status"] == "INSUFFICIENT_SUPPORT"
    assert result["pbo"] is None



def test_incremental_recursive_features_match_full_causal_recalculation() -> None:
    rng = np.random.default_rng(2027)
    history = rng.standard_t(7, size=500) * .01
    state = _feature_state_init(history, 2)
    initial = _feature_state_matrix(state, True)[0]
    assert np.allclose(initial, feature_vector(history, True), rtol=2e-5, atol=1e-7)
    draw = np.array([.017, -.013])
    _feature_state_update(state, draw)
    updated = _feature_state_matrix(state, True)[0]
    expected = feature_vector(np.concatenate([history, draw[:1]]), True)
    assert np.allclose(updated, expected, rtol=2e-5, atol=1e-7)



def test_training_feature_alignment_is_strictly_lagged() -> None:
    rng = np.random.default_rng(2028)
    history = rng.standard_t(6, size=420) * .01
    features, targets = training_matrix(history, True)
    assert np.allclose(features[0], feature_vector(history[:240], True), rtol=2e-5, atol=1e-7)
    assert np.allclose(features[-1], feature_vector(history[:-1], True), rtol=2e-5, atol=1e-7)
    assert np.array_equal(targets, history[240:])



def test_numba_regression_path_matches_reference_pathwise_recursion() -> None:
    rng = np.random.default_rng(2029)
    history = rng.standard_t(7, size=500) * .01
    p = 10
    model = {
        "coef": rng.normal(0.0, 0.015, size=3*p),
        "x_mean": np.zeros(p-1),
        "x_scale": np.ones(p-1),
        "include_tail": True,
        "p": p,
    }
    n_paths, horizon, seed = 12, 5, 9917
    actual = simulate_regression(model, history, n_paths, horizon, seed)

    reference_rng = np.random.default_rng(seed)
    state = _feature_state_init(history, n_paths, horizon)
    expected = np.empty((n_paths, horizon), dtype=np.float32)
    for step in range(horizon):
        features = _feature_state_matrix(state, True)
        sigma, lam, nu = _reg_params(model, features)
        draw = sigma * fs_rvs(reference_rng, lam, nu)
        expected[:, step] = draw.astype(np.float32)
        _feature_state_update(state, draw)
    assert np.allclose(actual, expected, rtol=2e-6, atol=1e-8)


def test_numba_training_matrix_matches_causal_feature_reference() -> None:
    rng = np.random.default_rng(2030)
    history = rng.standard_t(6, size=430) * .01
    features, targets = training_matrix(history, True)
    for index in (0, 1, 37, len(features)-1):
        end = 240 + index
        expected = feature_vector(history[:end], True)
        assert np.allclose(features[index], expected, rtol=2e-5, atol=1e-7)
    assert np.array_equal(targets, history[240:])



def test_numba_regression_likelihood_matches_numpy_reference() -> None:
    from generative_agent.research.test2_kernels import regression_nll

    rng = np.random.default_rng(2031)
    design = np.column_stack([np.ones(120), rng.normal(size=(120, 5))])
    y = rng.standard_t(7, size=120) * .01
    theta = rng.normal(0.0, .03, size=18)
    ridge, p = .3, 6
    bs, bl, bn = theta[:p], theta[p:2*p], theta[2*p:]
    sigma = np.exp(np.clip(design @ bs, -12, 5))
    lam = .95*np.tanh(design @ bl)
    nu = 2.1+np.logaddexp(0, np.clip(design @ bn, -8, 8))
    expected = -np.mean(fs_logpdf(y/sigma, lam, nu)-np.log(sigma))
    expected += ridge*(np.sum(bs[1:]**2)+np.sum(bl[1:]**2)+np.sum(bn[1:]**2))
    actual = regression_nll(design, y, theta, ridge, p)
    assert np.isclose(actual, expected, rtol=2e-12, atol=2e-12)




def test_numba_regression_parameters_use_stable_softplus_for_all_eta_signs() -> None:
    from generative_agent.research.test2_kernels import regression_parameters

    n = 3
    ones = np.ones(n, dtype=float)
    zeros = np.zeros(n, dtype=float)
    counts = np.zeros(n, dtype=np.int32)
    eta = np.array([-4.0, 0.0, 3.0])
    observed = []
    for value in eta:
        coef = np.array([0.0, 0.0, value])
        result = regression_parameters(
            ones, ones, ones, ones, ones,
            zeros, zeros, zeros, zeros, zeros, zeros,
            zeros, counts, zeros, counts, counts, counts,
            coef, np.empty(0), np.empty(0), False)
        observed.append(float(result[2][0]))
    expected = 2.1 + np.logaddexp(0.0, eta)
    assert np.allclose(observed, expected, rtol=1e-14, atol=1e-14)
    assert np.all(np.asarray(observed) > 2.1)


def test_legacy_regression_transform_is_explicit_and_reproducible() -> None:
    from generative_agent.research.test2_kernels import regression_nll

    design = np.ones((4, 1))
    y = np.array([-.02, -.01, .01, .02])
    theta = np.array([0.0, 0.0, -4.0])
    corrected = regression_nll(design, y, theta, 0.0, 1)
    legacy = regression_nll(design, y, theta, 0.0, 1, legacy_df_transform=True)
    assert np.isfinite(corrected) and np.isfinite(legacy)
    assert corrected != legacy


def test_numba_egarch_likelihood_matches_numpy_reference() -> None:
    from generative_agent.research.test2_kernels import egarch_nll

    rng = np.random.default_rng(2032)
    x = rng.standard_t(7, size=180)*.01
    theta = np.array([-5.0, .08, .90, -.04, .1, 1.4])
    leverage = True
    lam = .95*np.tanh(theta[4])
    nu = 2.1+np.logaddexp(0, theta[5])
    abs_mean = fs_abs_mean(lam, nu)
    logv = np.empty(len(x))
    logv[0] = np.log(max(float(np.mean(x*x)), 1e-8))
    for i in range(1, len(x)):
        zprev = x[i-1]/np.sqrt(np.exp(np.clip(logv[i-1], -25, 10)))
        logv[i] = theta[0]+theta[2]*logv[i-1]+theta[1]*(abs(zprev)-abs_mean)+theta[3]*zprev
    sigma = np.sqrt(np.exp(np.clip(logv, -25, 10)))
    expected = -np.mean(fs_logpdf(x/sigma, lam, nu)-np.log(sigma))
    actual = egarch_nll(x, theta, leverage, abs_mean)
    assert np.isclose(actual, expected, rtol=2e-12, atol=2e-12)
