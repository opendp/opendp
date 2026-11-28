"""Censored Poisson normalized score, ideal arithmetic, add/remove."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import pdtr, gammainc, gammaln, hyp1f1
from scipy.optimize import brentq
from local import clip
from profile import gaussian_delta, half_delta, invert

TAU=1e-5


def parts(t,C):
    mu=np.exp(np.clip(t,-700,700))
    # tail conditional excess above mu: tau=C*p_C/P(Y>=C)
    small=mu<=C
    tau=np.empty_like(mu)
    tau[small]=C/hyp1f1(1,C+1,mu[small])
    m=mu[~small]
    tau[~small]=C*np.exp(C*np.log(m)-m-gammaln(C+1))/gammainc(C,m)
    M=mu+tau
    A=mu/M; k=np.clip(A+(tau/M)*(C-M),0,1)
    return mu,tau,M,A,k


def score(t,y,C,kind):
    mu,tau,M,A,k=parts(t,C)
    if kind=='normalized':
        c=np.where(y<C,y/M,1.)
        return A-c,A*(1-k)+np.where(y<C,c*k,0.)
    if kind=='exact':
        return np.where(y<C,mu-y,-tau),np.where(y<C,mu,tau*(M-C))
    if kind=='quasi':
        F=pdtr(C-1,mu);m=mu*(pdtr(C-2,mu) if C>1 else 0.)+C*(1-F)
        return m-y,mu*F
    raise ValueError(kind)


def info(mu,C):
    j=np.arange(C+1);p=np.r_[np.exp(j[:-1]*np.log(mu)-mu-gammaln(j[:-1]+1)),gammainc(C,mu)]
    s,h=score(np.full(C+1,np.log(mu)),j,C,'exact')
    q,b=score(np.full(C+1,np.log(mu)),j,C,'quasi')
    return np.dot(p,s*s),np.dot(p,b)**2/np.dot(p,q*q)


def scale(C,kind):
    if kind=='quasi':return pdtr(C-1,1.)
    I,_=info(1.,C)
    if kind=='normalized':return I/parts(np.array(0.),C)[2]
    return I


def root(X,y,C,kind,lam,b):
    t=np.zeros(X.shape[1]);I=np.eye(len(t));sc=scale(C,kind)
    def calc(t):
        g,h=score(X@t,y,C,kind)
        return X.T@g/sc+lam*t+b,(X.T*h)@X/sc+lam*I
    for _ in range(100):
        g,H=calc(t);r=np.linalg.norm(g)
        if r<=TAU:return t,r
        step=np.linalg.solve(H,g);s=1.
        while np.linalg.norm(calc(t-s*step)[0])>=r and s>2**-30:s*=.5
        t-=s*step
    raise RuntimeError('residual failure')


def calibrate(N,C,kind,ridge,eps,delta):
    sc=scale(C,kind);L=(1 if kind=='normalized' else C)/sc
    def eq(mu):return sum(np.prod(np.arange(C-i,C,dtype=float))/mu**i for i in range(C))-mu
    peak=brentq(eq,.01,C+1.)
    B=(1. if kind=='normalized' else peak*pdtr(C-1,peak))/sc
    lam=N*ridge;j=np.log1p(B/lam);ep=.99*eps;dp=.99*delta
    if ep<=j:return None
    def bound(e,q):
        def g(v):return gaussian_delta(e-j,v) if v>0 else 0.
        if kind=='normalized':
            endpoints=g(q)+g(q*(C-1)/C)
        else:
            endpoints=max(g(q*y/C)+g(q*(C-y)/C) for y in range(C+1))
        return min(half_delta(e,q,j),endpoints)
    q=invert(ep,dp,bound);mr=invert(.01*eps,.01*delta)
    return L/q,2*TAU/(lam*mr)


def checks():
    for C in [1,2,5,10]:
        t=np.linspace(-12,12,2001)[:,None];y=np.arange(C+1)[None,:]
        g,h=score(t,y,C,'normalized');fd=(score(t+1e-5,y,C,'normalized')[0]-score(t-1e-5,y,C,'normalized')[0])/2e-5
        np.testing.assert_allclose(fd,h,atol=2e-8);assert np.max(abs(g))<=1+1e-12 and np.min(h)>=-1e-12 and np.max(h)<=1+1e-12
        for m in [.1,1.,3.,10.,20.]:
            I,Q=info(m,C);assert Q<=I+1e-12
            j=np.arange(C+1);p=np.r_[np.exp(j[:-1]*np.log(m)-m-gammaln(j[:-1]+1)),gammainc(C,m)]
            s,_=score(np.full(C+1,np.log(m)),j,C,'normalized');assert abs(p@s)<1e-10
            print('info',C,m,I,Q,Q/I)
    print('derivative, bound, unbiasedness and information checks passed')


def run(reps):
    rng=np.random.default_rng(1381);rows=[];maxres=0.
    for N,C,ridge,eps in it.product([256,2048],[2,5,10],[.002,.02],[1.,3.]):
        d=3;R=3.;agg={};rates=[];pars={k:calibrate(N,C,k,ridge,eps,1e-6) for k in ['normalized','quasi']}
        for _ in range(reps):
            beta=rng.normal(size=d);beta*=.9*R/np.linalg.norm(beta);X=clip(rng.normal(size=(N+512,d))/np.sqrt(d));y=rng.poisson(np.exp(X@beta));X,V=X[:N],X[N:];y,z=y[:N],y[N:];yc=np.minimum(y,C);rates.append(np.mean(y>C));e,er=rng.normal(size=(2,d))
            def rec(k,t):
                t=clip(t,R);a=V@t;agg.setdefault(k,[]).append([float(np.sum((t-beta)**2)),float(np.mean(np.exp(a)-z*a))])
            for k in ['exact','quasi','normalized']:
                t,r=root(X,yc,C,k,N*ridge,np.zeros(d));rec(k+'-oracle',t)
                if k=='exact' or pars[k] is None:continue
                s,o=pars[k];t,r=root(X,yc,C,k,N*ridge,s*e);maxres=max(maxres,r);rec(k+'-op',t+o*er)
        rows.append(dict(N=N,C=C,ridge=ridge,eps=eps,reps=reps,clip=float(np.mean(rates)),params=pars,metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
        print('cell',N,C,ridge,eps,flush=True)
    return rows,maxres

if __name__=='__main__':
    checks();rows,m=run(int(sys.argv[1]) if len(sys.argv)>1 else 12)
    Path(__file__).with_name('censored-results.json').write_text(json.dumps(dict(rows=rows,maxres=m),indent=2)+'\n')
    print('maxres',m)
    for C,ridge in it.product([2,5,10],[.002,.02]):
        a=[r for r in rows if r['C']==C and r['ridge']==ridge]
        print('summary',C,ridge,[(k,round(float(np.median([r['metrics'][k][0] for r in a if k in r['metrics']])),6),sum(k in r['metrics'] for r in a)) for k in ['exact-oracle','quasi-oracle','normalized-oracle','quasi-op','normalized-op']])
    paired=[r for r in rows if 'quasi-op' in r['metrics'] and 'normalized-op' in r['metrics']]
    print('paired',len(paired),'normalized wins',sum(r['metrics']['normalized-op'][0]<r['metrics']['quasi-op'][0] for r in paired))
