"""Ideal Gaussian rank inference, fixed public sampling count, add/remove release."""
import json
import numpy as np
from scipy.special import ndtr, logsumexp
from scipy.stats import binom
from scipy.optimize import brentq


def strategy(grid):
    # Each grid knot has its own atom slot, with open intervals between.
    L = 2**int(np.ceil(np.log2(2*len(grid)+1)))
    J = int(np.log2(L))
    H = []
    for w in (2**j for j in range(1,J+1)):
        for i in range(0,L,w):
            h=np.zeros(L);h[i:i+w//2]=1;h[i+w//2:i+w]=-1;H.append(h)
    H=np.array(H)
    F=(np.arange(L)[None,:]<np.arange(1,2*len(grid)+1)[:,None]).astype(float)
    centered=F-F.mean(1,keepdims=True)
    R=(F@H.T)/np.sum(H*H,axis=1)
    assert np.allclose(R@H,centered)
    assert np.allclose(np.sum(H*H,axis=0),J)
    return F,centered,R,J


def hist(y,grid,L):
    i=np.searchsorted(grid,y,side='left');eq=(i<len(grid))&(y==grid[np.minimum(i,len(grid)-1)])
    return np.bincount(2*i+eq,minlength=L)


def cutoff(n,sd,alpha):
    if sd==0:
        k=int(binom.ppf(alpha,n,.5));return k if binom.cdf(k,n,.5)<=alpha else k-1
    k=np.arange(n+1);p=binom.pmf(k,n,.5)
    return brentq(lambda t: p@ndtr((t-k)/sd)-alpha,-12*sd,n+12*sd)


def interval(grid,low_accept,high_accept):
    # Alternate singleton knots and open cells. Use their closures for the hull.
    # For an open cell use F(right-) >= tau and F(left) <= tau.
    lo=np.min(np.where(low_accept,np.repeat(grid,2)[:-1,None],np.inf),axis=0)
    hi=np.max(np.where(high_accept,np.repeat(grid,2)[1:,None],-np.inf),axis=0)
    return lo,hi


def summarize(lo,hi,truth):
    nonempty=lo<=hi
    return dict(coverage=float(np.mean((lo<=truth[0])&(hi>=truth[1]))),width=float(np.mean(np.where(nonempty,hi-lo,0))),empty=float(np.mean(~nonempty)))


def exact_intervals(grid,obs,sd,n,alpha):
    cuts=np.array([cutoff(n,s,alpha/2) for s in sd])
    # Strict counts rows 0::2, inclusive counts 1::2.
    return interval(grid,obs[1:]>cuts[1:,None],obs[:-1]<n-cuts[:-1,None])


def e_intervals(grid,obs,sd,n,alpha):
    # Exact Bernoulli likelihood bets, fixed alternatives; privacy MGF correction.
    deltas=np.minimum(np.array([.5,1,2,4])/np.sqrt(n),.49)
    lp=[];lm=[]
    for d in deltas:
        slope=np.log((.5+d)/(.5-d));offset=n*np.log(1-2*d)
        correction=.5*slope*slope*sd[:,None]**2
        lp.append(slope*obs+offset-correction)
        lm.append(slope*(n-obs)+offset-correction)
    pos=logsumexp(lp,axis=0)-np.log(len(deltas));neg=logsumexp(lm,axis=0)-np.log(len(deltas))
    return interval(grid,neg[1:]<np.log(2/alpha),pos[:-1]<np.log(2/alpha))


def run(reps=1000):
    rng=np.random.default_rng(20261128);grid=np.linspace(-4,4,129);F,B,R,J=strategy(grid);L=F.shape[1];rows=[]
    assert np.array_equal(F@hist(grid,grid,L),np.ravel(np.column_stack([np.arange(len(grid)),np.arange(1,len(grid)+1)])))
    for n in (200,1000):
        for design in ('normal','atom','flat','weak'):
            if design=='normal':y=rng.normal(size=(n,reps))
            elif design=='atom':y=rng.normal(size=(n,reps));y[rng.random(y.shape)<.4]=0
            elif design=='flat':y=rng.choice([-1.,1.],size=(n,reps))
            else:
                u=rng.random((n,reps));y=np.where(u<.49,-1.,np.where(u>.51,1.,(u-.5)*100))
            truth=(-1.,1.) if design=='flat' else (0.,0.)
            counts=np.stack([hist(y[:,j],grid,L) for j in range(reps)],axis=1);raw=F@counts
            base=summarize(*exact_intervals(grid,raw,np.zeros(len(F)),n,.05),truth)
            for rho in (.01,.1,1.):
                for name,A,v in [('cell',B,1/(2*rho)),('haar',R,J/(2*rho))]:
                    sd=np.sqrt(v*np.sum(A*A,axis=1));obs=raw+A@(rng.normal(size=(A.shape[1],reps))*np.sqrt(v))
                    rows.append(dict(n=n,design=design,rho=rho,strategy=name,nonprivate=base,exact=summarize(*exact_intervals(grid,obs,sd,n,.05),truth),evalue=summarize(*e_intervals(grid,obs,sd,n,.05),truth)))
    return dict(reps=reps,grid=len(grid),slots=L,rows=rows)


if __name__=='__main__':print(json.dumps(run(),indent=2))
