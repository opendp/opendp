"""Ideal Gaussian binned Cox research, not deployment code."""
import itertools
import json
import math
import sys
from pathlib import Path
import numpy as np


def basis(d,p,r):
    a=np.array([np.bincount(ids,minlength=d) for k in range(p+1)
                for ids in itertools.combinations_with_replacement(range(d),k)])
    w=np.array([math.sqrt(r**sum(v)/math.prod(math.factorial(int(j)) for j in v)) for v in a])
    return a,w


def feature(x,a,w):
    return np.prod(x[...,None,:]**a,axis=-1)*w


def project(x,r):
    return x*min(1.,r/max(np.linalg.norm(x),1e-20))


def tree(t):
    a=np.vstack([np.repeat(np.eye(t//k),k,axis=1) for k in (2**j for j in range(t.bit_length()))])
    return np.linalg.cholesky(np.linalg.inv(a.T@a/t.bit_length()))


def release(x,idx,event,center,r,p,rho,rng,factor):
    a,w=basis(x.shape[1],p,r)
    shift=np.linalg.norm(center)
    phi=feature(x,a,w)*np.exp(x@center-shift)[:,None]
    hist=np.zeros((len(factor),len(w)))
    np.add.at(hist,idx,phi)
    count=np.bincount(idx,weights=event,minlength=len(factor)); s=event@x
    sens=sum(r**k/math.factorial(k) for k in range(p+1))+2
    assert np.max(np.sum(phi**2,axis=1)+event*(1+np.sum(x*x,axis=1)))<=sens+1e-10
    if rho is not None:
        sd=np.sqrt(sens/(2*rho))
        hist+=sd*(factor@rng.normal(size=hist.shape)); count+=sd*(factor@rng.normal(size=len(count))); s+=sd*rng.normal(size=len(s))
    moments=np.cumsum(hist[::-1],axis=0)[::-1]
    count=np.maximum(count,0); s=project(s,count.sum())
    def score(b):
        theta=(b-center)/r
        z=feature(theta,a,w)
        jac=np.column_stack([a[:,j]*feature(theta,np.maximum(a-np.eye(len(b),dtype=int)[j],0),w)/r for j in range(len(b))])
        den=np.maximum(moments@z,.25*np.exp(-r-2*shift))
        mu=(moments@jac)/den[:,None]; mu/=np.maximum(1,np.linalg.norm(mu,axis=1))[:,None]
        return s-count@mu
    return score


def exact_score(x,idx,event,t):
    d=np.bincount(idx,weights=event,minlength=t); s=event@x
    def score(b):
        w=np.exp(x@b); hist=np.zeros((t,x.shape[1]+1))
        np.add.at(hist,idx,np.column_stack((w,w[:,None]*x)))
        risk=np.cumsum(hist[::-1],axis=0)[::-1]
        return s-d@(risk[:,1:]/np.maximum(risk[:,:1],1e-20))
    return score


def optimize(score,center,r,nref,steps=40):
    b=center.copy()
    for _ in range(steps):
        b=project(center+project(b+4*(score(b)-.01*nref*b)/nref-center,r),1.)
    return b


def direct(score,d,nref,rho,rng,steps=12):
    b=np.zeros(d)
    for j in range(steps):
        a=np.exp(2*np.linalg.norm(b))
        sens=2*(1+np.sum(a/(np.arange(1,2*nref+1)+a)))
        noisy=score(b)+sens*np.sqrt(steps/(2*rho))*rng.normal(size=d)
        b=project(b+4*(noisy/nref-.01*b)/np.sqrt(j+1),1.)
    return b


def run(reps):
    rng=np.random.default_rng(20261128); quadratic_rng=np.random.default_rng(20261129); rows=[]
    for d,t,n,rho in itertools.product((2,8),(16,32),(512,2048),(.5,2.)):
        factor=tree(t); truth=np.zeros(d); truth[0]=.7; zero=np.zeros(d)
        names=('exact','poly3','tree3','tree2','pilot-local2','pilot-only','direct12')
        vals={k:[] for k in (*names,'pilot-miss')}
        for _ in range(reps):
            x=rng.normal(size=(n,d)); x/=np.linalg.norm(x,axis=1)[:,None]; x*=rng.uniform(.5,1.,n)[:,None]
            et=rng.exponential(size=n)*np.exp(-x@truth); ct=rng.exponential(2.,n)
            time=np.minimum(np.minimum(et,ct),2.); event=(et<=np.minimum(ct,2.)).astype(float)
            idx=np.minimum((time*t/2).astype(int),t-1)
            score=exact_score(x,idx,event,t); ref=optimize(score,zero,1.,n)
            poly=optimize(release(x,idx,event,zero,1.,3,None,rng,factor),zero,1.,n)
            glob=optimize(release(x,idx,event,zero,1.,3,rho,rng,factor),zero,1.,n)
            pilot=optimize(release(x,idx,event,zero,1.,1,rho/3,rng,factor),zero,1.,n)
            local=optimize(release(x,idx,event,pilot,.5,2,2*rho/3,rng,factor),pilot,.5,n)
            dr=direct(score,d,n,rho,rng)
            quad=optimize(release(x,idx,event,zero,1.,2,rho,quadratic_rng,factor),zero,1.,n)
            for k,b in zip(names,(ref,poly,glob,quad,local,pilot,dr)):
                vals[k].append([np.sum((b-truth)**2),np.sum((b-ref)**2),np.linalg.norm(b)])
            vals['pilot-miss'].append([float(np.linalg.norm(pilot-truth)>.5),float(np.linalg.norm(pilot-ref)>.5),0.])
        for k,v in vals.items():
            rows.append(dict(d=d,t=t,nref=n,rho=rho,method=k,metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,metrics=['population_squared_error','reference_squared_error','norm'],results=rows)


if __name__=='__main__':
    Path(__file__).with_name('optimization-results.json').write_text(json.dumps(run(int(sys.argv[1]) if len(sys.argv)>1 else 8),indent=2)+'\n')
