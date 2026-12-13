import opendp.prelude as dp
from opendp.extras.numpy.canonical import (
    BinomialCND,
    _cnd_cdf,
    one_sided_pvalue,
    one_sided_uniformly_most_powerful_tests,
)
import pytest

np = pytest.importorskip("numpy")
stats = pytest.importorskip("scipy.stats")


def test__tulap_cdf_positive_input():
    """Test with a positive t, checks basic operation"""
    t = np.array([1])  # Adjusted to array
    result = _cnd_cdf(t, shift=0.0, d_in=1.0, d_out=(0.1, 1e-8))
    assert isinstance(result, np.ndarray)
    assert result[0] > 0, "Result should be positive for positive t"


def test__tulap_cdf_negative_input():
    """Test with a negative t, checks basic operation"""
    t = -1
    result = _cnd_cdf(t, shift=0.0, d_in=1.0, d_out=(0.1, 0.1))
    assert isinstance(result, np.ndarray)
    assert result < 1, "Result should be less than 1 for negative t"


def test__tulap_cdf_array_input():
    """Test with an array of t values"""
    t = np.array([0, 1, -1])
    result = _cnd_cdf(t, shift=0.0, d_in=1.0, d_out=(0.1, 1e-6))
    assert isinstance(result, np.ndarray)
    assert len(result) == 3, "Result should have the same length as input"

    t_values = np.array([-1.0, -0.5, 0.0, 0.5, 1.0])

    ptulap_results = _cnd_cdf(t_values, shift=0.0, d_in=1.0, d_out=(0.5, 1e-7))
    assert np.allclose(
        ptulap_results,
        [
            0.30326526920325075,
            0.37754063104407853,
            0.5,
            0.6224593689559215,
            0.6967347307967493,
        ],
    )


def test__tulap_cdf_limits():
    t = np.array([-np.inf, -0.5, 0.0, 0.5, np.inf])
    assert np.allclose(_cnd_cdf(t, 0.0, 1.0, (1000.0, 0.0)), [0, 0, 0.5, 1, 1])
    assert np.allclose(_cnd_cdf(t, 0.0, 1.0, (1e-18, 0.0)), [0, 0.5, 0.5, 0.5, 1])
    assert np.allclose(_cnd_cdf(t, 0.0, 1.0, (1.0, 1.0)), [0, 0, 0.5, 1, 1])
    assert np.allclose(_cnd_cdf([-1.0, 1.0], 0.0, 1.0, (1e-18, 0.1)), [0.4, 0.6])
    with pytest.raises(ValueError, match="d_in must be finite and positive"):
        _cnd_cdf(0.0, 0.0, 0.0, (1.0, 0.0))


def test_confidence_interval():
    Z = 100.0
    d_in = 1.0
    d_out = 0.1, 1e-8

    size = 1000
    tulap = BinomialCND(Z, d_in=d_in, d_out=d_out, size=size)

    alpha = 0.05
    lower, upper = tulap.confidence_interval(alpha=alpha)
    assert lower < Z / size < upper
    assert tulap.p_value(lower, tail="right") == pytest.approx(alpha / 2, abs=1e-5)
    assert tulap.p_value(upper, tail="left") == pytest.approx(alpha / 2, abs=1e-5)

    one_sided_lower = tulap.confidence_interval(alpha=alpha, side="lower")
    one_sided_upper = tulap.confidence_interval(alpha=alpha, side="upper")
    assert one_sided_lower < Z / size < one_sided_upper
    assert tulap.p_value(one_sided_lower, tail="right") == pytest.approx(
        alpha, abs=1e-5
    )
    assert tulap.p_value(one_sided_upper, tail="left") == pytest.approx(alpha, abs=1e-5)


def test_confidence_interval_binomial_coverage():
    # At Z=0, theta=0.2 is accepted by the left-tail test.
    # The old inversion incorrectly excluded it from the upper interval.
    size, theta, alpha = 10, 0.2, 0.05
    d_out = (10.0, 0.0)
    cnd = BinomialCND(0.0, 1.0, d_out, size)
    upper = cnd.confidence_interval(alpha, side="upper")
    assert upper >= theta
    assert cnd.p_value(upper, tail="left") == pytest.approx(alpha, abs=1e-5)

    # Extreme observations may put the decision boundary outside [0, 1].
    for z, endpoint in [(-0.5, 0.0), (size + 0.5, 1.0)]:
        cnd = BinomialCND(z, 1.0, d_out, size)
        assert cnd.confidence_interval(alpha, side="lower") == endpoint
        assert cnd.confidence_interval(alpha, side="upper") == endpoint
        assert cnd.confidence_interval(alpha) == (endpoint, endpoint)


def test_oneside_pvalue():
    tulap = BinomialCND(5.0, d_in=1.0, d_out=(0.1, 1e-6), size=10)
    assert (
        str(tulap) == "BinomialCND(estimate=5.0, d_in=1.0, d_out=(0.1, 1e-06), size=10)"
    )

    assert np.allclose(tulap.p_value(theta=0.5, tail="right"), 0.5)
    assert np.allclose(tulap.p_value(theta=0.5, tail="left"), 0.5)

    pvalue = one_sided_pvalue(
        Z=3, d_in=1.0, d_out=(0.5, 1e-8), size=10, theta=0.5, tail="right"
    )
    assert np.allclose(pvalue, 0.7616207531435369)

    # A small left-tail probability must not be lost to subtraction from one.
    cnd = BinomialCND(-50.0, 1.0, (1.0, 0.0), 10)
    assert cnd.p_value(0.0, tail="left") == pytest.approx(np.exp(-50) / 2, abs=0)


def test_pvalue_integer_subtraction():
    cnd = BinomialCND(-2**63, 1.0, (1.0, 0.0), 10)
    assert cnd.p_value(0.5, tail="left") == 0.0
    assert cnd.p_value(0.5, tail="right") == pytest.approx(1.0)


def test_twoside_pvalue():
    tulap = BinomialCND(1.0, d_in=1.0, d_out=(0.5, 1e-8), size=10)
    assert np.allclose(tulap.p_value(theta=0.5), 0.1841407488015684)


def test_twoside_pvalue_preserves_observation():
    cnd = BinomialCND(1e-18, 1e-20, (1.0, 0.0), 10)
    # At this noise scale, the left tail includes count 0 and the right
    # tail includes half the mass at count 2 and all higher counts.
    expected = stats.binom.pmf(0, 10, 0.1) + (
        stats.binom.pmf(2, 10, 0.1) / 2 + stats.binom.sf(2, 10, 0.1)
    )
    assert cnd.p_value(0.1) == pytest.approx(expected)


def test_pvalue_range():
    cnd = BinomialCND(0.3, 1.0, (1.0, 0.0), 1)
    pvalue = cnd.p_value(0.3)
    assert pvalue <= 1.0
    assert pvalue == pytest.approx(1.0)
    cnd = BinomialCND(float("inf"), 1.0, (1.0, 0.0), 1)
    pvalue = cnd.p_value(0.3, tail="left")
    assert pvalue <= 1.0
    assert pvalue == pytest.approx(1.0)


@pytest.mark.parametrize("size, theta", [(-1, 0.5), (1.5, 0.5), (10, 1.1)])
def test_invalid_binomial_parameters(size, theta):
    cnd = BinomialCND(0.0, 1.0, (1.0, 0.0), size)
    with pytest.raises(ValueError):
        cnd.p_value(theta, tail="left")
    with pytest.raises(ValueError):
        one_sided_uniformly_most_powerful_tests(
            1.0, (1.0, 0.0), size, theta, 0.05, "left"
        )


def test_invalid_inference_inputs():
    cnd = BinomialCND(float("nan"), 1.0, (1.0, 0.0), 10)
    with pytest.raises(ValueError, match="estimate"):
        cnd.confidence_interval(0.05)
    cnd = BinomialCND(0.0, 1.0, (1.0, 0.0), 10)
    with pytest.raises(ValueError, match="alpha"):
        cnd.confidence_interval(1.5)
    with pytest.raises(ValueError, match="alpha"):
        one_sided_uniformly_most_powerful_tests(
            1.0, (1.0, 0.0), 10, 0.5, 0.0, "left"
        )


def test_1s_ump_basic():
    pmf = stats.binom.pmf(np.arange(11), 10, 0.5)
    for tail, direction in (("left", 1), ("right", -1)):
        result = one_sided_uniformly_most_powerful_tests(
            d_in=1.0, d_out=(0.1, 1e-7), size=10, theta=0.5, alpha=0.05, tail=tail
        )
        assert np.all(direction * np.diff(result) > 0)
        assert np.dot(pmf, result) == pytest.approx(0.95)


def test_canonical_context_no_transformation():
    context = dp.Context.compositor(
        data=1.0,
        privacy_unit=dp.unit_of(absolute=1.0),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=2,
        domain=dp.atom_domain(nan=False, T=float),
    )

    assert isinstance(context.query().canonical_noise().release(), float)
    assert isinstance(
        context.query().canonical_noise(binomial_size=1000).release(), BinomialCND
    )


def test_canonical_context_with_transformation():
    context = dp.Context.compositor(
        data=[1.0, 2.0, 3.0, 4.0],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=2,
    )

    query = context.query().impute_constant(0.0).clamp((0.0, 1.0)).sum()

    assert isinstance(query.canonical_noise().release(), float)
    assert isinstance(query.canonical_noise(binomial_size=1000).release(), BinomialCND)


def test_canonical_context_with_partial_transformation():
    context = dp.Context.compositor(
        data=[1.0, 2.0, 3.0, 4.0],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=2,
    )

    with pytest.raises(
        ValueError,
        match="Canonical noise requires all arguments in the input query to be specified.",
    ):
        context.query().resize(constant=1.0).clamp((0.0, 1.0)).sum().canonical_noise()
