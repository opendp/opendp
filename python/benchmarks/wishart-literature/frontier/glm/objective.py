"""Gaussian objective perturbation, public N, ideal add/remove accounting."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit, log_ndtr
from scipy.optimize import brentq
from sklearn.datasets import load_breast_cancer, load_digits
from local import clip, trial

TAU=1e-5
REPAIR=.01


def jacobian_cost(lam, beta=.25):
    return -np.log1p(-beta/lam) if lam>beta else np.inf


def rho_bound(lam, sigma, L=1., beta=.25):
    return jacobian_cost(lam,beta)+.5*(L/sigma)**2+np.sqrt(2/np.pi)*L/sigma


def rdp_bound(alpha,lam,sigma,L=1.,beta=.25):
    t=(alpha-1)*L/sigma
    return jacobian_cost(lam,beta)+alpha*.5*(L/sigma)**2+(np.log(2)+log_ndtr(t))/(alpha-1)


def calibrate(N,ridge,rho,alpha=None):
    lam=N*ridge; budget=rho*(1-REPAIR)
    j=jacobian_cost(lam)
    if alpha is None:
        if j>=budget:return None
        # solve q^2/2+c*q+j=budget, stably
        c=np.sqrt(2/np.pi); q=2*(budget-j)/(np.sqrt(c*c+2*(budget-j))+c)
        sigma=1/q
    else:
        if j>=alpha*budget:return None
        q=brentq(lambda q:rdp_bound(alpha,lam,1/q)-alpha*budget,1e-12,np.sqrt(2*budget))
        sigma=1/q
    out=2*TAU/(lam*np.sqrt(2*rho*REPAIR))
    return sigma,out


def solve(X,y,lam,b):
    d=X.shape[1];t=np.zeros(d)
    def f(t):
        a=X@t;p=expit(a)
        return np.sum(np.logaddexp(0,a)-y*a)+lam*t@t/2+b@t, X.T@(p-y)+lam*t+b, p
    for _ in range(100):
        v,g,p=f(t)
        if np.linalg.norm(g)<=TAU:return t,float(np.linalg.norm(g))
        H=(X.T*(p*(1-p)))@X+lam*np.eye(d);step=np.linalg.solve(H,g);s=1.
        # avoid cancellation in objective near convergence
        if np.linalg.norm(g)<1e-3:t=t-step;continue
        while f(t-s*step)[0]>v-1e-4*s*(g@step):s*=.5
        t=t-s*step
    raise RuntimeError('solver residual target not met; benchmark failed')


def compare(X,y,V,z,beta,R,rho,N,rng):
    ridge=.02;lam=N*ridge;d=X.shape[1]
    out=trial(X,y,V,z,R,rho,N,beta,rng)
    # local.trial reference is exact constrained; recover it separately.
    from local import fit
    def loss(t):
        a=X@t;return np.mean(np.logaddexp(0,a)-y*a)+ridge*t@t/2,X.T@(expit(a)-y)/N+ridge*t
    ref=fit(loss,d,R)
    def rec(k,t):
        a=V@t;out[k]=[float(np.sum((t-ref)**2)),float(np.mean(np.logaddexp(0,a)-z*a)),float(np.sum((t-beta)**2))]
    oracle,_=solve(X,y,lam,np.zeros(d));rec('unconstrained-clip-oracle',clip(oracle,R))
    e,er=rng.normal(size=(2,d));res=[]
    for key,alpha in [('op-zcdp',None),('op-rdp8',8.)]:
        par=calibrate(N,ridge,rho,alpha)
        if par is None:continue
        sigma,sout=par;t,r=solve(X,y,lam,e*sigma);res.append(r);rec(key,clip(t+sout*er,R))
    return out,max(res,default=0.)


def run(reps):
    rng=np.random.default_rng(881);rows=[];maxres=0.
    def aggregate(kind,N,d,R,rho,samples):
        nonlocal maxres
        agg={}
        for X,y,V,z,beta in samples:
            out,r=compare(X,y,V,z,beta,R,rho,N,rng);maxres=max(maxres,r)
            for k,v in out.items():agg.setdefault(k,[]).append(v)
        rows.append(dict(kind=kind,N=N,d=d,R=R,rho=rho,reps=reps,metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
    for N,d,R,rho in it.product([256,2048],[3,8],[1.,4.],[.1,1.]):
        def samples():
            for _ in range(reps):
                beta=rng.normal(size=d);beta*=.8*R/np.linalg.norm(beta);X=clip(rng.normal(size=(N+512,d))/np.sqrt(d));y=rng.binomial(1,expit(X@beta))
                yield X[:N],y[:N],X[N:],y[N:],beta
        aggregate('synthetic',N,d,R,rho,samples())
    # Public data; fixed feature subsets and public transforms, not data-fitted standardization.
    bc=load_breast_cancer(); dg=load_digits()
    for kind,X,y in [('cancer',bc.data[:,[0,1,4,5]]/np.array([30,40,.2,.4]),bc.target),('digits',dg.data[:,[10,13,18,21,42,45,50,53]]/16,dg.target%2)]:
        X=clip(X);N=int(.7*len(X));d=X.shape[1]
        for R,rho in it.product([1.,4.],[.1,1.]):
            def samples():
                for _ in range(reps):
                    ix=rng.permutation(len(X));a,b=ix[:N],ix[N:];yield X[a],y[a],X[b],y[b],np.zeros(d)
            aggregate(kind,N,d,R,rho,samples())
    return rows,maxres


def checks():
    for N,ridge,rho in it.product([128,256,2048],[.001,.005,.02],[.01,.1,1.]):
        for alpha in [None,8.]:
            p=calibrate(N,ridge,rho,alpha)
            if p is None:continue
            s,o=p;lam=N*ridge;repair=2*TAU**2/(o*o*lam*lam)
            if alpha is None:
                assert rho_bound(lam,s)+repair<=rho+1e-10
                for a in [1.0001,1.01,2.,8.,32.,128.]:assert rdp_bound(a,lam,s)/a+repair<=rho+1e-9
            else:assert rdp_bound(alpha,lam,s)+alpha*repair<=alpha*rho+1e-9
    print('calibration checks passed')

if __name__=='__main__':
    checks(); rows,m=run(int(sys.argv[1]) if len(sys.argv)>1 else 6)
    Path(__file__).with_name('objective-results.json').write_text(json.dumps(dict(rows=rows,max_residual=m),indent=2)+'\n')
    print('max residual',m)
    for N in [256,2048]:
        for rho in [.1,1.]:print('calibration',N,rho,calibrate(N,.02,rho),calibrate(N,.02,rho,8.))
    for R in [1.,4.]:
        r=[r for r in rows if r['kind']=='synthetic' and r['R']==R]
        print('synthetic R',R)
        for k in ['global2','global4','local-0.25-0.5','gd40-average','op-zcdp','op-rdp8','unconstrained-clip-oracle']:
            print(k, np.median([v['metrics'][k][0] for v in r]))
    for kind in ['cancer','digits']:
        r=[r for r in rows if r['kind']==kind];print(kind)
        for k in ['global2','global4','local-0.25-0.5','gd40-average','op-zcdp','op-rdp8','unconstrained-clip-oracle']:
            print(k, np.median([v['metrics'][k][0] for v in r]),np.median([v['metrics'][k][1]-v['metrics']['exact'][1] for v in r]))
