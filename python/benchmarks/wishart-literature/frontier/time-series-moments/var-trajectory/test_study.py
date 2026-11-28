import numpy as np
from study import basis, gram, mechanism, sensitivity2, simulate


def norm2(delta,E,w):
    return np.sum(w*np.einsum('kij,ij->k',E,delta)**2)


def test_basis_and_covariance():
    for d in (1,2,4):
        for p in (1,2,4):
            for adjacency in ('event','trajectory'):
                E,w=basis(d,p,adjacency,True)
                F,v=basis(d,p,adjacency,False)
                np.testing.assert_array_equal(E,F)
                flat=E.reshape(len(E),-1)
                np.testing.assert_allclose(flat@flat.T,np.eye(len(E)),atol=1e-14)
                assert np.all(w>=v)


def test_event_sensitivity():
    rng=np.random.default_rng(1)
    for d in (1,2,4):
        for p in (1,2,4):
            t=2*p+3
            E,w=basis(d,p,'event',True)
            x=np.zeros((1,t,d)); x[...,0]=1
            y=x.copy(); y[0,p,0]=-1
            bound=sensitivity2(p,t,'event')
            np.testing.assert_allclose(norm2(gram(x,p)-gram(y,p),E,w),bound)
            for _ in range(100):
                x=rng.normal(size=(1,t,d)); x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))
                y=x.copy(); z=rng.normal(size=d); z/=max(1,np.linalg.norm(z)); y[0,rng.integers(t)]=z
                assert norm2(gram(x,p)-gram(y,p),E,w)<=bound+1e-12


def test_trajectory_sensitivity():
    rng=np.random.default_rng(2)
    for d in (2,4):
        for p in (1,2,4):
            t=2*p+3; E,w=basis(d,p,'trajectory',True)
            x=np.zeros((1,t,d)); x[...,0]=1
            y=np.zeros_like(x); y[...,1]=1
            bound=sensitivity2(p,t,'trajectory')
            np.testing.assert_allclose(norm2(gram(x,p)-gram(y,p),E,w),bound)
            np.testing.assert_allclose(norm2(gram(x,p),E,w),bound)
            for _ in range(100):
                z=rng.normal(size=(2,t,d)); z/=np.maximum(1,np.linalg.norm(z,axis=-1,keepdims=True))
                assert norm2(gram(z[:1],p)-gram(z[1:],p),E,w)<=bound+1e-12


def test_generator():
    for p,phis in ((1,(.85,)),(2,(.5,.25))):
        x,B=simulate(np.random.default_rng(3),4,100,3,phis,True)
        assert np.linalg.norm(x,axis=-1).max()<=1
        assert B.shape==(3*p,3)


def test_directional_score_and_proxy():
    from inference import coordinates, log_test
    rng=np.random.default_rng(92); d=2; n,t=3,12
    x,_=simulate(rng,n,t,d,(.5,),True)
    E,var=mechanism(d,1,t,'trajectory',1.,True)
    G=gram(x,1); m=np.einsum('kij,ij->k',E,G)
    s,g=coordinates(E,d,[.2,.5])
    dirs=np.array([[1.,0.],[0.,1.],[1.,-1.],[1.,1.]])
    dirs/=np.linalg.norm(dirs,axis=-1,keepdims=True)
    a=x[:,:-1]@dirs.T; b=x[:,1:]@dirs.T
    for j,beta in enumerate((.2,.5)):
        np.testing.assert_allclose(s[j]@m,(a*(b-beta*a)).sum(axis=(0,1))/(t-1))
    np.testing.assert_allclose(g@m,(a*a).sum(axis=(0,1))/(t-1))
    for pred in (True,False):
        assert np.isfinite(log_test(m[None,:],E,var,[.2,.5],n,t,pred)).all()
