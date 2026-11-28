import itertools
import numpy as np
from study import design,moments,coordinates


def test_sensitivity_and_saturation():
    rng=np.random.default_rng(23)
    for p in (1,2,4,8):
        _,_,w,d2=design(p,True)
        x=np.ones(2*p+1); y=x.copy(); y[p]=-1
        np.testing.assert_allclose(np.sum(w*(moments(x,p,True)-moments(y,p,True))**2),d2)
        for _ in range(250):
            x=rng.uniform(-1,1,2*p+1); y=x.copy(); y[rng.integers(len(x))]=rng.uniform(-1,1)
            assert np.sum(w*(moments(x,p,True)-moments(y,p,True))**2)<=d2+1e-10
    for x in itertools.product((-1.,0.,1.),repeat=5):
        x=np.array(x); m=moments(x,2,True); _,_,w,d2=design(2,True)
        for i in range(5):
            for b in (-1.,0.,1.):
                y=x.copy(); y[i]=b
                assert np.sum(w*(m-moments(y,2,True))**2)<=d2+1e-10


def test_score_reconstruction_and_gram_variance():
    rng=np.random.default_rng(24)
    for p in (1,2,4,8):
        x=rng.uniform(-1,1,(5,20)); beta=rng.uniform(-.2,.2,(3,p))
        z=np.lib.stride_tricks.sliding_window_view(x,p+1,axis=-1)[...,::-1]
        score=(z[:,None,:,0]-np.einsum('rti,bi->rbt',z[...,1:],beta))[...,None]*z[:,None,:,1:]
        for compact in (False,True):
            s,q,o=coordinates(beta,compact,x.shape[-1]); m=moments(x,p,compact)
            np.testing.assert_allclose(np.einsum('rd,bid->rbi',m,s),score.sum(axis=2),atol=1e-12)
            np.testing.assert_allclose(np.einsum('rd,bid->rbi',m,q)+o,(score**2).sum(axis=2),atol=1e-12)
        a,_,w,d2=design(p,False); _,_,wc,dc2=design(p,True)
        np.testing.assert_array_equal(w[:len(a)],wc[:len(a)]); assert d2==dc2
        assert len(wc)<=len(w)
