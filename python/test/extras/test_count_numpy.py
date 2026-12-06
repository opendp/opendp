import opendp.prelude as dp
import pytest
from opendp.extras.numpy._make_np_count import then_np_count, then_private_np_count

np = pytest.importorskip("numpy")


@pytest.fixture
def space():
    try:
        dp.absolute_distance(T=dp.i64)
    except dp.OpenDPException as err:
        if "debug binary" not in str(err):
            raise
        pytest.skip("i64 count requires a release build")
    return dp.numpy.array2_domain(T=float, num_columns=0), dp.symmetric_distance()


def test_np_count(space):
    trans = space >> then_np_count()
    assert trans(np.empty((2**31, 0))) == 2**31
    assert trans.map(1) == 1


def test_private_np_count(space):
    meas = space >> then_private_np_count(dp.zero_concentrated_divergence(), scale=1.0)
    assert isinstance(meas(np.empty((1000, 0))), int)
    assert meas.map(1) == 0.5
