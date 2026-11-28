import itertools

import numpy as np

from study import accept, design, moments, score_coordinates, simulate


def test_exact_saturation_and_replacements():
    rng = np.random.default_rng(11)
    for p in (1,2,4,8):
        _, w, bound = design(p)
        x = np.ones(2*p+1)
        y = x.copy()
        y[p] = -1
        np.testing.assert_allclose(np.sum(w*(moments(x,p)-moments(y,p))**2), bound)
        for _ in range(300):
            x = rng.choice([-1.,-.75,0.,.75,1.],2*p+1)
            y = x.copy()
            y[rng.integers(len(x))] = rng.uniform(-1,1)
            assert np.sum(w*(moments(x,p)-moments(y,p))**2) <= bound+1e-10
    for values in itertools.product((-1.,0.,1.), repeat=5):
        x = np.array(values)
        for i in range(5):
            y = x.copy()
            y[i] = -x[i]
            _, w, bound = design(2)
            assert np.sum(w*(moments(x,2)-moments(y,2))**2) <= bound+1e-10


def test_score_reconstruction():
    rng = np.random.default_rng(12)
    for p in (1,2,4):
        x = rng.uniform(-1,1,(5,20))
        beta = rng.uniform(-.3,.3,(3,p))
        z = np.lib.stride_tricks.sliding_window_view(x,p+1,axis=-1)[...,::-1]
        score = (z[:,None,:,0]-np.einsum('rti,bi->rbt',z[...,1:],beta))[...,None]*z[:,None,:,1:]
        s,q = score_coordinates(beta)
        m = moments(x,p)
        np.testing.assert_allclose(np.einsum('rd,bid->rbi',m,s),score.sum(axis=2),atol=1e-12)
        np.testing.assert_allclose(np.einsum('rd,bid->rbi',m,q),(score**2).sum(axis=2),atol=1e-12)


def test_model_and_accept_shapes():
    beta = np.array([.5,-.2])
    x = simulate(np.random.default_rng(13),100,beta,.9,True,10)
    assert np.max(abs(x))<=1
    _, w, d2 = design(2)
    h,e = accept(moments(x,2),d2/(2*w),beta,100)
    assert h.shape == e.shape == (10,1)
