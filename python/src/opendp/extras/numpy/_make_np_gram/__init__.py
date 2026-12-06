import math

from opendp.extras._utilities import to_then
from opendp.extras.numpy import _symmetric_matrix_domain
from opendp.mod import Domain, Metric, Transformation
from opendp._lib import import_optional_dependency
from opendp._internal import _make_transformation

# planning to make this public, but may make more API changes


def _gram_sensitivity(radius, dimension, fixed, *, nuclear=False):
    """Gram sensitivity per row addition or replacement."""
    square = float(radius) * float(radius)
    if square == 0:
        if radius != 0:
            raise ValueError("row norm squared underflows")
        return 0.0
    if not math.isfinite(square):
        raise ValueError("row norm squared overflows")
    # Orthogonal extremal rows attain the multivariate replacement bounds.
    if fixed and dimension > 1:
        if nuclear:
            return 2 * square
        square = math.nextafter(square * math.sqrt(2), math.inf)
        if not math.isfinite(square):
            raise ValueError("Frobenius replacement sensitivity overflows")
    return square


def make_np_gram(
    input_domain: Domain, input_metric: Metric, output_metric: Metric
) -> Transformation:
    """Compute the uncentered column Gram matrix, ``X.T @ X``.

    The data is not centered or normalized. A declared norm bound must be centered
    at zero. To use a nonzero public origin, subtract that origin from the data
    and update the input domain to reflect the centered data first.

    :param input_domain: instance of `array2_domain(size=_, num_columns=_)`
    :param input_metric: instance of `symmetric_distance()`
    :param output_metric: nuclear norm or Frobenius/L2 distance.
    """
    import opendp.prelude as dp

    np = import_optional_dependency("numpy")

    dp.assert_features("contrib", "idealized-numerics")

    if not str(input_domain).startswith("NPArray2Domain"):
        raise ValueError(
            f"input_domain ({input_domain}) must be a 2d-numpy array domain"
        )  # pragma: no cover

    if input_metric != dp.symmetric_distance():
        raise ValueError(
            f"input_metric ({input_metric}) must be symmetric distance"
        )  # pragma: no cover

    input_desc = input_domain.descriptor
    nuclear_metric = dp.nuclear_distance()
    is_l2 = False
    if output_metric != nuclear_metric:
        # Nuclear output needs no native Lp metrics, which debug builds may omit.
        is_l2 = output_metric == dp.l2_distance(T=input_desc.T)
        if not is_l2:
            raise ValueError("output_metric must be L2 or nuclear norm")

    if input_desc.nan:
        raise ValueError(
            f"input_domain ({input_domain}) must not contain NaN values"
        )  # pragma: no cover

    if input_desc.num_columns is None:
        raise ValueError(
            f"input_domain ({input_domain}) must have known num_columns"
        )  # pragma: no cover

    if input_desc.norm is None or not np.isfinite(input_desc.norm):
        raise ValueError("input_domain must have a finite row norm bound")
    if input_desc.origin is not None and np.any(input_desc.origin != 0):
        raise ValueError(
            "input_domain origin must be zero. Center the data and "
            "update its domain first."
        )

    fixed = input_desc.size is not None
    sensitivity = _gram_sensitivity(
        input_desc.norm, input_desc.num_columns, fixed, nuclear=not is_l2
    )

    def stability(edits):
        steps = edits // 2 if fixed else edits
        return steps * sensitivity if steps else 0.0

    return _make_transformation(
        input_domain,
        input_metric,
        _symmetric_matrix_domain(num_features=input_desc.num_columns, T=input_desc.T),
        output_metric,
        lambda arg: arg.T @ arg,
        stability,
    )


# generate then variant of the constructor
then_np_gram = to_then(make_np_gram)
