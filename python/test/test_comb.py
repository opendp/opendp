import math

import opendp.prelude as dp
import pytest


def test_amplification():
    sample_map = lambda d: float(d)
    amplified = dp.c.amplify_without_replacement(
        dp.change_one_distance(),
        dp.max_divergence(),
        sample_map,
        population_size=100,
        sample_size=10,
    )
    assert amplified(0) == 0.0
    assert 0.158 < amplified(1) < 0.159
    assert 0.316 < amplified(2) < 0.318

    # A returned Function can itself be passed as a privacy-map callback.
    composed = dp.c.amplify_without_replacement(
        dp.change_one_distance(),
        dp.max_divergence(),
        amplified,
        population_size=100,
        sample_size=10,
    )
    assert 0 < composed(1) < amplified(1)


def test_amplification_approximate():
    amplified = dp.c.amplify_without_replacement(
        dp.change_one_distance(),
        dp.approximate(dp.max_divergence()),
        lambda d: (float(d), 0.01 * d),
        population_size=100,
        sample_size=10,
    )
    assert amplified(0) == (0.0, 0.0)
    eps1, delta1 = amplified(1)
    eps2, delta2 = amplified(2)
    assert 0.158 < eps1 < 0.159
    assert abs(delta1 - 0.001) < 1e-12
    assert abs(eps2 - 2 * eps1) < 1e-12
    assert delta2 > delta1


def test_amplification_rejects_invalid_inputs():
    sample_map = lambda d: float(d)

    with pytest.raises(dp.OpenDPException):
        dp.c.amplify_without_replacement(
            dp.symmetric_distance(),
            dp.max_divergence(),
            sample_map,
            population_size=100,
            sample_size=10,
        )

    with pytest.raises(dp.OpenDPException):
        dp.c.amplify_without_replacement(
            dp.change_one_distance(),
            dp.zero_concentrated_divergence(),
            sample_map,
            population_size=100,
            sample_size=10,
        )

    amplified = dp.c.amplify_without_replacement(
        dp.change_one_distance(),
        dp.max_divergence(),
        sample_map,
        population_size=100,
        sample_size=10,
    )
    with pytest.raises(dp.OpenDPException):
        amplified(-1)


@pytest.mark.parametrize("epsilon", [-1.0, float("nan"), float("-inf")])
def test_amplification_invalid_epsilon(epsilon):
    with pytest.raises(dp.OpenDPException, match="epsilon"):
        dp.c.amplify_without_replacement(
            dp.change_one_distance(),
            dp.max_divergence(),
            lambda _d: epsilon,
            population_size=10,
            sample_size=5,
        )


@pytest.mark.parametrize("delta", [-0.1, 1.1, float("nan"), float("inf")])
def test_amplification_invalid_delta(delta):
    with pytest.raises(dp.OpenDPException, match="delta"):
        dp.c.amplify_without_replacement(
            dp.change_one_distance(),
            dp.approximate(dp.max_divergence()),
            lambda _d: (0.0, delta),
            population_size=10,
            sample_size=5,
        )


@pytest.mark.parametrize("epsilon", [0.0, -0.0])
@pytest.mark.parametrize("delta", [0.0, -0.0, 1.0])
def test_amplification_signed_zero(epsilon, delta):
    amplified = dp.c.amplify_without_replacement(
        dp.change_one_distance(),
        dp.approximate(dp.max_divergence()),
        lambda _d: (epsilon, delta),
        population_size=10,
        sample_size=10,
    )
    for d in (1, 2):
        result_epsilon, result_delta = amplified(d)
        assert math.copysign(1.0, result_epsilon) == 1.0
        assert result_epsilon == 0.0
        assert math.copysign(1.0, result_delta) == 1.0
        assert result_delta == abs(delta)


def test_amplification_infinite_epsilon():
    amplified = dp.c.amplify_without_replacement(
        dp.change_one_distance(),
        dp.max_divergence(),
        lambda _d: float("inf"),
        population_size=10,
        sample_size=5,
    )
    assert amplified(0) == 0.0
    assert amplified(1) == float("inf")


def test_fix_delta():
    input_space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)

    m_gauss = dp.c.make_zCDP_to_approxDP(dp.m.make_gaussian(*input_space, 10.0))
    assert m_gauss.map(1.0).epsilon(1e-6) == 0.42994146883694934

    m_gauss_fixed = dp.c.make_fix_delta(m_gauss, 1e-6)
    assert m_gauss_fixed.map(1.0) == (0.42994146883694934, 1e-06)


def test_make_composition():
    input_space = dp.vector_domain(dp.atom_domain(T=int)), dp.symmetric_distance()
    composed = dp.c.make_composition(
        [
            input_space
            >> dp.t.then_count()
            >> dp.c.make_composition(
                [
                    dp.space_of(int) >> dp.m.then_laplace(scale=2.0),
                    dp.space_of(int) >> dp.m.then_laplace(scale=200.0),
                ]
            ),
            input_space
            >> dp.t.then_cast_default(bool)
            >> dp.t.then_cast_default(int)
            >> dp.t.then_count()
            >> dp.m.then_laplace(scale=2.0),
            input_space
            >> dp.t.then_cast_default(float)
            >> dp.t.then_impute_constant(0.0)
            >> dp.t.then_clamp((0.0, 10.0))
            >> dp.t.then_sum()
            >> dp.m.then_laplace(scale=2.0),
            dp.c.make_composition(
                [
                    input_space >> dp.t.then_count() >> dp.m.then_laplace(scale=2.0),
                    input_space
                    >> dp.t.then_count(TO=float)
                    >> dp.m.then_laplace(scale=2.0),
                    (
                        input_space
                        >> dp.t.then_cast_default(str)
                        >> dp.t.then_count_by_categories(categories=["0", "12", "22"])
                        >> dp.m.then_laplace(scale=2.0)
                    ),
                ]
            ),
        ]
    )

    print("Check:", composed.check(1, 2.0))
    print("Forward map:", composed.map(3))
    print("Invocation:", composed.invoke([22, 12]))


def test_multidp_composition_preserves_exact_certificate():
    measurement = dp.m.make_noise(
        dp.vector_domain(dp.atom_domain(T=int)),
        dp.l1_distance(T=int),
        dp.multi_dp(),
        scale=2.0,
    )
    composed = dp.c.make_composition([measurement, measurement])
    guarantee = composed.map(1)
    assert isinstance(guarantee, dp.PrivacyGuarantee)
    assert guarantee.delta(epsilon=1.0) == 0.0
    assert composed.map(0).epsilon(delta=0.0) == 0.0


def test_multidp_composition_mixed_noise():
    space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)
    laplace = dp.m.make_noise(*space, dp.multi_dp("pure_dp"), scale=2.0)
    gaussian = dp.m.make_noise(*space, dp.multi_dp("zcdp"), scale=2.0)
    composed = dp.c.make_composition([laplace, gaussian])

    # Laplace's pure-DP bound is 0.5, hence rho <= 0.5.
    # Gaussian's rho is 0.125. Both share the same output measure.
    reference = dp.PrivacyGuarantee().with_zCDP(0.625)
    guarantee = composed.map(1.0)
    assert guarantee.delta(2.0) <= reference.delta(2.0)
    assert guarantee.epsilon(0.0) == float("inf")
    assert composed.map(0.0).delta(0.0) == 0.0
    assert len(composed(0.0)) == 2


@pytest.mark.skip(reason="long-running process to detect potential memory leaks")
def test_make_composition_leak():

    # choose a vector-valued mechanism that should run quickly for large inputs
    # we want to add as little noise as possible, so that execution time is small
    space = dp.vector_domain(dp.atom_domain(T=int)), dp.l1_distance(T=int)
    meas = space >> dp.m.then_laplace(0.0)

    # memory usage remains the same when this line is commented,
    # supporting that AnyObject's free recursively frees children
    meas = dp.c.make_composition([meas])

    # watch for leaked AnyObjects with 1 million i32 values
    # memory would jump by ~40mb every iteration
    for i in range(1000):
        print("iteration", i)
        meas([0] * 1_000_000)


def test_make_composition_approx():
    input_space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)
    composed_fixed = dp.c.make_composition(
        [
            dp.c.make_fix_delta(
                dp.c.make_zCDP_to_approxDP(dp.m.make_gaussian(*input_space, 1.0)), 1e-7
            )
        ]
        * 2
    )
    epsilon, delta = composed_fixed.map(1.0)
    assert epsilon == pytest.approx(11.341717670937543, rel=1e-14)
    assert delta == 2e-07


def test_cast_zcdp_approxdp():
    input_space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)

    base_gaussian = input_space >> dp.m.then_gaussian(
        10.0, MO=dp.ZeroConcentratedDivergence
    )
    assert base_gaussian.map(1.0) == 0.005

    approx_gaussian = dp.c.make_zCDP_to_approxDP(base_gaussian)
    assert approx_gaussian.map(1.0).epsilon(1e-6) == 0.42994146883694934


def test_cast_azcdp_approxdp():
    m_azcdp = dp.m.make_user_measurement(
        dp.atom_domain(T=bool),
        dp.absolute_distance(T=float),
        dp.approximate(dp.zero_concentrated_divergence()),
        lambda x: x,
        # rho, and catastrophic delta
        lambda d_in: (d_in * 0.05, d_in * 1e-7),
    )
    m_asdp = dp.c.make_zCDP_to_approxDP(m_azcdp)
    curve, delta = m_asdp.map(1.0)
    assert delta == 1e-7

    m_adp = dp.c.make_fix_delta(m_asdp, delta=1e-6)
    assert m_adp.map(1.0) == (curve.epsilon(1e-6 - 1e-7), 1e-6)


def test_renyidp():
    import gc

    m_rdp = dp.m.make_user_measurement(
        dp.atom_domain(T=bool),
        dp.absolute_distance(T=float),
        dp.renyi_divergence(),
        lambda x: x,
        lambda d_in: lambda alpha: d_in * alpha / 2.0,
    )
    rdp_curve = m_rdp.map(1.0)
    # this used to cause a use-after free,
    # as the ε(α) curve created by the map would not be kept alive
    gc.collect()
    assert rdp_curve(4.0) == 2.0


def test_make_approximate():
    input_space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)

    # spot check that mechanisms get delta terms
    m_gauss = dp.c.make_approximate(dp.m.make_gaussian(*input_space, 1.0))
    assert m_gauss.map(1.0) == (0.5, 0.0)

    m_lap = dp.c.make_approximate(dp.m.make_laplace(*input_space, 1.0))
    assert m_lap.map(1.0) == (1.0, 0.0)

    # composition works properly
    m_comp = dp.c.make_composition(
        [
            m_lap,
            dp.c.make_fix_delta(
                dp.c.make_zCDP_to_approxDP(dp.m.make_gaussian(*input_space, 1.0)),
                delta=1e-6,
            ),
        ]
    )
    assert isinstance(m_comp.map(1.0), tuple)


def test_make_pureDP_to_zCDP():
    input_space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)
    meas = dp.c.make_composition(
        [
            dp.c.make_pureDP_to_zCDP(dp.m.make_laplace(*input_space, 10.0)),
            dp.m.make_gaussian(*input_space, 10.0),
        ]
    )

    # (1/10)^2 / 2 + 1 / 10^2 / 2
    assert meas.map(1.0) == 0.010000000000000002


def test_make_fixed_approxDP_to_approxDP():
    input_space = dp.atom_domain(T=float, nan=False), dp.absolute_distance(T=float)
    fadp_meas = dp.c.make_approximate(dp.m.make_laplace(*input_space, 10.0))

    adp_meas = dp.c.make_fixed_approxDP_to_approxDP(fadp_meas)

    assert adp_meas.map(1.0).epsilon(delta=1e-7) == 0.1


def test_privacy_budget_rejects_ambiguous_specifications():
    with pytest.raises(TypeError, match="expected exactly one privacy budget"):
        dp.PrivacyBudget()
    with pytest.raises(TypeError, match="expected exactly one privacy budget"):
        dp.PrivacyBudget(approx_dp=(0.5, 0.0), zCDP=(0.1, 0.0))
    with pytest.raises(TypeError, match="_ptr cannot be combined with a budget"):
        dp.PrivacyBudget(approx_dp=(0.5, 0.0), _ptr=object())


def test_multidp_adaptive_fixed_budget():
    domain = dp.vector_domain(dp.atom_domain(T=int))
    metric = dp.l1_distance(T=int)
    measure = dp.multi_dp()
    compositor = dp.c.make_adaptive_composition(
        domain,
        metric,
        measure,
        d_in=1,
        d_mids=[dp.PrivacyBudget(approx_dp=(0.5, 0.0))],
    )
    queryable = compositor([1, 2])
    too_expensive = dp.m.make_noise(domain, metric, measure, scale=1.0)
    with pytest.raises(dp.OpenDPException, match="insufficient budget"):
        queryable(too_expensive)
    admissible = dp.m.make_noise(domain, metric, measure, scale=2.0)
    assert len(queryable(admissible)) == 2
