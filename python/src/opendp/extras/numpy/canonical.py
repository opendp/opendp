"""
This module requires extra installs: ``pip install 'opendp[numpy]'``

For convenience, all the members of this module are also available from :py:mod:`opendp.prelude`.
We suggest importing under the conventional name ``dp``:

.. code:: pycon

    >>> import opendp.prelude as dp

The members of this module will then be accessible at ``dp.numpy.canonical``.
"""

from __future__ import annotations

import math
from numbers import Integral
from typing import Literal
from opendp._lib import import_optional_dependency
from opendp.mod import binary_search


class BinomialCND:
    """
    Utilities to conduct statistical inference on the output of the canonical noise mechanism on binomially-distributed data.

    Use :func:`~opendp.measurements.make_canonical_noise` to instantiate the canonical noise mechanism.

    The mechanism outputs a sample from X + N,
    where X ~ Binomial(n=size, p=theta), N ~ CND(0, d_in, d_out).

    A counting query is a realization of X ~ Binomial(n=size, p=theta) when,
    for each row in data with ``size`` rows, a counter is incremented with probability theta.

    :param estimate: the differentially private outcome of the canonical noise mechanism on binomial data
    :param d_in: positive, finite sensitivity of the input to the mechanism
    :param d_out: privacy parameters (ε, δ)
    :param size: total number of Bernoulli trials (coverage assumes this is correct)
    """

    def __init__(
        self, estimate: float, d_in: float, d_out: tuple[float, float], size: int
    ) -> None:
        self.estimate = estimate
        self.d_in = d_in
        self.d_out = d_out
        self.size = size

    def confidence_interval(
        self, alpha: float, side: Literal["lower", "upper"] | None = None
    ) -> float | tuple[float, float]:
        """Compute a confidence interval for ``self.estimate``.

        * side=None: return the two bounds of an equal-tailed confidence interval
        * side="lower": return a one-sided confidence interval lower bound
        * side="upper": return a one-sided confidence interval upper bound

        :param alpha: statistical significance level
        :param side: configure interval type
        :return: confidence interval bound(s)
        """
        if side is None:
            return two_sided_confidence_interval(
                self.estimate, self.d_in, self.d_out, self.size, alpha
            )

        if side in {"lower", "upper"}:
            return one_sided_confidence_interval(
                self.estimate, self.d_in, self.d_out, self.size, alpha, side
            )

        raise ValueError(
            f"tail must be None, 'lower' or 'upper', not '{side}'"
        )  # pragma: no cover

    def p_value(
        self, theta: float, tail: Literal["left", "right"] | None = None
    ) -> float:
        """
        Computes a p-value based on ``self.estimate``.

        * tail=None: null hypothesis states that true proportion is theta
        * tail="left": null hypothesis states that true proportion is no less than theta
        * tail="right": null hypothesis states that true proportion is no greater than theta

        :param theta: success rate
        :param tail: configure the null hypothesis
        :return: the probability of a result at least as extreme under the boundary null
        """
        if tail is None:
            return two_sided_pvalue(
                self.estimate, self.d_in, self.d_out, self.size, theta
            )

        if tail in {"left", "right"}:
            return one_sided_pvalue(
                self.estimate, self.d_in, self.d_out, self.size, theta, tail
            )

        raise ValueError(
            f"tail must be None, 'left' or 'right', not '{tail}'"
        )  # pragma: no cover

    def __repr__(self) -> str:
        return f"BinomialCND(estimate={self.estimate}, d_in={self.d_in}, d_out={self.d_out}, size={self.size})"


# If the canonical noise mechanism is generalized beyond (ε, δ)-DP,
# then this needs to be updated, as it only considers the Tulap noise generated from this definition.
def _cnd_cdf(t, shift, d_in: float, d_out: tuple[float, float]):
    """CDF of the ideal Tulap distribution with location shift and scale d_in."""
    np = import_optional_dependency("numpy")
    epsilon, delta = d_out
    if not math.isfinite(d_in) or d_in <= 0:
        raise ValueError("d_in must be finite and positive for Tulap inference")
    if not math.isfinite(epsilon) or epsilon <= 0 or not 0 <= delta <= 1:
        raise ValueError("require finite positive epsilon and delta in [0, 1]")

    b = math.exp(-epsilon)
    gap = -math.expm1(-epsilon)
    c = (1 - delta) * b / (1 + b)
    slope = (gap + 2 * delta * b) / (1 + b)

    with np.errstate(over="ignore"):
        t = np.subtract(np.atleast_1d(t), shift, dtype=float) / d_in
        # Write |t| = r + frac, with integer r and |frac| <= 1/2.
        # modf also handles infinite arguments without inf - inf.
        frac, r = np.modf(np.abs(t))
        upper = frac > 0.5
        r = r + upper
        frac = frac - upper
        decay = -r * epsilon

        # Iterate F(x - 1) = max(0, b(F(x) - delta)) from the central interval.
        tail = np.exp(decay) * (c + (0.5 - frac) * slope)
        if delta:
            tail -= delta * b * (-np.expm1(decay) / gap)

    tail = np.clip(tail, 0, 0.5)
    return np.where(t <= 0, tail, 1 - tail)


def _binomial_pmf(size: int, theta: float):
    if not isinstance(size, Integral) or size < 0:
        raise ValueError("size must be a non-negative integer")
    if not 0 <= theta <= 1:
        raise ValueError("theta must be in [0, 1]")

    stats = import_optional_dependency("scipy.stats")
    np = import_optional_dependency("numpy")
    values = np.arange(size + 1)
    return values, stats.binom.pmf(k=values, n=size, p=theta)


def _validate_alpha(alpha: float) -> None:
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0, 1)")


def two_sided_confidence_interval(
    Z: float, d_in: float, d_out: tuple[float, float], size: int, alpha: float
) -> tuple[float, float]:
    """Compute an equal-tailed confidence interval for the binomial success rate.

    Invert each one-sided test at significance level alpha / 2. The union
    bound gives coverage of at least 1 - alpha in the ideal continuous model.

    :param Z: realization of cnd random variable
    :param d_in: positive, finite sensitivity of the input to the mechanism
    :param d_out: privacy parameters (ε, δ)
    :param size: number of Bernoulli trials
    :param alpha: statistical significance level
    :return: confidence interval bounds
    """
    _validate_alpha(alpha)
    return (
        one_sided_confidence_interval(Z, d_in, d_out, size, alpha / 2, "lower"),
        one_sided_confidence_interval(Z, d_in, d_out, size, alpha / 2, "upper"),
    )


def one_sided_confidence_interval(
    Z: float,
    d_in: float,
    d_out: tuple[float, float],
    size: int,
    alpha: float,
    side: Literal["lower", "upper"],
) -> float:
    """Compute a one-sided confidence interval for ``self.estimate``.

    * tail="lower": return a one-sided confidence interval lower bound
    * tail="upper": return a one-sided confidence interval upper bound

    :param Z: realization of cnd random variable
    :param d_in: positive, finite sensitivity of the input to the mechanism
    :param d_out: privacy parameters (ε, δ)
    :param size: number of Bernoulli trials
    :param alpha: statistical significance level
    :param side: configure interval type
    :return: lower or upper confidence interval bound
    """
    _validate_alpha(alpha)
    tail = {"lower": "right", "upper": "left"}.get(side)
    if tail is None:
        raise ValueError(
            f"tail must be 'lower' or 'upper', not {tail}"
        )  # pragma: no cover
    pred = lambda theta: one_sided_pvalue(Z, d_in, d_out, size, theta, tail) > alpha  # type: ignore[arg-type]
    if side == "lower":
        if pred(0.0):
            return 0.0
        if not pred(1.0):
            return 1.0
    else:
        if pred(1.0):
            return 1.0
        if not pred(0.0):
            return 0.0
    return float(binary_search(pred, bounds=(0.0, 1.0)))


def two_sided_pvalue(
    Z: float, d_in: float, d_out: tuple[float, float], size: int, theta: float
) -> float:
    """Computes a p-value for a hypothesis test on the probability of success.

    :param Z: realization of cnd random variable
    :param d_in: positive, finite sensitivity of the input to the mechanism
    :param d_out: privacy parameters (ε, δ)
    :param size: number of Bernoulli trials
    :param theta: true probability of binomial distribution
    :return: Probability of a result at least as extreme under the boundary null
    """
    reflected = 2 * (size * float(theta)) - Z
    right_tail = one_sided_pvalue(
        Z=max(Z, reflected),
        d_in=d_in,
        d_out=d_out,
        size=size,
        theta=theta,
        tail="right",
    )
    left_tail = one_sided_pvalue(
        Z=min(Z, reflected),
        d_in=d_in,
        d_out=d_out,
        size=size,
        theta=theta,
        tail="left",
    )

    return min(left_tail + right_tail, 1.0)


def one_sided_pvalue(
    Z: float,
    d_in: float,
    d_out: tuple[float, float],
    size: int,
    theta: float,
    tail: Literal["left", "right"],
) -> float:
    """Computes a p-value for a hypothesis test on the probability of success.

    * tail="left": null hypothesis states that true proportion is no less than theta
    * tail="right": null hypothesis states that true proportion is no greater than theta

    :param Z: realization of cnd random variable
    :param d_in: positive, finite sensitivity of the input to the mechanism
    :param d_out: privacy parameters (ε, δ)
    :param size: number of Bernoulli trials
    :param theta: true probability of binomial distribution
    :param tail: either "left" or "right"
    :return: Probability of a result at least as extreme under the boundary null
    """
    if math.isnan(Z):
        raise ValueError("estimate must not be NaN")

    np = import_optional_dependency("numpy")
    values, B = _binomial_pmf(size, theta)
    if tail == "right":
        F = _cnd_cdf(values, Z, d_in=d_in, d_out=d_out)
    elif tail == "left":
        F = _cnd_cdf(Z, values, d_in=d_in, d_out=d_out)
    else:
        raise ValueError(
            f"tail must be 'left' or 'right', not '{tail}'"
        )  # pragma: no cover
    return min(float(np.dot(F.T, B)), 1.0)


def one_sided_uniformly_most_powerful_tests(
    d_in: float,
    d_out: tuple[float, float],
    size: int,
    theta: float,
    alpha: float,
    tail: Literal["left", "right"],
) -> list[float]:
    """Compute conditional probabilities of not rejecting a one-sided null.

    * tail="left": null hypothesis is that the success rate is at least theta.
    * tail="right": null hypothesis is that the success rate is at most theta.

    For unit sensitivity, these are the DP-UMP tests under the ideal Tulap model.
    For other positive sensitivities, these are calibrated threshold tests.

    :param d_in: positive, finite sensitivity of the input to the mechanism
    :param d_out: privacy parameters (ε, δ)
    :param size: number of Bernoulli trials
    :param theta: true probability of binomial distribution
    :param alpha: statistical significance level
    :param tail: either "left" or "right"
    :return: Probability of not rejecting the null for each count from 0 to size.
    """
    _validate_alpha(alpha)
    np = import_optional_dependency("numpy")
    values, B = _binomial_pmf(size, theta)

    if tail not in {"left", "right"}:
        raise ValueError(
            f"tail must be either 'left' or 'right', not '{tail}'"
        )  # pragma: no cover

    direction = 1 if tail == "right" else -1

    def rejection(s):
        return _cnd_cdf(direction * values, direction * s, d_in, d_out)

    root = binary_search(lambda s: np.dot(B, rejection(s)) <= alpha)
    return 1 - rejection(root)
