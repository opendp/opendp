import pytest
import opendp.prelude as dp

np = pytest.importorskip("numpy")

from opendp._internal import _make_transformation
from opendp.extras.numpy._make_np_regression_moments import (
    _make_gaussian_regression_moments,
    _wishart_floor,
)


@pytest.mark.parametrize("size", [None, 1])
@pytest.mark.parametrize("fit_intercept", [False, True])
def test_regression_joint_calibration(size, fit_intercept):
    domain = dp.numpy.array2_domain(T=float, num_columns=3, size=size, nan=False)
    output = dp.numpy.array2_domain(
        T=float, num_columns=2, size=size, norm=1, p=2, nan=False
    )
    metric = dp.symmetric_distance()
    features = _make_transformation(
        domain, metric, output, metric, lambda X: X[:, :2], lambda d: d
    )
    joint, decode, _ = _make_gaussian_regression_moments(
        features,
        target=lambda X: X[:, 2],
        public_size=size,
        y_bound=1,
        fit_intercept=fit_intercept,
    )
    x = np.array([[1.0, 0.0, 1.0]])
    cosine = -0.5 if fit_intercept else 0.25
    neighbor = np.array([[cosine, np.sqrt(1 - cosine**2), -1.0]]) if size else x[:0]
    edits = 2 if size else 1
    actual = np.linalg.norm(np.asarray(joint(x)) - joint(neighbor))
    assert actual == pytest.approx(joint.map(edits))
    if not size and fit_intercept:
        # Both zero-norm and unit-norm rows saturate the same bound.
        zero = np.array([[0.0, 0.0, 1.0]])
        assert np.linalg.norm(joint(zero)) == pytest.approx(joint.map(1))
    features = np.array([[1.0, 0.0, 1.0]]) if fit_intercept else x[:, :2]
    gram, cross = decode(joint(x))
    np.testing.assert_allclose(gram, features.T @ features, atol=1e-12)
    np.testing.assert_allclose(cross, features[0])
    assert joint.map(0) == 0
    if size:
        assert joint.map(1) == 0
        assert joint.map(3) == joint.map(2)


@pytest.mark.parametrize("size", [None, 1])
def test_gaussian_regression_unit_invariance(size):
    metric = dp.symmetric_distance()
    queries = []
    for radius, target_bound in [(1.0, 1.0), (0.125, 8.0)]:
        domain = dp.numpy.array2_domain(
            T=float, num_columns=2, size=size, norm=radius, p=2, nan=False
        )
        t = _make_transformation(
            domain, metric, domain, metric, lambda x: x, lambda d: d
        )
        joint, decode, _ = _make_gaussian_regression_moments(
            t,
            target=lambda X: np.full(len(X), target_bound / 2),
            public_size=size,
            y_bound=target_bound,
            fit_intercept=True,
        )
        queries.append((joint(np.array([[radius, 0.0]])), joint.map(2)))
    np.testing.assert_allclose(queries[0][0], queries[1][0])
    assert queries[0][1] == queries[1][1]


def test_wishart_spectral_bounds():
    # In dimension one the difference of two chi-square(3) variables
    # has fourth moment 720. The fourth-moment bound is the tighter one.
    assert _wishart_floor(1, 2.0, 0.05, False) == pytest.approx(2 * 14400**0.25)
    # At larger dimensions the joint Gaussian bound is tighter.
    assert _wishart_floor(64, 1.0, 0.05, False) == pytest.approx(313.430, abs=0.001)
    # The fourth-moment ratio would overflow if formed before taking its root.
    assert np.isfinite(_wishart_floor(64, 1.0, 5e-324, False))


def test_regression_clipped_statistics():
    from opendp.extras.numpy import make_np_clamp

    domain = dp.numpy.array2_domain(T=float, num_columns=3, size=2, nan=False)
    features_domain = dp.numpy.array2_domain(T=float, num_columns=2, size=2, nan=False)
    metric = dp.symmetric_distance()
    features = _make_transformation(
        domain, metric, features_domain, metric, lambda X: X[:, :2], lambda d: d
    ) >> make_np_clamp(features_domain, metric, 2.0, p=2)
    joint, decode, _ = _make_gaussian_regression_moments(
        features,
        target=lambda X: X[:, 2],
        public_size=2,
        y_bound=3.0,
        fit_intercept=True,
    )
    gram, cross = decode(joint(np.array([[3.0, 4.0, 10.0], [0.0, -5.0, -9.0]])))
    np.testing.assert_allclose(cross, [0.6, 1.8, 0.0], atol=1e-12)
    np.testing.assert_allclose(
        gram,
        [[0.36, 0.48, 0.6], [0.48, 1.64, -0.2], [0.6, -0.2, 2.0]],
        atol=1e-12,
    )
