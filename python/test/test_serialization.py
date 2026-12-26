import json
import re

from opendp.extras.polars import Margin
import pytest

import opendp.prelude as dp
from opendp._lib import import_optional_dependency

atom = dp.atom_domain(bounds=(0.0, 10.0), nan=False)
input_space = dp.vector_domain(atom, size=10), dp.symmetric_distance()
chained = input_space >> dp.t.then_mean() >> dp.m.then_laplace(scale=0.5)
odometer = dp.c.make_fully_adaptive_composition(
    dp.vector_domain(dp.atom_domain(T=int)),
    dp.symmetric_distance(),
    dp.max_divergence(),
)


@pytest.mark.parametrize(
    "dp_obj",
    [
        # Python objects:
        ("nested", ("tuple", ("containing", ("domain", (atom,))))),
        {"dict key": atom},
        input_space,
        # Domains:
        atom,
        dp.categorical_domain(),
        dp.series_domain("A", atom),
        dp.lazyframe_domain([dp.series_domain("A", atom)]),
        dp.wild_expr_domain([]),
        # Metrics:
        dp.absolute_distance("int"),
        dp.change_one_distance(),
        dp.linf_distance("float", True),
        dp.user_distance("user_distance"),
        # Measures:
        dp.m.max_divergence(),
        dp.m.approximate(dp.m.max_divergence()),
        dp.m.user_divergence("user_divergence"),
        # Functions:
        dp.as_array(),
        # Odometers:
        odometer,
        # Measurements:
        dp.m.make_gaussian(atom, dp.absolute_distance(float), 1),
        dp.m.then_gaussian(1),
        # Compositions:
        chained,
        dp.m.make_laplace(
            dp.vector_domain(dp.atom_domain(T=int)),
            dp.l1_distance(T=int),
            scale=2.0,
        )
        >> dp.as_array(),
        dp.c.make_privacy_filter(odometer, d_in=1, d_out=2.0),
    ],
    ids=lambda arg: str(arg),
)
def test_serializable_equal(dp_obj):
    serialized = dp.serialize(dp_obj)
    deserialized = dp.deserialize(serialized)
    # We don't want to define __eq__ just for the sake of testing,
    # so check the serializations before and after.
    # (We should remember that if the first serialization
    #  dropped some detail, this test wouldn't catch it.)
    assert serialized == dp.serialize(deserialized)


@pytest.mark.parametrize(
    "dp_obj",
    [
        dp.user_domain("trivial_user_domain", lambda: True),
        dp.m.new_privacy_profile(lambda x: x),
        dp.t.then_clamp((0, 10)) >> dp._PartialConstructor(dp.t.make_sum),
    ],
    ids=lambda arg: str(arg),
)
def test_not_ever_serializable(dp_obj):
    with pytest.raises(Exception, match=r"OpenDP JSON Encoder does not handle"):
        dp.serialize(dp_obj)


@pytest.mark.parametrize(
    "dp_obj",
    [
        {("tuple", "key"): "value"},
    ],
    ids=lambda arg: str(arg),
)
def test_not_json_serializable(dp_obj):
    with pytest.raises(
        Exception, match=r"keys must be str, int, float, bool or None, not tuple"
    ):
        dp.serialize(dp_obj)


@pytest.mark.parametrize(
    "partial",
    [
        dp.t.then_clamp((0, 10)) >> dp.t.then_sum(),
        dp.t.then_clamp((0, 10)) >> dp.t.then_resize(4, 2) >> dp.t.then_sum(),
    ],
)
def test_partial_chain_round_trip(partial):
    restored = dp.deserialize(dp.serialize(partial))
    space = dp.vector_domain(dp.atom_domain(T=int)), dp.symmetric_distance()
    data = [-1, 4, 12]
    assert (space >> restored)(data) == (space >> partial)(data)


def test_version_mismatch_warning():
    bad_serialized = json.dumps(
        {
            "__function__": "atom_domain",
            "__module__": "domains",
            "__kwargs__": {"bounds": {"__tuple__": [0, 10]}, "nan": False, "T": "i32"},
            "__version__": "bad-version",
        }
    )
    with pytest.warns(UserWarning, match=re.escape("(bad-version) != this version")):
        dp.deserialize(bad_serialized)
