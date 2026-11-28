import itertools

import numpy as np

from study import compact, lower_radius, predictable_coordinates, log_tests


def test_one_sided_radius():
    rng = np.random.default_rng(4)
    for p in (1,2,4):
        beta = rng.uniform(-1,1,(20,p))
        bounds = lower_radius(beta)
        x = rng.uniform(-1,1,(5000,p))
        y = rng.choice([-1.,1.],len(x))
        r = (y[:,None]-x@beta.T)[...,None]*x[:,None,:]
        assert np.all(-r[...,None]*np.array([-1,1]) <= bounds+1e-12)
        for b,R in zip(beta,bounds):
            for i in range(p):
                for j,sign in enumerate((-1,1)):
                    A = 1+np.abs(b).sum()-abs(b[i]); B = sign*b[i]
                    u = min(1.,A/(-2*B)) if B < 0 else 1.
                    a = sign*np.sign(b); a[i] = u
                    np.testing.assert_allclose(-sign*u*(-sign-a@b),R[i,j])


def test_predictable_score_reconstruction():
    rng = np.random.default_rng(13)
    p = 3; x = rng.uniform(-1,1,(5,40)); beta = rng.uniform(-.3,.3,(4,p))
    s,g = predictable_coordinates(beta)
    z = np.lib.stride_tricks.sliding_window_view(x,p+1,axis=-1)[...,::-1]
    dirs = list(np.eye(p))
    for i,j in itertools.combinations(range(p),2):
        for sign in (-1,1):
            a = np.zeros(p); a[i]=.5; a[j]=.5*sign; dirs.append(a)
    a = z[...,1:]@np.array(dirs).T
    e = z[:,None,:,0]-np.einsum('rti,bi->rbt',z[...,1:],beta)
    m = compact.moments(x,p,True)
    np.testing.assert_allclose(np.einsum('rd,bud->rbu',m,s),np.einsum('rtu,rbt->rbu',a,e),atol=1e-12)
    np.testing.assert_allclose(m@g.T,(a*a).sum(axis=1),atol=1e-12)


def test_mixture_and_finite_outputs():
    rng=np.random.default_rng(91)
    beta=np.array([.2,.1]); n=20
    _,_,w,d2=compact.design(2,True)
    var=d2/(200*w)
    m=compact.moments(rng.uniform(-1,1,(1,n)),2,True)
    noisy=m+rng.normal(size=(200,len(w)))*np.sqrt(var)
    actual=log_tests(noisy,var,beta,n)
    # Bet sizes depend on var, so check combined arithmetic on same release.
    np.testing.assert_allclose(actual[2],np.logaddexp(actual[0],actual[1])-np.log(2))
    assert all(np.isfinite(a).all() for a in actual)
