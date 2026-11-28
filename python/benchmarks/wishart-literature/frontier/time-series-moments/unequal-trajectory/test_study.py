import numpy as np
from study import basis, coefficients, contribution, directions, information, log_test, simulate


def test_sensitivity_and_saturation():
    rng=np.random.default_rng(1)
    for d in (1,2,4):
        E=basis(d)
        for a in (1.,.75,.5):
            H=information(E,a)
            for L in (4,16,64):
                x=rng.normal(size=(50,L+1,d)); x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))
                q=contribution(x,E,(4,64),a)
                assert np.max(np.einsum('ri,ij,rj->r',q,H,q))<=5+1e-12
            for L in (4,64):
                x=np.zeros((1,L+1,d)); x[...,0]=1
                q=contribution(x,E,(4,64),a)[0]
                np.testing.assert_allclose(q@H@q,5)


def test_score_proxy_and_covariance():
    rng=np.random.default_rng(2); E=basis(2); beta=.45; u=directions(2)
    data=[simulate(rng,3,L,2,beta,True) for L in (4,16,64)]
    S=sum(((x[:,:-1]@u.T)*((x[:,1:]-beta*x[:,:-1])@u.T)).sum(axis=(0,1))/(x.shape[1]-1) for x in data)
    V=sum(((x[:,:-1]@u.T)**2).sum(axis=(0,1))/(x.shape[1]-1)**2 for x in data)
    for a in (1.,.75,.5):
        m=sum(contribution(x,E,(4,64),a).sum(axis=0) for x in data)
        s,v=coefficients(E,[beta],(4,64),a)
        np.testing.assert_allclose(s[0]@m,S,atol=1e-12)
        if a==1:
            assert np.all(v@m>=V-1e-12)
        else:
            np.testing.assert_allclose(v@m,V,atol=1e-12)
        cov=2.5*np.linalg.inv(information(E,a))
        assert cov[len(E),len(E)]<2.5
        assert np.isfinite(log_test(m[None,:],cov,E,[beta],(4,64),a)).all()
