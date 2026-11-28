import itertools

import numpy as np
from scipy.special import logsumexp

from study import WEIGHTS, e_log, moments, simulate


def test_sensitivity():
    for x in itertools.product((-1., -.5, 0., .5, 1.), repeat=3):
        x = np.array(x)
        m = moments(x)
        for s in range(3):
            for new in (-1., -.5, 0., .5, 1.):
                y = x.copy()
                y[s] = new
                assert np.sum(WEIGHTS*(m-moments(y))**2) <= 16 + 1e-12
    assert np.sum(WEIGHTS*(moments(np.ones(3))-moments(np.array([1.,-1.,1.])))**2) == 16


def test_score_coordinates():
    x = np.array([.2, -.9, .3, .1])
    C,G,U,D,E = moments(x)
    for b in (-.9, 0., .8):
        s = x[:-1]*(x[1:]-b*x[:-1])
        np.testing.assert_allclose([C-b*G,U-2*b*(C+D)+b*b*(G+E)], [s.sum(), s@s])
        r = 1+abs(b)
        lam = np.array([sign*2.**(-k)/r for k in range(1,13) for sign in (-1,1)])
        c = (-np.log1p(-abs(lam)*r)-abs(lam)*r)/r**2
        expected = logsumexp(lam*s.sum()-c*(s@s))-np.log(len(lam))
        np.testing.assert_allclose(e_log(moments(x)[None,:], np.zeros(5), [b])[0,0], expected)


def test_bounded_simulator():
    for b in (0., .5, .9):
        for hetero in (False, True):
            x = simulate(np.random.default_rng(1), 128,b,.9,hetero,100)
            assert np.abs(x).max() <= 1
