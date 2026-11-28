"""Ideal add/remove logistic OP profile comparison; no certified numerics."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import log_ndtr, expit
from scipy.optimize import brentq
from local import clip, fit, trial
from objective import solve, TAU


def gaussian_delta(eps, mu):
    a=log_ndtr(mu/2-eps/mu)
    b=eps+log_ndtr(-mu/2-eps/mu)
    return float(np.exp(a)*(-np.expm1(min(0., b-a))))


def half_delta(eps,mu,j):
    c=eps-j-mu*mu/2
    if c>=0:return min(1.,2*gaussian_delta(eps-j,mu))
    return min(1.,-np.expm1(c)+np.exp(c)*2*gaussian_delta(mu*mu/2,mu))


def invert(eps,delta,fun=gaussian_delta):
    return brentq(lambda m:fun(eps,m)-delta,1e-7,20.,xtol=1e-13)


def calibration(N,eps,delta,ridge=.02):
    lam=N*ridge; j=np.log1p(.25/lam); oldj=-np.log1p(-.25/lam)
    # Basic composition: public 1% epsilon and delta for approximate solver repair.
    ep,dp=.99*eps,.99*delta
    if ep<=oldj or ep<=j:raise ValueError('profile shift exceeds budget')
    m=invert(eps,delta); mp=invert(ep,dp,lambda e,q:half_delta(e,q,oldj))
    ms=invert(ep-j,dp); mr=invert(.01*eps,.01*delta)
    return m*m/2,1/mp,1/ms,2*TAU/(lam*mr)


def checks():
    # Test density ratio for actual scalar neighbor pairs at many outputs.
    rng=np.random.default_rng(913); max_violation=-np.inf
    for _ in range(100):
        X=rng.uniform(-1,1,30);y=rng.integers(0,2,30);z=rng.uniform(-1,1)*(2*rng.integers(0,2)-1)
        lam=float(rng.uniform(.05,10));sig=float(rng.uniform(.1,10));t=rng.uniform(-20,20,1000)
        p=expit(t[:,None]*X); b=-(p-y)@X-lam*t;H=(p*(1-p))@(X*X)+lam
        g=-expit(-t*z)*z;h=expit(-t*z)*expit(t*z)*z*z;bp=b-g
        ell=np.log(H/(H+h))+(bp*bp-b*b)/(2*sig*sig)
        q=1/sig;sgn=np.sign(z);j=np.log1p(.25/lam)
        fwd=np.maximum(0,q*sgn*b/sig+q*q/2);rev=j+np.maximum(0,-q*sgn*bp/sig+q*q/2)
        max_violation=max(max_violation,float(np.max(ell-fwd)),float(np.max(-ell-rev)))
        assert np.all(ell<=fwd+1e-9) and np.all(-ell<=rev+1e-9)
    print('100000 scalar pairs both directions; max bound residual',max_violation)
    for N,e in it.product([256,2048],[.5,1.,3.]):
        rho,p,s,o=calibration(N,e,1e-6)
        print('cal',N,e,rho,p,s,o, 'signed/gaussian',s*np.sqrt(2*rho))


def run(reps):
    rng=np.random.default_rng(914);rows=[];maxres=0.
    for N,d,R,eps in it.product([256,2048],[3,8],[1.,4.],[.5,3.]):
        delta=1e-6;rho,old,new,repair=calibration(N,eps,delta);agg={}
        for _ in range(reps):
            beta=rng.normal(size=d);beta*=.8*R/np.linalg.norm(beta)
            X=clip(rng.normal(size=(N+512,d))/np.sqrt(d));y=rng.binomial(1,expit(X@beta));X,V=X[:N],X[N:];y,z=y[:N],y[N:]
            out=trial(X,y,V,z,R,rho,N,beta,rng)
            def loss(t):
                a=X@t;return np.mean(np.logaddexp(0,a)-y*a)+.01*t@t,X.T@(expit(a)-y)/N+.02*t
            ref=fit(loss,d,R);e,er=rng.normal(size=(2,d))
            for key,s in [('op-half',old),('op-signed',new)]:
                t,r=solve(X,y,.02*N,s*e);maxres=max(maxres,r);t=clip(t+repair*er,R);a=V@t
                out[key]=[float(np.sum((t-ref)**2)),float(np.mean(np.logaddexp(0,a)-z*a)),float(np.sum((t-beta)**2))]
            for k,v in out.items():agg.setdefault(k,[]).append(v)
        rows.append(dict(N=N,d=d,R=R,eps=eps,delta=delta,reps=reps,rho=rho,metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
    return rows,maxres

if __name__=='__main__':
    checks();rows,m=run(int(sys.argv[1]) if len(sys.argv)>1 else 6)
    Path(__file__).with_name('profile-results.json').write_text(json.dumps(dict(rows=rows,maxres=m),indent=2)+'\n')
    print('max residual',m)
    for R,eps in it.product([1.,4.],[.5,3.]):
        a=[r for r in rows if r['R']==R and r['eps']==eps]
        print(R,eps,[(k,round(float(np.median([r['metrics'][k][0] for r in a])),6)) for k in ['global2','global4','local-0.25-0.5','gd40-average','op-half','op-signed']])
