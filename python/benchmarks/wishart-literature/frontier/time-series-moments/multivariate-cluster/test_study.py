import numpy as np
from study import moments, coefficients, simulate, trace_noise, log_tests, svec


def test_score_reconstruction():
    rng=np.random.default_rng(1)
    for d in (2,4,8):
        M,beta=simulate(rng,20,d,.6,.9); w,f,c=moments(M)
        s,F,C=coefficients(beta); r=M[:,:d,-1]-M[:,:d,:d]@beta
        np.testing.assert_allclose(s[0]@w,r.mean(0),atol=1e-12)
        np.testing.assert_allclose(F[0]@f,(r*r).mean(0),atol=1e-12)
        np.testing.assert_allclose(C[0]@c,(r*r).mean(0),atol=1e-12)


def test_bounds_and_saturation():
    rng=np.random.default_rng(2)
    for d in (2,4,8):
        M,_=simulate(rng,20,d,.6,.9); q=[moments(m[None]) for m in M]
        w,f,c=map(np.array,zip(*q)); tf=svec(np.eye(w.shape[1])); tc=np.tile(svec(np.eye(d+1)),d)
        for a,t in ((f,tf),(c,tc)):
            D=a[::2]-a[1::2]
            assert np.max(np.sum(D*D,axis=1)+(D@t)**2)<=2+1e-12
        p=np.zeros((2,d+1,d+1)); p[0,0,0]=p[1,1,1]=1
        for a,b in zip(moments(p[:1]),moments(p[1:])): np.testing.assert_allclose(np.sum((a-b)**2),2)


def test_covariance_and_evalues():
    rng=np.random.default_rng(3); M,beta=simulate(rng,10,2,.6,.9); w,f,c=moments(M); t=svec(np.eye(6))
    L=trace_noise(np.eye(len(t)),t,1.)
    np.testing.assert_allclose(L.T@L,np.linalg.inv(np.eye(len(t))+np.outer(t,t)),atol=1e-12)
    for mode,q,t in [('gram',None,None),('proxy',None,None),('full',f,svec(np.eye(6))),('compact',c,np.tile(svec(np.eye(3)),2))]:
        actual=log_tests(w[None,:],None if q is None else q[None,:],.01,.02,t,beta,10,mode)
        assert actual.shape==(1,1) and np.isfinite(actual).all()


def test_proxy_bound():
    rng=np.random.default_rng(12)
    for d in (2,4,8):
        x=rng.normal(size=(30,20,d+1)); x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))
        M=np.einsum('nti,ntj->nij',x,x)/20
        beta=rng.normal(size=d); v=np.r_[-beta,1.]
        assert np.all((M[:,:d,:]@v)**2<=np.diagonal(M,axis1=1,axis2=2)[:,:d]*(v@v)+1e-12)
