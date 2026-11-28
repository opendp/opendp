"""Research adapter to OpenDP's existing NumPy and Gaussian measurements.

The joint input is a dense numeric matrix [X, Y] with a public column split.
No sklearn API or production constructor is proposed by this module.
"""
import math

import numpy as np
import opendp.prelude as dp
from opendp._internal import _make_transformation, _new_pure_function
from opendp.extras.numpy import NPArray2Domain, make_np_clamp
from encoding import Encoding


def make_joint(input_domain, input_metric, *, d, x_radius, y_radius, strategy="contrast"):
    dp.assert_features("contrib", "idealized-numerics")
    desc = input_domain.cast(NPArray2Domain)
    if input_metric != dp.symmetric_distance() or desc.num_columns is None or not 0 < d < desc.num_columns:
        raise ValueError("expected symmetric adjacency and a public positive column split")
    q = desc.num_columns - d
    enc = Encoding(d, q, desc.size, strategy)
    clamp = [make_np_clamp(dp.numpy.array2_domain(T=desc.T, size=desc.size, num_columns=k),
                           input_metric, radius, p=2)
             for k, radius in ((d, x_radius), (q, y_radius))]
    edits = 1 if desc.size is None else 2
    sensitivity = math.nextafter(math.sqrt(enc.sensitivity2), math.inf)

    def statistics(data):
        X = clamp[0](data[:, :d]) / x_radius
        Y = clamp[1](data[:, d:]) / y_radius
        Z = np.column_stack((X, np.ones(len(X))))
        return enc.encode(Z.T @ Z, Z.T @ Y, Y.T @ Y)

    t = _make_transformation(input_domain, input_metric,
        dp.vector_domain(dp.atom_domain(T=float, nan=False), size=int(enc.size)),
        dp.l2_distance(T=float), statistics, lambda distance: sensitivity * (distance // edits))
    return t, enc


def make_release(input_domain, input_metric, d_in, rho, *, d, x_radius, y_radius, strategy="contrast", delta=.05):
    t, enc = make_joint(input_domain, input_metric, d=d, x_radius=x_radius, y_radius=y_radius, strategy=strategy)
    if not t.map(d_in) > 0 or not 0 < rho < math.inf or not 0 < delta < 1:
        raise ValueError("expected a positive adjacency distance, budget and valid tail probability")
    def measurement(scale):
        return t >> dp.m.then_noise(dp.zero_concentrated_divergence(), scale)
    scale = dp.binary_search_param(measurement, d_in=d_in, d_out=rho, T=float)
    m = measurement(scale)
    if not m.check(d_in, rho):
        raise ValueError("privacy calibration exceeds budget")
    # Scale the real-arithmetic unit-step tail bound to the actual noise scale.
    floor = enc.floor(rho, delta) * (scale / enc.noise_scale(rho))
    return m >> _new_pure_function(enc.decode), floor


def check_native():
    dp.enable_features("contrib", "idealized-numerics")
    metric = dp.symmetric_distance()
    for n in (None, 1):
        domain = dp.numpy.array2_domain(T=float, num_columns=4, size=n, nan=False)
        t, enc = make_joint(domain, metric, d=2, x_radius=2., y_radius=3.)
        first = np.array([[8.,0.,6.,0.]])
        G,C,Q = enc.decode(t(first))
        np.testing.assert_allclose(G, [[1,0,1],[0,0,0],[1,0,1]], atol=1e-12)
        np.testing.assert_allclose(C, [[1,0],[0,0],[1,0]], atol=1e-12)
        np.testing.assert_allclose(Q, [[1,0],[0,0]], atol=1e-12)
        if n is None:
            for row in (np.zeros_like(first), np.array([[2.,0.,0.,0.]]), np.array([[0.,0.,3.,0.]]), first):
                np.testing.assert_allclose(np.linalg.norm(t(row)), t.map(1))
            step = 1
        else:
            second = np.array([[-2.,0.,0.,3.]])
            np.testing.assert_allclose(np.linalg.norm(np.asarray(t(first))-t(second)),t.map(2))
            assert t.map(1) == 0
            step = 2
        m, floor = make_release(domain, metric, step, 1., d=2, x_radius=2., y_radius=3.)
        assert m.check(step, 1.) and 0 < floor < math.inf
        G,C,Q = m(first)
        assert G.shape == (3,3) and C.shape == (3,2) and Q.shape == (2,2)
        np.testing.assert_array_equal(G,G.T)
        np.testing.assert_array_equal(Q,Q.T)
        assert all(np.isfinite(v).all() for v in (G,C,Q))
        if n is not None:
            assert G[-1,-1] == n

if __name__ == '__main__':
    check_native()
    print('native joint release checks passed')
