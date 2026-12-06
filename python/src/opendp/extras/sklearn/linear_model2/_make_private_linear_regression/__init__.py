"""Private sufficient-statistic regression with spectral flooring."""

from __future__ import annotations

import math
from numbers import Integral, Real

from opendp._internal import _make_transformation, _new_pure_function
from opendp._lib import import_optional_dependency
from opendp.context import _check_sized_contributions
from opendp.extras.numpy import NPArray2Domain, make_np_clamp
from opendp.extras.numpy._make_np_regression_moments import (
    make_private_np_regression_moments,
)
from opendp.extras.sklearn._domains import SklearnFitDescriptor
from opendp.mod import AtomDomain, VectorDomain
from opendp.typing import _NUMERIC_TYPES


def _solve(gram, cross, gram_tail):
    """Stabilize the already-private Gram matrix and solve."""
    np = import_optional_dependency("numpy")
    eigvals, eigvecs = np.linalg.eigh(gram)
    theta = eigvecs @ ((eigvecs.T @ cross) / np.maximum(eigvals, gram_tail))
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
    Supports Gaussian/zCDP and augmented Wishart/pure-DP releases.
    """
    import opendp.prelude as dp

    dp.assert_features("contrib", "idealized-numerics")

    if input_metric != dp.symmetric_distance():
        raise ValueError("LinearRegression requires symmetric_distance()")
    if output_measure not in (dp.zero_concentrated_divergence(), dp.max_divergence()):
        raise ValueError("Expected zero_concentrated_divergence() or max_divergence()")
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
    _check_sized_contributions(input_domain, input_metric, d_in)

    clip_norm, y_bound = float(clip_norm), float(y_bound)
    # Projection preserves row adjacency. The existing NumPy clamp certifies
    # the rowwise L2 bound before constructing the sufficient statistics.
    t_x = _make_transformation(
        input_domain,
        input_metric,
        desc.X,
        input_metric,
        lambda data: data.X,
        lambda edits: edits,
    )
    t_clamp = make_np_clamp(desc.X, input_metric, clip_norm, p=2)
    t_features = t_x >> t_clamp
    measurement, floor, coefficient_scale = make_private_np_regression_moments(
        t_features,
        output_measure,
        d_in,
        d_out,
        target=lambda data: data.y,
        public_size=public_size,
        y_bound=y_bound,
        fit_intercept=fit_intercept,
        failure_probability=failure_probability,
    )

    def solve(release):
        gram, cross = release
        return _solve(gram, cross, floor) * coefficient_scale

    return measurement >> _new_pure_function(solve)
