"""Focused mathematical and executable checks for the time-series study."""

import math

import numpy as np
import pytest

from benchmark import (
    Model,
    autocross,
    frobenius_sensitivity,
    gaussian_rho,
    nuclear_sensitivity_bound,
    projected_full_gaussian,
    projected_wishart,
    run_study,
    structured_gaussian,
    toeplitz,
    toeplitz_project,
    weighted_lag_sensitivity_squared,
)


def test_toeplitz_is_exact_zero_padded_gram():
    rng = np.random.default_rng(3)
    for n in (7, 15):
        x = rng.uniform(-1, 1, size=n)
        for p in (0, 1, 3, 5):
            padded = np.pad(x, (p, p))
            design = np.stack([
                padded[p + t - np.arange(p + 1)]
                for t in range(n + p)
            ])
            np.testing.assert_allclose(
                design.T @ design, toeplitz(autocross(x, p)), atol=1e-13
            )


def test_event_replacement_sensitivity_and_tight_example():
    rng = np.random.default_rng(7)
    for p in (0, 1, 2, 5):
        n = 3 * p + 5
        for _ in range(200):
            x = rng.uniform(-1, 1, size=n)
            y = x.copy()
            y[rng.integers(n)] = rng.uniform(-1, 1)
            diff = toeplitz(autocross(x, p) - autocross(y, p))
            assert np.linalg.norm(diff, "fro") <= frobenius_sensitivity(p) * (1 + 1e-12)
            assert np.linalg.svd(diff, compute_uv=False).sum() <= nuclear_sensitivity_bound(p) * (1 + 1e-12)
        if p > 0:
            x = np.ones(n)
            y = x.copy()
            y[p] = -1
            change = autocross(x, p) - autocross(y, p)
            np.testing.assert_allclose(change, np.r_[0.0, np.full(p, 4.0)])
            np.testing.assert_allclose(np.linalg.norm(toeplitz(change), "fro"), frobenius_sensitivity(p))


def test_weighted_amplification_exact_sensitivity():
    for p in (1, 2, 4, 8):
        w = np.r_[8.0 * p, np.ones(p)]
        assert weighted_lag_sensitivity_squared(w) == 16 * p
        assert weighted_lag_sensitivity_squared(np.ones(p + 1)) == 16 * p
        for u in np.linspace(0, 2, 1001):
            # Weighted squared sensitivity at maximal admissible neighbors.
            actual = u*u * (w[0]*(2-u)**2 + 4*sum(w[1:]))
            assert actual <= 16*p + 1e-10
    with pytest.raises(ValueError):
        weighted_lag_sensitivity_squared(np.array([100.0, 1.0]))


def test_privacy_conversion():
    for epsilon in (0.1, 1.0, 4.0):
        delta = 1e-6
        rho = gaussian_rho(epsilon, delta)
        assert math.isclose(rho + 2*math.sqrt(rho*math.log(1/delta)), epsilon)


def test_noisy_releases_and_projections():
    rng = np.random.default_rng(89)
    c = np.array([12.0, 3.0, 2.0, 1.0])
    np.testing.assert_allclose(toeplitz_project(toeplitz(c)), c)
    for f in (
        lambda: projected_full_gaussian(c, 1.0, 1.0, rng),
        lambda: structured_gaussian(c, 1.0, 1.0, rng, amplify_energy=False),
        lambda: structured_gaussian(c, 1.0, 1.0, rng, amplify_energy=True),
        lambda: projected_wishart(c, 2.0, 1.0, rng),
    ):
        assert f().shape == (4,)
        assert np.all(np.isfinite(f()))


def test_amplified_lag_gaussian_contracts_energy_variance():
    # Relative to isotropic lag-vector, diagonal variance shrinks by 8p.
    p = 4
    rho = 0.25
    isotropic = 16*p / (2*rho)
    amplified = isotropic / (8*p)
    assert amplified == 1/rho
    # Gaussian on full Gram, after Toeplitz projection, has the same
    # c0 variance as isotropic lag-vector release.
    full_diagonal = frobenius_sensitivity(p)**2 / (2*rho*(p+1))
    assert math.isclose(isotropic, full_diagonal)


def test_reproducible_small_study():
    opts = dict(
        repetitions=2, sizes=(48,), epsilons=(4.0,),
        models=(Model("ar1-check", (0.5,)),), test_size=24, seed=12,
    )
    a = run_study(**opts)
    b = run_study(**opts)
    assert a == b
    assert len(a["rows"]) == 4
    for row in a["rows"]:
        assert all(np.isfinite(v) and v >= 0 for v in row["mean"].values())
