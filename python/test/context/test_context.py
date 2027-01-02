import re
from math import inf, nextafter
import pytest
import logging
import opendp.prelude as dp
from opendp._internal import _make_measurement


def test_unit_of():
    assert dp.unit_of(contributions=3) == (dp.symmetric_distance(), 3)
    assert dp.unit_of(contributions=3, ordered=True) == (dp.insert_delete_distance(), 3)
    assert dp.unit_of(local=True) == (dp.discrete_distance(), 1)
    with pytest.raises(ValueError, match='"local" must be the only parameter'):
        dp.unit_of(local=True, ordered=True)

    assert dp.unit_of(changes=3) == (dp.change_one_distance(), 3)
    assert dp.unit_of(changes=3, ordered=True) == (dp.hamming_distance(), 3)

    # For the rest, "ordered=True" is not allowed:

    assert dp.unit_of(absolute=3) == (dp.absolute_distance(dp.i32), 3)
    with pytest.raises(ValueError):
        dp.unit_of(absolute=3, ordered=True)

    assert dp.unit_of(l1=2.0) == (dp.l1_distance(T=float), 2.0)
    with pytest.raises(ValueError):
        dp.unit_of(l1=2.0, ordered=True)

    assert dp.unit_of(l2=2.0) == (dp.l2_distance(T=float), 2.0)
    with pytest.raises(ValueError):
        dp.unit_of(l2=2.0, ordered=True)


def test_unit_of_identifier():
    pytest.importorskip("polars")
    with pytest.raises(ValueError, match="Must specify exactly one distance."):
        dp.unit_of(identifier="A")
    assert dp.unit_of(identifier="A", contributions=3) == (
        dp.symmetric_id_distance("A"),
        3,
    )

    with pytest.raises(ValueError):
        dp.unit_of(identifier="A", contributions=3, ordered=True)

    assert dp.unit_of(identifier="A", changes=3) == (dp.change_one_id_distance("A"), 3)


def test_privacy_loss_of():
    assert dp.loss_of(epsilon=3) == (dp.max_divergence(), 3.0)
    assert dp.loss_of(rho=2.0) == (dp.zero_concentrated_divergence(), 2.0)
    assert dp.loss_of(epsilon=2.0, delta=1e-6) == (
        dp.approximate(dp.max_divergence()),
        (2.0, 1e-6),
    )
    assert dp.loss_of(rho=0.5, delta=1e-7) == (
        dp.approximate(dp.zero_concentrated_divergence()),
        (0.5, 1e-7),
    )


def test_loss_of_logging(caplog):
    with caplog.at_level(logging.INFO):
        dp.loss_of(epsilon=100.0)
        assert caplog.record_tuples == [
            (
                "opendp.context",
                logging.WARN,
                "epsilon should be less than or equal to 5, and is typically less than or equal to 1",
            )
        ]
        caplog.clear()

        dp.loss_of(epsilon=2.0, delta=1e-5)
        assert caplog.record_tuples == [
            (
                "opendp.context",
                logging.INFO,
                "epsilon is typically less than or equal to 1",
            ),
            (
                "opendp.context",
                logging.WARN,
                "delta should be less than or equal to 1e-06",
            ),
        ]
        caplog.clear()

        dp.loss_of(rho=0.3)
        assert caplog.record_tuples == [
            (
                "opendp.context",
                logging.INFO,
                "rho is typically less than or equal to 0.25",
            )
        ]


def test_option_domain():
    domain = dp.domain_of("Option<int>")
    assert str(domain) == "OptionDomain(AtomDomain(T=i32))"


def test_context_repr():
    assert (
        repr(
            dp.Context.compositor(
                data=[1, 2, 3],
                privacy_unit=dp.unit_of(contributions=3),
                privacy_loss=dp.loss_of(epsilon=3.0),
                split_evenly_over=1,
            )
        )
        == """Context(
    accountant = Measurement(
        input_domain   = VectorDomain(AtomDomain(T=i32)),
        input_metric   = SymmetricDistance(),
        output_measure = MaxDivergence),
    d_in       = 3,
    d_mids     = [3.0],
    d_out      = None)"""
    )

    assert (
        repr(
            dp.Context.compositor(
                data=[1, 2, 3],
                privacy_unit=dp.unit_of(contributions=3),
                privacy_loss=dp.loss_of(epsilon=3.0),
            )
        )
        == """Context(
    accountant = Measurement(
        input_domain   = VectorDomain(AtomDomain(T=i32)),
        input_metric   = SymmetricDistance(),
        output_measure = MaxDivergence),
    d_in       = 3,
    d_mids     = None,
    d_out      = 3.0)"""
    )

    assert (
        repr(
            dp.Context.compositor(
                data=[1, 2, 3],
                privacy_unit=dp.unit_of(contributions=3),
                privacy_loss=dp.loss_of(epsilon=float("inf")),
            )
        )
        == """Context(
    accountant = Odometer(
        input_domain   = VectorDomain(AtomDomain(T=i32)),
        input_metric   = SymmetricDistance(),
        output_measure = MaxDivergence),
    d_in       = 3,
    d_mids     = None,
    d_out      = None)"""
    )


def test_context_init_split_by_weights():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=3),
        privacy_loss=dp.loss_of(epsilon=3.0),
        split_by_weights=[1, 1, 1],
        domain=dp.domain_of(list[int]),
    )

    context.remaining_privacy_loss() == [1.0, 1.0, 1.0]
    context.current_privacy_loss() == []

    with pytest.raises(
        ValueError, match="Cannot specify data when the query is part of a context."
    ):
        context.query().count().laplace().release(data=[1, 2, 3])


@pytest.mark.parametrize(
    "split", [{"split_evenly_over": 2}, {"split_by_weights": [1, 2]}]
)
@pytest.mark.parametrize(
    "loss", [dp.loss_of(epsilon=0), dp.loss_of(epsilon=0.0, delta=0.0)]
)
def test_split_zero_budget(split, loss):
    context = dp.Context.compositor(
        data=[1, 2],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=loss,
        **split,
    )
    assert context.accountant.map(context.d_in) == loss[1]
    with pytest.raises(ValueError, match="exceeds the requested privacy budget"):
        context.query().count().laplace(1.0).release()
    assert context.remaining_privacy_loss() == [loss[1], loss[1]]


@pytest.mark.parametrize("weights", [[0, 0], [1, -1]])
def test_split_zero_budget_invalid_weights(weights):
    with pytest.raises(ValueError, match="Weights must be nonnegative"):
        dp.Context.compositor(
            data=[1, 2],
            privacy_unit=dp.unit_of(contributions=1),
            privacy_loss=dp.loss_of(epsilon=0.0),
            split_by_weights=weights,
        )


def test_zero_rho_child_in_pure_dp():
    context = dp.Context.compositor(
        data=[1, 2],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(rho=0.125),
        split_evenly_over=1,
    )
    child = (
        context.query()
        .compositor(split_evenly_over=2, d_out=0.0, output_measure=dp.max_divergence())
        .release()
    )

    assert child.accountant.map(child.d_in) == 0.0
    with pytest.raises(ValueError, match="exceeds the requested privacy budget"):
        child.query().count().laplace(10.0).release()
    assert child.remaining_privacy_loss() == [0.0, 0.0]


@pytest.mark.parametrize("inherited", [False, True])
@pytest.mark.parametrize("approximate", [False, True])
def test_zero_approx_dp_child_in_zcdp(inherited, approximate):
    context = dp.Context.compositor(
        data=[1, 2],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=(
            dp.loss_of(epsilon=0.0, delta=0.0)
            if inherited
            else dp.loss_of(epsilon=1.0, delta=1e-6)
        ),
        split_evenly_over=1,
    )
    query = context.query()
    assert isinstance(query, dp.Query)
    measure = dp.zero_concentrated_divergence()
    zero = (0.0, 0.0) if approximate else 0.0
    child = query.compositor(
        split_evenly_over=2,
        output_measure=dp.approximate(measure) if approximate else measure,
        alpha=0.3 if approximate else None,
        d_out=None if inherited else (0.0, 0.0),
    ).release()

    assert child.accountant.map(child.d_in) == zero
    with pytest.raises(ValueError, match="exceeds the requested privacy budget"):
        child.query().count().gaussian(10.0).release()
    assert child.remaining_privacy_loss() == [zero, zero]


def test_zero_epsilon_with_positive_delta_in_zcdp():
    context = dp.Context.compositor(
        data=[1, 2],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=0.0, delta=1e-6),
        split_evenly_over=1,
    )
    query = context.query()
    assert isinstance(query, dp.Query)
    child = query.compositor(
        split_evenly_over=1, output_measure=dp.zero_concentrated_divergence()
    ).release()
    assert child.accountant.map(child.d_in) > 0.0


def test_split_zero_budget_in_child_context():
    context = dp.Context.compositor(
        data=[1, 2],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
    )

    child = context.query().compositor(split_evenly_over=2, d_out=0.0).release()
    assert child.remaining_privacy_loss() == [0.0, 0.0]
    with pytest.raises(ValueError, match="exceeds the requested privacy budget"):
        child.query().count().laplace(10.0).release()

    inherited = context.query().compositor(split_evenly_over=2).release()
    assert inherited.remaining_privacy_loss() == [0.25, 0.25]


def test_context_init_split_evenly_over():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=3),
        privacy_loss=dp.loss_of(epsilon=3),
        split_evenly_over=3,
        domain=dp.domain_of(list[int]),
    )

    dp_sum = context.query().clamp((1, 10)).sum().laplace(100.0)  # type: ignore
    print("dp_sum.release()", dp_sum.release())

    # this time the scale parameter is omitted, but it is resolved from the context
    print(
        "context.query().clamp((1, 10)).sum().laplace().release()",
        context.query().clamp((1, 10)).sum().laplace().release(),
    )  # type: ignore
    # where we're headed:
    # print("context.query().dp_sum((1, 10)).release()", context.query().dp_sum((1, 10)).release())


def test_context_zCDP():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=3.0, delta=1e-6),
        split_evenly_over=2,
    )

    dp_sum = context.query().clamp((1, 10)).sum().gaussian(100.0)  # type: ignore
    print("gaussian(100.0)", dp_sum.release())

    dp_sum = context.query().clamp((1, 10)).sum().gaussian()  # type: ignore
    print("gaussian()", dp_sum.release())


def test_middle_param():
    context = dp.Context.compositor(
        data=[1.0, 2.0, 3.0],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=3.0),
        split_evenly_over=1,
    )

    dp_sum = (
        context.query()
        .resize(constant=2.0)
        .impute_constant(0.0)
        .clamp((1.0, 10.0))
        .mean()
        .laplace(1.0)
    )
    # scale = (U - L) / n / ε
    # 1     = (10- 1) / n / 3
    # n     = 9 / 3
    # Due to float rounding, n = 3 results in slightly higher sensitivity,
    # so the lib picks n=4, which is large enough for the sensitivity to be small enough
    # for the query to satisfy ε=3
    dp_sum.param() == 4

    # a sample from Laplace(loc=6 / n, scale=1)
    assert isinstance(dp_sum.release(), float)


def test_query_resolves_transformations_when_allowed():
    space = dp.atom_domain(T=int), dp.absolute_distance(T=int)
    transform = dp.t.make_identity(*space)
    query = dp.Query(transform, dp.max_divergence(), d_in=1, d_out=1.0)

    with pytest.raises(ValueError, match="not yet a measurement"):
        query.resolve()
    assert query.resolve(allow_transformations=True) is transform
    assert query.resolve(allow_transformations=True)(10) == 10


def test_query():
    space = dp.atom_domain(T=int), dp.absolute_distance(T=int)
    query = dp.Query(space, dp.max_divergence(), d_in=1, d_out=1.0).laplace()

    with pytest.raises(
        ValueError, match="Cannot release query without data or context."
    ):
        query.release()

    assert isinstance(query.release(10), int)


def test_query_argument_binding():
    query = dp.Query(
        (dp.atom_domain(T=int), dp.absolute_distance(T=int)),
        dp.max_divergence(),
    )

    with pytest.raises(ValueError, match="resize is missing 2 parameter"):
        query.resize()
    with pytest.raises(TypeError, match="multiple values for argument"):
        query.resize(4, size=5, constant=0)
    with pytest.raises(TypeError, match="unexpected keyword argument"):
        query.resize(size=4, constant=0, unexpected=True)
    with pytest.raises(TypeError, match="too many positional arguments"):
        query.resize(4, 0, "SymmetricDistance", "extra")


def test_query_keyword_only_after_default():
    def make_keyword_only(input_domain, input_metric, default=1, *, required):
        return _make_measurement(
            input_domain,
            input_metric,
            dp.max_divergence(),
            lambda _: default + required,
            lambda _: 0.0,
        )

    dp.register(make_keyword_only)
    query = dp.Query(
        (dp.atom_domain(T=int), dp.absolute_distance(T=int)),
        dp.max_divergence(),
    )
    assert query.keyword_only()._chain(3)(10) == 4
    assert query.keyword_only(default=2)._chain(3)(10) == 5


@pytest.mark.parametrize(
    ("mechanism", "measure", "metric"),
    [
        ("laplace_threshold", dp.max_divergence, dp.l01inf_distance),
        ("gaussian_threshold", dp.zero_concentrated_divergence, dp.l02inf_distance),
    ],
)
@pytest.mark.parametrize("scale", [None, 1.0])
def test_query_threshold_budget(mechanism, measure, metric, scale):
    dp.enable_features("contrib")
    query = dp.Query(
        chain=(
            dp.map_domain(dp.atom_domain(T=str), dp.atom_domain(T=int)),
            metric(dp.absolute_distance(T=int)),
        ),
        output_measure=dp.approximate(measure()),
        d_in=(1, 1, 1),  # type: ignore[arg-type]
        d_out=(1.0, 1e-9),
    )
    kwargs = {"threshold": 2}
    if scale is not None:
        kwargs["scale"] = scale
    query = getattr(query, mechanism)(**kwargs)

    with pytest.raises(ValueError, match="exceeds the requested privacy budget"):
        query.resolve()
    with pytest.raises(ValueError, match="exceeds the requested privacy budget"):
        query.release(data={"secret": 1})


@pytest.mark.parametrize(
    ("mechanism", "measure", "metric"),
    [
        ("laplace_threshold", dp.max_divergence, dp.l01inf_distance),
        ("gaussian_threshold", dp.zero_concentrated_divergence, dp.l02inf_distance),
    ],
)
def test_query_threshold_feasible_budget(mechanism, measure, metric):
    dp.enable_features("contrib")
    query = dp.Query(
        chain=(
            dp.map_domain(dp.atom_domain(T=str), dp.atom_domain(T=int)),
            metric(dp.absolute_distance(T=int)),
        ),
        output_measure=dp.approximate(measure()),
        d_in=(1, 1, 1),  # type: ignore[arg-type]
        d_out=(2.0, 0.5),
    )
    measurement = getattr(query, mechanism)(threshold=2, scale=1.0).resolve()
    assert measurement.check((1, 1, 1), (2.0, 0.5))


def test_query_rejects_numpy_coercion():
    np = pytest.importorskip("numpy")
    query = dp.Query(
        (dp.vector_domain(dp.atom_domain(T=int)), dp.symmetric_distance()),
        dp.max_divergence(),
        d_in=1,
        d_out=1.0,
    )

    with pytest.raises(TypeError, match="Query is symbolic"):
        np.asarray(query)


def test_query_repr():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )
    assert (
        repr(context.query())
        == """Query(
    chain          = (VectorDomain(AtomDomain(T=i32)), SymmetricDistance()),
    output_measure = MaxDivergence,
    d_in           = 1,
    d_out          = 1.0,
    context        = Context(
        accountant = Measurement(
            input_domain   = VectorDomain(AtomDomain(T=i32)),
            input_metric   = SymmetricDistance(),
            output_measure = MaxDivergence),
        d_in       = 1,
        d_mids     = [1.0],
        d_out      = None))"""
    )


def test_subcontext_changes_metric():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
        domain=dp.vector_domain(dp.atom_domain(T=int)),
    )
    subcontext: dp.Context = (
        context.query().clamp((0, 1)).sum().compositor(split_evenly_over=1).release()
    )

    # This still corresponds to the top-level context:
    assert subcontext.accountant.input_domain == dp.vector_domain(dp.atom_domain(T=int))

    # TODO: Is there a good way to make this assertion through the public API?
    assert subcontext.query()._chain == (
        dp.atom_domain(T=dp.i32),
        dp.absolute_distance(dp.i32),
    )


def test_measure_cast():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
        domain=dp.vector_domain(dp.atom_domain(T=int)),
    )
    context.query().compositor(
        split_evenly_over=1
    )  # TODO: Exercise different output_measure params


def test_split_by_weights_ints():
    dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=3.0, delta=1e-6),
        split_by_weights=[1, 2],
        domain=dp.vector_domain(dp.atom_domain(T=int)),
    )


def test_split_by_weights_floats():
    dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=3.0, delta=1e-6),
        split_by_weights=[1.0, 2.0],
        domain=dp.vector_domain(dp.atom_domain(T=int)),
    )


def test_sc_query():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=3.0, delta=1e-6),
        split_by_weights=[1, 2],
        domain=dp.vector_domain(dp.atom_domain(T=int)),
    )

    # build a child sequential compositor, and then use it to release a laplace sum
    sub_context_1 = context.query().compositor(split_evenly_over=3).release()  # type: ignore[attr-defined]
    dp_sum_1 = sub_context_1.query().clamp((1, 10)).sum().laplace()
    print("laplace dp_sum", dp_sum_1.release())

    # build a child sequential compositor in zCDP, and then use it to release some gaussian queries
    sub_context_2 = (
        context.query()
        .compositor(  # type: ignore[attr-defined]
            split_evenly_over=2, output_measure=dp.zero_concentrated_divergence()
        )
        .release()
    )
    dp_sum_2 = sub_context_2.query().clamp((1, 10)).sum().gaussian()
    # with partials, fusing, and measure convention, would shorten to
    # dp_sum = sub_context_2.query().dp_sum((1, 10))
    print("gaussian dp_sum", dp_sum_2.release())

    dp_mean = (
        sub_context_2.query()
        .cast_default(float)
        .impute_constant(0.0)
        .clamp((1.0, 10.0))
        .resize(3, constant=5.0)
        .mean()
        .gaussian()
    )
    # with partials, fusing, and measure convention, would shorten to
    # dp_mean = sub_context.query().cast(float).dp_mean((1., 10.))
    print("gaussian dp_mean", dp_mean.release())


def test_rho_to_eps():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(rho=3.0),
        split_evenly_over=1,
    )

    dp_sum = context.query().clamp((1, 10)).sum().laplace()  # type: ignore

    print("dp_sum.release()", dp_sum.release())


def test_approx_to_approx_zCDP():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-6),
        split_evenly_over=1,
    )

    azcdp_measure = dp.approximate(dp.zero_concentrated_divergence())
    context_azcdp = (
        context.query().compositor(3, output_measure=azcdp_measure, alpha=0.3).release()
    )

    dom, met = context_azcdp.accountant.input_space
    # the important test is that the following is a valid query for an approx-zCDP compositor
    release = context_azcdp(
        _make_measurement(
            dom,
            met,
            azcdp_measure,
            lambda x: x,
            # remaining rho, and catastrophic delta
            lambda _: (0.006, 1e-6 * 0.3 / 3),
        )
    )

    assert release == [1, 2, 3]


def test_agg_input():
    context = dp.Context.compositor(
        data=0,
        privacy_unit=dp.unit_of(absolute=1),
        privacy_loss=dp.loss_of(rho=0.5, delta=0.0),
        split_evenly_over=1,
    )

    assert isinstance(context.query().gaussian().release(), int)


def test_rshift_multi_partial():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(l1=1),
        privacy_loss=dp.loss_of(epsilon=0.5),
        split_evenly_over=1,
    )
    with pytest.raises(ValueError, match="laplace is missing 1 parameter"):
        context.query().b_ary_tree(
            output_metric=dp.l1_distance(T=int), leaf_count=3
        ).laplace()


def test_transformation_release_error():
    privacy_unit = dp.unit_of(contributions=2)
    privacy_loss = dp.loss_of(epsilon=1.0)
    context = dp.Context.compositor(
        data=[1.0, 2.0, 3.0],
        privacy_unit=privacy_unit,
        privacy_loss=privacy_loss,
        domain=dp.vector_domain(dp.atom_domain(T=float, nan=False), size=3),
        split_evenly_over=1,
    )
    clamped = context.query().impute_constant(0.0)
    with pytest.raises(ValueError, match=r"Query is not yet a measurement"):
        clamped.release()


def test_register():

    def make_constant(input_domain, input_metric, constant):
        return _make_measurement(
            input_domain,
            input_metric,
            dp.max_divergence(),
            lambda _: constant,
            lambda _: 0.0,
        )

    dp.register(make_constant)
    # now call the constructor through the context API
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )
    assert context.query().constant("z").release() == "z"


def test_register_fail():
    with pytest.raises(ValueError, match="must start with 'make_',"):
        dp.register(lambda: 0)  # type: ignore[arg-type, return-value]

    with pytest.raises(ValueError, match="is already registered in the Context API"):
        dp.register(dp.t.make_sum)


def test_local_DP():
    context = dp.Context.compositor(
        data=True,
        privacy_unit=dp.unit_of(local=True),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
    )
    query = context.query().randomized_response_bool()

    assert query.param() == 0.6224593312018545
    assert isinstance(query.release(), bool)

    context = dp.Context.compositor(
        data="A",
        privacy_unit=dp.unit_of(local=True),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
    )
    query = context.query().randomized_response(["A", "B"])

    assert query.param() == 0.6224593312018545
    assert isinstance(query.release(), str)

    keyword_query = context.query().randomized_response(categories=["A", "B"])
    assert keyword_query.param() == query.param()
    assert isinstance(keyword_query.release(), str)


def test_filter_pure_dp():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )

    assert context.current_privacy_loss() == 0.0
    assert context.remaining_privacy_loss() == 1.0

    # query with fixed privacy loss
    query = context.query(epsilon=0.5).count().laplace()
    assert isinstance(query.release(), int)
    assert context.current_privacy_loss() == 0.5
    assert context.remaining_privacy_loss() == nextafter(0.5, -inf)

    # query with fixed measurement
    query = context.query().count().laplace(scale=2.0)
    assert isinstance(query.release(), int)
    assert context.current_privacy_loss() == 1.0
    assert context.remaining_privacy_loss() == 0.0

    # reject query because privacy budget is exhausted
    msg = "filter is now exhausted: pending privacy loss (1.5) would exceed privacy budget (1.0)"
    with pytest.raises(dp.OpenDPException, match=re.escape(msg)):
        context.query(epsilon=0.5).count().laplace().release()
    msg = "filter is exhausted: no more queries can be answered"
    with pytest.raises(dp.OpenDPException, match=re.escape(msg)):
        context.current_privacy_loss()


def test_filter_approx_dp():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-8),
    )

    assert context.current_privacy_loss() == (0.0, 0.0)
    assert context.remaining_privacy_loss() == (1.0, 1e-8)

    with pytest.raises(ValueError, match="Consider setting `delta=0.0` in your query"):
        context.query(epsilon=0.5)

    # query with fixed privacy loss
    query = context.query(epsilon=0.5, delta=0.0).count().laplace()
    assert isinstance(query.release(), int)
    assert context.current_privacy_loss() == (0.5, 0.0)
    assert context.remaining_privacy_loss() == (nextafter(0.5, -inf), 1e-8)


def test_odometer():
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=float("inf")),
    )
    assert context.current_privacy_loss() == 0.0

    # query with fixed privacy loss
    query = context.query(epsilon=0.5).count().laplace()
    assert isinstance(query.release(), int)
    assert context.current_privacy_loss() == 0.5

    # query with fixed measurement
    query = context.query().count().laplace(scale=2.0)
    assert isinstance(query.release(), int)
    assert context.current_privacy_loss() == 1.0

    with pytest.raises(ValueError, match="The privacy loss is unbounded"):
        context.remaining_privacy_loss()


def test_split_by_weights_with_integer_loss():
    dp.Context.compositor(
        data=[1, 2],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1),
        split_by_weights=[1, 2],
    )


@pytest.mark.parametrize(
    "privacy_loss, query_loss",
    [
        ({"epsilon": 0.1}, {"epsilon": 0.01}),
        ({"epsilon": 0.1, "delta": 1e-8}, {"epsilon": 0.01, "delta": 0.0}),
    ],
)
def test_filter_remaining_privacy_loss_is_conservative(privacy_loss, query_loss):
    context = dp.Context.compositor(
        data=[1, 2, 3],
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(**privacy_loss),
    )
    context.query(**query_loss).count().laplace().release()
    spent = context.current_privacy_loss()
    allowance = context.remaining_privacy_loss()

    from math import inf, nextafter

    if isinstance(allowance, tuple):
        assert allowance == (
            nextafter(privacy_loss["epsilon"] - spent[0], -inf),
            privacy_loss["delta"],  # zero delta expenditure should not reduce this
        )
    else:
        assert allowance == nextafter(privacy_loss["epsilon"] - spent, -inf)

    # The advertised remainder must pass the exact accounting relation.
    check = dp.c.make_adaptive_composition(
        context.accountant.input_domain,
        context.accountant.input_metric,
        context.accountant.output_measure,
        context.d_in,
        d_mids=[spent, allowance],
    )
    assert check.check(context.d_in, context.d_out)
    assert isinstance(
        context.query(
            epsilon=allowance[0] if isinstance(allowance, tuple) else allowance,
            **({"delta": allowance[1]} if isinstance(allowance, tuple) else {}),
        )
        .count()
        .laplace()
        .release(),
        int,
    )
