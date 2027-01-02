import re
from opendp.extras.mbi import (
    Fixed,
    AIM,
    MST,
    ContingencyTable,
    Count,
    Marginals,
    Sequential,
)
from opendp.extras.mbi._table import (
    _deindex,
    _get_null_index,
    _increasing,
    _make_oneway_marginals,
    _unique,
    _with_null,
)
from opendp.extras.mbi._utilities import mirror_descent, SelectPrefixQuery
import pytest
import opendp.prelude as dp
import warnings

from ..helpers import ids


@pytest.mark.parametrize(
    "privacy_loss", [{"epsilon": 5.0}, {"rho": 0.2}], ids=["DP", "zCDP"]
)
@pytest.mark.parametrize("approximate", [True, False], ids=["approximate", "pure"])
@pytest.mark.parametrize(
    "algorithm",
    [
        AIM(queries=2),
        MST(),
        Fixed(queries=[Count(("C",)), Count(("A", "B"))]),
        Sequential(algorithms=[Fixed(queries=[Count(("A", "B"))]), AIM()]),
    ],
    ids=["AIM", "MST", "Fixed", "Sequential"],
)
def test_fit_effectiveness(algorithm, privacy_loss, approximate):
    pytest.importorskip("mbi")
    # mutating `parameter` interferes with other pytest parameterizations
    privacy_loss = privacy_loss.copy()

    cuts = {"A": [-2, -1, 0, 1, 2]}
    keys: dict[str, list] = {"B": ["a", "b", "c", "d", "e", "f"]}
    if approximate:
        privacy_loss["delta"] = 1e-8
    else:
        keys["C"] = [0, 1, 2, 3, 4, 5, 6, 7]

    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    cov = np.array([[1.0, 0.75, 0.0], [0.75, 1.0, 0.0], [0.0, 0.0, 1.0]])

    rng = np.random.default_rng(1)
    data_np = rng.multivariate_normal(mean=[0.0] * 3, cov=cov, size=10_000)

    categories_B = list("abcdef")
    edges_B = np.linspace(-2, 2, num=5)
    edges_C = np.linspace(-3, 3, num=7)
    data_dict = {
        # continuous float
        "A": data_np.T[0],
        # categorical string
        "B": np.array(categories_B)[np.digitize(data_np.T[1], bins=edges_B)],
        # categorical int
        "C": np.digitize(data_np.T[2], bins=edges_C),
    }
    data_lf = pl.LazyFrame(data_dict)
    lookup_B = {"a": -2.5, "b": -1.5, "c": -0.5, "d": 0.5, "e": 1.5, "f": 2.5, None: 0}
    lookup_C = dict(zip(range(8), np.linspace(-3.5, 3.5, 8)))
    lookup_C[None] = np.float64(0)  # type: ignore[index]
    # synthesize() resamples A uniformly within its bins, which inflates var(A) by ~0.15,
    # so compare A at bin midpoints on both sides, like B and C
    midpoints_A = np.linspace(-2.5, 2.5, 6)
    to_mid_A = lambda a: midpoints_A[np.digitize(a, cuts["A"], right=True)]

    roundtrip_np = np.stack(
        [
            to_mid_A(data_dict["A"]),
            [lookup_B[i] for i in data_dict["B"]],
            [lookup_C[i] for i in data_dict["C"]],
        ]
    )
    assert np.linalg.norm(cov - np.cov(roundtrip_np)) < 0.5

    context = dp.Context.compositor(
        data=data_lf,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(**privacy_loss),
    )

    table: ContingencyTable = (
        context.query(**privacy_loss)
        .contingency_table(cuts=cuts, keys=keys, algorithm=algorithm)
        .release()
    )

    try:
        std = table.std(("A",))
        assert isinstance(std, float)
        # a coarser marginal that covers "A" (e.g. ("A", "B")) can now
        # legitimately inform this estimate, not just a direct ("A",) release,
        # so this is a loose sanity bound rather than a tight calibration
        assert 0 < std < 20
    except ValueError:
        pass

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        synthetic_df = table.synthesize()

    synthetic_list = [
        to_mid_A(synthetic_df["A"]),
        [lookup_B[c] for c in synthetic_df["B"]],
        [lookup_C[c] for c in synthetic_df["C"]],
    ]
    cov_syn = np.cov(np.stack(synthetic_list))
    cov_ref = np.cov(roundtrip_np)

    def test_cov(clique):
        idx = {"A": 0, "B": 1, "C": 2}
        i, j = idx[clique[0]], idx[clique[-1]]
        assert abs(cov_ref[i, j] - cov_syn[i, j]) < 0.2, (
            f"{clique} cov drifted: {cov_ref[i, j]=:.3f}, {cov_syn[i, j]=:.3f}"
        )

    # in an MRF, a missing 2-way marginal does not imply independence
    # max-entropy does not guarantee spurious correlations won't be formed on undetermined pairs
    test_cov(("A", "B"))
    for clique in (cl for cl in table.marginals.cliques() if 0 < len(cl) <= 2):
        test_cov(clique)


def test_contingency_table_snapshots_mutable_algorithm():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]
    from opendp.extras.mbi._table import make_contingency_table

    algorithm = Fixed(queries=[Count(("A",))])
    measurement, _, _ = make_contingency_table(
        input_domain=dp.lazyframe_domain(
            [dp.series_domain("A", dp.atom_domain(T="i32", bounds=(0, 1)))]
        ),
        input_metric=dp.frame_distance(dp.symmetric_distance()),
        output_measure=dp.max_divergence(),
        d_in=[dp.polars.Bound(per_group=1)],
        d_out=5.0,
        keys={"A": [0, 1]},
        algorithm=algorithm,
    )

    def changed_estimator(*args, **kwargs):
        raise AssertionError("configuration mutated after construction")

    algorithm.estimator = changed_estimator
    algorithm.queries = [Count(("B",))]
    result = measurement(pl.LazyFrame({"A": pl.Series("A", [0, 1], dtype=pl.Int32)}))
    assert result.model is not None


@pytest.mark.parametrize("oneway", ["unkeyed", "all"])
@pytest.mark.parametrize("with_null", [False, True])
def test_contingency_table_cut_enum_indexing(oneway, with_null):
    pytest.importorskip("mbi")
    import polars as pl

    # Both one-way and final indexing must use the Enum encoding of cut bins,
    # including nulls, while the released labels remain strings.
    values: list[float | None] = [-1.0, 0.0, 1.0, 2.0]
    if with_null:
        values[0] = None
    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": values}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=10.0),
    )
    table = (
        context.query(epsilon=10.0)
        .contingency_table(
            cuts={"A": [0.5]},
            algorithm=Fixed(queries=[Count(("A",))], oneway=oneway),
        )
        .release()
    )

    assert table.keys["A"].to_list() == ["(-inf, 0.5]", "(0.5, inf]"]
    assert table.schema == {"A": pl.String}
    assert table.project(["A"]).shape == (2,)


def test_contingency_table_int_cuts():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    exact = np.array([100, 200, 400, 300, 200])

    lm = LinearMeasurement(exact, clique=("A",), stddev=0.01)
    model = mirror_descent(Domain(("A",), (5,)), [lm])
    A_cuts = pl.Series("A", [0, 2, 4, 6])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a", "b", "c", "d", "e"])},
        cuts={"A": A_cuts},
        # Exercise the backwards-compatible dict-to-Marginals conversion.
        marginals={("A",): lm},  # type: ignore[arg-type]
        model=model,
    )

    assert table.schema == {"A": pl.String}
    assert np.allclose(table.project(("A",)), exact)

    frequencies = table.synthesize()["A"].cut(A_cuts).value_counts()
    residuals = frequencies.sort("A")["count"] - pl.Series(exact)

    assert all(r == 0 for r in residuals)


def test_contingency_table_project():
    pytest.importorskip("mbi")
    from mbi import LinearMeasurement, Domain  # type: ignore[import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]
    from polars.testing import assert_frame_equal  # type: ignore[import-not-found]

    A_exact = np.array([3, 5])
    B_exact = np.array([1, 3, 4])
    A_keys = pl.Series("A", ["a1", "a2"])
    B_keys = pl.Series("B", ["b1", "b2", "b3"])

    A_lm = LinearMeasurement(A_exact, clique=("A",))
    B_lm = LinearMeasurement(B_exact, clique=("B",))

    model = mirror_descent(Domain(("A", "B"), (2, 3)), [A_lm, B_lm])
    table = ContingencyTable(
        keys={"A": A_keys, "B": B_keys},
        cuts={},
        marginals=Marginals({("A",): [A_lm], ("B",): [B_lm]}),
        model=model,
    )

    assert np.allclose(table.project("A"), A_exact)
    assert np.allclose(table.project("B"), B_exact)

    AB_exact = [[0.375, 1.125, 1.5], [0.625, 1.875, 2.5]]
    assert np.allclose(table.project(("A", "B")), AB_exact)

    assert_frame_equal(
        table.project_melted("A"),
        pl.DataFrame([A_keys, pl.Series("len", A_exact).cast(float)]),
    )
    assert_frame_equal(
        table.project_melted("B"),
        pl.DataFrame([B_keys, pl.Series("len", B_exact).cast(float)]),
    )

    expected = {
        "A": ["a1"] * 3 + ["a2"] * 3,
        "B": ["b1", "b2", "b3"] * 2,
        "len": np.array(AB_exact).ravel().astype(float),
    }
    assert_frame_equal(table.project_melted(("A", "B")), pl.DataFrame(expected))


def test_contingency_table_reuse_requires_hbc(monkeypatch):
    import opendp.mod as mod
    from opendp.extras.mbi._table import make_contingency_table

    with monkeypatch.context() as patch:
        patch.setattr(
            mod, "GLOBAL_FEATURES", mod.GLOBAL_FEATURES - {"honest-but-curious"}
        )
        with pytest.raises(dp.OpenDPException, match="honest-but-curious"):
            make_contingency_table(
                input_domain=None,  # type: ignore[arg-type]
                input_metric=None,  # type: ignore[arg-type]
                output_measure=None,  # type: ignore[arg-type]
                d_in=[],
                d_out=1.0,
                table=object(),  # type: ignore[arg-type]
            )


def test_make_contingency_table_multi_fit():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    data = {
        "A": list(range(5)) * 100,
        "B": list(range(10)) * 50,
        "C": list(range(20)) * 25,
    }
    context = dp.Context.compositor(
        data=pl.LazyFrame(data),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(rho=0.2),
    )

    table: ContingencyTable = (
        context.query(rho=0.15)
        .select("A", "B")
        .contingency_table(
            keys={"A": list(range(5)), "B": list(range(10))},
            algorithm=Fixed(queries=[Count(("A", "B"))]),
        )
        .release()
    )

    cliques_before = set(table.marginals.cliques())

    # expand the contingency table to also include ("B", "C")
    table2: ContingencyTable = (
        context.query(rho=0.05)
        .select("B", "C")
        .contingency_table(keys={"C": list(range(20))}, table=table)
        .release()
    )

    assert table2.schema == {"A": pl.Int64, "B": pl.Int64, "C": pl.Int64}

    # reusing `table` as input to a later query must not mutate it
    assert set(table.marginals.cliques()) == cliques_before
    assert set(table2.marginals.cliques()) > cliques_before


def test_make_contingency_table_invalid_d_out():
    pytest.importorskip("mbi")
    message = "d_out type ((f64, f64)) must be f64"
    with pytest.raises(ValueError, match=re.escape(message)):
        dp.mbi.make_contingency_table(
            dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T=int))]),
            dp.frame_distance(dp.symmetric_distance()),
            dp.max_divergence(),
            d_in=[dp.polars.Bound(per_group=1)],
            d_out=(1.0, 1e-8),
        )


def get_model(domain: dict[str, int]):
    from mbi import CliqueVector, MarkovRandomField, Domain  # type: ignore[import-not-found]

    clique_vector = CliqueVector(domain=Domain.fromdict(domain), cliques=[], tables={})
    return MarkovRandomField(potentials=clique_vector, marginals=clique_vector)


def test_contingency_table_invalid_shape():
    pytest.importorskip("mbi")
    with pytest.raises(
        ValueError, match="Model domain must match key attrs and sizes."
    ):
        ContingencyTable(
            keys={},
            cuts={},
            marginals=Marginals(),
            model=get_model({"A": 3}),
        )


def test_contingency_table_missing_cut():
    pytest.importorskip("mbi")
    with pytest.raises(ValueError, match='"B" in cuts is not present in keys'):
        ContingencyTable(
            keys={"A": [1, 2, 3]},
            cuts={"B": [1, 2, 3]},
            marginals=Marginals(),
            model=get_model({"A": 3}),
        )


def test_contingency_table_misshapen_cut():
    pytest.importorskip("mbi")
    msg = '"B" keyset length (3) must be one greater than the number of cuts (3)'
    with pytest.raises(ValueError, match=re.escape(msg)):
        ContingencyTable(
            keys={"A": [1, 2, 3], "B": ["a", "b", "c"]},
            cuts={"B": [1, 2, 3]},
            marginals=Marginals(),
            model=get_model({"A": 3, "B": 3}),
        )


def test_contingency_table_delta():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [1]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-8),
    )

    message = "delta (1e-08) must be zero because keys and cuts span all columns"
    with pytest.raises(ValueError, match=re.escape(message)):
        context.query(epsilon=1.0, delta=1e-8).contingency_table(keys={"A": [1]})

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [1]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )

    message = (
        "delta (None) must be nonzero because keys and cuts don't span all columns"
    )
    with pytest.raises(ValueError, match=re.escape(message)):
        context.query(epsilon=1.0).contingency_table()

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [1]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-7),
    )

    context.query(epsilon=1.0, delta=1e-7).contingency_table(
        algorithm=AIM(oneway_split=0.9)
    )


@pytest.mark.parametrize("as_numpy", [False, True])
@pytest.mark.parametrize("first_ns", [1000, 1001, -1001])
def test_public_timestamp_precision(as_numpy, first_ns):
    pytest.importorskip("mbi")
    import polars as pl

    times = pl.Series("t", [1, 2] * 100, dtype=pl.Datetime("us"))
    labels = pl.Series("t", [first_ns, None, 2000], dtype=pl.Datetime("ns"))
    context = dp.Context.compositor(
        data=times.to_frame().lazy(),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )

    def make():
        return context.query(epsilon=1.0).contingency_table(
            keys={"t": labels.to_numpy() if as_numpy else labels},
            algorithm=Fixed(queries=[Count(("t",))]),
        )

    if first_ns != 1000:
        # A fractional microsecond must not be rounded onto another group.
        with pytest.raises(ValueError, match="timestamp precision"):
            make()
    else:
        result = make().release()
        assert result.keys["t"].to_physical().to_list() == [1, None, 2]


@pytest.mark.parametrize(
    "source, target, ticks, expected",
    [
        ("ns", "ns", [1001, 1002, 2000], [1001, None, 2000]),
        ("ns", "us", [1000, 3001, 2000], [1, None, 2]),
        ("ns", "us", [1000, 1000, 2000], [1, None, 2]),
        ("us", "ns", [1, 2, 3], [1000, None, 3000]),
        ("us", "ns", [1, None, 3], [1000, None, 3000]),
        ("D", "D", [1, 2, 3], [1, None, 3]),
        ("D", "D", [1, 1, 3], [1, None, 3]),
        # A public calendar may store timestamps even when the data uses dates.
        ("ms", "D", [-1, None, 0], [-1, None, 0]),
        ("us", "D", [-1, -1, 0], [-1, None, 0]),
        ("ns", "D", [-1, 0, 86_400_000_000_000], [-1, None, 1]),
    ],
)
def test_numpy_missing_timestamp_keys(source, target, ticks, expected):
    pytest.importorskip("mbi")
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl

    labels = np.array(ticks, dtype=f"datetime64[{source}]")
    if ticks[1] is not None:
        # The hidden value must not become a public key or fail validation.
        labels = np.ma.array(labels, mask=[False, True, False])
    source_dtype = pl.Date if source == "D" else pl.Datetime(source)
    target_dtype = pl.Date if target == "D" else pl.Datetime(target)
    times = pl.Series("t", ticks * 100, dtype=source_dtype).cast(target_dtype)
    context = dp.Context.compositor(
        data=times.to_frame().lazy(),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )
    result = (
        context.query(epsilon=1.0)
        .contingency_table(keys={"t": labels}, algorithm=Fixed(queries=[Count(("t",))]))
        .release()
    )
    assert result.keys["t"].to_physical().to_list() == expected
    assert result.project_melted("t")["t"].to_physical().to_list() == expected


@pytest.mark.parametrize("source", ["array", "masked", "pandas"])
def test_public_date_labels(source):
    pytest.importorskip("mbi")
    from datetime import date

    import numpy as np  # type: ignore[import-not-found]
    import polars as pl

    first, last = date(2026, 1, 1), date(2026, 1, 3)
    if source == "pandas":
        pd = pytest.importorskip("pandas")
        labels = pd.Series(pd.to_datetime([last, None, first])).dt.date.to_numpy()
    elif source == "masked":
        labels = np.ma.array([last, last, first], mask=[False, True, False])
    else:
        labels = np.array([last, None, first])
    context = dp.Context.compositor(
        data=pl.LazyFrame({"day": [first, first, last, None]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )
    result = (
        context.query(epsilon=1.0)
        .contingency_table(
            keys={"day": labels}, algorithm=Fixed(queries=[Count(("day",))])
        )
        .release()
    )
    assert result.project_melted("day")["day"].to_list() == [last, None, first]


def test_public_date_labels_reject_time_of_day():
    pytest.importorskip("mbi")
    from datetime import date, datetime

    import numpy as np  # type: ignore[import-not-found]
    import polars as pl

    context = dp.Context.compositor(
        data=pl.LazyFrame({"day": [date(2026, 1, 1)]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )
    labels = np.array([datetime(2026, 1, 1, 12, 30)], dtype=object)
    with pytest.raises(pl.exceptions.ComputeError):
        context.query(epsilon=1.0).contingency_table(
            keys={"day": labels}, algorithm=Fixed(queries=[Count(("day",))])
        )


@pytest.mark.parametrize("dtype", [object, "datetime64[ns]"])
def test_reuse_public_calendar_after_projection(dtype):
    pytest.importorskip("mbi")
    from datetime import date

    import numpy as np  # type: ignore[import-not-found]
    import polars as pl

    first, last = date(2026, 1, 1), date(2026, 1, 3)
    labels = np.ma.array([last, last, first], dtype=dtype, mask=[False, True, False])
    data = pl.LazyFrame({"day": [first, last], "sector": ["A", "B"]})
    if dtype is not object:
        data = data.with_columns(pl.col("day").cast(pl.Datetime("ns")))

    context = dp.Context.compositor(
        data=data,
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(rho=0.25),
    )
    keys = {"day": labels, "sector": ["A", "B"]}
    table = (
        context.query(rho=0.125)
        .contingency_table(
            keys=keys, algorithm=Fixed(queries=[Count(("day", "sector"))])
        )
        .release()
    )
    # Reuse the same calendar even though the second query omits day.
    updated = (
        context.query(rho=0.125)
        .select("sector")
        .contingency_table(
            keys=keys, table=table, algorithm=Fixed(queries=[Count(("sector",))])
        )
        .release()
    )
    assert updated.keys["day"].equals(table.keys["day"], check_dtypes=True)
    assert updated.keys["day"].is_null().to_list() == [False, True, False]


@pytest.mark.parametrize("unit", ["ns", "us"])
@pytest.mark.parametrize("zone", [None, "America/New_York"])
@pytest.mark.parametrize("source", ["list", "array", "masked"])
def test_public_timestamps(unit, zone, source):
    pytest.importorskip("mbi")
    pd = pytest.importorskip("pandas")
    import polars as pl

    # A list of Timestamp scalars can be read as Python datetimes, rounding
    # the first public key onto the adjacent group at 1000 ns.
    times = pl.Series("t", [1000, 1001, -1001] * 100, dtype=pl.Datetime("ns", zone))
    context = dp.Context.compositor(
        data=times.cast(pl.Datetime(unit, zone)).to_frame().lazy(),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )
    labels = [
        pd.Timestamp(1001, unit="ns", tz=zone),
        None,
        pd.Timestamp(-1001, unit="ns", tz=zone),
    ]
    if source == "array":
        # pandas returns an object array for a timezone-aware schedule.
        labels = pd.Series(labels).to_numpy()
    elif source == "masked":
        import numpy as np

        labels = np.ma.array(
            [labels[0], labels[0], labels[2]], mask=[False, True, False]
        )

    def make():
        return context.query(epsilon=1.0).contingency_table(
            keys={"t": labels}, algorithm=Fixed(queries=[Count(("t",))])
        )

    if unit == "us":
        with pytest.raises(ValueError, match="timestamp precision"):
            make()
    else:
        result = make().release()
        assert result.keys["t"].dtype == times.dtype
        assert result.keys["t"].to_physical().to_list() == [1001, None, -1001]


@pytest.mark.parametrize("public", [False, True])
@pytest.mark.parametrize("zone", [None, "America/New_York"])
def test_oneway_keeps_distinct_timestamps(monkeypatch, public, zone):
    pytest.importorskip("mbi")
    import polars as pl
    from opendp.domains import _lazyframe_from_domain

    # Adjacent nanoseconds, or the two occurrences of 01:30 on Nov 2, 2025.
    early, late = (1, 2) if zone is None else (1762061400000000, 1762065000000000)
    dtype = pl.Datetime("ns" if zone is None else "us", zone)
    times = pl.Series("t", [late, None, early], dtype=dtype)
    frame = times.to_frame().lazy()
    domain = dp.domain_of(frame, infer=True)
    # Supply fixed released counts so the check is independent of random noise.
    counts = pl.DataFrame({"t": times.gather([1, 0, 2]), "len": [-1, 7, 3]})
    monkeypatch.setattr(dp.polars.OnceFrame, "collect", lambda self: counts)

    measure = dp.max_divergence()
    oneway, _, _ = _make_oneway_marginals(
        domain,
        dp.frame_distance(dp.symmetric_distance()),
        measure if public else dp.approximate(measure),
        d_in=[dp.polars.Bound(per_group=1)],
        d_out=1.0 if public else (1.0, 1e-7),
        keys={"t": times} if public else {},
        plan=_lazyframe_from_domain(domain),
        unknown_only=False,
        has_prior_total=False,
        release_total=False,
    )
    keys, (release,) = oneway(frame)
    if public:
        assert release.noisy_measurement.tolist() == [7, -1, 3]
    else:
        assert keys["t"].dtype == dtype
        assert keys["t"].to_physical().to_list() == [early, late, None]
        assert release.noisy_measurement.tolist() == [3, 7]
        assert release.query == SelectPrefixQuery(2)


def test_make_oneway_marginals_releases_total():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]
    from opendp.domains import _lazyframe_from_domain

    input_domain = dp.lazyframe_domain(
        [dp.series_domain("A", dp.atom_domain(T="u32", bounds=(0, 1)))]
    )
    m_oneway, _, _ = _make_oneway_marginals(
        input_domain,
        dp.frame_distance(dp.symmetric_distance()),
        dp.approximate(dp.max_divergence()),
        d_in=[dp.polars.Bound(per_group=1)],
        d_out=(0.5, 1e-8),
        keys={},
        plan=_lazyframe_from_domain(input_domain),
        unknown_only=False,
        has_prior_total=False,
        release_total=True,
    )

    _, releases = m_oneway(pl.LazyFrame({"A": [0]}))
    assert any(release.clique == () for release in releases)


def test_contingency_table_len():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"len": [1]}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )

    message = 'input_domain must not contain a column named "len"'
    with pytest.raises(ValueError, match=message):
        context.query(epsilon=1.0).contingency_table(keys={"len": [1]})


def test_contingency_table_minimum_variance_weighted_total():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    # tests fit when no columns have keys, using the fixed identity marginal
    # to constrain the total
    num_retries = 5
    for _ in range(num_retries):
        context = dp.Context.compositor(
            data=pl.LazyFrame({"A": [1] * 1000}),
            privacy_unit=dp.unit_of(contributions=1),
            privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-8),
        )
        table: ContingencyTable = (
            context.query(epsilon=1.0, delta=1e-8)
            .contingency_table(
                algorithm=Fixed(queries=[Count(("A",))], oneway_split=0.9)
            )
            .release()
        )

        fixed_measurement = table.marginals.by_clique[("A",)][-1]
        assert not isinstance(fixed_measurement.query, SelectPrefixQuery)
        total = table.project([])
        assert total == pytest.approx(fixed_measurement.noisy_measurement.sum())
        if 950 < total < 1050:
            break
    else:
        pytest.fail(f"total was inaccurate {num_retries} times")


def test_fixed_unkeyed_does_not_release_zero_way_total():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [1] * 1000}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-8),
    )

    table: ContingencyTable = (
        context.query(epsilon=1.0, delta=1e-8)
        .contingency_table(algorithm=Fixed(queries=[Count(("A",))], oneway_split=0.9))
        .release()
    )

    assert () not in table.marginals.by_clique
    fixed_measurement = table.marginals.by_clique[("A",)][-1]
    # The fixed workload receives the remaining 10% of the budget.
    assert fixed_measurement.stddev == pytest.approx(10 * 2**0.5)


def test_contingency_table_std_ignores_zero_way_total():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    A_lm = LinearMeasurement(np.array([3.0, 5.0]), clique=("A",), stddev=1.0)
    total_lm = LinearMeasurement(np.array([8.0]), clique=(), stddev=0.01)

    model = mirror_descent(Domain(("A",), (2,)), [A_lm, total_lm])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"])},
        cuts={},
        marginals=Marginals({("A",): [A_lm], (): [total_lm]}),
        model=model,
    )

    # a total constrains the sum of cells, not each cell directly,
    # so its precision shouldn't count towards the std of an individual cell
    assert table.std(("A",)) == pytest.approx(1.0)


def test_contingency_table_std_sums_independent_identity_measurements():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    # a partial (prefix) query contributes no per-cell precision, so only
    # `full`'s precision should count -- this is only reachable now that a
    # clique can hold more than one independent measurement
    prefix = LinearMeasurement(
        np.array([3.0]), clique=("A",), stddev=1.0, query=SelectPrefixQuery(1)
    )
    full = LinearMeasurement(np.array([3.0, 5.0]), clique=("A",), stddev=2.0)

    model = mirror_descent(Domain(("A",), (2,)), [prefix, full])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"])},
        cuts={},
        marginals=Marginals({("A",): [prefix, full]}),
        model=model,
    )
    assert table.std(("A",)) == pytest.approx(full.stddev)

    # two independent full identity measurements over the same clique each
    # contribute precision independently, summing by inverse variance
    full2 = LinearMeasurement(np.array([3.0, 5.0]), clique=("A",), stddev=4.0)
    model2 = mirror_descent(Domain(("A",), (2,)), [full, full2])
    table2 = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"])},
        cuts={},
        marginals=Marginals({("A",): [full, full2]}),
        model=model2,
    )
    expected_std = (1 / full.stddev**2 + 1 / full2.stddev**2) ** -0.5
    assert table2.std(("A",)) == pytest.approx(expected_std)


def test_contingency_table_std_larger_measurement_informs_smaller_projection():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    # a complete identity measurement over (A, B) informs the projection
    # onto the smaller clique (A,), by summing independent noisy cells
    AB_lm = LinearMeasurement(
        np.array([1.0, 2.0, 3.0, 4.0]), clique=("A", "B"), stddev=2.0
    )
    domain = Domain(("A", "B"), (2, 2))
    model = mirror_descent(domain, [AB_lm])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"]), "B": pl.Series("B", ["b1", "b2"])},
        cuts={},
        marginals=Marginals({("A", "B"): [AB_lm]}),
        model=model,
    )

    expected = AB_lm.stddev * (domain.size(("A", "B")) / domain.size(("A",))) ** 0.5
    assert table.std(("A",)) == pytest.approx(expected)


def test_contingency_table_std_smaller_measurement_does_not_inform_larger_projection():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    # a measurement over (A,) alone cannot provide per-cell uncertainty
    # for the larger clique (A, B)
    A_lm = LinearMeasurement(np.array([1.0, 2.0]), clique=("A",), stddev=1.0)
    model = mirror_descent(Domain(("A", "B"), (2, 2)), [A_lm])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"]), "B": pl.Series("B", ["b1", "b2"])},
        cuts={},
        marginals=Marginals({("A",): [A_lm]}),
        model=model,
    )

    with pytest.raises(ValueError, match="are not covered by the query set"):
        table.std(("A", "B"))


def test_contingency_table_std_of_total():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    # any complete identity measurement informs the zero-way total, since
    # a nonempty clique is always a superset of the empty attrs set
    A_lm = LinearMeasurement(np.array([3.0, 5.0]), clique=("A",), stddev=1.0)
    domain = Domain(("A",), (2,))
    model = mirror_descent(domain, [A_lm])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"])},
        cuts={},
        marginals=Marginals({("A",): [A_lm]}),
        model=model,
    )

    expected = A_lm.stddev * domain.size(("A",)) ** 0.5
    assert table.std(()) == pytest.approx(expected)


def test_unique():
    pytest.importorskip("polars")
    import polars as pl  # type: ignore[import-not-found]

    with pytest.raises(ValueError, match='cuts must be unique: "col" has duplicates'):
        _unique(pl.Series("col", ["A", "A"]), "cuts")


def test_increasing():
    pytest.importorskip("polars")
    import polars as pl  # type: ignore[import-not-found]

    message = 'cuts must be strictly increasing: "col" is not strictly increasing'
    with pytest.raises(ValueError, match=message):
        _increasing(pl.Series("col", [1, 2, 3, 3]))


def test_with_null():
    pytest.importorskip("polars")
    import polars as pl  # type: ignore[import-not-found]
    from polars.testing import assert_series_equal

    assert_series_equal(_with_null(pl.Series(["a", "b"])), pl.Series(["a", "b", None]))
    assert_series_equal(
        _with_null(pl.Series(["a", None, "b"])), pl.Series(["a", None, "b"])
    )


def test_get_null_index():
    pytest.importorskip("polars")
    import polars as pl  # type: ignore[import-not-found]

    assert _get_null_index(pl.Series(["a", "b", None])) == 2
    assert _get_null_index(pl.Series(["a", None, "b"])) == 1
    assert _get_null_index(pl.Series(["a", "b"])) is None


@pytest.mark.parametrize(
    "cuts",
    [
        {"A": []},
        {"A": [1, 1]},
        {"A": [2, 1]},
        {"A": [float("-inf"), 0.0]},
        {"A": [0.0, float("inf")]},
        {"A": [0.0, float("nan")]},
        {"A": [0.0, None]},
        {"A": [0.0, float.fromhex("0x1.fffffffffffffp+1023")]},
    ],
    ids=[
        "empty",
        "duplicate",
        "decreasing",
        "-inf",
        "+inf",
        "nan",
        "null",
        "float-max",
    ],
)
def test_make_contingency_table_rejects_invalid_float_cuts(cuts):
    pytest.importorskip("mbi")

    with pytest.raises(ValueError):
        dp.mbi.make_contingency_table(
            dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T="f64"))]),
            dp.frame_distance(dp.symmetric_distance()),
            dp.max_divergence(),
            d_in=[dp.polars.Bound(per_group=1)],
            d_out=1.0,
            cuts=cuts,
        )


def test_make_contingency_table_rejects_integer_cuts_at_dtype_bounds():
    pytest.importorskip("mbi")
    import numpy as np  # type: ignore[import-not-found]

    info = np.iinfo(np.int32)

    def make(cutset):
        dp.mbi.make_contingency_table(
            dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T="i32"))]),
            dp.frame_distance(dp.symmetric_distance()),
            dp.max_divergence(),
            d_in=[dp.polars.Bound(per_group=1)],
            d_out=1.0,
            cuts={"A": cutset},
        )

    with pytest.raises(
        ValueError, match='"A" integer cuts: the last cut cannot be the dtype maximum'
    ):
        make([0, info.max])

    make([info.min, 5])
    make([0, 5])


def test_deindex_rejects_non_numeric_bins():
    pytest.importorskip("polars")
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    cuts = pl.Series("A", ["a", "b"])
    keys = pl.Series("A", ["(-inf, a]", "(a, b]", "(b, inf]"])

    with pytest.raises(TypeError, match="cuts must be integer or float"):
        _deindex(np.array([0, 1, 2]), keys, cuts=cuts)


@pytest.mark.parametrize("dtype_str", ["Int32", "Int64", "UInt32", "UInt64"], ids=ids)
def test_deindex_integer_bins(dtype_str):
    pytest.importorskip("polars")
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    dtype = getattr(pl, dtype_str)

    np.random.seed(0)
    np_dtype = pl.Series("_", [], dtype=dtype).to_numpy().dtype
    info = np.iinfo(np_dtype)

    cutset = [10, 20]
    keys = pl.Series("A", ["(-inf, 10]", "(10, 20]", "(20, inf]"])
    cuts = pl.Series("A", cutset, dtype=dtype)

    repeats = 50
    indices = np.repeat(np.arange(3), repeats)
    values = _deindex(indices, keys, cuts=cuts)

    assert values.dtype == np_dtype

    first, interior, last = indices == 0, indices == 1, indices == 2
    assert np.all(values[first] <= 10)
    assert np.all((values[interior] > 10) & (values[interior] <= 20))
    assert np.all(values[last] > 20)

    # Sampling above the signed 64-bit maximum preserves unsigned precision
    if np_dtype == np.uint64:
        big = 2**63 + 1000
        cuts_big = pl.Series("A", [2**63, big], dtype=dtype)
        values_big = _deindex(indices, keys, cuts=cuts_big)
        assert values_big.dtype == np.uint64
        assert np.all(values_big[first] <= 2**63)
        assert np.all((values_big[interior] > 2**63) & (values_big[interior] <= big))
        assert np.all(values_big[last] > big)

    # The dtype minimum is a valid first cut.
    cuts_min = pl.Series("A", [info.min, 20], dtype=dtype)
    values_min = _deindex(indices, keys, cuts=cuts_min)
    assert np.all(values_min[indices == 0] == info.min)


@pytest.mark.parametrize("dtype_str", ["Float32", "Float64"], ids=ids)
def test_deindex_float_bins(dtype_str):
    pytest.importorskip("polars")
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    dtype = getattr(pl, dtype_str)

    np.random.seed(0)
    np_dtype = pl.Series("_", [], dtype=dtype).to_numpy().dtype

    cutset = [10.0, 20.0]
    keys = pl.Series("A", ["(-inf, 10.0]", "(10.0, 20.0]", "(20.0, inf]"])
    cuts = pl.Series("A", cutset, dtype=dtype)

    repeats = 50
    indices = np.repeat(np.arange(3), repeats)
    values = _deindex(indices, keys, cuts=cuts)

    assert values.dtype == np_dtype
    assert np.all(np.isfinite(values))

    first, interior, last = indices == 0, indices == 1, indices == 2
    assert np.all(values[first] <= 10.0)
    assert np.all((values[interior] > 10.0) & (values[interior] <= 20.0))
    assert np.all(values[last] > 20.0)

    # Wide intervals must not overflow.
    large = float(2**53)
    cuts_large = pl.Series("A", [-large, large], dtype=dtype)
    values_large = _deindex(indices, keys, cuts=cuts_large)
    assert np.all(np.isfinite(values_large))
    assert np.all(values_large[first] <= -large)
    assert np.all((values_large[interior] > -large) & (values_large[interior] <= large))
    assert np.all(values_large[last] > large)

    # adjacent representable floats: the interior bin has exactly one member
    adjacent_upper = np.nextafter(np_dtype.type(10.0), np_dtype.type(np.inf))
    cuts_adjacent = pl.Series("A", [10.0, float(adjacent_upper)], dtype=dtype)
    values_adjacent = _deindex(indices, keys, cuts=cuts_adjacent)
    assert np.all(values_adjacent[interior] == adjacent_upper)


@pytest.mark.parametrize(
    "dtype_str, cutset",
    [("Int32", [1, 3, 5]), ("Float64", [1.0, 3.0, 5.0])],
)
def test_synthesize_with_cuts(monkeypatch, dtype_str, cutset):
    pytest.importorskip("mbi")
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    deindex = _deindex

    def assert_correct_bin(indices, keys, cuts=None):
        values = deindex(indices, keys, cuts=cuts)
        if cuts is not None:
            np.testing.assert_array_equal(
                np.searchsorted(cuts.to_numpy(), values, side="left"),
                np.asarray(indices),
            )
        return values

    monkeypatch.setattr("opendp.extras.mbi._table._deindex", assert_correct_bin)

    dtype = getattr(pl, dtype_str)
    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": list(range(20)) * 5}, schema={"A": dtype}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=5.0),
    )
    table: ContingencyTable = (
        context.query(epsilon=5.0)
        .contingency_table(cuts={"A": cutset}, algorithm=Fixed(queries=[Count(("A",))]))
        .release()
    )

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        synthetic = table.synthesize(rows=2000)["A"]

    assert synthetic.dtype == dtype
    if dtype == pl.Float64:
        assert synthetic.is_finite().all()

    assert synthetic.len() == 2000


def test_project_melted_empty():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    A_lm = LinearMeasurement(np.array([3.0, 5.0]), clique=("A",), stddev=1.0)
    model = mirror_descent(Domain(("A",), (2,)), [A_lm])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"])},
        cuts={},
        marginals=Marginals({("A",): [A_lm]}),
        model=model,
    )

    melted = table.project_melted([])
    assert melted.shape == (1, 1)
    assert melted["len"][0] == pytest.approx(8.0)


def test_project_melted_unknown_attr():
    pytest.importorskip("mbi")
    from mbi import Domain, LinearMeasurement  # type: ignore[import-untyped,import-not-found]
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    A_lm = LinearMeasurement(np.array([3.0, 5.0]), clique=("A",), stddev=1.0)
    model = mirror_descent(Domain(("A",), (2,)), [A_lm])
    table = ContingencyTable(
        keys={"A": pl.Series("A", ["a1", "a2"])},
        cuts={},
        marginals=Marginals({("A",): [A_lm]}),
        model=model,
    )

    with pytest.raises(
        ValueError, match=re.escape("attrs (['Z']) are not present in keys")
    ):
        table.project_melted(["Z"])


@pytest.mark.parametrize(
    "weight", [0, float("nan"), float("inf"), float("-inf")], ids=ids
)
def test_count_rejects_invalid_weight(weight):
    with pytest.raises(ValueError, match="must be finite and positive"):
        Count(("A",), weight=weight)


@pytest.mark.parametrize(
    "algorithm",
    [
        Fixed(queries=[Count(("A",))], oneway_split=0),
        Fixed(queries=[Count(("A",))], oneway="unkeyed"),
    ],
    ids=["explicit-zero", "default-zero"],
)
def test_oneway_split_zero_all_keys_known(algorithm):
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [0, 1, 2] * 10}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )

    table: ContingencyTable = (
        context.query(epsilon=1.0)
        .contingency_table(
            keys={"A": [0, 1, 2]},
            algorithm=algorithm,
        )
        .release()
    )
    assert table.schema == {"A": pl.Int64}


def test_oneway_split_zero_unknown_keys():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [0, 1, 2] * 10}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0, delta=1e-8),
    )

    message = "oneway_split must be positive when discovering private keysets"
    with pytest.raises(ValueError, match=re.escape(message)):
        context.query(epsilon=1.0, delta=1e-8).contingency_table(
            algorithm=Fixed(queries=[Count(("A",))], oneway_split=0),
        )


def test_table_extension_removes_need_for_new_oneway_phase():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [0, 1, 2] * 10, "B": [0, 1] * 15}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=2.0),
    )

    table: ContingencyTable = (
        context.query(epsilon=1.0)
        .select("A")
        .contingency_table(
            keys={"A": [0, 1, 2]},
            algorithm=Fixed(queries=[Count(("A",))]),
        )
        .release()
    )

    table2: ContingencyTable = (
        context.query(epsilon=1.0)
        .select("A", "B")
        .contingency_table(
            keys={"B": [0, 1]},
            table=table,
            algorithm=Fixed(queries=[Count(("A", "B"))], oneway_split=0),
        )
        .release()
    )
    assert table2.schema == {"A": pl.Int64, "B": pl.Int64}


def test_integer_cuts_reject_precision_loss():
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    big = 2**63
    cutset = pl.Series("A", [big, big + 1000], dtype=pl.UInt64)
    assert _increasing(cutset).len() == 2

    with pytest.raises(ValueError, match="integer cuts must lie strictly between"):
        dp.mbi.make_contingency_table(
            dp.lazyframe_domain([dp.series_domain("A", dp.atom_domain(T="u64"))]),
            dp.frame_distance(dp.symmetric_distance()),
            dp.max_divergence(),
            d_in=[dp.polars.Bound(per_group=1)],
            d_out=1.0,
            cuts={"A": cutset.to_list()},
        )


@pytest.mark.parametrize("dtype_str", ["Float32", "Float64"], ids=ids)
def test_deindex_float_extreme_range(dtype_str):
    pytest.importorskip("polars")
    import numpy as np  # type: ignore[import-not-found]
    import polars as pl  # type: ignore[import-not-found]

    dtype = getattr(pl, dtype_str)
    max_value = np.finfo(getattr(np, dtype_str.lower())).max
    cuts = pl.Series("A", [-max_value, max_value / 2], dtype=dtype)
    keys = pl.Series("A", ["low", "middle", "high"])
    indices = np.ones(500, dtype=np.int64)
    values = _deindex(indices, keys, cuts)
    assert np.all(np.isfinite(values))
    assert np.all(values > cuts[0])
    assert np.all(values <= cuts[1])


@pytest.mark.parametrize(
    "algorithm",
    [
        AIM(queries=1, oneway_split=0),
        AIM(queries=1, oneway="unkeyed"),
    ],
    ids=["explicit-zero", "default-zero"],
)
def test_oneway_split_zero_adaptive_requires_prior_model(algorithm):
    pytest.importorskip("mbi")
    import polars as pl  # type: ignore[import-not-found]

    context = dp.Context.compositor(
        data=pl.LazyFrame({"A": [0, 1, 2] * 10}),
        privacy_unit=dp.unit_of(contributions=1),
        privacy_loss=dp.loss_of(epsilon=1.0),
    )
    with pytest.raises(ValueError, match="without a prior model"):
        context.query(epsilon=1.0).contingency_table(
            keys={"A": [0, 1, 2]},
            algorithm=algorithm,
        )
