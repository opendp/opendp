from typing import Any

import opendp.prelude as dp
import pytest
from opendp.extras.numpy._make_np_gram import make_np_gram, then_np_gram

np = pytest.importorskip("numpy")


def test_np_gram_sym():
    space = (
        dp.numpy.array2_domain(num_columns=4, T=float, nan=False, norm=10.0, p=2),
        dp.symmetric_distance(),
    )
    trans = space >> then_np_gram(dp.nuclear_distance())
    data = np.random.normal(size=(1000, 4))
    assert np.array_equal(trans(data), data.T @ data)
    assert trans.map(1) == 100.0


@pytest.mark.parametrize("T, dtype", [(dp.f32, np.float32), (dp.f64, np.float64)])
@pytest.mark.parametrize("origin_kind", ["positive", "negative", "subnormal"])
def test_nonzero_origin_rejected(T, dtype, origin_kind):
    origin = np.zeros(2, dtype=dtype)
    if origin_kind == "positive":
        origin[0] = 10.0
    elif origin_kind == "negative":
        origin[1] = -10.0
    else:
        origin[0] = np.finfo(dtype).smallest_subnormal
    domain = dp.numpy.array2_domain(
        norm=1.0, p=2, origin=origin, num_columns=2, size=2, nan=False, T=T
    )

    with pytest.raises(ValueError, match="origin must be zero"):
        make_np_gram(domain, dp.symmetric_distance(), dp.nuclear_distance())


@pytest.mark.parametrize("T, dtype", [(dp.f32, np.float32), (dp.f64, np.float64)])
@pytest.mark.parametrize(
    "origin_kind", ["default", "scalar_zero", "zero_vector", "signed_zero"]
)
def test_zero_origin_preserves_gram(T, dtype, origin_kind):
    kwargs: dict[str, Any] = {"norm": 1.0, "p": 2}
    if origin_kind == "scalar_zero":
        kwargs["origin"] = 0.0
    elif origin_kind == "zero_vector":
        kwargs["origin"] = np.zeros(2, dtype=dtype)
    elif origin_kind == "signed_zero":
        kwargs["origin"] = np.array([-0.0, 0.0], dtype=dtype)
    domain = dp.numpy.array2_domain(num_columns=2, size=2, nan=False, T=T, **kwargs)
    trans = make_np_gram(domain, dp.symmetric_distance(), dp.nuclear_distance())
    data = np.array([[0.5, 0.0], [0.5, 0.5]], dtype=dtype)

    assert domain.member(data)
    actual = trans(data)
    assert np.array_equal(actual, data.T @ data)
    assert actual.dtype == data.dtype
    assert trans.output_domain.member(actual)
    assert trans.map(1) == 0.0


@pytest.mark.parametrize("norm", [None, float("nan"), float("inf")])
def test_np_gram_requires_finite_norm(norm):
    kwargs = {} if norm is None else {"norm": norm, "p": 2}
    domain = dp.numpy.array2_domain(num_columns=2, T=float, nan=False, **kwargs)
    with pytest.raises(ValueError, match="finite row norm"):
        make_np_gram(domain, dp.symmetric_distance(), dp.nuclear_distance())


def test_np_gram_nuclear_sensitivity():
    B = 2.0
    domain = dp.numpy.array2_domain(
        num_columns=2, size=2, T=float, norm=B, p=2, nan=False
    )
    trans = make_np_gram(domain, dp.symmetric_distance(), dp.nuclear_distance())

    assert trans.output_metric == dp.nuclear_distance()
    assert trans.map(1) == 0.0
    assert trans.map(2) == pytest.approx(2 * B**2)

    x = np.array([B, 0.0])
    y = np.array([0.0, B])
    delta = np.outer(x, x) - np.outer(y, y)
    nuclear_distance = np.linalg.svd(delta, compute_uv=False).sum()
    assert nuclear_distance == trans.map(2)
    assert trans.map(3) == trans.map(2)


@pytest.mark.parametrize("T, dtype", [(dp.f32, np.float32), (dp.f64, np.float64)])
def test_nuclear_gram_output(T, dtype):
    domain = dp.numpy.array2_domain(
        num_columns=2, size=2, T=T, norm=1.0, p=2, nan=False
    )
    nuclear_metric = dp.nuclear_distance()
    trans = make_np_gram(domain, dp.symmetric_distance(), nuclear_metric)
    data = np.array([[0.5, 0.0], [0.5, 0.5]], dtype=dtype)
    result = trans(data)
    np.testing.assert_array_equal(result, data.T @ data)
    assert result.dtype == dtype
    assert trans.output_domain.member(result)
    assert trans.output_metric == nuclear_metric
    assert trans.map(1) == 0.0
    assert trans.map(2) == pytest.approx(2.0)


@pytest.mark.parametrize(
    "norm, error",
    [
        (1e-200, "row norm squared underflows"),
        (1e200, "row norm squared overflows"),
    ],
)
def test_nuclear_gram_rejects_unrepresentable_sensitivity(norm, error):
    domain = dp.numpy.array2_domain(num_columns=2, T=float, norm=norm, p=2, nan=False)
    with pytest.raises(ValueError, match=error):
        make_np_gram(domain, dp.symmetric_distance(), dp.nuclear_distance())


def test_nuclear_gram_scalar_substitution():
    domain = dp.numpy.array2_domain(
        num_columns=1, size=2, T=float, norm=2.0, p=2, nan=False
    )
    trans = make_np_gram(domain, dp.symmetric_distance(), dp.nuclear_distance())
    assert trans.map(1) == 0.0
    assert trans.map(2) == 4.0
    assert trans.map(4) == 8.0


def test_np_gram_rejects_wrong_output_metric():
    domain = dp.numpy.array2_domain(num_columns=2, T=float, norm=1.0, p=2, nan=False)
    with pytest.raises(ValueError, match="output_metric"):
        make_np_gram(domain, dp.symmetric_distance(), dp.absolute_distance(T=float))
