import numpy as np
from study import encode, stats, covariance, score_coordinates, simulate, e_log


def test_disk_and_saturation():
    rng=np.random.default_rng(2)
    xy=rng.normal(size=(50,30,2)); xy/=np.maximum(1,np.linalg.norm(xy,axis=-1,keepdims=True))
    w=encode(np.mean(xy[...,0]**2,axis=1),np.mean(xy[...,0]*xy[...,1],axis=1))
    assert np.linalg.norm(w,axis=1).max()<=1+1e-12
    # All points on the unit circle are attainable by a constant trajectory.
    t=np.linspace(0,2*np.pi,100)
    x=np.cos(t/2); y=np.sin(t/2)
    np.testing.assert_allclose(encode(x*x,x*y),np.stack([np.cos(t),np.sin(t)],axis=-1),atol=1e-12)
    D=w[:25,:,None]*w[:25,None,:]-w[25:,:,None]*w[25:,None,:]
    assert np.max(np.sum((w[:25]-w[25:])**2,axis=1)+.5*np.sum(D*D,axis=(1,2))+1.5*np.trace(D,axis1=1,axis2=2)**2)<=4
    assert np.sum((encode(1.,0.)-encode(0.,0.))**2)==4


def test_score_and_noise():
    rng=np.random.default_rng(3)
    a,c=simulate(rng,12,30,16,.6,.9)
    w=encode(a,c); assert np.max(np.linalg.norm(w,axis=-1))<=1
    m=stats(w)
    for b in (-.8,0.,.5):
        s,so,q,qo=score_coordinates([b]); r=c-b*a
        np.testing.assert_allclose(m@s[0]+so[0],r.mean(axis=1),atol=1e-12)
        np.testing.assert_allclose(m@q[0]+qo[0],(r*r).mean(axis=1),atol=1e-12)
    cov=covariance(100,1.)
    np.testing.assert_allclose(np.linalg.eigvalsh(cov[2:,2:]),[4/70000,4/10000,4/10000])
    assert np.isfinite(e_log(m,cov,[.5],100)).all()


def test_evalue_reconstruction_and_gaussian_correction():
    # Test the exponential identity conditional on fixed true moments.
    rng=np.random.default_rng(4); b=.5; n=64; cov=covariance(n,2.)
    s,so,q,qo=score_coordinates([b]); lam=.1; k=.01
    a=n*(lam*s[0]-k*q[0]); var=a@cov@a
    eta=rng.multivariate_normal(np.zeros(5),cov,size=50000)
    assert abs(np.exp(eta@a-var/2).mean()-1)<.02
