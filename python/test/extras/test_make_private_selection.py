import math

import opendp.prelude as dp
import pytest

dp.enable_features("contrib")


def make_laplace_scorer():
    np = pytest.importorskip("numpy")
    space = dp.atom_domain(T=float), dp.absolute_distance(T=float)
    return space >> dp.m.then_user_measurement(
        dp.max_divergence(),
        lambda x: (float(np.random.laplace(loc=x, scale=1.0)), "candidate"),
        lambda d_in: d_in,
        TO="(f64, ExtrinsicObject)",
    )


def make_gaussian_scorer():
    np = pytest.importorskip("numpy")
    space = dp.atom_domain(T=float), dp.absolute_distance(T=float)
    return space >> dp.m.then_user_measurement(
        dp.renyi_divergence(),
        lambda x: (float(np.random.normal(loc=x, scale=1.0)), "candidate"),
        lambda d_in: lambda alpha: d_in**2 * alpha / 2.0,
        TO="(f64, ExtrinsicObject)",
    )


def test_private_selection_threshold_composition():
    np = pytest.importorskip("numpy")
    bounds = 0.0, 100.0
    epsilon = 1.0
    threshold = 23.0
    space = dp.vector_domain(dp.atom_domain(T=float)), dp.symmetric_distance()

    m_count = space >> dp.t.then_count() >> dp.m.then_laplace(scale=2 / epsilon)
    m_sum = (
        space
        >> dp.t.then_impute_constant(0.0)
        >> dp.t.then_clamp(bounds)
        >> dp.t.then_sum()
        >> dp.m.then_laplace(scale=2 * max(abs(bounds[0]), bounds[1]) / epsilon)
    )
    m_scored_candidate = dp.c.make_composition([m_count, m_sum])

    m_select = dp.c.make_select_private_candidate_at_least(
        m_scored_candidate, mean_repetitions=100.0, min_score=threshold
    )
    data = np.random.default_rng(seed=42).normal(10, 5, 20)
    release = m_select(data)
    assert release is None or release[0] >= threshold
    assert m_select.map(1) == 2 * m_scored_candidate.map(1)

    # The original API remains callable with its original argument names.
    with pytest.warns(DeprecationWarning):
        legacy = dp.c.make_select_private_candidate(
            m_scored_candidate, stop_probability=0.5, threshold=threshold
        )
    assert legacy.map(1) == 2 * m_scored_candidate.map(1)


def test_private_selection_best_candidate():
    m_plugin = make_laplace_scorer()
    selected = dp.c.make_select_private_candidate_best(m_plugin, mean_repetitions=2.0)
    score, candidate = selected(20.0)
    assert isinstance(score, float)
    assert candidate == "candidate"
    assert selected.map(1.0) == 3.0


def test_private_selection_no_answer():
    m_plugin = make_laplace_scorer()
    m_select = dp.c.make_select_private_candidate_at_least(
        m_plugin, mean_repetitions=100.0, min_score=10_000.0
    )
    assert m_select(20.0) is None
    assert m_select.map(1.0) == 2.0


def test_private_selection_distribution_arguments():
    m_pure = make_laplace_scorer()
    m_rdp = make_gaussian_scorer()
    for select, kwargs in (
        (dp.c.make_select_private_candidate_at_least, {"min_score": 0.0}),
        (dp.c.make_select_private_candidate_best, {}),
    ):
        assert select(m_pure, 1.0, **kwargs).map(1.0) == 1.0
        assert select(m_pure, 2.0, eta=-0.5, **kwargs).map(1.0) == 1.5
        assert select(m_pure, 2.0, eta=0.0, **kwargs).map(1.0) == 2.0
        for distribution in ("negative_binomial", "poisson"):
            assert math.isfinite(
                select(m_rdp, 2.0, distribution=distribution, **kwargs).map(1.0)(4.0)
            )
        for eta in (-1.0, 1.5, float("nan"), float("inf")):
            with pytest.raises(Exception):
                select(m_pure, 2.0, eta=eta, **kwargs)
        with pytest.raises(Exception):
            select(m_rdp, 2.0, distribution="poisson", eta=1.0, **kwargs)
        with pytest.raises(Exception):
            select(m_pure, 2.0, distribution="poisson", **kwargs)
        with pytest.raises(Exception):
            select(m_pure, 2.0, distribution="geometric", **kwargs)
