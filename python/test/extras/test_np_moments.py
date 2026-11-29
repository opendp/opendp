import numpy as np
import pytest
import opendp.prelude as dp

from opendp.extras.numpy._make_np_moments import (
    make_np_moments,
    make_private_np_moments,
)


def _domain(size=None, y=False):
    X = dp.numpy.array2_domain(
        T=float, num_columns=2, norm=2.0, p=2, size=size, nan=False
    )
    Y = dp.numpy.array2_domain(
        T=float, num_columns=1, norm=3.0, p=2, size=size, nan=False
    )
    return dp.sklearn.sklearn_fit_domain(X, Y if y else None)


def test_joint_moments_pca_encoding():
    domain = _domain()
    X = np.array([[2.0, 0.0], [0.0, 1.0]])
    t, decode = make_np_moments(
        domain,
        dp.symmetric_distance(),
        moments=["count", "feature_sum", "feature_gram"],
    )
    actual = decode(t(dp.sklearn.SklearnFit(X)))
    np.testing.assert_allclose(actual.feature_sum, X.sum(axis=0)[None])
    np.testing.assert_allclose(actual.feature_gram, (X.T @ X)[None])
    np.testing.assert_allclose(actual.count, [len(X)])
    empty = t(dp.sklearn.SklearnFit(X[:0]))
    for row in (X[:1], np.zeros((1, 2))):
        delta = np.array(t(dp.sklearn.SklearnFit(row))) - empty
        assert np.linalg.norm(delta) == pytest.approx(t.map(1))
    assert t.map(1) == pytest.approx(np.sqrt(2 / 0.95))


def test_joint_replacement_gram_cross_product():
    domain = _domain(size=1, y=True)
    t, decode = make_np_moments(
        domain,
        dp.symmetric_distance(),
        moments=["count", "feature_gram", "cross_product"],
    )
    x = np.array([[2.0, 0.0]])
    y = np.array([[3.0]])
    # Inner product of normalized X rows = 1/2; opposite target signs.
    xp = np.array([[1.0, np.sqrt(3.0)]])
    old = np.array(t(dp.sklearn.SklearnFit(x, y)))
    new = np.array(t(dp.sklearn.SklearnFit(xp, -y)))
    assert np.linalg.norm(old - new) == pytest.approx(t.map(2))
    assert t.map(2) == pytest.approx(np.sqrt(4.5))
    assert t.map(1) == 0.0
    actual = decode(old)
    np.testing.assert_allclose(actual.cross_product, (x.T @ y)[None])
    np.testing.assert_array_equal(actual.count, [1])
    assert actual.target_gram is None
    m = make_private_np_moments(
        domain, dp.symmetric_distance(), dp.zero_concentrated_divergence(),
        moments=["feature_gram", "cross_product"], scale=2.
    )
    assert m.map(2) == pytest.approx(4.5 / 8.0)
    assert m(dp.sklearn.SklearnFit(x, y)).cross_product.shape == (1, 2, 1)


def test_default_fixed_pca_trace_encoding():
    domain = _domain(size=1)
    t, decode = make_np_moments(
        domain, dp.symmetric_distance(), moments=["feature_gram"]
    )
    x = np.array([[2.0, 0.0]])
    zero = np.zeros_like(x)
    delta = np.array(t(dp.sklearn.SklearnFit(x))) - t(dp.sklearn.SklearnFit(zero))
    assert np.linalg.norm(delta) == pytest.approx(t.map(2))
    assert t.map(2) == pytest.approx(np.sqrt(2))
    np.testing.assert_allclose(
        decode(t(dp.sklearn.SklearnFit(x))).feature_gram, (x.T @ x)[None]
    )


def test_moment_estimators_share_calibration():
    pytest.importorskip("sklearn")
    X = np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0]])
    Y = np.array([1.0, 0.0, -1.0])
    X_domain = _domain(size=3).descriptor.X
    Y_domain = dp.vector_domain(dp.atom_domain(T=float), size=3)
    pca = dp.sklearn.decomposition.PCA(n_components=1)
    regression = dp.sklearn.linear_model2.LinearRegression(fit_intercept=False)
    metric, distance = dp.symmetric_distance(), 2
    measure, loss = dp.zero_concentrated_divergence(), 1.0
    for model, domain, data in (
        (pca, _domain(size=3), dp.sklearn.SklearnFit(X)),
        (
            regression,
            dp.sklearn.sklearn_fit_domain(X_domain, Y_domain),
            dp.sklearn.SklearnFit(X, Y),
        ),
    ):
        m = model.make_measurement(domain, metric, measure, distance, loss)
        assert m.check(distance, loss)
        model._ingest_release(m(data))
        assert model.n_features_in_ == 2
    assert pca.components_.shape == (1, 2)
    assert regression.coef_.shape == (2,)
