"""Exact real-arithmetic quadratic profiling of one publicly bounded nuisance.
Floating-point implementation is an offline demonstration, not certified.
"""
import itertools
import json
from pathlib import Path
import numpy as np
from iv import regions, stats, threshold


def quadratic(a,b,c):
    # a*t*t + 2*b*t+c <= 0, excluding measure-zero degenerate coefficients.
    if a==0:
        if b==0: return [(-np.inf,np.inf)] if c<=0 else []
        t=-c/(2*b); return [(-np.inf,t)] if b>0 else [(t,np.inf)]
    disc=b*b-a*c
    if disc<0: return [] if a>0 else [(-np.inf,np.inf)]
    r=np.sqrt(disc); l,h=sorted(((-b-r)/a,(-b+r)/a))
    return [(l,h)] if a>0 else [(-np.inf,l),(h,np.inf)]


def profile(Q,b,c,M):
    # Score region t^T Q t - 2 b^T t + c <= 0. Nuisance s in [-M,M].
    pieces=[]
    for s in (-M,M):
        pieces.extend(quadratic(Q[0,0],Q[0,1]*s-b[0],Q[1,1]*s*s-2*b[1]*s+c))
    if Q[1,1]>0:
        # The stationary nuisance s=(b1-Q01*t)/Q11 is feasible only on this interval.
        a=Q[0,0]-Q[0,1]**2/Q[1,1]; bb=-b[0]+Q[0,1]*b[1]/Q[1,1]; cc=c-b[1]**2/Q[1,1]
        if Q[0,1]!=0:
            l,h=sorted(((b[1]-M*Q[1,1])/Q[0,1],(b[1]+M*Q[1,1])/Q[0,1]))
        elif abs(b[1])<=M*Q[1,1]: l,h=-np.inf,np.inf
        else: l,h=np.inf,-np.inf
        pieces.extend((max(l,u),min(h,v)) for u,v in quadratic(a,bb,cc) if max(l,u)<=min(h,v))
    # Report the hull. The true projected set is the union of these pieces.
    return (min(u for u,v in pieces),max(v for u,v in pieces)) if pieces else (np.inf,-np.inf)


def run(reps=1500):
    rng=np.random.default_rng(883);rows=[];q=4;p=2;beta=np.array([.5,.3]);direction=np.ones(2)/np.sqrt(2);k=threshold(q,.05)
    for n,rho,strong,weak,M in itertools.product((128,512,2048),(.25,2.),(.2,.4),(.02,.1),(.5,1.)):
        m=n//q;U=np.zeros((q,p));U[:p]=np.diag([strong,weak]);V=2*rng.binomial(m,.5,(reps,q))-m;W=2*rng.binomial(m,.5,(reps,q))-m
        B=m*U[None,:,:]+.3*V[:,:,None]*direction;C=B@beta+.15*V+.1*W
        sb2=sc2=4/rho; BB=B+np.sqrt(sb2)*rng.normal(size=B.shape);CC=C+np.sqrt(sc2)*rng.normal(size=C.shape);sampling=m*(.15**2+.1**2)
        lo,hi=regions(BB,CC,sampling,sb2,sc2,.05)
        Q=np.swapaxes(BB,-1,-2)@BB-k*sb2*np.eye(p);b=np.einsum('rqp,rq->rp',BB,CC);c=np.sum(CC*CC,axis=1)-k*(sampling+sc2)
        lp,hp=np.array([profile(Qi,bi,ci,M) for Qi,bi,ci in zip(Q,b,c)]).T
        rows.append(dict(n=n,rho=rho,strong=strong,weak=weak,M=M,unrestricted=stats(lo,hi,beta[0]).tolist(),profiled=stats(lp,hp,beta[0]).tolist()))
    return rows

if __name__=='__main__':
    rows=run();Path(__file__).with_name('nuisance-results.json').write_text(json.dumps(rows,indent=2))
    for n in (128,512,2048):
        for M in (.5,1.):
            s=[r for r in rows if r['n']==n and r['M']==M];print(n,M,*[(k,np.round(np.nanmedian([r[k] for r in s],axis=0),4)) for k in ('unrestricted','profiled')])
    print('configurations',len(rows),'replicates',len(rows)*1500)
