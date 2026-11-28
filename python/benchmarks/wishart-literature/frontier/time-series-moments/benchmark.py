"""Research-only event-private lag-moment benchmarks (not an OpenDP mechanism).

All input series are synthetic, publicly bounded, and privatized in ideal real
arithmetic. NumPy RNGs are NOT cryptographically secure. No claimed end-to-end
floating-point DP guarantee or statistical coverage result.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.signal import lfilter


@dataclass(frozen=True)
class Model:
    name: str
    coefficients: tuple[float, ...]


MODELS = (
    Model("ar1-moderate", (0.4,)),
    Model("ar1-persistent", (0.95,)),
    Model("ar1-near-unit", (0.99,)),
    Model("ar4", (0.50, 0.20, 0.08, 0.05)),
    Model("ar8", (0.42, 0.18, 0.09, 0.04, 0.02, 0.01, 0.005, 0.002)),
)


def autocross(x: np.ndarray, p: int) -> np.ndarray:
    """Raw zero-extended autocross products for lags 0,...,p."""
    if p < 0 or len(x) <= p:
        raise ValueError("Require 0 <= p < length of series")
    return np.array(
        [float(x @ x) if lag == 0 else float(x[lag:] @ x[:-lag])
         for lag in range(p + 1)]
    )


def toeplitz(c: np.ndarray) -> np.ndarray:
    indices = np.arange(len(c))
    return c[np.abs(indices[:, None] - indices[None, :])]


def toeplitz_project(m: np.ndarray) -> np.ndarray:
    """Project symmetric matrix onto Toeplitz subspace in Frobenius norm."""
    return np.array([np.mean(np.diag(m, k)) for k in range(len(m))])


def frobenius_sensitivity(p: int, radius: float = 1.0) -> float:
    """Tight single-event replacement bound if T >= 2p+1, otherwise safe."""
    if p < 0 or radius <= 0:
        raise ValueError("Require nonnegative lag and positive radius")
    return radius**2 if p == 0 else 4 * radius**2 * math.sqrt(p * (p + 1))


def nuclear_sensitivity_bound(p: int, radius: float = 1.0) -> float:
    """Safe but not necessarily tight: ||A||_* <= sqrt(p+1)||A||_F."""
    return math.sqrt(p + 1) * frobenius_sensitivity(p, radius)


def weighted_lag_sensitivity_squared(weights: np.ndarray, radius: float = 1.0) -> float:
    """Sharp (interior-event) replacement sensitivity for diagonal precision.

    For p>=1, any 0<w0<=8*sum(w[1:]) has sharp squared
    sensitivity 16*sum(w[1:])*radius**4. Larger ratios require
    a separate exact maximization and are deliberately rejected.
    """
    weights = np.asarray(weights, dtype=float)
    if weights.ndim != 1 or len(weights) == 0 or np.any(weights <= 0):
        raise ValueError("Require a nonempty vector of positive precisions")
    p = len(weights) - 1
    if p == 0:
        return float(weights[0] * radius**4)
    s = float(weights[1:].sum())
    if weights[0] > 8 * s * (1 + 1e-12):
        raise ValueError("Only analytically certified information designs supported")
    return 16 * s * radius**4


def gaussian_rho(epsilon: float, delta: float) -> float:
    """Maximal rho with rho+2 sqrt(rho log(1/delta)) <= epsilon."""
    if epsilon <= 0 or not 0 < delta < 1:
        raise ValueError("Require epsilon>0 and delta in (0,1)")
    l = math.log(1 / delta)
    # Stable form avoids cancellation for small epsilon.
    return (epsilon / (math.sqrt(l + epsilon) + math.sqrt(l)))**2


def projected_full_gaussian(
    c: np.ndarray, rho: float, radius: float, rng: np.random.Generator
) -> np.ndarray:
    """Full svec-isotropic Gaussian release, then orthogonal Toeplitz projection.

    Projected per-lag variance is sigma^2 / multiplicity, where multiplicity
    equals p+1 on the diagonal and 2*(p+1-lag) for off-diagonal entries.
    Samples are exactly distributed as a projected full symmetric Gaussian.
    """
    p = len(c) - 1
    d = p + 1
    mult = np.array([d] + [2 * (d - h) for h in range(1, d)])
    sigma = frobenius_sensitivity(p, radius) / math.sqrt(2 * rho)
    return c + rng.normal(size=d) * sigma / np.sqrt(mult)


def structured_gaussian(
    c: np.ndarray, rho: float, radius: float, rng: np.random.Generator,
    *, amplify_energy: bool,
) -> np.ndarray:
    """Lag-vector Gaussian; optional free diagonal-information amplification."""
    p = len(c) - 1
    if p == 0:
        weights = np.ones(1)
    else:
        weights = np.ones(p + 1)
        if amplify_energy:
            weights[0] = 8 * p
    sensitivity_squared = weighted_lag_sensitivity_squared(weights, radius)
    return c + rng.normal(size=len(c)) * np.sqrt(
        sensitivity_squared / (2 * rho * weights)
    )


def projected_wishart(
    c: np.ndarray, epsilon: float, radius: float, rng: np.random.Generator
) -> np.ndarray:
    """Ideal real-arithmetic difference of Wisharts with safe nuclear bound.

    Pure epsilon-DP for the Toeplitz query under single-event replacement,
    from the parent branch's full-support Wishart-difference density bound.
    This NumPy sampling is not an implementation-certified DP mechanism.
    """
    p = len(c) - 1
    d = p + 1
    q = nuclear_sensitivity_bound(p, radius) / (2 * epsilon)
    # df=d+1; difference has full symmetric support.
    a = rng.normal(size=(d, d + 1))
    b = rng.normal(size=(d, d + 1))
    return c + toeplitz_project(q * (a @ a.T - b @ b.T))


def yule_walker(c: np.ndarray, n: int) -> np.ndarray:
    """Same fixed public spectral floor and stability postprocessing for all."""
    p = len(c) - 1
    if p == 0:
        return np.zeros(0)
    gram = toeplitz(c[:p])
    eigenvalues, vectors = np.linalg.eigh(gram)
    floor = 0.005 * n
    inverse = (vectors * (1 / np.maximum(eigenvalues, floor))) @ vectors.T
    coefficients = inverse @ c[1:]
    # Sufficient stability constraint, consistently applied to all methods.
    norm = np.linalg.norm(coefficients, ord=1)
    if norm > 0.995:
        coefficients *= 0.995 / norm
    return coefficients


def sample_ar(
    model: Model, n: int, test_size: int, rng: np.random.Generator,
    *, radius: float = 1.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    """Stationary bounded synthetic AR series; target marginal SD = 0.32."""
    phi = np.array(model.coefficients)
    p = len(phi)
    if sum(abs(phi)) >= 1:
        raise ValueError("Require a stable benchmark AR polynomial")
    omega = 2 * np.pi * np.arange(4096) / 4096
    transfer = 1 - np.exp(-1j * omega[:, None] * np.arange(1, p + 1)) @ phi
    gain = np.mean(np.abs(transfer)**-2)
    innovation_sd = 0.32 * radius / np.sqrt(gain)
    raw = lfilter([1.0], np.r_[1.0, -phi], rng.normal(
        scale=innovation_sd, size=1536 + n + test_size
    ))[1536:]
    clipped = np.clip(raw, -radius, radius)
    train = clipped[:n]
    test = clipped[n:n + test_size]
    x_test = np.column_stack(
        [clipped[n - lag - 1:n + test_size - lag - 1]
         for lag in range(p)]
    )
    return train, test, x_test, float(np.mean(raw != clipped))


def spectral_error(c_est: np.ndarray, c_true: np.ndarray, n: int) -> float:
    omega = 2 * np.pi * np.arange(64) / 64
    p = len(c_true) - 1
    cosines = np.cos(np.outer(omega, np.arange(1, p + 1)))
    v = (c_est[0] - c_true[0]) + 2 * cosines @ (c_est[1:] - c_true[1:])
    return float(np.mean((v / n)**2))


def run_study(
    *, repetitions: int = 48, sizes: tuple[int, ...] = (256, 1024, 4096),
    epsilons: tuple[float, ...] = (1.0, 4.0), delta: float = 1e-6,
    models: tuple[Model, ...] = MODELS, seed: int = 20261128,
    test_size: int = 512,
) -> dict:
    if repetitions <= 0:
        raise ValueError("repetitions must be positive")
    rng = np.random.default_rng(seed)
    rows = []
    methods = ("full-gaussian", "lag-gaussian", "lag-amplified", "wishart")
    for model in models:
        p = len(model.coefficients)
        for n in sizes:
            if n <= p:
                raise ValueError("series must be longer than lag order")
            for epsilon in epsilons:
                rho = gaussian_rho(epsilon, delta)
                scores = {method: [] for method in methods}
                clipping = []
                for _ in range(repetitions):
                    train, test, x_test, clipped = sample_ar(
                        model, n, test_size, rng
                    )
                    clipping.append(clipped)
                    c = autocross(train, p)
                    ref_coefficients = yule_walker(c, n)
                    ref_forecast = x_test @ ref_coefficients
                    for method in methods:
                        if method == "full-gaussian":
                            noisy = projected_full_gaussian(c, rho, 1.0, rng)
                        elif method == "lag-gaussian":
                            noisy = structured_gaussian(
                                c, rho, 1.0, rng, amplify_energy=False
                            )
                        elif method == "lag-amplified":
                            noisy = structured_gaussian(
                                c, rho, 1.0, rng, amplify_energy=True
                            )
                        else:
                            noisy = projected_wishart(c, epsilon, 1.0, rng)
                        coefficient = yule_walker(noisy, n)
                        forecast = x_test @ coefficient
                        scores[method].append((
                            float(np.mean(((noisy - c) / n)**2)),
                            float(((noisy[0] - c[0]) / n)**2),
                            float(np.mean((coefficient - ref_coefficients)**2)),
                            float(np.mean((forecast - ref_forecast)**2)),
                            float(np.mean((forecast - test)**2)),
                            spectral_error(noisy, c, n),
                        ))
                for method in methods:
                    values = np.array(scores[method])
                    rows.append({
                        "model": model.name, "p": p, "n": n,
                        "epsilon": epsilon, "rho": rho,
                        "method": method, "repetitions": repetitions,
                        "clipped_fraction": float(np.mean(clipping)),
                        "mean": dict(zip(("lag_mse", "energy_mse", "coeff_mse",
                                          "forecast_disagreement_mse", "forecast_mse",
                                          "spectrum_mse"), map(float, values.mean(axis=0)))),
                        "median_forecast_disagreement_mse": float(
                            np.median(values[:, 3])
                        ),
                    })
    return {
        "description": "Research-only synthetic AR lag-moment benchmark",
        "privacy": "One event replacement; |x_t|<=1; pure epsilon Wishart versus rho-zCDP Gaussian, both imply (epsilon,delta)-DP. Not equivalent privacy guarantees.",
        "note": "Ideal real-arithmetic privacy calculations; seeded NumPy noise is NOT safe for production DP.",
        "seed": seed, "delta": delta, "test_size": test_size,
        "rows": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repetitions", type=int, default=48)
    parser.add_argument("--sizes", default="256,1024,4096")
    parser.add_argument("--epsilons", default="1,4")
    parser.add_argument("--delta", type=float, default=1e-6)
    parser.add_argument("--seed", type=int, default=20261128)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results.json"))
    args = parser.parse_args()
    result = run_study(
        repetitions=args.repetitions,
        sizes=tuple(map(int, args.sizes.split(","))),
        epsilons=tuple(map(float, args.epsilons.split(","))),
        delta=args.delta, seed=args.seed,
    )
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    for method in ("full-gaussian", "lag-gaussian", "lag-amplified", "wishart"):
        rows = [row for row in result["rows"] if row["method"] == method]
        for metric in ("lag_mse", "energy_mse", "coeff_mse", "forecast_disagreement_mse"):
            print(f"{method:18} {metric:27} {np.median([row['mean'][metric] for row in rows]):.6g}")
    print(f"Saved {len(result['rows'])} method/configuration summaries to {args.output}")


if __name__ == "__main__":
    main()
