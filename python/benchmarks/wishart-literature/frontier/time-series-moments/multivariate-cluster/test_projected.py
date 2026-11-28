import numpy as np
from study import moments, coefficients, simulate, trace_noise, svec
import projected


def test_projection_exact():
    rng=np.random.default_rng(3)
    for d in (2,4,8,16):
        M,beta=simulate(rng,20,d,.6,.9); _,full,_=moments(M)
        i,j,index=projected.layout(d); k=d+1; m=k*(k+1)//2
        assert len(index)==d*m-d*(d-1)//2+1
        np.testing.assert_allclose(projected.moment(M),full[index],atol=1e-12)
        _,f,_=coefficients(beta); c=projected.coefficients(beta)
        np.testing.assert_allclose(f[...,index],c)
        assert np.count_nonzero(f[...,np.setdiff1d(np.arange(len(full)),index)])==0
        z=rng.normal(size=(5,len(full)))
        q=trace_noise(z,svec(np.eye(m)),1.)
        np.testing.assert_allclose(projected.noise(z[:,index],d,1.),q[:,index],atol=1e-12)
        np.testing.assert_allclose(q@f[0].T,projected.noise(z[:,index],d,1.)@c[0].T,atol=1e-12)


def test_projected_sensitivity():
    rng=np.random.default_rng(11)
    for d in (2,4,8):
        M,_=simulate(rng,20,d,.6,.9); i,j,_=projected.layout(d)
        p=np.array([projected.moment(m[None]) for m in M]); D=p[::2]-p[1::2]
        assert np.max(np.sum(D*D,axis=1)+np.sum(D[:,i==j],axis=1)**2)<=2+1e-12
        x=np.zeros((2,d+1,d+1)); x[0,0,0]=x[1,1,1]=1
        D=projected.moment(x[:1])-projected.moment(x[1:])
        np.testing.assert_allclose(D@D,2)
