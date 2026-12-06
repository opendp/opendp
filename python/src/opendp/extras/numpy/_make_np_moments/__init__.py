"""Joint private first and second moments and count."""

import math
from fractions import Fraction

from opendp._internal import _make_measurement, _make_transformation, _new_pure_function
from opendp._lib import import_optional_dependency
from opendp.extras.numpy import _symmetric_matrix_domain
from opendp.extras.numpy._make_np_gram import _gram_sensitivity
from opendp.extras.numpy._make_np_svec import svec, unsvec
from opendp.extras.numpy._make_np_wishart import _round_up, make_private_np_wishart


def _gaussian_moment_sensitivity(
    dimension, fixed, *, a, b=0.0, c=0.0, e=0.0, h=1.0, deficit=0.0, count=0.0
):
    """One-step L2 sensitivity of weighted quadratic moments of unit rows.

    The query contains a*svec(xx^T), b*x, c*x*y, e*y, where ||x|| <= 1
    and |y| <= 1. The Gram trace is amplified by h. A variable-size
    query may also contain deficit*(1-||x||²) and count per row.
    For replacement require deficit=0 and a²(h²-1)/d <= a²+b²+c²
    (h=1 in dimension one). The mixed scalar case uses the multidimensional
    upper bound; the other cases are sharp.
    """
    if not fixed:
        # Convex in squared row norm, so the maximum is at zero or one.
        return math.hypot(
            e,
            count,
            max(deficit, math.hypot(a * math.sqrt(1 + (h * h - 1) / dimension), b, c)),
        )

    if dimension == 1 and (b == 0 or c == 0):
        linear = max(b, c)
        # For one scalar linear statistic, opposite signs maximize the
        # change. By homogeneity one magnitude can be set to one.
        if linear >= a / math.sqrt(2):
            bound = 2 * linear
        else:
            ratio_sq = (linear / a) ** 2
            v = ratio_sq / (1 + math.sqrt(1 - 2 * ratio_sq))
            bound = max(2 * linear, math.hypot(a * (1 - v * v), linear * (1 + v)))
        return math.hypot(bound, 2 * e)

    # Convexity in the responses permits y,y' in {-1,1}. For their
    # product s and inner product t=x·x', replace squared row norms by
    # one: u²+v²+(u-v)² <= 2 and u+v+(u-v)² <= 2.
    # The latter inequality allows the linear-statistic weights to support
    # additional trace amplification without changing the bound.
    # Maximize 2|b²+s*c²| r - 2a²r² over r=|t| in [0,1].
    A, B, C = a * a, b * b, c * c

    def maximum(weight):
        if weight >= 2 * A:
            return 2 * (weight - A)
        return weight * (weight / (2 * A))

    return math.sqrt(
        2 * (A + B + C) + max(maximum(B + C), 4 * e * e + maximum(abs(B - C)))
    )


def _bounded_rows(input_domain, input_metric):
    """Validate the common zero-centered, finite L2 row-bound contract."""
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")
    dp.assert_features("contrib", "idealized-numerics")
    desc = input_domain.cast(dp.numpy.NPArray2Domain)
    if (
        input_metric != dp.symmetric_distance()
        or desc.p != 2
        or desc.norm is None
        or not math.isfinite(desc.norm)
        or desc.norm <= 0
        or desc.num_columns is None
        or desc.num_columns < 1
        or desc.nan
        or (desc.origin is not None and np.any(desc.origin != 0))
    ):
        raise ValueError("Expected finite zero-centered L2-bounded rows")
    return desc


def _make_gaussian_pca_moments(input_domain, input_metric, estimate_mean):
    """Encode trace-aware moments and return their inverse postprocessing."""
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")
    desc = _bounded_rows(input_domain, input_metric)
    d, size, radius = desc.num_columns, desc.size, float(desc.norm)
    fixed = size is not None
    edits = 2 if fixed else 1
    gram_unit = _gram_sensitivity(radius, d, fixed)
    sum_unit = math.nextafter(radius * edits, math.inf)
    if not all(math.isfinite(v) and v > 0 for v in (gram_unit, sum_unit)):
        raise ValueError("Moment units must be positive and finite")
    m = d * (d + 1) // 2
    upper = np.triu_indices(d)
    diagonal = upper[0] == upper[1]

    a = radius * radius / gram_unit
    b = radius / sum_unit if estimate_mean else 0.0
    if fixed:
        # The first-moment weight also provides trace sensitivity slack.
        h = math.sqrt(1 + d * (1 + (b / a) ** 2)) if d > 1 else 1.0
        deficit = 0.0
    else:
        # Retain the 5% trace/count allowance and the previous weighting.
        k0 = 1 + int(estimate_mean)
        k = k0 / 0.95
        h = math.sqrt(1 + d * (k - k0))
        deficit = math.sqrt(k)
    sensitivity = _gaussian_moment_sensitivity(d, fixed, a=a, b=b, h=h, deficit=deficit)

    def statistics(data):
        gram = svec(data.T @ data) / gram_unit
        energy = gram[diagonal].sum()
        gram[diagonal] += (h - 1) * energy / d
        parts = [gram]
        if estimate_mean:
            parts.append(data.sum(axis=0) / sum_unit)
        if not fixed:
            parts.append([deficit * (len(data) - energy)])
        return np.concatenate(parts)

    t_moments = _make_transformation(
        input_domain,
        input_metric,
        dp.vector_domain(dp.atom_domain(T=float, nan=False)),
        dp.l2_distance(T=float),
        statistics,
        lambda distance: math.nextafter(sensitivity, math.inf) * (distance // edits),
    )

    def decode(values):
        gram = np.array(values[:m], dtype=float, copy=True)
        scaled_trace = gram[diagonal].sum()
        energy = scaled_trace / h
        count = size
        if not fixed:
            energy = max(0.0, energy)
            noisy_deficit = max(0.0, values[-1] / deficit)
            count = round(energy + noisy_deficit)
        gram[diagonal] += (energy - scaled_trace) / d
        sums = np.asarray(values[m : m + d]) * sum_unit if estimate_mean else None
        return sums, unsvec(gram * gram_unit, d), count

    return t_moments, decode


def make_private_np_moments(
    input_domain, input_metric, output_measure, d_in, d_out, *, estimate_mean
):
    """Release (feature sums or None, Gram matrix, count) under the requested measure."""
    import opendp.prelude as dp

    if output_measure == dp.max_divergence():
        return _make_wishart_pca_moments(
            input_domain, input_metric, d_in, d_out, estimate_mean=estimate_mean
        )
    if output_measure != dp.zero_concentrated_divergence():
        raise ValueError("Expected max divergence or zero-concentrated divergence")

    t_moments, decode = _make_gaussian_pca_moments(
        input_domain, input_metric, estimate_mean
    )
    return dp.binary_search_chain(
        lambda scale: (
            t_moments >> dp.m.then_noise(dp.zero_concentrated_divergence(), scale)
        ),
        d_in=d_in,
        d_out=d_out,
        T=float,
    ) >> _new_pure_function(decode)


def _make_wishart_pca_moments(
    input_domain, input_metric, d_in, d_out, *, estimate_mean
):
    """Release bounded-row PCA moments with joint nuclear/energy calibration.

    The caller supplies a finite zero-centered L2-bounded array domain.
    For unit-radius rows z=(x, alpha), K=1+alpha². Under replacement,
    ||zz^T-z'z'^T||_* + | ||x||²-||x'||² | <= 2K.
    Under addition, ||zz^T||_* + (1-||x||²) = K.
    These are joint bounds, not sequential composition of the two maps.
    Unknown size uses a separate 5% count budget and releases the deficit.
    """
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")
    desc = _bounded_rows(input_domain, input_metric)
    if not math.isfinite(d_out) or d_out <= 0:
        raise ValueError("Expected positive finite privacy budget")
    d, size, radius = desc.num_columns, desc.size, float(desc.norm)
    fixed = size is not None
    steps = 2 * (d_in // 2) if fixed else d_in
    if steps <= 0:
        raise ValueError("Expected at least one adjacency step")
    budget = Fraction(float(d_out))
    count_budget = Fraction(0) if fixed else budget / 20
    K = Fraction(5, 4) if estimate_mean else Fraction(1)
    q = _round_up(steps * K / (2 * (budget - count_budget)))
    dim = d + int(estimate_mean)
    matrix = make_private_np_wishart(
        _symmetric_matrix_domain(num_features=dim), dp.nuclear_distance(), q
    )
    energy_noise = dp.m.make_laplace(
        dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float), 2 * q
    )
    count_scale = None if fixed else _round_up(steps / count_budget)
    if not fixed:
        if not math.isfinite(count_scale):
            raise ValueError("Count scale must be finite")
        count_noise = dp.m.make_laplace(
            dp.atom_domain(T="i64"), dp.absolute_distance(T="i64"), count_scale
        )

    def release(data):
        X = np.asarray(data, dtype=float) / radius
        Z = np.column_stack((X, np.full(len(X), 0.5))) if estimate_mean else X
        gram = Z.T @ Z
        energy = float(np.trace(gram[:d, :d]))
        noisy = matrix(gram)
        if fixed:
            count = size
            energy = energy_noise(energy)
        else:
            count = count_noise(len(X))
            energy = count - energy_noise(len(X) - energy)
        energy = max(0.0, energy)
        gram = noisy[:d, :d].copy()
        gram.flat[:: d + 1] += (energy - np.trace(gram)) / d
        sums = noisy[:d, d] * (2 * radius) if estimate_mean else None
        return sums, gram * radius**2, count

    def privacy_map(edits):
        steps = 2 * (edits // 2) if fixed else edits
        loss = steps * K / (2 * Fraction(q))
        if not fixed:
            loss += Fraction(steps) / Fraction(count_scale)
        return _round_up(loss)

    measurement = _make_measurement(
        input_domain, input_metric, dp.max_divergence(), release, privacy_map
    )
    return measurement
