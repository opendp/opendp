"""Ideal source codec reconstruction: fixed count no intercept, or private count intercept.

Not a native OpenDP call. All radii refer to the source's relaxed row domain.
"""
import numpy as np
from sklearn.linear_model import Ridge
from comparator_preflight import clip, svec, spectral_floor


def unsvec(v,d):
    i,j=np.triu_indices(d); A=np.zeros((d,d)); A[i,j]=v/np.where(i==j,1,np.sqrt(2)); A[j,i]=A[i,j]; return A


def codec(d,R,Y,case, instrument_radius=None):
    """Return physical row map, encoded linear factor, and one-edit radius.

    Fixed cases: one replacement (two symmetric edits); intercept: one addition.
    Fixed adaptive uses separately bounded weighted X and score cross blocks.
    """
    q=d*(d+1)//2;i,j=np.triu_indices(d);diag=np.flatnonzero(i==j)
    t=np.zeros(q+d+(d+2 if case=='intercept' else 0));t[diag]=1/np.sqrt(d)
    if case in ('fixed_ridge','fixed_adaptive'):
        g=1.;b=.5 if case=='fixed_ridge' else 1.
        H=1+d*((g+b)/g if case=='fixed_ridge' else 1.)
        F=np.eye(len(t))+(np.sqrt(H)-1)*np.outer(t,t)
        I=R if instrument_radius is None else instrument_radius
        weights=np.r_[np.full(q,np.sqrt(g)/R**2),np.full(d,np.sqrt(b)/(I*Y))]
        delta=np.sqrt(2*(g+b+b*b/(4*g))) if case=='fixed_ridge' else np.sqrt(2*g+4*b)
    elif case=='intercept':
        a=R**2;k=a+1;g=(a/k)**2;s=2*a/k**2;b=a/k;m=1/k**2
        weights=np.r_[np.full(q,np.sqrt(g)/R**2),np.full(d,np.sqrt(b)/(R*Y)),np.full(d,np.sqrt(s)/R),1/(Y*np.sqrt(k)),np.sqrt(m)]
        u=np.zeros(len(t));u[-1]=1; V=np.stack([t,u],axis=1)
        v=np.array([np.sqrt(d/g),-1/np.sqrt(m)])
        H=np.eye(2)+(g+s+b)*np.outer(v,v)
        F=np.eye(len(t))+V@(np.linalg.cholesky(H).T-np.eye(2))@V.T
        delta=np.sqrt(2.)
    else:raise ValueError(case)
    def row(x,y,instrument=None):
        raw=np.r_[svec(np.outer(x,x)),(x if instrument is None else instrument)*y]
        if case=='intercept':raw=np.r_[raw,x,y,1.]
        return raw
    return row,F*weights[None,:],delta


def verify():
    rng=np.random.default_rng(12012026);max_ratio={};max_cov={};max_err=0.
    for d in (2,5,16):
        for R,Y in ((.5,2.),(1.,1.),(2.,.7)):
            for case in ('fixed_ridge','fixed_adaptive','intercept'):
                I=2*R if case=='fixed_adaptive' else R
                row,A,D=codec(d,R,Y,case,instrument_radius=I); inv=np.linalg.inv(A)
                X=clip(rng.normal(size=(500,d)),R);Yv=rng.uniform(-Y,Y,len(X))
                Z=clip(rng.normal(size=(500,d)),I) if case=='fixed_adaptive' else X
                V=np.array([row(x,y,z) for x,y,z in zip(X,Yv,Z)]);Q=V@A.T
                vals=np.linalg.norm(Q if case=='intercept' else Q[::2]-Q[1::2],axis=1)/D
                max_ratio[case]=max(max_ratio.get(case,0.),vals.max());assert vals.max()<=1+1e-12
                np.testing.assert_allclose(Q@inv.T,V,rtol=1e-10,atol=1e-10)
                # Check physical-noise covariance on a small set of contrasts.
                W=rng.normal(size=(5,len(A))); J=W@inv; L=np.linalg.cholesky(J@J.T);E=rng.normal(size=(12000,len(A)))@J.T;white=np.linalg.solve(L,E.T)
                err=np.max(abs(np.cov(white)-np.eye(5)));max_cov[case]=max(max_cov.get(case,0),err);assert err<.05
                if case=='intercept':
                    q=d*(d+1)//2;v=inv@Q.sum(0);G=unsvec(v[:q],d);G=np.block([[G,v[q+d:q+2*d,None]],[v[q+d:q+2*d][None,:],v[-1:].reshape(1,1)]]);c=np.r_[v[q:q+d],v[-2]];pen=np.diag(np.r_[np.full(d,4.),0.]);b=np.linalg.solve(G+pen,c);ref=Ridge(alpha=4.,fit_intercept=True).fit(X,Yv);ref=np.r_[ref.coef_,ref.intercept_];max_err=max(max_err,np.max(abs(b-ref)));np.testing.assert_allclose(b,ref,rtol=1e-10,atol=1e-10)
    # Exact boundary contact for equal-radius replacement with normalized y=+/-1.
    row,A,D=codec(2,1.,1.,'fixed_ridge');x=np.array([1.,0.]);u=np.array([.25,np.sqrt(1-.25**2)]);np.testing.assert_allclose(np.linalg.norm(A@(row(x,1.)-row(u,-1.))),D,atol=1e-12)
    row,A,D=codec(2,1.,1.,'fixed_adaptive',instrument_radius=2.);u=np.array([0.,1.]);v=2*x;np.testing.assert_allclose(np.linalg.norm(A@(row(x,1.,v)-row(u,-1.,v))),D,atol=1e-12)
    print('max sampled normalized radius fractions',max_ratio)
    print('max whitened covariance errors',max_cov)
    print('max noiseless intercept ridge discrepancy',max_err)
    print('27 codec configurations, 9000 adjacent row checks; two analytic contacts passed')

if __name__=='__main__':verify()
