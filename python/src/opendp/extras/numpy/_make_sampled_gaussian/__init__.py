import math

import numpy as np
import opendp.prelude as dp
from opendp.measurements import then_gaussian
from opendp._lib import get_np_csprng

CAP = 256


def epsilon_a_helper(q, rho, alpha):
    """Rényi DP curve of the Poisson-subsampled Gaussian mechanism, at one order.

    Computes the integer-order formula of Mironov, Talwar and Zhang (2019),
    "Rényi Differential Privacy of the Sampled Gaussian Mechanism",
    with 1/(2σ²) written as ρ so that a ρ from an OpenDP measurement can be used directly.
    The sum is computed in log space to avoid overflow.

    Fractional orders are rounded up, which is valid because Rényi divergence
    is non-decreasing in the order, but slightly loose.
    Orders above a cap of 256 return infinity.

    :param q: sampling rate, the probability that each row is kept, in [0, 1]
    :param rho: zCDP parameter of the unsampled mechanism, non-negative and finite
    :param alpha: Rényi order, greater than 1
    :return: an upper bound on the Rényi divergence at order alpha
    :raises ValueError: if alpha <= 1, q is outside [0, 1], or rho is negative or not finite
    """

    if not alpha > 1:
        raise ValueError(f"alpha ({alpha}) must be greater than 1")
    if not 0 <= q <= 1:
        raise ValueError(f"q ({q}) must be in [0, 1]")
    if not (rho >= 0 and math.isfinite(rho)):
        raise ValueError(f"rho ({rho}) must be non-negative and finite")

    if math.isinf(alpha):
        return math.inf
    a = math.ceil(alpha)
    if a > CAP:
        return math.inf

    if q == 0 or rho == 0:
        return 0.0
    if q == 1:
        return a * rho

    # log A_a: log of the sum over k of C(a, k) (1 - q)^(a - k) q^k e^((k^2 - k) rho)
    log_terms = [
        math.lgamma(a + 1)
        - math.lgamma(k + 1)
        - math.lgamma(a - k + 1)
        + (a - k) * math.log1p(-q)
        + k * math.log(q)
        + (k * k - k) * rho
        for k in range(a + 1)
    ]
    log_A_a = float(np.logaddexp.reduce(log_terms))

    epsilon_a = log_A_a / (a - 1)
    return epsilon_a


def make_sampled_gaussian(T, q, sigma):
    """Make a measurement that Poisson-subsamples rows, applies ``T``, and adds Gaussian noise.

    Each row of the input is kept independently with probability ``q``.
    The kept rows are passed to ``T``, and Gaussian noise with scale ``sigma``
    is added to the result. The privacy map is the Rényi DP curve of the
    sampled Gaussian mechanism (Mironov, Talwar and Zhang, 2019).

    **Status (draft):** the noise is OpenDP's discrete Gaussian, while the privacy
    map uses the paper's formula for the continuous Gaussian. Its validity for the
    discrete case is not yet proven in this library. The privacy-map arithmetic
    does not yet round conservatively.

    :param T: a transformation from 2-D arrays under the symmetric distance
        (add/remove rows), to vectors under the L2 distance.
        ``T`` must accept any number of rows.
    :param q: sampling rate, the probability that each row is kept, in [0, 1]
    :param sigma: scale (standard deviation) of the Gaussian noise, positive and finite
    :return: a measurement whose output measure is the Rényi divergence.
        Only ``d_in = 1`` is supported. ``map(1)`` returns a curve, which must be
        called with a float order, for example ``curve(2.0)``.
    :raises ValueError: if ``T`` does not use the required metrics,
        or ``q`` or ``sigma`` are out of range
    """

    if not isinstance(T, dp.Transformation):
        raise ValueError("T must be a Transformation")
    if T.input_metric != dp.symmetric_distance():
        raise ValueError(
            f"T's input metric must be symmetric distance, got {T.input_metric}"
        )
    if T.output_metric.type.origin != "L2Distance":
        raise ValueError(
            f"T's output metric must be L2 distance, got {T.output_metric}"
        )
    if not 0 <= q <= 1:
        raise ValueError(f"q ({q}) must be in [0, 1]")
    if not (sigma > 0 and math.isfinite(sigma)):
        raise ValueError(f"sigma ({sigma}) must be positive and finite")

    inner = T >> then_gaussian(sigma)
    rho = inner.map(1)

    rng = get_np_csprng()

    def function(data):
        kept_rows = data[rng.random(data.shape[0]) < q]
        return inner(kept_rows)

    def privacy_map(d_in):
        if d_in == 1:

            def curve(alpha):
                return epsilon_a_helper(q, rho, alpha)

            return curve
        else:
            raise ValueError("only d_in = 1 is supported")

    return dp.m.make_user_measurement(
        input_domain=T.input_domain,
        input_metric=T.input_metric,
        output_measure=dp.renyi_divergence(),
        function=function,
        privacy_map=privacy_map,
    )
