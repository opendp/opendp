"""Ideal bounded-count GLM OP; Poisson and geometric conditional laws."""
import itertools as it
import json
from pathlib import Path
import sys
import numpy as np
from scipy.special import expit, pdtr
from scipy.optimize import brentq
from profile import gaussian_delta, half_delta, invert
from local import fit, sym_noise, clip

TAU=1e-5


def mean_curv(t,C,kind):
    if kind=='geom':
        p=expit(t); q=expit(-t)
        j=np.arange(1,C+1); v=p[...,None]**j
        return v.sum(axis=-1),q*(v*j).sum(axis=-1)
    mu=np.exp(np.minimum(t,50.))
    if kind=='naive':return mu,mu # only evaluated within public ball
    F=pdtr(C-1,mu)
    return mu*(pdtr(C-2,mu) if C>=2 else 0.)+C*(1-F),mu*F


def beta_bound(C):
    # Maximum of mu*Pr_Poisson(mu)(Y<C). The gamma-Poisson mixture
    # implies the same upper bound for geometric curvature.
    def equation(mu):return sum(np.prod(np.arange(C-i,C,dtype=float))/mu**i for i in range(C))-mu
    root=brentq(equation,.01,C+1.)
    return root*pdtr(C-1,root)


def directional(e,q,C):
    def g(v):return gaussian_delta(e,v) if v>0 else 0.
    return max(g(q*y/C)+g(q*(C-y)/C) for y in range(C+1))


def calibrate(N,C,ridge,eps,delta):
    lam=N*ridge;B=beta_bound(C);j=np.log1p(B/lam)
    ep,dp=.99*eps,.99*delta
    if ep<=j:raise ValueError('shift too large')
    q=invert(ep-j,dp,lambda e,q:directional(e,q,C))
    qhalf=invert(ep,dp,lambda e,q:half_delta(e,q,j))
    mr=invert(.01*eps,.01*delta)
    return invert(eps,delta)**2/2,C/q,C/qhalf,2*TAU/(lam*mr),q*q<=2*(ep-j)


def root(X,y,C,kind,lam,b):
    t=np.zeros(X.shape[1]);I=np.eye(len(t))
    def calc(t):
        m,h=mean_curv(X@t,C,kind);return X.T@(m-y)+lam*t+b,(X.T*h)@X+lam*I
    for _ in range(150):
        g,H=calc(t);r=np.linalg.norm(g)
        if r<=TAU:return t,r
        step=np.linalg.solve(H,g);s=1.
        while np.linalg.norm(calc(t-s*step)[0])>=r and s>2**-30:s*=.5
        t-=s*step
    raise RuntimeError('residual failure')


def local(X,y,C,kind,N,ridge,R,rho,e0,E0,e1,E1):
    def stage(t,budget,h,e,E):
        m,k=mean_curv(X@t,C,kind);G=X.T@(m-y);H=(X.T*k)@X
        r=np.linalg.norm(t);lo,hi=mean_curv(np.array([-r,r]),C,kind)[0]
        B=max(hi,C-lo);K=np.exp(r) if kind=='naive' else min(beta_bound(C),np.exp(r))
        a=np.sqrt(len(t))*B;v=np.sqrt((len(t)+1)/2)*h*K;f=a/(a+v)
        g=(G+e*B/np.sqrt(2*budget*f))/N+ridge*t
        H=(H+E*K/np.sqrt(2*budget*(1-f)))/N
        eig,U=np.linalg.eigh(H);H=(U*(np.maximum(eig,0)+ridge))@U.T
        def obj(u):
            z=u-t;return g@z+z@H@z/2,g+H@z
        return fit(obj,len(t),R,[t],center=t,h=h)
    t=stage(np.zeros(X.shape[1]),.25*rho,R,e0,E0)
    return stage(t,.75*rho,R/2,e1,E1)


def run(reps):
    rng=np.random.default_rng(7624);rows=[];maxres=0.
    for law,N,C,eps in it.product(['pois','geom'],[256,2048],[2,5],[1.,3.]):
        R=3.;d=3;ridge=.02;delta=1e-6;rho,s,sh,repair,convex=calibrate(N,C,ridge,eps,delta);agg={};rates=[]
        for _ in range(reps):
            beta=rng.normal(size=d);beta*=.9*R/np.linalg.norm(beta)
            X=clip(rng.normal(size=(N+512,d))/np.sqrt(d));mu=np.exp(X@beta)
            y=rng.poisson(mu) if law=='pois' else rng.geometric(1/(1+mu))-1
            X,V=X[:N],X[N:];y,z=y[:N],y[N:];yc=np.minimum(y,C);rates.append(np.mean(y>C))
            def record(key,t):
                a=V@t;agg.setdefault(key,[]).append([float(np.sum((t-beta)**2)),float(np.mean(np.exp(a)-z*a))])
            # Matched uncapped Poisson mean target, both count laws share this conditional mean.
            def ref(t):
                a=X@t;return np.mean(np.exp(a)-y*a)+ridge*t@t/2,X.T@(np.exp(a)-y)/N+ridge*t
            record('uncapped',fit(ref,d,R))
            e0,e1,e,er=rng.normal(size=(4,d));E0,E1=sym_noise(d,rng),sym_noise(d,rng)
            for kind in ['naive','pois','geom']:
                record(kind+'-local',local(X,yc,C,kind,N,ridge,R,rho,e0,E0,e1,E1))
                if kind=='naive':continue
                t,r=root(X,yc,C,kind,N*ridge,np.zeros(d));record(kind+'-oracle',clip(t,R))
                for key,sd in [('op',s),('half',sh)]:
                    t,r=root(X,yc,C,kind,N*ridge,e*sd);maxres=max(maxres,r);record(kind+'-'+key,clip(t+repair*er,R))
            # Noisy exact mean-model gradients, tail average, same GDP budget.
            for kind in ['pois','geom']:
                t=np.zeros(d);tail=[];L=ridge+beta_bound(C)
                for _ in range(60):
                    m,_=mean_curv(X@t,C,kind);lo,hi=mean_curv(np.array([-np.linalg.norm(t),np.linalg.norm(t)]),C,kind)[0];B=max(hi,C-lo)
                    t=clip(t-(X.T@(m-yc)/N+ridge*t+rng.normal(size=d)*B/N*np.sqrt(60/(2*rho)))/L,R);tail.append(t.copy())
                record(kind+'-gd',np.mean(tail[30:],axis=0))
        rows.append(dict(law=law,N=N,C=C,eps=eps,rho=rho,signed_sd=s,half_sd=sh,convex=bool(convex),clip=float(np.mean(rates)),reps=reps,metrics={k:np.mean(v,axis=0).tolist() for k,v in agg.items()}))
    return rows,maxres


def checks():
    for C in [1,2,5,10,20]:
        t=np.linspace(-5,5,1001);B=beta_bound(C)
        for kind in ['pois','geom']:
            m,h=mean_curv(t,C,kind);diff=(mean_curv(t+1e-5,C,kind)[0]-mean_curv(t-1e-5,C,kind)[0])/2e-5
            np.testing.assert_allclose(diff,h,atol=1e-8);assert np.max(h)<=B+1e-10
        print('cap',C,'curvature',B)
    for N,C,eps in it.product([256,2048],[2,5],[1.,3.]):
        rho,s,sh,r,ok=calibrate(N,C,.02,eps,1e-6);print('cal',N,C,eps,s,sh,ok)
        assert ok and s<=sh

if __name__=='__main__':
    checks();rows,m=run(int(sys.argv[1]) if len(sys.argv)>1 else 6)
    Path(__file__).with_name('count-profile-results.json').write_text(json.dumps(dict(rows=rows,maxres=m),indent=2)+'\n')
    print('max residual',m)
    for law,C in it.product(['pois','geom'],[2,5]):
        a=[r for r in rows if r['law']==law and r['C']==C]
        print(law,C,'clip',np.mean([r['clip'] for r in a]))
        for k in a[0]['metrics']:print(k, np.round(np.median([r['metrics'][k] for r in a],axis=0),6))
