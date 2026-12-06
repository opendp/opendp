"""Symmetric matrix coordinates for additive noise mechanisms."""

import math

from opendp._internal import _make_transformation
from opendp._lib import import_optional_dependency


def make_np_svec(input_domain, input_metric):
    """Encode the upper triangle, scaling off-diagonal entries by sqrt(2).

    This is an isometry from Frobenius distance to L2 distance.
    """
    import opendp.prelude as dp

    dp.assert_features("contrib", "idealized-numerics")
    if not str(input_domain).startswith("NPSymmetricMatrixDomain"):
        raise ValueError("Expected a symmetric matrix domain")
    desc = input_domain.descriptor
    if input_metric != dp.l2_distance(T=desc.T):
        raise ValueError("Expected Frobenius distance")

    num_entries = desc.num_features * (desc.num_features + 1) // 2

    return _make_transformation(
        input_domain,
        input_metric,
        dp.vector_domain(dp.atom_domain(T=float, nan=False), size=num_entries),
        dp.l2_distance(T=float),
        svec,
        lambda distance: distance,
    )


def svec(matrix):
    """Encode a symmetric matrix as Euclidean coordinates."""
    np = import_optional_dependency("numpy")
    upper = np.triu_indices(matrix.shape[0])
    values = np.asarray(matrix[upper], dtype=float)
    values[upper[0] != upper[1]] *= math.sqrt(2.0)
    return values


def unsvec(values, dimension):
    """Reconstruct a symmetric matrix from its scaled upper triangle."""
    np = import_optional_dependency("numpy")
    upper = np.triu_indices(dimension)
    values = np.array(values, dtype=float, copy=True)
    values[upper[0] != upper[1]] /= math.sqrt(2.0)
    matrix = np.zeros((dimension, dimension))
    matrix[upper] = values
    matrix[(upper[1], upper[0])] = values
    return matrix
