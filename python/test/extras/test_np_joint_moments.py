import math

import pytest

np = pytest.importorskip("numpy")

from opendp.extras.numpy._make_np_moments import _gaussian_moment_sensitivity
from opendp.extras.numpy._make_np_svec import svec


@pytest.mark.parametrize("b", [0.5, 1.0])
def test_scalar_joint_moment_sensitivity(b):
    x = np.linspace(-1.0, 1.0, 501)
    gram = x[:, None] ** 2 - x[None, :] ** 2
    cross = b * (x[:, None] - x[None, :])
    actual = np.hypot(gram, cross).max()
    bound = _gaussian_moment_sensitivity(1, True, a=1.0, b=b)
    assert actual <= bound + 1e-12
    assert actual == pytest.approx(bound, abs=2e-5)


@pytest.mark.parametrize(
    "a,b,c,e,cosine,response",
    [
        (1, 0.5, 0.5, 0, -0.25, 1),  # interior, equal responses
        (1, 0.5, 1, 1, 0.375, -1),  # interior, opposite responses
        (0, 1, 2, 0.5, -1, 1),  # endpoint, zero Gram weight
    ],
)
def test_gaussian_replacement_sensitivity(a, b, c, e, cosine, response):
    h = math.sqrt(1 + 2 * (1 + (b * b + c * c) / (a * a))) if a else 1.0

    def query(x, y):
        gram = np.outer(x, x)
        gram += (h - 1) * np.trace(gram) * np.eye(2) / 2
        return np.concatenate((a * svec(gram), b * x, c * x * y, [e * y]))

    bound = _gaussian_moment_sensitivity(2, True, a=a, b=b, c=c, e=e, h=h)
    first = query(np.array([1.0, 0.0]), 1)
    second = query(np.array([cosine, math.sqrt(1 - cosine**2)]), response)
    assert np.linalg.norm(first - second) == pytest.approx(bound)
    # Unequal row norms also obey the trace-amplified bound.
    assert np.linalg.norm(first - query(np.zeros(2), -1)) <= bound + 1e-12


@pytest.mark.parametrize("deficit,expected", [(0.0, 3.52), (3.0, 9.34)])
def test_gaussian_addition_sensitivity(deficit, expected):
    # The unit row and zero row respectively maximize these two queries.
    bound = _gaussian_moment_sensitivity(
        2, False, a=1, b=0.2, c=0.8, e=0.5, h=2, deficit=deficit, count=0.3
    )
    assert bound**2 == pytest.approx(expected)
