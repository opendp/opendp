import pytest
import opendp.prelude as dp
from opendp.mod import OpenDPException


def test_binary_search_fail():
    with pytest.raises(OpenDPException, match="division by zero") as error:
        dp.binary_search(lambda _: bool(1 / 0), T=float)
    assert error.value.variant == "FFI"


def test_binary_search_overflow():

    input_domain = dp.vector_domain(dp.atom_domain(T=float, nan=False))
    input_metric = dp.symmetric_distance()

    d_in = 1
    d_out = 1.01
    bounded_sum = (
        dp.t.make_clamp(input_domain, input_metric, bounds=(0.0, 1.0))
        >> dp.t.then_sum()
    )
    dp.binary_search_param(
        lambda s: bounded_sum >> dp.m.then_laplace(scale=s), d_in=d_in, d_out=d_out
    )


def test_stuck():
    input_space = (
        dp.vector_domain(dp.atom_domain(T=float, nan=False)),
        dp.symmetric_distance(),
    )

    epsilon = 1.3
    sens = 500_000.0 * 500_000.0
    bounded_sum = input_space >> dp.t.then_clamp(bounds=(0.0, sens)) >> dp.t.then_sum()
    real_v = sens / epsilon
    discovered_scale = dp.binary_search_param(
        lambda s: bounded_sum >> dp.m.then_laplace(scale=s),
        d_in=1,
        bounds=(0.0, real_v * 2.0),
        d_out=epsilon,
    )
    # Independently account for both endpoint errors of a depth-20 pairwise sum.
    n, h, u = 2**20, 20, 2.0**-53
    relaxation = 2 * n * sens * (h * u) / (1 - h * u)
    expected_scale = (sens + relaxation) / epsilon
    assert discovered_scale == pytest.approx(expected_scale, rel=1e-14)


def test_binary_search():
    assert dp.binary_search(lambda x: x <= -5, T=int) == -5
    assert dp.binary_search(lambda x: x <= 5, T=int) == 5
    assert dp.binary_search(lambda x: x >= -5, T=int) == -5
    assert dp.binary_search(lambda x: x >= 5, T=int) == 5


@pytest.mark.parametrize("bounds", [(0, None), (None, 10)])
def test_binary_search_one_sided(bounds):
    assert dp.binary_search(lambda x: x <= 5, bounds=bounds) == 5


@pytest.mark.parametrize("bounds", [(0,), (0, 10, 20)])
def test_binary_search_rejects_malformed_bounds(bounds):
    with pytest.raises(ValueError, match="bounds must contain exactly two elements"):
        dp.binary_search(lambda x: x <= 5, bounds=bounds)


@pytest.mark.parametrize(
    ("bounds", "message"),
    [
        ((10, None), "decision boundary is below the lower bound"),
        ((None, 0), "decision boundary is above the upper bound"),
    ],
)
def test_binary_search_one_sided_errors(bounds, message):
    with pytest.raises(OpenDPException, match=message) as error:
        dp.binary_search(lambda x: x <= 5, bounds=bounds)
    assert error.value.variant == "Search"


def test_mixed_type_bounds():
    with pytest.raises(TypeError, match="bounds must share the same type"):
        dp.binary_search(lambda x: x <= -5, bounds=(-10, 20.0))


def test_binary_search_inferred_int():
    def predicate(v):
        if not isinstance(v, int):
            raise TypeError("Expected int")
        return v <= 5

    assert dp.binary_search(predicate) == 5


def test_binary_search_inferred_int_fail():
    def predicate(v):
        if not isinstance(v, int):
            raise TypeError("Expected int")
        raise ValueError("I always fail for some other reason")

    # int is inferred, but the callback failure is returned by Rust.
    with pytest.raises(OpenDPException, match="I always fail") as error:
        dp.binary_search(predicate)
    assert error.value.variant == "FFI"


def test_binary_search_failed_infer():
    def predicate(_):
        raise TypeError("always raised for some other reason")

    # type inference should fail, and we get the error from type inference
    with pytest.raises(TypeError):
        dp.binary_search(predicate)


def test_search_propagates_rust_type_errors():
    with pytest.raises(OpenDPException) as error:
        dp.binary_search(lambda _: True, T=bool)
    assert error.value.variant == "Type"


def test_search_interruption_is_not_recoverable():
    calls = []

    def predicate(value):
        calls.append(value)
        if value == 0:
            raise ValueError("initial parameter unavailable")
        raise KeyboardInterrupt()

    with pytest.raises(OpenDPException) as error:
        dp.binary_search(predicate, T=int)
    assert error.value.variant == "Interrupted"
    assert calls[-1] != 0
    assert sum(value != 0 for value in calls) == 1


@pytest.mark.parametrize("reject_float", [False, True])
def test_structured_search_interruption_during_type_inference(reject_float):
    calls = []

    def predicate(value):
        calls.append(type(value))
        if reject_float and isinstance(value, float):
            raise TypeError("integer required")
        raise OpenDPException("Interrupted", "cancelled")

    with pytest.raises(OpenDPException) as error:
        dp.binary_search(predicate)
    assert error.value.variant == "Interrupted"
    assert calls == ([float, int] if reject_float else [float])


def test_exponential_bounds_search():
    assert dp.exponential_bounds_search(lambda x: x > 0, int) == (0, 1)
    assert dp.exponential_bounds_search(lambda x: x > 0, float) == (0.0, 0.5)


def test_type_inference():
    def chainer(b):
        return dp.t.make_sum(
            dp.vector_domain(dp.atom_domain(bounds=(-b, b), nan=False), size=1000),
            dp.symmetric_distance(),
        )

    assert dp.binary_search_param(chainer, 2, 100) == pytest.approx(50)

    def mean_chainer_n(n):
        return dp.t.make_mean(
            dp.vector_domain(dp.atom_domain(bounds=(-20.0, 20.0), nan=False), size=n),
            dp.symmetric_distance(),
        )

    assert dp.binary_search_param(mean_chainer_n, 2, 1.0) == 41

    def mean_chainer_b(b):
        return dp.t.make_mean(
            dp.vector_domain(dp.atom_domain(bounds=(-b, b), nan=False), size=1000),
            dp.symmetric_distance(),
        )

    assert 499.999 < dp.binary_search_param(mean_chainer_b, 2, 1.0) < 500.0
