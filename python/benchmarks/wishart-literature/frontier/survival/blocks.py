"""Ideal Gaussian blockwise Cox inference; fixed public subject slots."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logit, logsumexp
from scipy.stats import beta as beta_dist, norm

ALPHA = .05
GRID = np.linspace(-3., 3., 401)
SHIFTS = np.array([-.8, -.4, -.2, -.1, -.05, .05, .1, .2, .4, .8, -1.6, 1.6])


def states(k):
    return [(a,b,y) for a in range(1,k) for b in range(1,k-a+1) for y in (0,1)]


def counts(g, time, event, k):
    """Public slots are consecutive fixed blocks; g=-1 denotes an empty slot."""
    g, time, event = (a.reshape(-1,k) for a in (g,time,event))
    order = np.argsort(time, axis=1, kind='stable')
    g, event = (np.take_along_axis(a,order,axis=1) for a in (g,event))
    a = np.cumsum((g==0)[:,::-1],axis=1)[:,::-1]
    b = np.cumsum((g==1)[:,::-1],axis=1)[:,::-1]
    valid = event & (a>0) & (b>0) & (g>=0)
    codes = ((a*(k+1)+b)*2+g)[valid]
    hist = np.bincount(codes,minlength=2*(k+1)**2)
    return hist[[2*(i*(k+1)+j)+y for i,j,y in states(k)]]


def check():
    # Exhaustive ordered covariate/event sequences; delete at every position.
    for k in (2,3,4):
        best=0
        for seq in itertools.product(range(4),repeat=k):
            g=np.array(seq)//2; d=(np.array(seq)%2).astype(bool)
            t=np.arange(k,dtype=float)
            full=counts(g,t,d,k)
            for j in range(k):
                gg=g.copy(); dd=d.copy(); tt=t.copy()
                gg[j]=-1; dd[j]=False; tt[j]=np.inf
                diff=full-counts(gg,tt,dd,k)
                best=max(best,int(diff@diff))
        assert best==2*k-3,(k,best)


def coefficients(k):
    a,b,y=np.array(states(k)).T
    logodds=np.log(b/a)
    t=GRID[None,:,None]+logodds[None,None,:]
    h=SHIFTS[:,None,None]
    return h*y[None,None,:] - (np.logaddexp(0,t+h)-np.logaddexp(0,t))


def interval(hist, coeff, sd):
    # Monotone coefficients and concave corrected quadratics give lower
    # bounds throughout every cell, not just at grid points.
    terms=coeff*hist[None,None,:]-.5*sd**2*coeff**2
    lower=np.minimum(terms[:,:-1,:],terms[:,1:,:]).sum(axis=2)
    loge=logsumexp(lower,axis=0)-np.log(len(SHIFTS))
    ok=np.flatnonzero(loge<=np.log(1/ALPHA))
    return None if not len(ok) else (GRID[ok[0]],GRID[ok[-1]+1])


def cp(a,b,alpha):
    lo=0 if b==0 else beta_dist.ppf(alpha/2,b,a+1)
    hi=1 if a==0 else beta_dist.ppf(1-alpha/2,b+1,a)
    return logit(lo),logit(hi)


def exact_pair(hist,sd=0.):
    # Nonprivate conditional binomial CP; or Bonferroni noise rectangle
    # followed by the envelope of CP intervals over feasible raw counts.
    if sd==0:
        lo,hi=cp(*map(int,hist),ALPHA)
    else:
        noise_alpha=.01
        rad=norm.ppf(1-noise_alpha/4)*sd
        lower=np.maximum(0,np.ceil(hist-rad)).astype(int)
        upper=np.floor(hist+rad).astype(int)
        if np.any(lower>upper):return None
        lo=cp(upper[0],lower[1],ALPHA-noise_alpha)[0]
        hi=cp(lower[0],upper[1],ALPHA-noise_alpha)[1]
    lo,hi=max(GRID[0],lo),min(GRID[-1],hi)
    return None if lo>hi else (lo,hi)


def run(reps):
    check(); rng=np.random.default_rng(20261128); rows=[]
    ks=(2,4,8); co={k:coefficients(k) for k in ks}
    truth=np.log(2.)
    for shape,base,n,rho in itertools.product((1.,2.),(.12,.8),(256,2048),(.05,.5,2.)):
        vals={}; events=[]
        for _ in range(reps):
            g=rng.integers(0,2,n); r=base*2.**g
            failure=(rng.exponential(size=n)/r)**(1/shape)
            censor=rng.exponential(1/np.where(g==0,.3,2.))
            time=np.minimum(np.minimum(failure,censor),1.)
            d=failure<=np.minimum(censor,1.); events.append(d.sum())
            for k in ks:
                hist=counts(g,time,d,k); sd=np.sqrt((2*k-3)/(2*rho))
                noisy=hist+sd*rng.normal(size=len(hist))
                options={'private-e':interval(noisy,co[k],sd),'nonprivate-e':interval(hist,co[k],0.)}
                if k==2:
                    options['nonprivate-exact']=exact_pair(hist)
                    options['private-cp-envelope']=exact_pair(noisy,sd)
                for name,ci in options.items():
                    if ci is None: v=[0.,0.,1.,0.,hist.sum()]
                    else:
                        lo,hi=ci; v=[float(lo<=truth<=hi),hi-lo,0.,float(lo==GRID[0] or hi==GRID[-1]),hist.sum()]
                    vals.setdefault((k,name),[]).append(v)
        for (k,name),v in vals.items():
            rows.append(dict(shape=shape,baseline=base,n=n,rho=rho,k=k,method=name,metrics=np.mean(v,axis=0).tolist(),mean_total_events=float(np.mean(events))))
    return dict(seed=20261128,repetitions=reps,alpha=ALPHA,parameter_domain=[-3,3],metrics=['coverage','width_empty_zero','empty_fraction','boundary_fraction','informative_events'],results=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--repetitions',type=int,default=64); args=p.parse_args()
    Path(__file__).with_name('blocks-results.json').write_text(json.dumps(run(args.repetitions),indent=2)+'\n')
