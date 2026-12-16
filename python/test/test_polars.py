import io
import pytest
import re
import warnings

from datetime import date, time, datetime

import opendp.prelude as dp
from opendp.extras.polars import Margin

from .helpers import ids

pl = pytest.importorskip("polars")
pl_testing = pytest.importorskip("polars.testing")


def test_polars_version():
    from opendp.mod import _EXPECTED_POLARS_VERSION

    assert pl.__version__ == _EXPECTED_POLARS_VERSION


def seed(schema):
    return pl.DataFrame(None, schema, orient="row").lazy()  # type: ignore[attr-defined]


def example_series():
    return [
        dp.series_domain("A", dp.option_domain(dp.atom_domain(T=dp.f64))),
        dp.series_domain("B", dp.atom_domain(T=dp.i32)),
        dp.series_domain("C", dp.option_domain(dp.atom_domain(T=dp.String))),
        dp.series_domain("D", dp.atom_domain(T=dp.i32)),
    ], [
        pl.Series("A", [1.0] * 50, dtype=pl.Float64),
        pl.Series("B", [1, 2, 3, 4, 5] * 10, dtype=pl.Int32),
        pl.Series("C", ["1"] * 49 + [None], dtype=pl.String),
        pl.Series("D", [2] * 50, dtype=pl.Int32),
    ]


def test_infer():
    series = pl.Series("A", [1] * 100)
    assert dp.RuntimeType.infer(series) == dp.Series
    assert dp.RuntimeType.infer(pl.DataFrame(series)) == dp.DataFrame
    assert dp.RuntimeType.infer(pl.LazyFrame(series)) == dp.LazyFrame
    assert dp.RuntimeType.infer(pl.col("A")) == dp.Expr


def example_lf(margin=None, **kwargs):
    domains, series = example_series()
    lf_domain, lf = dp.lazyframe_domain(domains), pl.LazyFrame(series)
    if margin is not None:
        margin = [col if isinstance(col, pl.Expr) else pl.col(col) for col in margin]
        lf_domain = dp.with_margin(lf_domain, Margin(by=margin, **kwargs))
    return lf_domain, lf


def test_expr_domain():
    series_domains, _ = example_series()

    by = [pl.col("A"), pl.col("B")]
    dp.wild_expr_domain(series_domains, dp.polars.Margin(by=by))
    dp.wild_expr_domain(series_domains, dp.polars.Margin(by=by, max_groups=10))
    dp.wild_expr_domain(series_domains, dp.polars.Margin(by=by, invariant="keys"))


def test_domains():
    example_lf(margin=["B"])
    example_lf(margin=["B"], invariant="keys", max_length=50)
    example_lf(
        margin=["B"],
        invariant="lengths",
        max_length=50,
        max_groups=3,
    )


# data loaders
@pytest.mark.parametrize(
    "domain,series",
    list(zip(*example_series())),
    ids=ids,
)
def test_series_ffi(domain, series):
    """ensure that series can be passed to/from Rust"""

    t_ident = (domain, dp.symmetric_distance()) >> dp.t.then_identity()
    pl_testing.assert_series_equal(t_ident(series), series)


def test_lazyframe_ffi():
    """ensure that lazyframes can be passed to/from Rust"""
    lf_domain, lf = example_lf()
    t_ident = (lf_domain, dp.symmetric_distance()) >> dp.t.then_identity()

    pl_testing.assert_frame_equal(t_ident(lf).collect(), lf.collect())


@pytest.mark.parametrize("dtype, atom_type", [(pl.UInt8, dp.u8), (pl.UInt16, dp.u16)])
@pytest.mark.parametrize("nullable", [False, True])
def test_small_unsigned_series_ffi(dtype, atom_type, nullable):
    element_domain = dp.atom_domain(T=atom_type)
    if nullable:
        element_domain = dp.option_domain(element_domain)
    domain = dp.series_domain("A", element_domain)
    values = [1, None] if nullable else [1, 2]
    series = pl.Series("A", values, dtype=dtype)

    t_ident = (domain, dp.symmetric_distance()) >> dp.t.then_identity()
    pl_testing.assert_series_equal(t_ident(series), series)


@pytest.mark.parametrize(
    "measure",
    [dp.max_divergence(), dp.zero_concentrated_divergence()],
    ids=ids,
)
def test_private_lazyframe_explicit_sum(measure):
    lf_domain, lf = example_lf(
        margin=["B"],
        invariant="keys",
        max_length=50,
        max_groups=10,
    )

    expr = pl.col("A").fill_nan(0.0).fill_null(0.0).clip(0.0, 1.0).sum().dp.noise(0.0)
    plan = seed(lf.collect_schema()).group_by("B").agg(expr)
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), measure, plan, 0.0
    )

    df_exp = pl.DataFrame(
        [
            pl.Series("B", list(range(1, 6)), dtype=pl.Int32),
            pl.Series("A", [10.0] * 5),
        ]
    )
    df_act = m_lf(lf).collect()
    pl_testing.assert_frame_equal(df_act.sort("B"), df_exp)


@pytest.mark.parametrize(
    "measure",
    [dp.max_divergence(), dp.zero_concentrated_divergence()],
    ids=ids,
)
def test_private_lazyframe_sum(measure):
    lf_domain, lf = example_lf(
        margin=["B"],
        invariant="keys",
        max_length=50,
        max_groups=10,
    )
    expr = pl.col("A").dp.sum((1.0, 2.0), scale=0.0)
    plan = seed(lf.collect_schema()).group_by("B").agg(expr)
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), measure, plan, 0.0
    )

    expect = pl.DataFrame(
        [
            pl.Series("B", [1, 2, 3, 4, 5], dtype=pl.Int32),
            pl.Series("A", [10.0] * 5, dtype=pl.Float64),
        ]
    )
    pl_testing.assert_frame_equal(m_lf(lf).collect().sort("B"), expect)


@pytest.mark.parametrize(
    "measure",
    [dp.max_divergence(), dp.zero_concentrated_divergence()],
    ids=ids,
)
def test_private_lazyframe_mean(measure):
    lf_domain, lf = example_lf(
        margin=["B"],
        invariant="lengths",
        max_length=50,
        max_groups=10,
    )

    expr = pl.col("A").dp.mean((1.0, 2.0), scale=0.0)
    plan = seed(lf.collect_schema()).group_by("B").agg(expr)
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), measure, plan, 1.0
    )

    expect = pl.DataFrame(
        [
            pl.Series("B", [1, 2, 3, 4, 5], dtype=pl.Int32),
            pl.Series("A", [1.0] * 5, dtype=pl.Float64),
        ]
    )
    pl_testing.assert_frame_equal(m_lf(lf).collect().sort("B"), expect)


@pytest.mark.parametrize("aggregation", ["sum", "mean"])
@pytest.mark.parametrize(
    "dtype, atom_type, bounds, expected, value",
    [
        (pl.Int32, dp.i32, (1_200_000_000, 1_600_000_000), 1_400_000_000, None),
        (pl.Int32, dp.i32, (-1_600_000_001, -1_200_000_000), -1_400_000_000, None),
        (pl.Int64, dp.i64, (-9, 4), -2, None),
        (pl.UInt32, dp.u32, (3_000_000_000, 3_400_000_000), 3_200_000_000, None),
        (pl.Float32, dp.f32, (1.0, 2.0), 1.5, float("nan")),
        (pl.Float64, dp.f64, (1.0, 2.0), 1.5, None),
    ],
)
def test_private_lazyframe_midpoint(
    aggregation, dtype, atom_type, bounds, expected, value
):
    lf = pl.LazyFrame({"A": pl.Series([value], dtype=dtype)})
    domain = dp.with_margin(
        dp.lazyframe_domain(
            [
                dp.series_domain("A", dp.option_domain(dp.atom_domain(T=atom_type))),
            ]
        ),
        Margin(invariant="lengths", max_length=1),
    )
    expr = getattr(pl.col("A").dp, aggregation)(bounds, scale=0.0)
    plan = seed(lf.collect_schema()).select(expr)
    measurement = dp.m.make_private_lazyframe(
        domain, dp.symmetric_distance(), dp.max_divergence(), plan, 1.0
    )

    assert measurement(lf).collect().item() == expected


def test_cast():
    lf_domain, lf = example_lf()
    m_lf = dp.t.make_stable_lazyframe(
        lf_domain,
        dp.symmetric_distance(),
        lf.select(pl.col("A").cast(int)),
    )

    assert m_lf(lf).collect()["A"].dtype == pl.Int64


def test_stable_expr():
    domain = dp.wild_expr_domain([dp.series_domain("A", dp.atom_domain(T=float))])
    dp.t.make_stable_expr(domain, dp.frame_distance(dp.symmetric_distance()), "A")


def test_private_expr():
    m_len = dp.m.make_private_expr(
        dp.wild_expr_domain([], dp.polars.Margin(by=[])),
        dp.l01inf_distance(dp.symmetric_distance()),
        dp.max_divergence(),
        dp.len(scale=1.0, signed=True),
    )
    e_plan = m_len(pl.LazyFrame(dict()))

    pl_testing.assert_frame_equal(e_plan.plan, pl.LazyFrame(dict()))

    assert re.match("len().*:noise_plugin()", str(e_plan.expr))
    assert re.match("0.*:noise_plugin()", str(e_plan.fill))


def test_private_lazyframe_median():
    lf_domain, lf = example_lf(margin=["D"], invariant="keys", max_length=50)
    candidates = list(range(1, 6))
    expr = pl.col("B").dp.median(candidates, 1.0)
    plan = seed(lf.collect_schema()).group_by("D").agg(expr)
    m_lf = dp.m.make_private_lazyframe(
        lf_domain,
        dp.symmetric_distance(),
        dp.max_divergence(),
        plan,
        0.0,
    )
    expect = pl.DataFrame(
        [pl.Series("D", [2], dtype=pl.Int32), pl.Series("B", [3], dtype=pl.Int32)]
    )

    pl_testing.assert_frame_equal(m_lf(lf).collect(), expect)


@pytest.mark.parametrize(
    "dtype,atom_type",
    [(pl.Int64, dp.i64), (pl.UInt64, dp.u64)],
)
@pytest.mark.parametrize("with_null", [False, True])
def test_private_lazyframe_quantile_integer_precision(dtype, atom_type, with_null):
    # Above 2**53, an f64 midpoint in fill_null rounds the private values.
    value = 2**53 + 1
    candidates = [value - 1, value + 1]
    values = [value, None] if with_null else [value]
    lf = pl.LazyFrame({"A": pl.Series("A", values, dtype=dtype)})

    atom_domain = dp.atom_domain(T=atom_type)
    series_domain = dp.series_domain(
        "A", dp.option_domain(atom_domain) if with_null else atom_domain
    )
    lf_domain = dp.with_margin(
        dp.lazyframe_domain([series_domain]),
        Margin(max_length=len(values), invariant="keys"),
    )

    query = seed(lf.collect_schema()).select(
        pl.col("A").dp.quantile(0.5, candidates, scale=1.0)
    )
    measurement = dp.m.make_private_lazyframe(
        lf_domain,
        dp.symmetric_distance(),
        dp.max_divergence(),
        query,
        global_scale=0.0,
    )
    # Both endpoints tie without nulls; at zero noise, ties select the last.
    # With a null, filling with the upper-middle candidate also selects last.
    assert measurement(lf).collect()["A"][0] == candidates[1]


def test_private_lazyframe_quantile_float32_candidate_rounding():
    lf = pl.LazyFrame({"A": pl.Series("A", [0.2] * 5, dtype=pl.Float32)})
    lf_domain = dp.with_margin(
        dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T=dp.f32))]),
        Margin(max_length=5, invariant="keys"),
    )
    query = seed(lf.collect_schema()).select(
        pl.col("A").dp.quantile(0.5, [0.1, 0.2, 0.3], scale=1.0)
    )
    measurement = dp.m.make_private_lazyframe(
        lf_domain,
        dp.symmetric_distance(),
        dp.max_divergence(),
        query,
        global_scale=0.0,
    )
    result = measurement(lf).collect()["A"]
    assert result.dtype == pl.Float32
    assert result[0] == pl.Series([0.2], dtype=pl.Float32)[0]


@pytest.mark.parametrize(
    "candidates,valid",
    [
        ([1.0, 2.0], True),  # Exact Float64 -> Int64
        ([1.1, 2.9], False),  # Fractional candidates cannot be represented
    ],
)
def test_private_lazyframe_quantile_candidate_coercion(candidates, valid):
    lf = pl.LazyFrame({"A": pl.Series("A", [1, 1, 1, 2, 2, 2, 5, 5], dtype=pl.Int64)})
    lf_domain = dp.with_margin(
        dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T=dp.i64))]),
        Margin(max_length=8, invariant="keys"),
    )
    query = seed(lf.collect_schema()).select(
        pl.col("A").dp.quantile(0.5, candidates, scale=1.0)
    )

    def make_measurement():
        return dp.m.make_private_lazyframe(
            lf_domain,
            dp.symmetric_distance(),
            dp.max_divergence(),
            query,
            global_scale=0.0,
        )

    if valid:
        result = make_measurement()(lf).collect()
        assert result["A"].dtype == pl.Int64
        assert result["A"][0] == 2
    else:
        with pytest.raises(dp.OpenDPException, match="represented exactly"):
            make_measurement()


@pytest.mark.parametrize(
    "measure",
    [dp.max_divergence(), dp.zero_concentrated_divergence()],
    ids=ids,
)
@pytest.mark.parametrize(
    "signed", [True, False], ids=["AllowsNegative", "NegativeIgnored"]
)
def test_filter(measure, signed):
    """ensure that expr domain's carrier type can be passed to/from Rust"""
    lf_domain, lf = example_lf(margin=[], invariant="keys", max_length=50)

    plan = lf.filter(pl.col("B") < 2).select(dp.len(scale=0.0, signed=signed))

    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), measure, plan
    )

    expected = pl.DataFrame(
        [pl.Series("len", [10], dtype=pl.Int64 if signed else pl.UInt32)]
    )

    pl_testing.assert_frame_equal(m_lf(lf).collect(), expected)


@pytest.mark.parametrize(
    "signed_kwargs",
    [{}, {"signed": None}, {"signed": False}, {"signed": True}],
    ids=["omitted", "none", "unsigned", "signed"],
)
def test_signed_counting_queries(signed_kwargs):
    """Zero-noise dtype and value check for all five counting query APIs."""
    dp.enable_features("contrib")

    lf = pl.LazyFrame({"A": [1, 2, None, 2]})
    lf_domain = dp.lazyframe_domain(
        [dp.series_domain("A", dp.option_domain(dp.atom_domain(T="i64")))]
    )
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        plan = lf.select(
            [
                dp.len(scale=0.0, **signed_kwargs).alias("frame_len"),
                pl.col.A.dp.len(scale=0.0, **signed_kwargs).alias("expr_len"),
                pl.col.A.dp.count(scale=0.0, **signed_kwargs).alias("count"),
                pl.col.A.dp.null_count(scale=0.0, **signed_kwargs).alias("null_count"),
                pl.col.A.dp.n_unique(scale=0.0, **signed_kwargs).alias("n_unique"),
            ]
        )
    if signed_kwargs.get("signed") is None:
        assert len(caught) == 5
        for warning in caught:
            assert warning.category is FutureWarning
            assert "default value is now signed=True" in str(warning.message)
            assert warning.filename == __file__
    else:
        assert not caught
    measurement = dp.m.make_private_lazyframe(
        lf_domain,
        dp.symmetric_distance(),
        dp.max_divergence(),
        plan,
        0.0,
    )
    result = measurement(lf).collect()

    dtype = pl.UInt32 if signed_kwargs.get("signed") == False else pl.Int64
    expected = pl.DataFrame(
        {
            "frame_len": pl.Series([4], dtype=dtype),
            "expr_len": pl.Series([4], dtype=dtype),
            "count": pl.Series([3], dtype=dtype),
            "null_count": pl.Series([1], dtype=dtype),
            "n_unique": pl.Series([3], dtype=dtype),
        }
    )
    pl_testing.assert_frame_equal(result, expected)


@pytest.mark.parametrize(
    ("dtype", "T", "values", "bounds", "expected"),
    [
        ("UInt32", dp.u32, [1, 2], (0, 2), 3),
        ("UInt64", dp.u64, [2**63 - 1, 1], (0, 2**63 - 1), 2**63),
    ],
)
def test_unsigned_sum(dtype, T, values, bounds, expected):
    """Signed counting defaults do not change unsigned sums or clip them to Int64."""
    dp.enable_features("contrib")

    lf = pl.LazyFrame({"A": pl.Series(values, dtype=getattr(pl, dtype))})
    lf_domain = dp.with_margin(
        dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T=T))]),
        dp.polars.Margin(max_length=len(values)),
    )
    plan = lf.select(pl.col("A").dp.sum(bounds, scale=0.0))
    measurement = dp.m.make_private_lazyframe(
        lf_domain,
        dp.symmetric_distance(),
        dp.max_divergence(),
        plan,
        0.0,
    )
    result = measurement(lf).collect()

    assert result.schema["A"] == getattr(pl, dtype)
    assert result["A"][0] == expected


@pytest.mark.parametrize("signed", [1, 0, "True", [], object()])
def test_signed_counting_rejects_non_bool(signed):
    for query in (
        dp.len,
        pl.col.A.dp.len,
        pl.col.A.dp.count,
        pl.col.A.dp.null_count,
        pl.col.A.dp.n_unique,
    ):
        with pytest.raises(TypeError, match="signed must be a bool or None"):
            query(scale=0.0, signed=signed)


def test_onceframe_multi_collect():
    import copy

    lf_domain, lf = example_lf()
    plan = seed(lf.collect_schema()).select(dp.len(0.0, signed=True))
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan
    )

    of = m_lf(lf)
    alias = copy.copy(of)
    assert alias is not of
    of.collect()
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        alias.collect()
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        of.collect()
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        of.lazy()


def test_onceframe_collect_without_hbc(monkeypatch):
    import opendp.mod as mod

    monkeypatch.setattr(
        mod, "GLOBAL_FEATURES", mod.GLOBAL_FEATURES - {"honest-but-curious"}
    )
    lf_domain, lf = example_lf()
    plan = seed(lf.collect_schema()).select(dp.len(0.0, signed=True))
    measurement = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan
    )
    onceframe = measurement(lf)
    with pytest.raises(dp.OpenDPException, match="honest-but-curious"):
        onceframe.lazy()
    assert onceframe.collect()["len"][0] == 50

    taken = measurement(lf)
    assert isinstance(taken._take_lazy(), pl.LazyFrame)
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        taken._take_lazy()
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        taken.collect()


@pytest.mark.parametrize("failure", ["collect", "shuffle"])
def test_onceframe_failed_collect_exhausts(monkeypatch, failure):
    lf_domain, lf = example_lf()
    plan = seed(lf.collect_schema()).select(dp.len(0.0, signed=True))
    measurement = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan
    )
    onceframe = measurement(lf)

    def fail(*args, **kwargs):
        raise ValueError(f"{failure} failed")

    if failure == "collect":
        monkeypatch.setattr(pl.LazyFrame, "collect", fail)
    else:
        import opendp._data as data

        monkeypatch.setattr(data, "_shuffle_dataframe", fail)

    with pytest.raises(ValueError, match=f"{failure} failed"):
        onceframe.collect()
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        onceframe.collect()
    with pytest.raises(dp.OpenDPException, match="OnceFrame has been exhausted"):
        onceframe._take_lazy()


@pytest.mark.parametrize("height", [0, 1, 10])
def test_onceframe_shuffle(monkeypatch, height):
    from opendp.extras.polars import OnceFrame

    expected = pl.DataFrame({"A": range(height)})
    monkeypatch.setattr(OnceFrame, "_take_lazy", lambda _: expected.lazy())
    import opendp._data as data

    original_shuffle = data._shuffle_dataframe
    calls = []

    def shuffle(frame):
        calls.append(frame.height)
        return original_shuffle(frame)

    monkeypatch.setattr(data, "_shuffle_dataframe", shuffle)
    result = OnceFrame(object()).collect()
    assert calls == [height]
    pl_testing.assert_frame_equal(result.sort("A"), expected)


def test_onceframe_shuffle_preserves_enum(monkeypatch):
    from opendp.extras.polars import OnceFrame

    enum_dtype = pl.Enum(["A", "B", "C"])
    expected = pl.DataFrame(
        {
            "id": [0, 1, 2, 3],
            "category": pl.Series("category", ["B", "A", None, "B"], dtype=enum_dtype),
        }
    )
    monkeypatch.setattr(OnceFrame, "_take_lazy", lambda _: expected.lazy())

    result = OnceFrame(object()).collect()
    assert result.schema == expected.schema
    pl_testing.assert_frame_equal(result.sort("id"), expected)


def test_lazyframe_membership_unsupported():
    domain, frame = example_lf()
    with pytest.raises(dp.OpenDPException, match="membership is unsupported"):
        domain.member(frame)


def test_onceframe_lazy():

    lf_domain, lf = example_lf()
    plan = seed(lf.collect_schema()).select(dp.len(0.0, signed=True))
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan
    )

    of = m_lf(lf)
    assert isinstance(of.lazy(), pl.LazyFrame)


@pytest.mark.parametrize(
    "measure",
    [dp.max_divergence(), dp.zero_concentrated_divergence()],
    ids=ids,
)
def test_mechanisms(measure):
    lf_domain, lf = example_lf()

    expr = pl.len().dp.noise(0.0)

    plan = seed(lf.collect_schema()).select(expr)
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), measure, plan, 0.0
    )

    expect = pl.DataFrame([pl.Series("len", [50], dtype=pl.UInt32)])
    pl_testing.assert_frame_equal(m_lf(lf).collect(), expect)


def test_polars_context():

    lf = pl.LazyFrame(
        {"A": [1, 2, 3, 4], "B": ["x", "x", "y", None]},
        schema={"A": pl.Int32, "B": pl.String},
    )

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
        margins=[
            dp.polars.Margin(max_length=5),
            dp.polars.Margin(by=["B"], invariant="keys"),
        ],
    )

    (
        context.query()
        .with_columns(pl.col("B").is_null().alias("B_nulls"))
        .filter(pl.col("B_nulls"))
        .select(pl.col("A").dp.sum((0, 3)))
        .release()
        .collect()
    )

    (
        context.query()
        .group_by("B")
        .agg(dp.len(signed=True), pl.col("A").dp.sum((0, 3)))
        .release()
        .collect()
    )


def test_polars_describe():

    lf = pl.LazyFrame(schema={"A": pl.Int32, "B": pl.String})

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=2,
        margins=[
            dp.polars.Margin(by=["B"], invariant="keys", max_length=5),
        ],
    )

    expected = pl.DataFrame(
        {
            "column": ["len", "A", "B"],
            "aggregate": ["Frame Length", "Sum", "Sum"],
            "distribution": ["Integer Laplace", "Integer Laplace", "Integer Laplace"],
            # * sensitivity of the count is 1 (adding/removing one row changes the count by at most one),
            # * sensitivity of each sum is 3 (adding/removing one row with value as big as three...)
            # Therefore the noise scale of the sum query should be 3x greater
            # in order to consume the same amount of budget as the count.
            "scale": [6.0, 18.0, 18.0],
        }
    )

    summer = pl.col("A").dp.sum((0, 3))

    query = (
        context.query()
        .group_by("B")
        .agg(dp.len(signed=True), summer, summer.alias("B"))
    )

    actual = query.summarize()
    pl_testing.assert_frame_equal(expected, actual)

    accuracy = [
        dp.discrete_laplacian_scale_to_accuracy(6.0, 0.05),
        dp.discrete_laplacian_scale_to_accuracy(18.0, 0.05),
        dp.discrete_laplacian_scale_to_accuracy(18.0, 0.05),
    ]
    expected = expected.hstack([pl.Series("accuracy", accuracy)])
    actual = query.summarize(alpha=0.05)
    pl_testing.assert_frame_equal(expected, actual)


def test_polars_accuracy_threshold():

    context = dp.Context.compositor(
        data=pl.LazyFrame(schema={"A": pl.Int32, "B": pl.String}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=2,
        margins=[
            dp.polars.Margin(by=["B"], max_length=5),
        ],
    )

    expected = pl.DataFrame(
        {
            "column": ["len", "A"],
            "aggregate": ["Frame Length", "Sum"],
            "distribution": ["Integer Laplace", "Integer Laplace"],
            "scale": [4.000000000000001, 12.000000000000004],
            "threshold": [65, None],
        },
        schema_overrides={"threshold": pl.UInt32},
    )

    query = (
        context.query()
        .group_by("B")
        .agg(dp.len(signed=True), pl.col("A").dp.sum((0, 3)))
    )

    actual = query.summarize()
    pl_testing.assert_frame_equal(expected, actual)


def test_polars_non_wrapping():

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": ["x", "x", "y", None]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )
    # only calls that return a LazyFrame or LazyGroupBy are wrapped
    assert context.query().explain() == 'DF ["A"]; PROJECT */1 COLUMNS'
    assert context.query().collect_schema() == {"A": pl.String}

    # for coverage: attribute access works properly
    context.query()._ldf

    # serialize/deserialize roundtrip
    query = context.query().select(dp.len(signed=True))
    serde_plan = pl.LazyFrame.deserialize(io.BytesIO(query.serialize()))  # type: ignore
    assert query.serialize() == serde_plan.serialize()


def test_polars_collect_early():

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": ["x", "x", "y", None]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )

    # catch the user trying to collect before release
    with pytest.raises(ValueError):
        context.query().collect()

    with pytest.raises(ValueError):
        context.query().describe()


def test_polars_threshold_epsilon():

    lf = pl.LazyFrame(
        {"A": [1] * 1000, "B": ["x"] * 500 + ["y"] * 500},
        schema={"A": pl.Int32, "B": pl.String},
    )

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=2,
        margins=[
            dp.polars.Margin(by=["A"], invariant="keys"),
        ],
    )

    actual = context.query().group_by("A").agg(dp.len(signed=True)).summarize()

    expected = pl.DataFrame(
        {
            "column": ["len"],
            "aggregate": ["Frame Length"],
            "distribution": ["Integer Laplace"],
            "scale": [2.0],
        }
    )

    # check that no threshold is set when keys are known
    pl_testing.assert_frame_equal(actual, expected)

    # check that query runs.
    print('output should be two columns ("A" and "len") with one row (1, ~1000)')
    print(context.query().group_by("A").agg(dp.len(signed=True)).release().collect())

    actual = context.query().group_by("B").agg(dp.len(signed=True)).summarize()

    expected = pl.DataFrame(
        {
            "column": ["len"],
            "aggregate": ["Frame Length"],
            "distribution": ["Integer Laplace"],
            "scale": [2.0],
            "threshold": [33],
        },
        schema_overrides={"threshold": pl.UInt32},
    )

    # threshold should work out to 33
    pl_testing.assert_frame_equal(actual, expected)

    # check that query runs.
    print('output should be two columns ("B" and "len") with two rows (1, ~500) each')
    print(context.query().group_by("B").agg(dp.len(signed=True)).release().collect())


def test_polars_threshold_rho():

    lf = pl.LazyFrame(
        {"A": [1] * 1000, "B": ["x"] * 500 + ["y"] * 500},
        schema={"A": pl.Int32, "B": pl.String},
    )

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(rho=0.5, delta=1e-7),
        split_evenly_over=2,
    )

    query = context.query().group_by("B").agg(dp.len(signed=True))

    actual = query.summarize()
    expected = pl.DataFrame(
        {
            "column": ["len"],
            "aggregate": ["Frame Length"],
            "distribution": ["Integer Gaussian"],
            # rho = .5, split over two queries, so rho_0 = 0.25.
            # gaussian formula is rho_0 = (d_in / scale)^2 / 2, now solve for scale:
            # scale = 1 / sqrt(2 * rho_0) = sqrt(2) ~= 1.414
            "scale": [1.4142135623730954],
            # probability of a partition with a unique individual being present in outcome must be at most 1e-7
            # since d_in = 1, only at most one partition may change
            # (when d_in is greater, then must consider union bound over up to L0 partitions)
            #
            # probability of returning an unstable partition
            # is the probability that noise added to the count in the unstable partition exceeds the threshold
            # therefore we must limit probability of sampling noise values greater than t to at most delta
            #
            # mass of discrete gaussian tail greater than t is bounded above by mass of continuous gaussian tail gte t
            # mass of continuous gaussian tail gte t is:
            # erfc(t / scale / sqrt(2)) / 2
            #
            # if you let t = 7, then mass is 3.7e-7 (too heavy by a factor of ~3.7)
            # if you let t = 8, then mass is 7.7e-9 (sufficiently unlikely enough)
            #
            # noise added to a true count d_in of 1 results in a threshold of 9
            "threshold": [9],
        },
        schema_overrides={"threshold": pl.UInt32},
    )

    # threshold should work out to 9
    pl_testing.assert_frame_equal(actual, expected)

    # check that query runs.
    print('output should be two columns ("B" and "len") with two rows (1, ~500) each')
    release = query.release().collect()
    assert release.columns == ["B", "len"]
    assert len(release) == 2


def test_polars_grouped_quantile_max_groups_contribution_bound():
    # Regression test for https://github.com/opendp/opendp/issues/2640
    # A loose explicit max_groups should not dominate a tighter total contribution bound.

    counts = {"first year": 485, "sophomore": 361, "junior": 85, "senior": 67}
    rows = []
    for group, n in counts.items():
        for i in range(n):
            rows.append(
                {
                    "class_year_str": group,
                    "grade": [50, 60, 70, 80, 90, 100][i % 6],
                }
            )

    lf = pl.DataFrame(rows).lazy()

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=10),
        privacy_loss=dp.loss_of(epsilon=50.0, delta=1e-7),
        split_by_weights=[1],
        margins=[
            dp.polars.Margin(
                by=["class_year_str"],
                max_length=10_000,
                max_groups=100,
            )
        ],
    )

    query = (
        context.query()
        .group_by(["class_year_str"])
        .agg(
            dp.len(signed=True),
            pl.col("grade").dp.quantile(0.5, [50, 60, 70, 80, 90, 100]),
        )
    )

    expected = pl.DataFrame(
        {
            "column": ["len", "grade"],
            "aggregate": ["Frame Length", "0.5-Quantile"],
            "distribution": ["Integer Laplace", "ExponentialMin"],
            "scale": [4.2, 4.2],
            "threshold": [84, None],
        },
        schema_overrides={"threshold": pl.UInt32},
    )

    pl_testing.assert_frame_equal(query.summarize(), expected)

    release = query.release().collect()
    assert release.columns == ["class_year_str", "len", "grade"]
    assert set(["first year", "sophomore"]).issubset(release["class_year_str"])


def test_pickle_bomb():

    from polars._utils.parse import parse_into_list_of_expressions  # type: ignore[import-not-found]
    from polars._utils.wrap import wrap_expr  # type: ignore[import-not-found]
    from opendp._lib import lib_path
    import io
    import pickle

    # modified from https://intoli.com/blog/dangerous-pickles/
    poison_binary = b"c__builtin__\neval\n(V1 / 0\ntR."

    # poison_binary raises a ZeroDivisionError if it is ever unpickled
    with pytest.raises(ZeroDivisionError):
        pickle.loads(poison_binary)

    # craft an expression that contains a poisoned pickle binary

    py_exprs = parse_into_list_of_expressions(
        (pl.len(), pl.lit("Laplace"), pl.lit(0.7))
    )

    # Replicates parts of register_plugin_function from Polars,
    # to allow injection of the specially-crafted pickle binary
    bomb_expr = wrap_expr(
        pl.polars.register_plugin_function(
            plugin_path=str(lib_path),
            function_name="noise",
            args=py_exprs,
            kwargs=poison_binary,
            is_elementwise=True,
            input_wildcard_expansion=False,
            returns_scalar=False,
            cast_to_supertype=False,
            pass_name_to_apply=False,
            changes_length=False,
        )
    )

    # craft a lazyframe that contains a poisoned pickle binary
    lf_domain, lf = example_lf()
    bomb_lf = lf.select(bomb_expr)

    # ensure that ser/de round-trip of expression does not trigger pickle
    ser_expr = bomb_expr.meta.serialize()
    pl.Expr.deserialize(io.BytesIO(ser_expr))

    # ensure that ser/de round-trip of lazyframe does not trigger pickle
    ser_lf = bomb_lf.serialize()
    pl.LazyFrame.deserialize(io.BytesIO(ser_lf))

    # OpenDP explicitly rejects any pickled data it finds
    err_msg_re = "OpenDP does not allow pickled keyword arguments as they may enable remote code execution."
    with pytest.raises(dp.OpenDPException, match=err_msg_re):
        dp.m.make_private_expr(
            dp.wild_expr_domain(example_series()[0], dp.polars.Margin(by=[])),
            dp.l01inf_distance(dp.symmetric_distance()),
            dp.max_divergence(),
            bomb_expr,
        )

    with pytest.raises(dp.OpenDPException, match=err_msg_re):
        dp.m.make_private_lazyframe(
            lf_domain,
            dp.symmetric_distance(),
            dp.max_divergence(),
            bomb_lf,
        )


def test_execute_shim():

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [1]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )
    plan = context.query(epsilon=1.0).select(dp.len(signed=True)).polars_plan

    with pytest.raises(
        pl.exceptions.ComputeError, match="OpenDP expressions must be passed through"
    ):
        plan.collect()  # type: ignore[union-attr]


def test_cut():

    data = pl.LazyFrame({"x": [0.4, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]})
    by = [pl.col("x").cut([1.0, 2.0, 3.0]).to_physical()]
    with warnings.catch_warnings():
        context = dp.Context.compositor(
            data=data,
            privacy_unit=dp.unit_of(contributions=1),
            privacy_loss=dp.loss_of(epsilon=10000.0),
            split_evenly_over=1,
        )
    # Use public keys in the stabilized Enum encoding.
    keys = pl.DataFrame({"x": [0, 1, 2, 3]}, schema={"x": pl.UInt8})
    actual = (
        context.query()
        .group_by(*by)
        .agg(dp.len(signed=True))
        .with_keys(keys)
        .release()
        .collect()
        .sort("x")
    )
    expected = pl.DataFrame(
        {"x": [0, 1, 2, 3], "len": [2, 2, 2, 1]},
        schema={"x": pl.UInt8, "len": pl.Int64},
    )

    pl_testing.assert_frame_equal(actual, expected)


def test_cut_nan_count_is_not_free():
    # #2939: NaN is a non-null float, but cut maps it to null.
    # Fixed row count therefore does not fix the count of non-null bins.
    dp.enable_features("contrib")
    frame = pl.LazyFrame({"x": [float("nan")] + [1.0] * 15})
    neighbor = pl.LazyFrame({"x": [1.0] * 16})
    domain = dp.with_margin(
        dp.lazyframe_domain(
            [dp.series_domain("x", dp.option_domain(dp.atom_domain(T=float)))]
        ),
        dp.polars.Margin(max_length=16, invariant="lengths"),
    )
    count = pl.col("x").fill_null(0.0).cut([1.5]).count()
    assert frame.select(count).collect().item() == 15
    assert neighbor.select(count).collect().item() == 16

    measurement = dp.m.make_private_lazyframe(
        domain,
        dp.frame_distance(dp.symmetric_distance()),
        dp.max_divergence(),
        frame.select(count.dp.noise()),
        global_scale=1.0,
    )
    assert measurement.map([dp.polars.Bound(per_group=2)]) > 0.0


def test_cut_direct_enum_group_by():
    by = pl.col("x").cut([1.0], labels=["low", "high"])
    data = pl.LazyFrame({"x": [2.0, 0.5, 0.5]})
    context = dp.Context.compositor(
        data=data,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=10000.0),
        split_evenly_over=1,
    )
    keys = pl.DataFrame({"x": ["low", "high"]}, schema={"x": pl.Enum(["low", "high"])})
    actual = (
        context.query()
        .group_by(by)
        .agg(dp.len(signed=True))
        .with_keys(keys)
        .release()
        .collect()
        .with_columns(pl.col("x").cast(pl.String))
        .sort("x")
    )
    pl_testing.assert_frame_equal(
        actual, pl.DataFrame({"x": ["high", "low"], "len": [1, 2]})
    )


def test_cut_truncation_bounds():
    by = pl.col("x").cut([1.0], labels=["low", "high"])
    context = dp.Context.compositor(
        data=pl.LazyFrame({"id": [1, 1, 1], "x": [2.0, 0.5, 0.5]}),
        privacy_unit=dp.unit_of(contributions=1, identifier="id"),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )
    keys = pl.DataFrame({"x": ["low", "high"]}, schema={"x": pl.Enum(["low", "high"])})
    query = (
        context.query()
        .truncate_per_group(1, by=[by])
        .truncate_num_groups(2, by=[by], keep="sample")
        .group_by(by)
        .agg(dp.len(signed=True))
        .with_keys(keys)
    )
    assert query.summarize()["scale"][0] == pytest.approx(2.0)


@pytest.mark.xfail(raises=AssertionError)
def test_csv_bad_encoding_loading():
    # See https://github.com/opendp/opendp/issues/1976
    # If a CSV is misencoded, Polars loads an empty dataframe.
    # Since we tell users not to look at their data,
    # we may want to try harder to load the csv,
    # or give more information on failure.
    import tempfile

    name = "André"
    name_b = name.encode("iso-8859-1")  # Polars only handles 'utf-8'.

    with tempfile.NamedTemporaryFile(delete=False) as fp:
        # By default, would delete file on "close()";
        # With "delete=False", clean up when exiting "with" instead.
        fp.write(b"name\n" + name_b)
        fp.close()
        observed = pl.scan_csv(fp.name, encoding="utf8-lossy")
        expected = pl.LazyFrame(
            {"name": [name]},
            schema={"name": pl.String},
        )
        pl_testing.assert_frame_equal(observed, expected)


def test_categorical_domain_no_mapping():

    lf = pl.LazyFrame(
        [pl.Series("A", ["Texas", "New York", None], dtype=pl.Categorical)]
    )

    # query should be rejected even when data is known to be non-null,
    # because Polars will still raise a warning if the fill value is not in the encoding
    for element_domain in [
        dp.option_domain(dp.categorical_domain()),
        dp.categorical_domain(),
    ]:
        lf_domain = dp.lazyframe_domain([dp.series_domain("A", element_domain)])
        assert str(lf_domain) == "FrameDomain(A: cat; margins=[])"
        match_msg = re.escape("fill_null cannot be applied to categorical data")
        with pytest.raises(dp.OpenDPException, match=match_msg):
            dp.t.make_stable_lazyframe(
                lf_domain,
                dp.symmetric_distance(),
                lf.with_columns(pl.col("A").fill_null("A")),
            )


@pytest.mark.parametrize("wrap_with_option", [False, True])
def test_categorical_group_by_rejected(wrap_with_option):
    categories = ["Texas", "New York"]
    keys = pl.LazyFrame([pl.Series("A", categories, dtype=pl.Categorical)])
    lf = pl.LazyFrame([pl.Series("A", categories + [None], dtype=pl.Categorical)])

    element_domain = dp.categorical_domain()
    if wrap_with_option:
        element_domain = dp.option_domain(element_domain)

    lf_domain = dp.lazyframe_domain([dp.series_domain("A", element_domain)])
    with pytest.raises(dp.OpenDPException, match="Categories are data-dependent"):
        dp.m.make_private_lazyframe(
            lf_domain,
            dp.symmetric_distance(),
            dp.max_divergence(),
            lf.group_by("A").agg(dp.len(signed=True)).join(keys, how="right", on=["A"]),
            global_scale=1.0,
        )


def test_categorical_context():

    lf = pl.LazyFrame(
        {"A": [1] * 1000, "B": ["x"] * 500 + ["y"] * 500},
        schema_overrides={"A": pl.Int32, "B": pl.Categorical},
    )

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-6),
        split_evenly_over=1,
    )

    with pytest.raises(dp.OpenDPException, match=r"Categories are data-dependent"):
        context.query().group_by("B").agg(dp.len(signed=True)).release()

    # check that query runs.
    print('output should be two columns ("B" and "len") with two rows (1, ~500)')
    release = (
        context.query()
        .select(pl.col.B.cast(str))
        .group_by("B")
        .agg(dp.len(signed=True))
        .release()
        .collect()
    )
    assert release.shape == (2, 2)


def test_to_physical_unordered():
    lf = pl.LazyFrame(
        [pl.Series("A", ["New York", "Texas", "New York"], dtype=pl.Categorical)]
    )
    for element_domain in [
        dp.categorical_domain(),
        dp.option_domain(dp.categorical_domain()),
    ]:
        lf_domain = dp.lazyframe_domain([dp.series_domain("A", element_domain)])
        with pytest.raises(
            dp.OpenDPException, match="categorical encodings are data-dependent"
        ):
            dp.t.make_stable_lazyframe(
                lf_domain,
                dp.symmetric_distance(),
                lf.with_columns(pl.col("A").to_physical()),
            )


def test_float_sum_with_unlimited_reorderable_partitions():
    lf_domain = dp.lazyframe_domain(
        [
            dp.series_domain("region", dp.atom_domain(T=dp.i64)),
            dp.series_domain("income", dp.atom_domain(T=dp.f64)),
        ]
    )
    lf_domain = dp.with_margin(
        lf_domain,
        dp.polars.Margin(by=[pl.col("region")], invariant="lengths", max_length=6),
    )

    from opendp.domains import _lazyframe_from_domain

    lf = _lazyframe_from_domain(lf_domain)

    # sum of income per region, add noise with scale of 1.0
    plan = lf.group_by("region").agg(
        [pl.col("income").fill_nan(0.0).dp.sum(bounds=(1_000, 100_000), scale=1.0)]
    )

    # since there are an unknown number of partitions, and each partition has non-zero sensitivity, sensitivity is undefined
    with pytest.raises(
        dp.OpenDPException,
        match="max_groups must be known for floating-point sums",
    ):
        dp.m.make_private_lazyframe(
            lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan
        )


def test_sort_usability():

    context = dp.Context.compositor(
        data=pl.LazyFrame(schema={"A": pl.Int32}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )
    with pytest.raises(dp.OpenDPException, match="Found sort in query plan."):
        context.query().select(pl.len().dp.noise()).sort(by="A").release()


def test_count_queries():

    lf_domain = dp.lazyframe_domain(
        [dp.series_domain("data", dp.atom_domain(T=dp.i64))]
    )

    from opendp.domains import _lazyframe_from_domain

    lf = _lazyframe_from_domain(lf_domain)

    # sum of income per region, add noise with scale of 1.0
    plan = lf.select(
        [
            pl.col("data").dp.len(scale=0, signed=True).alias("len"),
            pl.col("data").dp.count(scale=0, signed=True).alias("count"),
            pl.col("data").dp.n_unique(scale=0, signed=True).alias("n_unique"),
            pl.col("data").dp.null_count(scale=0, signed=True).alias("null_count"),
        ]
    )

    m_counts = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan
    )

    release = m_counts(pl.LazyFrame({"data": [1, 1, 1, None]})).collect()
    expected = pl.DataFrame(
        {
            "len": [4],
            "count": [3],
            "n_unique": [2],
            "null_count": [1],
        }
    ).cast({pl.Int64: pl.Int64})
    pl_testing.assert_frame_equal(release, expected)


def test_explicit_grouping_keys():

    lf_domain, lf = example_lf(margin=["B"], max_length=100)

    plan_right = (
        seed(lf.collect_schema()).group_by("B").agg(pl.col("D").dp.sum((0, 10)))
    )
    labels = pl.LazyFrame(pl.Series("B", [2, 3, 4, 5, 6], dtype=pl.Int32))
    plan = labels.join(plan_right, on="B", how="left")
    m_lf = dp.m.make_private_lazyframe(
        lf_domain, dp.symmetric_distance(), dp.max_divergence(), plan, 0.0
    )

    df_act = m_lf(lf).collect()

    df_exp = pl.DataFrame(
        [
            pl.Series("B", list(range(2, 7)), dtype=pl.Int32),
            pl.Series("D", [20] * 4 + [0], dtype=pl.Int32),
        ]
    )
    pl_testing.assert_frame_equal(df_act.sort("B"), df_exp)


def test_explicit_grouping_keys_context():

    lf_domain, lf = example_lf(margin=["B"], max_length=100)

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
        domain=lf_domain,
    )

    keys = pl.DataFrame(pl.Series("B", [2, 3, 4, 5, 6], dtype=pl.Int32))
    query = (
        context.query().group_by("B").agg(pl.col("D").dp.sum((0, 10))).with_keys(keys)
    )
    observed = query.release().collect().sort("B")

    expected = pl.DataFrame(
        [
            pl.Series("B", list(range(2, 7)), dtype=pl.Int32),
            pl.Series("D", [20] * 4 + [0], dtype=pl.Int32),
        ]
    )
    assert observed.collect_schema() == expected.collect_schema()
    observed = observed.with_columns(D=expected["D"])
    pl_testing.assert_frame_equal(observed, expected)


def test_large_keys_warns(monkeypatch):
    local_limit = 0.001
    local_scale_factor = int(local_limit * 1000**2)  # for mb comparison
    monkeypatch.setattr("opendp.extras.polars._KEY_SIZE_THRESHOLD_MB", local_limit)

    lf_domain, lf = example_lf(margin=["B"], max_length=100)

    context = dp.Context.compositor(
        data=lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
        domain=lf_domain,
    )

    # Negative test to verify small keys does not fail
    keys_small = pl.DataFrame(pl.Series("B", [2, 3, 4, 5, 6], dtype=pl.Int32))
    context.query().group_by("B").agg(pl.col("D").dp.sum((0, 10))).with_keys(keys_small)

    keys_large = pl.DataFrame(
        [
            pl.Series(str(x), [2, 3, 4, 5, 6], dtype=pl.Int32)
            for x in range(local_scale_factor)
        ]
    )
    with pytest.warns(
        UserWarning,
        match=rf"Large key-set \(~[\d.]+MB > {local_limit}MB\) loaded into memory\. "
        r"Consider writing it to disk for the plan to read it in via scan_parquet\.",
    ):
        context.query().group_by("B").agg(pl.col("D").dp.sum((0, 10))).with_keys(
            keys_large
        )


@pytest.mark.parametrize("time_unit", ["ms", "us"])
def test_out_of_range_datetime_component(time_unit):
    dtype = pl.Datetime(time_unit)
    domain = dp.lazyframe_domain(
        [dp.series_domain("t", dp.datetime_domain(time_unit=time_unit))]
    )
    query = seed({"t": dtype}).select(pl.col("t").dt.year())
    with pytest.raises(dp.OpenDPException, match="out-of-range") as exc:
        dp.t.make_stable_lazyframe(domain, dp.symmetric_distance(), query)
    assert "pl.Datetime('ns')" in str(exc.value)


@pytest.mark.parametrize("dtype", ["Time", "Datetime", "Date"])
def test_datetime(dtype):
    dtype = getattr(pl, dtype)

    context = dp.Context.compositor(
        data=pl.LazyFrame([pl.Series("x", ["2000-01-02T03:04:05"])]),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
    )
    query = (
        context.query()
        .group_by(pl.col.x.str.strptime(format=r"%Y-%m-%dT%H:%M:%S", dtype=dtype))
        .agg(dp.len(signed=True))
    )
    observed = query.release().collect()
    assert observed["x"].dtype == dtype


def test_temporal_domain():

    # this triggers construction of a lazyframe domain from the schema
    context = dp.Context.compositor(
        data=pl.LazyFrame(
            [
                pl.Series("date", [date(2000, 1, 1)]),
                pl.Series("time", [time(7, 8, 9)]),
                pl.Series("datetime", [datetime(2000, 1, 1, 7, 8, 9)]),
            ]
        ),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
    )
    observed = context.accountant.input_domain
    expected = dp.lazyframe_domain(
        [
            dp.series_domain("date", dp.option_domain(dp.atom_domain(T="NaiveDate"))),
            dp.series_domain("time", dp.option_domain(dp.atom_domain(T="NaiveTime"))),
            dp.series_domain(
                "datetime", dp.option_domain(dp.datetime_domain(time_unit="us"))
            ),
        ]
    )

    # check that domain is as expected
    assert observed == expected


def test_replace():

    # this triggers construction of a lazyframe domain from the schema
    context = dp.Context.compositor(
        data=pl.LazyFrame(pl.Series("alpha", ["A", "B", "C"] * 1000)),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=4,
        margins=[dp.polars.Margin(by=(), max_length=300)],
    )

    # replace multiple input values with one output value
    pl_testing.assert_series_equal(
        context.query()
        .group_by(pl.col.alpha.replace(["A", "B"], "D"))
        .agg(dp.len(signed=True))
        .release()
        .collect()["alpha"]
        .sort(),
        pl.Series("alpha", ["C", "D"]),
    )

    # replace multiple input values with respective output values (lists)
    pl_testing.assert_series_equal(
        context.query()
        .group_by(pl.col.alpha.replace(["A", "B"], ["D", "E"]))
        .agg(dp.len(signed=True))
        .release()
        .collect()["alpha"]
        .sort(),
        pl.Series("alpha", ["C", "D", "E"]),
    )

    # replace multiple input values with respective output values (dict)
    pl_testing.assert_series_equal(
        context.query()
        .group_by(pl.col.alpha.replace({"A": "D", "B": "E"}))
        .agg(dp.len(signed=True))
        .release()
        .collect()["alpha"]
        .sort(),
        pl.Series("alpha", ["C", "D", "E"]),
    )


def test_replace_strict():

    # this triggers construction of a lazyframe domain from the schema
    context = dp.Context.compositor(
        data=pl.LazyFrame(pl.Series("alpha", ["A", "B", "C"] * 100)),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
        margins=[dp.polars.Margin(by=(), max_length=300)],
    )

    # replace multiple input values with one output value
    assert isinstance(
        context.query()
        .select(
            pl.col("alpha")
            .replace_strict(["A", "B"], [1, 2], default=0, return_dtype=pl.Int64)
            .dp.sum((0, 2))
        )
        .release()
        .collect()["alpha"][0],
        int,
    )


def test_cast_enum():
    # this triggers construction of a lazyframe domain from the schema
    context = dp.Context.compositor(
        data=pl.LazyFrame(pl.Series("alpha", ["A", "B", "C"] * 100)),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
        margins=[dp.polars.Margin(by=(), max_length=300)],
    )

    enum_dtype = pl.Enum(["A", "B", "C"])

    pl_testing.assert_series_equal(
        context.query()
        .with_columns(pl.col.alpha.cast(enum_dtype))
        .group_by(pl.col.alpha)
        .agg(dp.len(signed=True))
        .release()
        .collect()["alpha"]
        .sort(),
        pl.Series("alpha", ["A", "B", "C"], enum_dtype),
    )


def test_enum_domain():

    enum_dtype = pl.Enum(["A", "B", "C"])
    # this triggers construction of a lazyframe domain from the schema
    context = dp.Context.compositor(
        data=pl.LazyFrame(pl.Series("alpha", ["A", "B", "C"] * 100, dtype=enum_dtype)),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
    )
    observed = context.accountant.input_domain
    expected = dp.lazyframe_domain(
        [
            dp.series_domain(
                "alpha", dp.option_domain(dp.enum_domain(enum_dtype.categories))
            ),
        ]
    )

    # check that domain is as expected
    assert observed == expected


@pytest.mark.xfail(
    reason="broken until https://github.com/pola-rs/polars/issues/20162 is fixed"
)
def test_array_domain_query():

    # this triggers construction of a lazyframe domain from the schema
    context = dp.Context.compositor(
        data=pl.LazyFrame(
            pl.Series("alpha", [["A", "B", "C"]] * 100, dtype=pl.Array(pl.String, 3))
        ),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
    )

    # this is broken until https://github.com/pola-rs/polars/issues/20162 is fixed
    context.query().with_columns(pl.col.alpha.explode()).select(
        dp.len(signed=True)
    ).release().collect()


def test_arithmetic():

    context = dp.Context.compositor(
        data=pl.LazyFrame(
            {
                "data": [1, 2, 3] * 100,
                "weights": [0.2, 0.5, 0.7] * 100,
            }
        ),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
        margins=[dp.polars.Margin(by=(), max_length=300)],
    )

    context.query().filter(pl.col.data.truediv(2) > 1.5).select(
        dp.len(signed=True)
    ).summarize()

    observed = (
        context.query()
        .select((pl.col.data * pl.col.weights).dp.sum((0, 5)))
        .release()
        .collect()["data"][0]
    )

    # expectation is 330.0
    assert 260 < observed < 400


@pytest.mark.parametrize(
    "privacy_unit",
    [
        dp.unit_of(changes=1, ordered=True),
        dp.unit_of(contributions=1, ordered=True),
    ],
)
def test_polars_rejects_ordered_metrics(privacy_unit):
    with pytest.raises(
        ValueError, match="Ordered metrics are not supported for Polars"
    ):
        dp.Context.compositor(
            data=pl.LazyFrame({"value": [1, 2, 3]}),
            privacy_unit=privacy_unit,
            privacy_loss=dp.loss_of(epsilon=1.0),
            split_evenly_over=1,
        )


def test_private_lazyframe_bounded_dp():

    context = dp.Context.compositor(
        data=pl.LazyFrame({"alpha": ["A", "B", "C"] * 100, "id": [1, 2, 3] * 100}),
        privacy_unit=dp.unit_of(changes=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
        split_evenly_over=1,
        margins=[dp.polars.Margin(by=(), max_length=300)],
    )

    query = context.query().select(pl.col.id.dp.sum((0, 3)))
    assert query.summarize()["scale"][0] == 3.000000000000001  # type: ignore[index]


def test_zero_budget():

    context = dp.Context.compositor(
        data=pl.LazyFrame({"alpha": ["A", "B", "C"] * 100, "id": [1, 2, 3] * 100}),
        privacy_unit=dp.unit_of(changes=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
        split_evenly_over=1,
    )
    context.query().select(pl.len()).release().collect()


def test_signed_groupby_len_preserves_negative_noise():
    """Tests that dp.len(signed=True) preserves negative noisy counts."""
    dp.enable_features("contrib")

    TEST_SIZE = 10_000

    # Polars dataframe with no rows so that the counts are all none.
    test_data: dict[str, list] = {"A": [], "B": []}
    data_schema = pl.Schema({"A": pl.Int32, "B": pl.Int32})

    # lots of keys where some portion should have negative counts with noise applied.
    keys = pl.LazyFrame({"A": [i for i in range(TEST_SIZE)]})

    # A very low budget for highly noisy results.
    privacy_budget = 10e-10

    context = dp.Context.compositor(
        data=pl.DataFrame(test_data, schema=data_schema).lazy(),
        privacy_unit=dp.unit_of(changes=1),
        privacy_loss=dp.loss_of(epsilon=privacy_budget),
        split_evenly_over=1,
    )
    result = (
        context.query()
        .group_by("A")
        .agg(dp.len(signed=True))
        .with_keys(keys)
        .release()
        .collect()
    )
    assert len(result.filter(pl.col("len") < 0)) > 0, (
        "dp.len result didn't have any negative values."
    )
