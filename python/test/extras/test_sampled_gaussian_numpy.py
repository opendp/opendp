import pytest

np = pytest.importorskip("numpy")

import opendp.prelude as dp
from opendp.extras.numpy import make_np_clamp
from opendp.extras.numpy._make_np_sum import make_np_sum
from opendp.extras.numpy._make_sampled_gaussian import (
    epsilon_a_helper,
    make_sampled_gaussian,
)

dp.enable_features("contrib", "honest-but-curious", "idealized-numerics")


def make_clipped_sum(num_columns=2, norm=1.0):
    domain = dp.numpy.array2_domain(num_columns=num_columns, T=float)
    clamp = make_np_clamp(domain, dp.symmetric_distance(), norm=norm, p=2)
    return clamp >> make_np_sum(clamp.output_domain, clamp.output_metric)


def test_helper_matches_known_value():
    assert epsilon_a_helper(0.1, 0.5, 2) == pytest.approx(0.017037, abs=1e-6)


def test_helper_no_sampling_is_plain_gaussian():
    assert epsilon_a_helper(1, 0.5, 2) == pytest.approx(1.0)


def test_helper_rejects_alpha_at_most_one():
    with pytest.raises(ValueError):
        epsilon_a_helper(0.1, 0.5, 1)

def test_combinator_curve():
    m = sgm_gaussian_combinator(make_clipped_sum(), q=0.1, sigma=1.0)
    assert m.map(1)(2.0) == pytest.approx(0.017037, abs=1e-4)


def test_combinator_runs_on_data():
    m = sgm_gaussian_combinator(make_clipped_sum(), q=0.1, sigma=1.0)
    out = m(np.zeros((100, 2)))
    assert len(out) == 2


def test_combinator_runs_with_no_rows():
    m = sgm_gaussian_combinator(make_clipped_sum(), q=0.1, sigma=1.0)
    out = m(np.zeros((0, 2)))
    assert len(out) == 2


def test_combinator_rejects_bad_q():
    with pytest.raises(ValueError):
        sgm_gaussian_combinator(make_clipped_sum(), q=1.5, sigma=1.0)