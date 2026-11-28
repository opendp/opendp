import numpy as np
from study import bartlett, contributions, basis, noise, markov_scores, cluster_contribution, exact_variance, trace_bound, joint_cluster_noise


def test_bartlett_identity_and_bound():
    rng=np.random.default_rng(1)
    for d in (1,2,4):
        x=rng.normal(size=(40,12,d)); x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))
        for b in (1,2,5,12):
            H=np.einsum('nti,ntj->nij',x,x)
            for h in range(1,b):
                C=np.einsum('nti,ntj->nij',x[:,h:],x[:,:-h]); H+=(1-h/b)*(C+C.swapaxes(-1,-2))
            np.testing.assert_allclose(bartlett(x,b),H,atol=1e-12)
            A=contributions(x,b)
            assert np.linalg.eigvalsh(A).min()>-1e-12
            assert np.trace(A,axis1=-2,axis2=-1).max()<=trace_bound(12,b)+1e-12
            D=A[::2]-A[1::2]
            assert np.max(np.sum(D*D,axis=(-1,-2))+np.trace(D,axis1=-2,axis2=-1)**2)<=2+1e-12


def test_saturation_and_covariance():
    A=np.diag([1.,0.]); B=np.diag([0.,1.]); D=A-B
    assert np.sum(D*D)+np.trace(D)**2==2
    assert np.sum(A*A)+np.trace(A)**2==2
    for d in (1,2,4):
        E=basis(d); flat=E.reshape(len(E),-1)
        np.testing.assert_allclose(flat@flat.T,np.eye(len(E)),atol=1e-14)
        z=np.eye(len(E)); a=noise(d,1,False,z); b=noise(d,1,True,z)
        np.testing.assert_allclose(b[0],a[0]/np.sqrt(1+d)); np.testing.assert_array_equal(b[1:],a[1:])


def test_markov_covariance_formula():
    rng=np.random.default_rng(2); x=markov_scores(rng,40000,12,2,.8)
    np.testing.assert_allclose(np.linalg.norm(x,axis=-1),1)
    np.testing.assert_allclose(cluster_contribution(x).mean(axis=0),np.eye(2)*exact_variance(12,2,.8),atol=.006)


def test_sharp_trace_bound_and_joint_query():
    rng=np.random.default_rng(3)
    for L in (4,12,32):
        for b in (1,2,L):
            x=np.ones((1,L,1))
            np.testing.assert_allclose(contributions(x,b)[0,0,0],trace_bound(L,b))
    for d in (1,2,4):
        x=rng.normal(size=(1000,d)); x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))
        y=rng.normal(size=(1000,d)); y/=np.maximum(1,np.linalg.norm(y,axis=-1,keepdims=True))
        D=x[...,None]*x[:,None,:]-y[...,None]*y[:,None,:]
        assert np.max(np.sum((x-y)**2,axis=-1)+.5*np.sum(D*D,axis=(-2,-1))+1.5*np.trace(D,axis1=-2,axis2=-1)**2)<=4+1e-12
        u=np.zeros(d); u[0]=1
        assert np.sum((u-(-u))**2)==4
        z=np.eye(len(basis(d))); zm=np.zeros((len(z),d))
        _,C=joint_cluster_noise(d,1,zm,z)
        np.testing.assert_allclose(C[0],2*basis(d)[0]/np.sqrt(1+3*d))
        np.testing.assert_allclose(C[1:],2*basis(d)[1:])
