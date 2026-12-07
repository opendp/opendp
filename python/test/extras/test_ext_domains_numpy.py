from opendp.extras.numpy import _sscp_domain, arrayd_domain
import opendp.prelude as dp
import pytest
import re

np = pytest.importorskip("numpy")


def test_array2_domain():
    # missing norm
    with pytest.raises(ValueError):
        dp.numpy.array2_domain(p=2, T=float)
    # origin is wrong type
    with pytest.raises(ValueError):
        dp.numpy.array2_domain(norm=1, p=2, origin="a", T=float)
    # scalar origin must be at zero
    with pytest.raises(ValueError):
        dp.numpy.array2_domain(norm=1, p=2, origin=2, T=float)
    # origin must be consistent with num_columns
    with pytest.raises(ValueError):
        dp.numpy.array2_domain(
            norm=1, p=2, origin=np.array([1, 2]), num_columns=3, T=float
        )
    # origin array dtype must be numeric
    with pytest.raises(ValueError):
        dp.numpy.array2_domain(norm=1, p=2, origin=np.array([True, False]))

    with pytest.raises(ValueError):
        dp.numpy.array2_domain(norm=1, p=2, T="AnyTransformation")

    # origin defaults to zero
    assert dp.numpy.array2_domain(norm=1, p=2, T=float).descriptor.origin == 0
    # when num columns known, origin defaults to zero vector
    domain = dp.numpy.array2_domain(norm=1, p=2, num_columns=4)
    assert np.array_equal(domain.descriptor.origin, np.zeros(4))
    assert domain.member(np.array([[1.0, 0.0, 0.0, 0.0]]))

    domain = dp.numpy.array2_domain(norm=1, p=2, origin=np.array([1, 2]), T=float)
    assert domain.descriptor.num_columns == 2
    assert domain.descriptor.origin.dtype.kind == "f"

    assert dp.numpy.array2_domain(T=bool).member(np.array([[True, False]]))


def test_array2_domain_member():
    # missing norm
    domain = dp.numpy.array2_domain(
        norm=1, p=1, nan=False, size=2, num_columns=2, T=float
    )

    with pytest.warns(match="must be a numpy ndarray"):
        domain.member([1, 2, 3])
    with pytest.warns(match="must have data of type f64, got i64"):
        domain.member(np.array([[1, 2, 3]]))
    with pytest.warns(match="must be a 2-dimensional array"):
        domain.member(np.array([1.0, 2.0, 3.0]))
    with pytest.warns(match="must have 2 columns"):
        domain.member(np.array([[1.0, 2.0, 3.0]]))
    with pytest.warns(match="must not contain NaN values"):
        domain.member(np.array([[float("NaN"), 2.0]]))
    with pytest.warns(match="must have row norm at most 1"):
        domain.member(np.array([[1.0, 2.0]]))
    with pytest.warns(match="must have exactly 2 rows"):
        domain.member(np.array([[1.0, 0.0]]))
    assert domain.member(np.array([[1.0, 0.0], [1.0, 0.0]]))

    empty_domain = dp.numpy.array2_domain(
        norm=1, p=1, nan=False, num_columns=2, T=float
    )
    assert empty_domain.member(np.zeros((0, 2)))


def test_array2_domain_max_size():
    assert dp.numpy.array2_domain(T=float).descriptor.max_size is None
    assert dp.numpy.array2_domain(
        T=float, size=2, max_size=3
    ) == dp.numpy.array2_domain(T=float, size=2)
    with pytest.raises(ValueError, match="size must not exceed max_size"):
        dp.numpy.array2_domain(T=float, size=3, max_size=2)
    data = np.zeros((2, 1))
    original = dp.domain_of(data, infer=True)
    domain = original.replace(max_size=2)
    assert original.descriptor.max_size is None
    assert domain == dp.numpy.array2_domain(T=float, num_columns=1, max_size=2)
    assert domain.member(data)
    with pytest.warns(match="must have at most 2 rows"):
        assert not domain.member(np.zeros((3, 1)))
    assert original.member(np.zeros((3, 1)))
    with pytest.raises(ValueError, match="size must not exceed max_size"):
        domain.replace(size=3)

    context = dp.Context.compositor(
        data,
        dp.unit_of(contributions=1),
        dp.loss_of(rho=1.0),
        domain=lambda d: d.replace(max_size=2),
    )
    assert context.accountant.input_domain == domain
    with pytest.raises(TypeError, match="callable returning a Domain"):
        dp.Context.compositor(
            data,
            dp.unit_of(contributions=1),
            dp.loss_of(rho=1.0),
            domain=lambda d: d.descriptor,  # type: ignore[arg-type]
        )

    for unsupported in (
        dp.vector_domain(dp.atom_domain(T=float)),
        arrayd_domain(shape=(2, 1), T=float),
    ):
        with pytest.raises(NotImplementedError, match="does not support replacement"):
            unsupported.replace(size=2)


def test_array2_domain_cardinalities():
    with pytest.raises(ValueError, match="cardinalities ndim"):
        dp.numpy.array2_domain(cardinalities=np.array(2), T=int)
    with pytest.raises(ValueError, match="cardinalities dtype"):
        dp.numpy.array2_domain(cardinalities=[], T=int)
    with pytest.raises(ValueError, match="must be positive"):
        dp.numpy.array2_domain(cardinalities=[-1], T=int)
    with pytest.raises(ValueError, match="cardinalities length"):
        dp.numpy.array2_domain(cardinalities=[1, 2], num_columns=1, T=int)
    with pytest.raises(
        ValueError, match="cardinalities must be a list, ndarray or None"
    ):
        dp.numpy.array2_domain(cardinalities=True, num_columns=1, T=int)  # type: ignore[arg-type]

    domain = dp.numpy.array2_domain(cardinalities=[1, 2, 3], T=int)

    with pytest.warns(
        match=re.escape(
            "unique values in data ([2 1 1]) must not exceed cardinalities ([1 2 3])"
        )
    ):
        domain.member(np.array([[1, 1, 1], [2, 1, 1]], dtype=np.int32))
    assert domain.member(np.array([[1, 1, 1], [1, 1, 1]], dtype=np.int32))


def test_sscp_domain():
    with pytest.raises(ValueError):
        _sscp_domain(T=bool)

    domain = _sscp_domain(num_features=2, T=float)

    with pytest.warns(match="must be a numpy ndarray"):
        domain.member(False)
    with pytest.warns(match="must have data of type"):
        domain.member(np.array([[1, 2, 3]]))
    with pytest.warns(match="must be a square array"):
        domain.member(np.array([[1.0, 2.0, 3.0]]))
    with pytest.warns(match="must have 2 features"):
        domain.member(np.random.normal(size=(3, 3)))
    with pytest.warns(match="must have finite values"):
        domain.member(np.array([[float("NaN"), 2.0], [2.0, 1.0]]))
    with pytest.warns(match="must be symmetric"):
        domain.member(np.array([[1.0, 2.0], [1.0, 2.0]]))
    with pytest.warns(match="must be positive semi-definite"):
        domain.member(np.array([[1.0, 2.0], [2.0, 1.0]]))

    assert domain.member(np.array([[2.0, 1.0], [1.0, 2.0]]))


def test_arrayd_domain():
    with pytest.raises(ValueError, match="must be a tuple"):
        arrayd_domain(shape=None, T=bool)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="must be a tuple of positive integers"):
        arrayd_domain(shape=(-1, 2), T=bool)
    with pytest.raises(ValueError, match="must be a primitive type"):
        arrayd_domain(shape=(2, 1), T=dp.Measurement)

    domain = arrayd_domain(shape=(2, 1), T=float)

    with pytest.warns(match="must be a numpy ndarray"):
        domain.member(False)
    with pytest.warns(match="must have data of type"):
        domain.member(np.array([[1, 2, 3]]))
    with pytest.warns(match="must have shape"):
        domain.member(np.array([[1.0, 2.0, 3.0]]))

    assert domain.member(np.array([[2.0], [1.0]]))


def test_array2_norm_requires_idealized_numerics():
    dp.disable_features("idealized-numerics")
    try:
        with pytest.raises(dp.OpenDPException, match="idealized-numerics"):
            dp.numpy.array2_domain(norm=1.0, p=2, T=float)
        assert dp.numpy.array2_domain(T=float)
    finally:
        dp.enable_features("idealized-numerics")


def test_array2_domain_snapshots_origin():
    origin = np.array([1.0, 2.0])
    domain = dp.numpy.array2_domain(norm=1.0, p=2, origin=origin, T=float)
    valid = np.array([[1.0, 2.0]])
    assert domain.member(valid)

    origin[:] = np.nan
    stored = domain.descriptor.origin
    np.testing.assert_array_equal(stored, [1.0, 2.0])
    stored[:] = np.nan  # Mutating the returned descriptor must not affect membership.
    assert domain.member(valid)


def test_array2_domain_snapshots_cardinalities():
    cardinalities = np.array([2, 3])
    domain = dp.numpy.array2_domain(cardinalities=cardinalities, T="i64")
    valid = np.array([[0, 0], [1, 1]], dtype=np.int64)
    assert domain.member(valid)

    cardinalities[:] = 1
    stored = domain.descriptor.cardinalities
    np.testing.assert_array_equal(stored, [2, 3])
    stored[:] = 1
    assert domain.member(valid)


def test_numpy_descriptor_without_hbc(monkeypatch):
    import opendp.mod as mod
    from opendp.extras.numpy import NPArray2Domain

    monkeypatch.setattr(
        mod, "GLOBAL_FEATURES", mod.GLOBAL_FEATURES - {"honest-but-curious"}
    )
    dp.enable_features("contrib", "idealized-numerics")
    assert "honest-but-curious" not in mod.GLOBAL_FEATURES

    domain = dp.numpy.array2_domain(T=float, num_columns=2)
    assert domain.cast(NPArray2Domain).num_columns == 2
    trans = (domain, dp.symmetric_distance()) >> dp.numpy.then_np_clamp(
        norm=1.0, p=2, origin=np.array([1.0, 2.0])
    )
    expected = trans(np.array([[3.0, 4.0]]))
    desc = trans.output_domain.descriptor
    desc.origin[:] = np.nan
    assert trans.output_domain.member(expected)
    assert np.array_equal(trans(np.array([[3.0, 4.0]])), expected)


@pytest.mark.parametrize("p", [1, 2])
def test_array2_norm_memory_layout_invariant(p):
    from opendp.extras.numpy._norm import _rows_within_norm

    data = np.random.default_rng(0).normal(size=(4, 16))
    data /= np.linalg.norm(data, ord=p, axis=1, keepdims=True)
    expected = _rows_within_norm(data, 1.0, p)

    for layout in (np.asfortranarray(data), np.repeat(data, 2, axis=1)[:, ::2]):
        np.testing.assert_array_equal(layout, data)
        np.testing.assert_array_equal(_rows_within_norm(layout, 1.0, p), expected)


@pytest.mark.parametrize("p", [1, 2])
@pytest.mark.parametrize("T,dtype", [("i64", np.int64), ("u64", np.uint64)])
def test_integer_norm_checks_are_exact_near_large_origins(p, T, dtype):
    origin = 1 << 60
    domain = dp.numpy.array2_domain(
        T=T, norm=1.25, p=p, origin=np.array([origin, 0.5]), nan=False
    )
    assert domain.member(np.array([[origin, 0]], dtype=dtype))
    with pytest.warns(match="must have row norm"):
        assert not domain.member(np.array([[origin + 128, 0]], dtype=dtype))
    with pytest.warns(match="must have row norm"):
        assert not domain.member(np.array([[origin - 64, 0]], dtype=dtype))

    boundary = np.array([[origin + 1, 0]], dtype=dtype)
    if p == 1:
        with pytest.warns(match="must have row norm"):
            assert not domain.member(boundary)
    else:
        assert domain.member(boundary)


@pytest.mark.parametrize("norm", [float("nan"), float("inf")])
def test_array2_domain_rejects_nonfinite_norms(norm):
    with pytest.raises(ValueError, match="norm must be finite"):
        dp.numpy.array2_domain(T="i64", norm=norm, p=1)


@pytest.mark.parametrize("origin", [float("nan"), float("inf"), -float("inf")])
def test_array2_domain_rejects_nonfinite_origin(origin):
    with pytest.raises(ValueError, match="origin must be finite"):
        dp.numpy.array2_domain(T="i64", norm=1.0, p=1, origin=np.array([0.0, origin]))
