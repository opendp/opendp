"""Private sufficient-statistic regression with spectral flooring."""

from __future__ import annotations

import math
from numbers import Integral, Real

from opendp._internal import _make_transformation, _new_pure_function
from opendp._lib import import_optional_dependency
from opendp.extras.numpy import (
    NPArray2Domain,
    array2_domain,
    make_np_clamp,
)
from opendp.extras.numpy._make_np_moments import _calibrate_private_np_moments
from opendp.extras.sklearn._domains import (
    SklearnFit,
    SklearnFitDescriptor,
    sklearn_fit_domain,
)
from opendp.mod import AtomDomain, VectorDomain
from opendp.typing import _NUMERIC_TYPES


def _solve(release, *, dimension, gram_scale, failure_probability, public_count=None):
    """Stabilize the already-private Gram matrix and solve."""
    np = import_optional_dependency("numpy")
    gram = release.feature_gram[0].copy()
    noisy_cross = release.cross_product[0, :, 0]
    if public_count is not None:
        # The final feature is constant 1, so this entry is exactly n.
        # Replacing its noisy value is postprocessing using public data.
        gram[-1, -1] = public_count

    t = math.log(dimension) - math.log(failure_probability)
    gram_tail = gram_scale * min(
        math.sqrt(2.0 * dimension) + math.sqrt(-2.0 * math.log(failure_probability)),
        math.sqrt((dimension + 1) * t),
    )

    # Eigenvalue flooring preserves strong directions rather than adding
    # the same ridge penalty to every coordinate. Everything here is
    # postprocessing of the two private releases.
    eigvals, eigvecs = np.linalg.eigh(gram)
    theta = eigvecs @ ((eigvecs.T @ noisy_cross) / np.maximum(eigvals, gram_tail))
    return np.nan_to_num(theta, copy=False)


def make_private_linear_regression(
    input_domain,
    input_metric,
    output_measure,
    d_in,
    d_out,
    *,
    clip_norm,
    y_bound,
    fit_intercept=True,
    failure_probability=0.05,
):
    """Fit using private Gram and cross-product sufficient statistics.

    Inspired by AdaSSP-Revised, but regularizes the already-private Gram
    matrix rather than spending privacy budget on a minimum eigenvalue.
    Supports native Gaussian/zCDP releases.
    """
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")
    dp.assert_features("contrib", "idealized-numerics")

    if input_metric != dp.symmetric_distance():
        raise ValueError("LinearRegression requires symmetric_distance()")
    if output_measure != dp.zero_concentrated_divergence():
        raise ValueError("Expected zero_concentrated_divergence()")
    if (
        isinstance(d_out, bool)
        or not isinstance(d_out, Real)
        or not 0 < float(d_out) < math.inf
    ):
        raise ValueError("d_out must be a finite positive privacy allowance")

    if isinstance(d_in, bool) or not isinstance(d_in, Integral) or d_in <= 0:
        raise ValueError("d_in must be a positive number of row edits")

    for name, value in (("clip_norm", clip_norm), ("y_bound", y_bound)):
        if (
            isinstance(value, bool)
            or not isinstance(value, Real)
            or not 0 < float(value) < math.inf
        ):
            raise ValueError(f"{name} must be a finite positive number")
    if not 0 < failure_probability < 1:
        raise ValueError("failure_probability must be in (0, 1)")
    if not isinstance(fit_intercept, bool):
        raise ValueError("fit_intercept must be boolean")

    desc = input_domain.cast(SklearnFitDescriptor)
    if desc.y is None:
        raise ValueError("LinearRegression requires targets")
    x_desc = desc.X.cast(NPArray2Domain)
    if x_desc.T not in _NUMERIC_TYPES:
        raise ValueError("X must contain numeric elements")
    if not isinstance(desc.y, VectorDomain) or not isinstance(
        desc.y.element_domain, AtomDomain
    ):
        raise ValueError("y must be a one-dimensional numeric vector")
    if desc.y.element_domain.carrier_type not in _NUMERIC_TYPES:
        raise ValueError("y must contain numeric elements")
    if x_desc.num_columns is None or x_desc.num_columns < 1:
        raise ValueError("X must have a positive, public number of features")
    if (
        x_desc.size is not None
        and desc.y.size is not None
        and x_desc.size != desc.y.size
    ):
        raise ValueError("X and y must have matching public row counts")
    public_size = x_desc.size if x_desc.size is not None else desc.y.size
    if public_size is not None and d_in % 2:
        raise ValueError("Sized data requires even d_in (row substitution)")

    clip_norm, y_bound = float(clip_norm), float(y_bound)
    dimension = x_desc.num_columns + int(fit_intercept)
    feature_norm = math.hypot(clip_norm, float(fit_intercept))
    feature_norm = float(np.nextafter(feature_norm, np.inf))
    t_clamp = make_np_clamp(desc.X, input_metric, clip_norm, p=2)
    bounded_X = array2_domain(
        T=float,
        num_columns=dimension,
        size=public_size,
        norm=feature_norm,
        p=2,
        nan=False,
    )
    bounded_y = array2_domain(
        T=float,
        num_columns=1,
        size=public_size,
        norm=y_bound,
        p=2,
        nan=False,
    )

    def preprocess(data):
        X = t_clamp(data.X)
        if fit_intercept:
            X = np.column_stack((X, np.ones(len(X))))
        y = np.clip(np.nan_to_num(np.asarray(data.y, dtype=float)), -y_bound, y_bound)
        return SklearnFit(X, y[:, None])

    t_preprocess = _make_transformation(
        input_domain,
        input_metric,
        sklearn_fit_domain(bounded_X, bounded_y),
        input_metric,
        preprocess,
        lambda edits: edits,
    )
    # Preserve the prototype's relative noise allocation. The common
    # backend operates in normalized units, with Gram precision one.
    cross_precision = 1.0 if public_size is None else (8 / 9 if fit_intercept else 0.5)
    measurement, scale = _calibrate_private_np_moments(
        t_preprocess.output_domain,
        input_metric,
        output_measure,
        d_in,
        d_out,
        moments=["feature_gram", "cross_product"],
        encoding={"cross_product": cross_precision},
    )
    return t_preprocess >> measurement >> _new_pure_function(
        lambda release: _solve(
            release,
            dimension=dimension,
            gram_scale=scale * feature_norm**2,
            failure_probability=failure_probability,
            public_count=public_size if fit_intercept else None,
        )
    )
