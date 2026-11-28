import numpy as np
from projection import decode, log_test, outer_box, penalty_bound, dual_bound, projected, svec, simulate


def test_decode():
    rng=np.random.default_rng(4)
    for d in (2,4,8):
        M,beta=simulate(rng,30,d,.6,.9)
        G,Q=decode(svec(M.mean(0)),projected.moment(M),d)
        np.testing.assert_allclose(G,M.mean(0))
        v=np.r_[-beta,1.]
        np.testing.assert_allclose(np.einsum('i,dij,j->d',v,Q,v),((M[:,:d]@v)**2).mean(0))


def test_upper_penalty():
    rng=np.random.default_rng(12)
    for d in (2,4,8):
        X=rng.normal(size=(d,d+1,d+1)); Q=X+X.swapaxes(-1,-2)
        lo=rng.uniform(-.8,0,d); hi=rng.uniform(0,.8,d)
        b=rng.uniform(lo,hi,(2000,d)); b=b[np.linalg.norm(b,axis=1)<=1]
        v=np.column_stack([-b,np.ones(len(b))]); q,s=penalty_bound(Q,lo,hi,1.)
        assert np.all(np.einsum('bi,dij,bj->bd',v,Q,v)<=q+1e-10)
        assert np.all((np.sum(v*v,axis=1)[:,None]+b*b)/2<=s+1e-10)


def test_dual_certificate_and_projection():
    rng=np.random.default_rng(7)
    for d in (2,4,8):
        lo=np.full(d,-1.); hi=-lo; A=rng.normal(size=(2*d,d)); b=np.ones(2*d)
        c=rng.normal(size=d); U=dual_bound(c,A,b,lo,hi)
        x=rng.uniform(lo,hi,(2000,d)); x=x[np.all(x@A.T<=b,axis=1)]
        assert np.all(x@c<=U+1e-10)
        n=2048; M,beta=simulate(rng,n,d,.6,.9)
        vm=1/(.75*n*n); vq=4/(n*n)
        m=svec(M.mean(0)); q=projected.moment(M)
        G,Q=decode(m+rng.normal(size=m.shape)*np.sqrt(vm),q+projected.noise(rng.normal(size=q.shape),d,vq),d)
        lo,hi=outer_box(G,Q,vm,vq,n)
        b=rng.uniform(-1,1,(10000,d)); b=b[np.linalg.norm(b,axis=1)<=1]
        b=np.concatenate([b,beta[None,:]])
        b=b[log_test(G,Q,vm,vq,b,n)<=np.log(20)]
        assert np.all((b>=lo-1e-8)&(b<=hi+1e-8))
