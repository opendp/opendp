"""Jointly privatize selected normalized numerical moments.

The intermediate named tuple is computational, not an OpenDP metric space.
All sensitivity claims in this module use ideal arithmetic.
"""

from __future__ import annotations

import math
from typing import NamedTuple, TYPE_CHECKING

from opendp._internal import _make_transformation, _new_pure_function
from opendp._lib import import_optional_dependency
from opendp.extras.numpy import NPArray2Domain
from opendp.extras.sklearn._domains import SklearnFitDescriptor

if TYPE_CHECKING:
    import numpy as np


class NPMoments(NamedTuple):
    count: np.ndarray | None = None
    feature_sum: np.ndarray | None = None
    target_sum: np.ndarray | None = None
    feature_gram: np.ndarray | None = None
    target_gram: np.ndarray | None = None
    cross_product: np.ndarray | None = None


# For each statistic, the fields whose row product is accumulated.
_BLOCKS = {
    "count": (),
    "feature_sum": ("X",),
    "target_sum": ("y",),
    "feature_gram": ("X", "X"),
    "target_gram": ("y", "y"),
    "cross_product": ("X", "y"),
}


def _make_workload(input_domain, moments):
    """Return public layout, normalized accumulation, and original units."""
    np = import_optional_dependency("numpy")
    desc = input_domain.cast(SklearnFitDescriptor)
    moments = tuple(moments)
    if (
        not moments
        or len(set(moments)) != len(moments)
        or not set(moments) <= _BLOCKS.keys()
    ):
        raise ValueError("Expected distinct supported moment names")
    fields = {field for name in moments for field in _BLOCKS[name]}
    # Always use the feature descriptor for the public row count.
    domains = {"X": desc.X.cast(NPArray2Domain)}
    if desc.y is not None:
        domains["y"] = desc.y.cast(NPArray2Domain)
    if not fields <= domains.keys():
        raise ValueError("Requested moments require missing input fields")
    sizes = {d.size for d in domains.values() if d.size is not None}
    if len(sizes) > 1:
        raise ValueError("Inconsistent public row counts")
    size = next(iter(sizes), None)
    for field in fields:
        d = domains[field]
        if (
            d.T not in ("f32", "f64")
            or d.p != 2
            or d.norm is None
            or not 0 < d.norm < math.inf
            or d.num_columns is None
            or d.num_columns < 1
            or d.nan
            or (d.origin is not None and np.any(d.origin != 0))
        ):
            raise ValueError("Expected finite zero-centered L2-bounded arrays")
    units = {
        name: math.prod(domains[f].norm for f in _BLOCKS[name]) for name in moments
    }
    if not all(0 < unit < math.inf for unit in units.values()):
        raise ValueError("Moment units must be positive and finite")
    shapes = {
        name: tuple(domains[f].num_columns for f in _BLOCKS[name]) for name in moments
    }
    private = tuple(name for name in moments if name != "count" or size is None)

    def compute(data):
        rows = {
            f: np.asarray(getattr(data, f), dtype=float) / domains[f].norm
            for f in fields
        }
        result = {}
        for name in private:
            blocks = _BLOCKS[name]
            if not blocks:
                result[name] = np.array([len(data.X)], dtype=float)
            elif len(blocks) == 1:
                result[name] = rows[blocks[0]].sum(axis=0)[None]
            else:
                result[name] = (rows[blocks[0]].T @ rows[blocks[1]])[None]
        return NPMoments(**result)

    return moments, private, shapes, units, size, compute


def make_np_moments(input_domain, input_metric, *, moments, encoding=None):
    """Return an encoded L2 transformation and its inverse postprocessing.

    The input is a SklearnFit of aligned, bounded two-dimensional arrays.
    An optional encoding maps requested moment names to positive precisions
    in normalized coordinates. Defaults include trace-aware PCA encoding.
    Grouping and observation weights are not supported in this first backend.
    """
    import opendp.prelude as dp
    from .gaussian import make_encoding

    dp.assert_features("contrib", "idealized-numerics")
    if input_metric != dp.symmetric_distance():
        raise ValueError("Expected symmetric distance")
    moments, private, shapes, units, size, compute = _make_workload(
        input_domain, moments
    )
    encode, decode, sensitivity = make_encoding(
        moments, private, shapes, units, size, encoding
    )
    def stability(edits):
        steps = edits if size is None else edits // 2
        if not steps or not sensitivity:
            return 0.0
        return math.nextafter(sensitivity * steps, math.inf)

    transform = _make_transformation(
        input_domain,
        input_metric,
        dp.vector_domain(dp.atom_domain(T=float, nan=False)),
        dp.l2_distance(T=float),
        lambda data: encode(compute(data)),
        stability,
    )
    return transform, decode


def _measurement_factory(input_domain, input_metric, output_measure, moments, encoding):
    """Construct once; reuse the layout and stability map during calibration."""
    import opendp.prelude as dp

    if output_measure != dp.zero_concentrated_divergence():
        raise ValueError("Only zCDP moment releases are implemented")
    transform, decode = make_np_moments(
        input_domain, input_metric, moments=moments, encoding=encoding
    )

    def measurement(scale):
        return (
            transform
            >> dp.m.then_noise(output_measure, scale)
            >> _new_pure_function(decode)
        )

    return measurement


def make_private_np_moments(
    input_domain, input_metric, output_measure, *, moments, scale, encoding=None
):
    """Release named moments in their original statistical units."""
    return _measurement_factory(
        input_domain, input_metric, output_measure, moments, encoding
    )(scale)


def _calibrate_private_np_moments(
    input_domain, input_metric, output_measure, d_in, d_out, *, moments, encoding=None
):
    """Calibrate the shared mechanism and return its public encoded noise scale."""
    import opendp.prelude as dp

    measurement = _measurement_factory(
        input_domain, input_metric, output_measure, moments, encoding
    )
    scale = dp.binary_search_param(measurement, d_in=d_in, d_out=d_out, T=float)
    result = measurement(scale)
    if not result.check(d_in, d_out):
        raise ValueError("Privacy calibration exceeds the requested allowance")
    return result, scale
