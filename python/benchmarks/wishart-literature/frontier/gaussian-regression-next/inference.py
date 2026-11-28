"""Conditional Gaussian plug-in inference. Synthetic research, not a certified measurement."""
import itertools,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from correlated_regression import baseline, scalar, perturbations, gram_floor
from count_preserving import count_preserving


def mechanism(d,rho,precision):
    dg,dc,dq,lengths=perturbations(d)
    L=np.zeros((len(dg),len(dg)))
    L[:-3,:-3]=np.diag(1/np.sqrt(np.repeat(precision[:4],lengths[:4])))
    L[-3:,-3:]=np.linalg.solve(np.linalg.cholesky(scalar(precision)).T,np.eye(3))
    L/=np.sqrt(2*rho)
    return np.einsum('ki,kab->iab',L,dg),L.T@dc,L.T@dq,gram_floor(precision,(dg,dc,dq,lengths),rho)


def fit(G,C,Q,floor):
    G=G.copy(); p=G.shape[-1]; n=np.maximum(p+2,G[..., -1,-1]); G[..., -1,-1]=n
    l,U=np.linalg.eigh(G)
    inv=(U*(1/np.maximum(l,floor))[...,None,:])@U.swapaxes(-1,-2)
    b=(inv@C[...,None])[...,0]
    rss=Q-2*np.sum(b*C,axis=-1)+np.einsum('...i,...ij,...j->...',b,G,b)
    sig2=np.clip(rss/(n-p),0,1)
    Gp=(U*np.maximum(l,floor)[...,None,:])@U.swapaxes(-1,-2)
    return b,sig2,inv,Gp,n


def intervals(G,C,Q,noise,floor,boot_z,rng,boot_noise):
    dg,dc,dq=noise
    b,sig2,inv,Gp,n=fit(G,C,Q,floor)
    deriv=inv@(dc-dg@b).T
    se=np.sqrt(np.maximum(0,np.diag(sig2*inv+deriv@deriv.T)))
    classical=1.96*np.sqrt(np.maximum(0,np.diag(sig2*inv)))
    root=np.linalg.cholesky(Gp)
    Cstar=Gp@b+np.sqrt(sig2)*(boot_z@root.T)
    rssstar=sig2*rng.chisquare(max(1,n-len(b)),len(boot_z))
    Qstar=np.einsum('bi,ij,bj->b',Cstar,np.linalg.inv(Gp),Cstar)+rssstar
    Gs=Gp+np.einsum('bk,kij->bij',boot_noise,dg)
    Cs=Cstar+boot_noise@dc; Qs=Qstar+boot_noise@dq
    bs,*_=fit(Gs,Cs,Qs,floor)
    low,high=np.quantile(bs-b,[.025,.975],axis=0)
    return np.array([b-classical,b-1.96*se,b-high]),np.array([b+classical,b+1.96*se,b-low])


def main():
    r=np.random.default_rng(420779); rows=[]; reps=200; boots=199
    for d,n,rho,weak in itertools.product((2,8),(128,512,2048),(.25,2.),(False,True)):
        X=r.normal(size=(n,d))*.38/np.sqrt(d)
        if weak: X[:,-1]*=.25
        X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
        Z=np.column_stack((X,np.ones(n))); G=Z.T@Z
        b=np.r_[np.full(d,.15/np.sqrt(d)),.1]; sig=.15
        cov=[]; width=[]; clipped=0
        specs=[mechanism(d,rho,p) for p in (baseline(d),count_preserving(d))]
        for _ in range(reps):
            y=Z@b+r.normal(scale=sig,size=n); clipped+=np.count_nonzero(abs(y)>1); y=np.clip(y,-1,1)
            C=Z.T@y; Q=y@y; nz=r.normal(size=len(specs[0][0])); bz=r.normal(size=(boots,d+1)); bn=r.normal(size=(boots,len(nz)))
            rr=[];ww=[]
            for dg,dc,dq,floor in specs:
                lo,hi=intervals(G+np.einsum('k,kij->ij',nz,dg),C+nz@dc,Q+nz@dq,(dg,dc,dq),floor,bz,r,bn)
                rr.append((lo<=b)&(b<=hi));ww.append(hi-lo)
            cov.append(rr);width.append(ww)
        cv=np.mean(cov,axis=0); wd=np.mean(width,axis=0)
        rows.append(dict(d=d,n=n,rho=rho,weak=weak,clipped=int(clipped),coverage=cv.tolist(),width=wd.tolist()))
        print(d,n,rho,weak,np.round(cv[0].mean(axis=1),3),flush=True)
    out=dict(replicates=reps,bootstrap_draws=boots,methods=['classical','delta','basic_bootstrap'],designs=['baseline','count_preserving'],rows=rows)
    Path(__file__).with_name('inference-results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
