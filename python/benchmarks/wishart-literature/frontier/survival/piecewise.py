"""Public-grid piecewise exponential PH, ideal Gaussian research only."""
import argparse
import json
from pathlib import Path
from math import factorial
import numpy as np
from scipy.optimize import brentq
from statsmodels.datasets import heart

R = 1.5
DEGREE = 6
SCALE = np.sqrt([R**k/factorial(k) for k in range(DEGREE+1)])
K = np.arange(DEGREE+1)
GRID = np.linspace(-R,R,301)
EVAL = SCALE[:,None]*(GRID/R)**K[:,None]
DERIV = np.zeros_like(EVAL)
DERIV[1:] = SCALE[1:,None]*K[1:,None]/R*(GRID/R)**(K[1:,None]-1)
SENS = float(SCALE@SCALE+2)


def tree_factor(t):
    a = np.vstack([np.repeat(np.eye(t//k),k,axis=1) for k in (2**j for j in range(t.bit_length()))])
    h = a.T@a/t.bit_length()
    return np.linalg.cholesky(np.linalg.inv(h))


def encode(x,time,event,edges):
    """Fractional exit coordinates for exact normalized exposure."""
    t = len(edges)-1
    j = np.clip(np.searchsorted(edges[1:],time,side='left'),0,t-1)
    f = (time-edges[j])/np.diff(edges)[j]
    assert np.all((f>=0)&(f<=1))
    phi = SCALE[None,:]*x[:,None]**K
    m = np.zeros((t,len(K)))
    np.add.at(m,j,f[:,None]*phi)
    ok = j>0
    np.add.at(m,j[ok]-1,(1-f[ok,None])*phi[ok])
    d = np.bincount(j,weights=event,minlength=t)
    full = np.zeros_like(m); np.add.at(full,j,phi)
    return m,d,event@x,full,j


def reverse(m):
    return np.cumsum(m[::-1],axis=0)[::-1]


def coarse(a,d,edges,k):
    t = len(d); assert t%k==0
    w = np.diff(edges).reshape(k,-1)
    return (np.sum(a.reshape(k,-1,a.shape[-1])*w[:,:,None],axis=1)/w.sum(axis=1)[:,None], d.reshape(k,-1).sum(axis=1))


def fit(a,d,s,nref):
    d = np.maximum(d,0); s = np.clip(s,-d.sum(),d.sum())
    mu = np.clip((a@DERIV)/np.maximum(a@EVAL,.25*np.exp(-R)),-1,1)
    score = s-d@mu-.01*nref*GRID
    objective = np.r_[0,np.cumsum((score[1:]+score[:-1])/2)]
    return float(GRID[np.argmax(objective)])


def exact_fit(x,time,event,nref,edges=None,exposure=False):
    if edges is None:
        times = np.unique(time[event>0]); d = np.array([event[time==u].sum() for u in times]); a=(time[None,:]>=times[:,None]).astype(float)
    else:
        j=np.clip(np.searchsorted(edges[1:],time,side='left'),0,len(edges)-2)
        d=np.bincount(j,weights=event,minlength=len(edges)-1)
        a=np.clip((time[None,:]-edges[:-1,None])/np.diff(edges)[:,None],0,1) if exposure else (np.arange(len(d))[:,None]<=j[None,:]).astype(float)
    def score(b):
        w=np.exp(b*x); den=a@w; mu=np.divide(a@(w*x),den,out=np.zeros_like(den),where=den>0)
        return event@x-d@mu-.01*nref*b
    return -R if score(-R)<=0 else (R if score(R)>=0 else brentq(score,-R,R))


def check():
    rng=np.random.default_rng(1); edges=np.array([0.,.2,.5,1.,2.]); x=rng.uniform(-1,1,32); time=np.r_[0.,.2,.5,1.,2.,rng.uniform(0,2,27)]; event=np.ones(len(x))
    m,d,s,_,_=encode(x,time,event,edges)
    phi=SCALE[None,:]*x[:,None]**K
    a=np.clip((time[None,:]-edges[:-1,None])/np.diff(edges)[:,None],0,1)
    np.testing.assert_allclose(reverse(m),a@phi,atol=1e-12)
    c,dc=coarse(reverse(m),d,edges,2)
    mc,dd,_,_,_=encode(x,time,event,edges[::2]); np.testing.assert_allclose(c,reverse(mc)); np.testing.assert_allclose(dc,dd)
    # The upper endpoint gives the same saturated atom as the Cox exit.
    m,d,s,_,_=encode(np.ones(1),np.array([2.]),np.ones(1),edges)
    np.testing.assert_allclose(np.sum(m*m)+d@d+s*s,SENS)


def trial(x,time,event,edges,nref,rho,rng):
    t=len(edges)-1; m,d,s,full,_=encode(x,time,event,edges); sd=np.sqrt(SENS/(2*rho)); factor=tree_factor(t)
    ref=exact_fit(x,time,event,nref)
    rows=[]
    # Draw once for all coarsenings. Sharing z across competing strategies is
    # Monte Carlo coupling only, not a claim of joint release at one budget.
    z=rng.normal(size=m.shape); zd=rng.normal(size=t); zs=rng.normal()
    for name,a in [('iid',np.eye(t)),('tree',factor)]:
        nz=sd*(a@z); nd=sd*(a@zd); ns=sd*zs
        for k in (1,4,16,64):
            if k>t: continue
            c,dc=coarse(reverse(m),d,edges,k); cn,dn=coarse(reverse(m+nz),d+nd,edges,k)
            ee=edges[::t//k]; exact=exact_fit(x,time,event,nref,ee,True)
            poly=fit(c,dc,s,nref); private=fit(cn,dn,s+ns,nref)
            rows.append(('exposure-'+name,k,exact,poly,private,ref))
        b=exact_fit(x,time,event,nref,edges,False); p=fit(reverse(full),d,s,nref); v=fit(reverse(full+nz),d+nd,s+ns,nref)
        rows.append(('cox-'+name,t,b,p,v,ref))
    # Separately calibrated native k-bin release (including global exposure).
    for k in (1,4,16,64):
        if k>t: continue
        ee=edges[::t//k]; mm,dd,ss,_,_=encode(x,time,event,ee); a=tree_factor(k)
        exact=exact_fit(x,time,event,nref,ee,True); poly=fit(reverse(mm),dd,ss,nref)
        v=fit(reverse(mm+sd*(a@rng.normal(size=mm.shape))),dd+sd*(a@rng.normal(size=k)),ss+sd*rng.normal(),nref)
        rows.append(('exposure-native',k,exact,poly,v,ref))
    return rows


def run(reps):
    check(); rng=np.random.default_rng(20261128); results=[]
    h=heart.load_pandas().data
    hx=np.clip((h.age.to_numpy()-45)/25,-1,1); ht=np.minimum(h.survival.to_numpy(),730.); he=(h.censors.to_numpy()==1)&(h.survival.to_numpy()<=730.)
    for cohort,n,shape,horizon in [('heart',64,None,730.),('synthetic',256,1.,2.),('synthetic',256,2.,2.),('synthetic',1024,1.,2.),('synthetic',1024,2.,2.)]:
        for rho in (.5,2.):
            vals={}
            for _ in range(reps if cohort=='synthetic' else 4*reps):
                if cohort=='heart': x,time,event=hx,ht,he.astype(float)
                else:
                    x=rng.uniform(-1,1,n); e=(rng.exponential(size=n)*np.exp(-.7*x))**(1/shape); c=rng.exponential(2,n); time=np.minimum(np.minimum(e,c),horizon); event=(e<=np.minimum(c,horizon)).astype(float)
                for method,k,exact,poly,private,ref in trial(x,time,event,np.linspace(0,horizon,65),n,rho,rng):
                    vals.setdefault((method,k),[]).append([exact,ref,(exact-ref)**2,(poly-exact)**2,(private-exact)**2,(private-ref)**2,(private-.7)**2 if cohort=='synthetic' else 0.,private-exact,abs(private)==R])
            for (method,k),v in vals.items():
                results.append(dict(cohort=cohort,nref=n,shape=shape,rho=rho,method=method,k=k,metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,degree=DEGREE,sensitivity=SENS,heart_n=len(h),heart_events=int(he.sum()),metrics=['exact_coefficient','cox_reference','representation_mse','polynomial_mse','privacy_disagreement','cox_disagreement','population_mse_synthetic_only','privacy_bias','boundary_fraction'],results=results)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--repetitions',type=int,default=32); args=p.parse_args()
    result=run(args.repetitions); Path(__file__).with_name('piecewise-results.json').write_text(json.dumps(result,indent=2)+'\n')
