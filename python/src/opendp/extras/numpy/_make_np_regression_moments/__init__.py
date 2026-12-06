"""Private normal equations and spectral noise bounds for regression."""

import math
from fractions import Fraction

from opendp._internal import _make_transformation, _new_pure_function
from opendp._lib import import_optional_dependency
from opendp.extras.numpy import _symmetric_matrix_domain
from opendp.extras.numpy._make_np_gram import _gram_sensitivity
from opendp.extras.numpy._make_np_moments import (
    _bounded_rows,
    _gaussian_moment_sensitivity,
)
from opendp.extras.numpy._make_np_svec import svec, unsvec
from opendp.extras.numpy._make_np_wishart import _round_up, make_private_np_wishart


def _gaussian_floor(dimension, scale, failure_probability):
    # With svec noise, diagonal variance is sigma² and off-diagonal
    # variance is sigma²/2. Take the better of two public tail bounds.
    t = math.log(dimension) - math.log(failure_probability)
    return scale * min(
        math.sqrt(2.0 * dimension) + math.sqrt(-2.0 * math.log(failure_probability)),
        math.sqrt((dimension + 1) * t),
    )


def _wishart_floor(dimension, scale, failure_probability, restore_count):
    # The Gram principal submatrix is AA^T - BB^T, with independent
    # standard Gaussian p-by-m factors (one extra response coordinate).
    p = dimension
    m = p + 2
    # Gordon comparison and Gaussian concentration bound
    # max_{||x||=1} (||A^T x|| - r ||B^T x||) and its counterpart with
    # A and B swapped by C, jointly with probability >= 1 - delta.
    # Completing the square gives the operator-norm bound C²/(1-r²).
    # The public r is a near-minimizer of this bound.
    t = math.sqrt(2 * (math.log(2) - math.log(failure_probability)))
    s = math.sqrt(p) + t
    r = math.sqrt(m - 1) / (math.sqrt(m) + 2 * s)
    C = s * math.hypot(1, r) + math.sqrt(m) - r * math.sqrt(m - 1)
    bound = C**2 / (1 - r * r)

    # Markov's inequality on the exact E tr((AA^T - BB^T)^4).
    # Take the roots separately to avoid overflow for very small delta.
    moment = (
        2 * m * p * (p**3 + 6 * p**2 + 21 * p + 20 + 2 * m * (2 * p**2 + 5 * p + 5))
    )
    bound = min(bound, moment**0.25 / failure_probability**0.25)

    # Zeroing the public intercept diagonal increases operator norm by at
    # most 2/sqrt(3), by nuclear/operator norm duality.
    correction = 2 / math.sqrt(3) if restore_count else 1.0
    return scale * bound * correction


def _make_wishart_regression(
    t_features,
    *,
    target,
    dimension,
    public_size,
    clip_norm,
    y_bound,
    fit_intercept,
    d_in,
    d_out,
    failure_probability,
):
    """Release the normalized feature/response augmented Gram once."""
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")
    alpha, gamma = 0.75, 0.5
    K = Fraction(25, 16) + Fraction(1, 4) * fit_intercept

    def statistics(data):
        X = t_features(data) / clip_norm
        y = (
            np.clip(
                np.nan_to_num(np.asarray(target(data), dtype=float), nan=0.0),
                -y_bound,
                y_bound,
            )
            / y_bound
        )
        parts = [X]
        if fit_intercept:
            parts.append(np.full(len(X), gamma))
        parts.append(alpha * y)
        Z = np.column_stack(parts)
        return Z.T @ Z

    t_gram = _make_transformation(
        *t_features.input_space,
        _symmetric_matrix_domain(num_features=dimension + 1),
        dp.nuclear_distance(),
        statistics,
        lambda edits: _round_up(
            K * (2 * (edits // 2) if public_size is not None else edits)
        ),
    )
    scale = _round_up(Fraction(t_gram.map(d_in)) / (2 * Fraction(float(d_out))))
    measurement = t_gram >> make_private_np_wishart(*t_gram.output_space, scale)
    restore_count = fit_intercept and public_size is not None
    floor = _wishart_floor(dimension, scale, failure_probability, restore_count)

    def decode(matrix):
        gram = matrix[:dimension, :dimension].copy()
        if restore_count:
            gram[-1, -1] = gamma**2 * public_size
        return gram, matrix[:dimension, dimension] / alpha

    coefficient_scale = np.full(dimension, y_bound / clip_norm)
    if fit_intercept:
        coefficient_scale[-1] = y_bound * gamma
    return measurement >> _new_pure_function(decode), floor, coefficient_scale


def make_private_np_regression_moments(
    t_features,
    output_measure,
    d_in,
    d_out,
    *,
    target,
    public_size,
    y_bound,
    fit_intercept,
    failure_probability,
):
    """Release private normal equations in solver coordinates.

    The caller provides a rowwise, L2-clipped feature transformation and an
    aligned target accessor. Return the measurement, a public spectral noise
    bound, and the public coefficient rescaling needed after solving.
    """
    import opendp.prelude as dp

    desc = _bounded_rows(*t_features.output_space)
    dimension = desc.num_columns + int(fit_intercept)
    if output_measure == dp.max_divergence():
        return _make_wishart_regression(
            t_features,
            target=target,
            dimension=dimension,
            public_size=public_size,
            clip_norm=float(desc.norm),
            y_bound=y_bound,
            fit_intercept=fit_intercept,
            d_in=d_in,
            d_out=d_out,
            failure_probability=failure_probability,
        )
    if output_measure != dp.zero_concentrated_divergence():
        raise ValueError("Expected max divergence or zero-concentrated divergence")

    coefficient_scale = y_bound / float(desc.norm)
    if not 0 < coefficient_scale < math.inf:
        raise ValueError("Coefficient rescaling must be positive and finite")
    np = import_optional_dependency("numpy")
    coefficient_scale = np.full(dimension, coefficient_scale)
    if fit_intercept:
        coefficient_scale[-1] = y_bound

    t_joint, decode, gram_unit = _make_gaussian_regression_moments(
        t_features,
        target=target,
        public_size=public_size,
        y_bound=y_bound,
        fit_intercept=fit_intercept,
    )

    def make_measurement(scale):
        return t_joint >> dp.m.then_noise(output_measure, scale)

    # The joint privacy map is calibrated in its native output measure.
    multiplier = dp.binary_search_param(
        make_measurement, d_in=d_in, d_out=d_out, T=float
    )
    gram_scale = multiplier * gram_unit
    measurement = make_measurement(multiplier)
    if not measurement.check(d_in, d_out):
        raise ValueError(
            "Privacy calibration exceeds the requested allowance"
        )  # pragma: no cover
    # The trace/count encoding only contracts Gram noise covariance
    # relative to isotropic svec noise, so the same lower spectral tail
    # bound applies by Gaussian comparison and concentration (or the
    # Gaussian matrix-series bound).
    floor = _gaussian_floor(dimension, gram_scale, failure_probability)

    return measurement >> _new_pure_function(decode), floor, coefficient_scale


def _make_gaussian_regression_moments(
    t_features, *, target, public_size, y_bound, fit_intercept
):
    """Encode dimensionless normal equations, exploiting scalar sensitivity slack."""
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")
    desc = _bounded_rows(*t_features.output_space)
    d, radius = desc.num_columns, float(desc.norm)
    fixed = public_size is not None
    edits = 2 if fixed else 1
    dimension = d + int(fit_intercept)
    feature_norm = math.sqrt(1 + int(fit_intercept))
    gram_unit = _gram_sensitivity(feature_norm, dimension, fixed)
    cross_unit = edits * feature_norm
    a, c = 1 / gram_unit, 1 / cross_unit
    b = math.sqrt(2) * a if fit_intercept else 0.0
    e = c if fit_intercept else 0.0
    count = a if fit_intercept and not fixed else 0.0
    h, mix, count_weight, deficit = 1.0, 0.0, 1.0, 0.0
    if fixed and d > 1:
        # Amplify the feature trace without changing replacement sensitivity.
        h = math.sqrt(1 + d * (1 + (b / a) ** 2 + (c / a) ** 2))
    elif not fixed and fit_intercept:
        # Add the information of an independent observation of N-E, where
        # E is feature energy. The zero-norm row has exactly this slack.
        # Factor the resulting 2-by-2 information matrix in (E,N)
        # coordinates, without adding a redundant noise coordinate.
        deficit = math.hypot(a, b, c)
        k2 = (deficit / a) ** 2
        h2 = 1 + d * k2
        h = math.sqrt(h2)
        mix = d * k2 / h2
        count_weight = math.sqrt(1 + k2 / h2)

    # For private counts, the triangular scalar encoding is equivalent in
    # squared norm to the original query plus the independent deficit.
    sensitivity = math.nextafter(
        _gaussian_moment_sensitivity(
            d,
            fixed,
            a=a,
            b=b,
            c=c,
            e=e,
            h=h if fixed else 1.0,
            deficit=deficit,
            count=count,
        ),
        math.inf,
    )

    diagonal = np.arange(d)
    num_entries = dimension * (dimension + 1) // 2
    if fixed and fit_intercept:
        num_entries -= 1  # last svec coordinate is the public count

    def statistics(data):
        X = t_features(data) / radius
        y = (
            np.clip(
                np.nan_to_num(np.asarray(target(data), dtype=float), nan=0.0),
                -y_bound,
                y_bound,
            )
            / y_bound
        )
        if fit_intercept:
            X = np.column_stack((X, np.ones(len(X))))
        gram = (X.T @ X) / gram_unit
        energy = gram[diagonal, diagonal].sum()
        gram[diagonal, diagonal] += (
            (h - 1) * energy - h * mix * (len(X) / gram_unit)
        ) / d
        if fit_intercept:
            gram[-1, -1] *= count_weight
        return np.concatenate((svec(gram)[:num_entries], (X.T @ y) / cross_unit))

    t_joint = _make_transformation(
        *t_features.input_space,
        dp.vector_domain(dp.atom_domain(T=float, nan=False)),
        dp.l2_distance(T=float),
        statistics,
        lambda distance: sensitivity * (distance // edits),
    )

    def decode(release):
        values = np.asarray(release[:num_entries])
        if fixed and fit_intercept:
            values = np.append(values, public_size / gram_unit)
        gram = unsvec(values, dimension)
        encoded_energy = gram[diagonal, diagonal].sum()
        energy = encoded_energy / h
        if fit_intercept:
            gram[-1, -1] /= count_weight
            energy += mix * gram[-1, -1]
        gram[diagonal, diagonal] += (energy - encoded_energy) / d
        return gram * gram_unit, np.asarray(release[num_entries:]) * cross_unit

    return t_joint, decode, gram_unit
