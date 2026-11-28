"""Exact ideal-Gaussian likelihood-ratio inference for binary exponential PH."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp
from scipy.stats import norm

ALPHA = .05
RATES = np.geomspace(.01, 8., 401)
H = np.array([-2., -1., -.5, -.25, -.125, .125, .25, .5, 1., 2.])
LOG_LIMIT = np.log(1 / ALPHA)
TRUE_BETA = np.log(2.)


def cell_loge(d, a, sd):
    """Lower envelope on each continuous candidate-rate cell."""
    c = np.expm1(H)[:, None] * RATES
    loge = H[:, None]*d - c*a - sd**2*(H[:, None]**2+c*c)/2
    # Each component is concave in rate, so its minimum is at an endpoint.
    return logsumexp(np.minimum(loge[:, :-1], loge[:, 1:]), axis=0)-np.log(len(H))


def hull(mask):
    idx = np.flatnonzero(mask)
    return None if not len(idx) else (RATES[idx[0]], RATES[idx[-1]+1])


def ratio_hull(a, b):
    return None if a is None or b is None else (np.log(b[0]/a[1]), np.log(b[1]/a[0]))


def population(d, a, sd):
    g = [cell_loge(d[i], a[i], sd) for i in range(2)]
    separate = ratio_hull(*(hull(v <= LOG_LIMIT+np.log(2.)) for v in g))
    # Joint e-value is a product conditional on the covariates. Project the
    # outer cell set efficiently: for each first-group cell find extrema of
    # second-group cells whose lower bound passes the joint threshold.
    order = np.argsort(g[1]); low = np.minimum.accumulate(order); high = np.maximum.accumulate(order)
    pos = np.searchsorted(g[1][order], LOG_LIMIT-g[0], side='right')-1
    i = np.flatnonzero(pos >= 0)
    joint = None if not len(i) else (np.min(np.log(RATES[low[pos[i]]]/RATES[i+1])),
                                    np.max(np.log(RATES[high[pos[i]]+1]/RATES[i])))
    return separate, joint


def finite_cohort(d, a, sd):
    """Outer confidence hull for the bounded, separable exact-data MLE."""
    z = norm.ppf(1-ALPHA/4)
    boxes = []
    for di, ai in zip(d, a):
        residual = di-RATES*ai
        lo, hi = residual[:-1], residual[1:]
        minimum = np.where(lo*hi <= 0, 0., np.minimum(abs(lo), abs(hi)))
        radius = z*sd*np.sqrt(1+RATES**2)
        keep = minimum <= radius[1:]
        # One-sided KKT condition at the lower/upper parameter boundary.
        keep[0] |= residual[0] <= radius[0]
        keep[-1] |= residual[-1] >= -radius[-1]
        boxes.append(hull(keep))
    return ratio_hull(*boxes)


def wald(d, a, sd, corrected):
    # Deliberately heuristic plug-in comparator, not a confidence theorem.
    dd, aa = np.maximum(d,.5), np.maximum(a,.5)
    rate = np.clip(dd/aa,RATES[0],RATES[-1])
    b = np.log(rate[1]/rate[0]); var = np.sum(1/dd)
    if corrected:
        var += sd**2*np.sum(1/dd**2+1/aa**2)
    rad = norm.ppf(.975)*np.sqrt(var)
    limit = np.log(RATES[-1]/RATES[0])
    return max(-limit,b-rad), min(limit,b+rad)


def check():
    rng = np.random.default_rng(7)
    for _ in range(20):
        d,a = rng.normal(10,15,2),rng.normal(20,15,2); sd=4.
        g = [cell_loge(d[i],a[i],sd) for i in range(2)]
        mid = (RATES[:-1]+RATES[1:])/2; c=np.expm1(H)[:,None]*mid
        exact = logsumexp(H[:,None]*d[0]-c*a[0]-sd**2*(H[:,None]**2+c*c)/2,axis=0)-np.log(len(H))
        assert np.all(g[0] <= exact+1e-10)
        ii,jj=np.nonzero(g[0][:,None]+g[1][None,:] <= LOG_LIMIT)
        expected=None if not len(ii) else (np.min(np.log(RATES[jj]/RATES[ii+1])),np.max(np.log(RATES[jj+1]/RATES[ii])))
        got=population(d,a,sd)[1]
        if expected is None: assert got is None
        else: np.testing.assert_allclose(got,expected)
    # An uninformative release must not be forced into a narrow interval.
    out=finite_cohort(np.zeros(2),np.zeros(2),10.)
    np.testing.assert_allclose(out,[-np.log(800),np.log(800)])


def run(reps):
    check(); rng=np.random.default_rng(20261128); rows=[]
    for shape in (1.,2.):
        for baseline in (.12,.8):
            for n in (256,2048):
                for rho in (.05,.5,2.):
                    sd=1/np.sqrt(rho)  # squared add/remove sensitivity 2
                    vals={k:[] for k in ('separate-e','joint-e','finite-cohort','wald','wald-noise')}
                    event_fractions=[]; fitted=[]
                    for _ in range(reps):
                        g=rng.integers(0,2,n); rate=baseline*2.**g
                        event=(rng.exponential(size=n)/rate)**(1/shape)
                        censor=rng.exponential(1/np.where(g==0,.3,2.))
                        time=np.minimum(np.minimum(event,censor),1.); delta=(event<=np.minimum(censor,1.))
                        d=np.bincount(g,weights=delta,minlength=2); a=np.bincount(g,weights=time,minlength=2)
                        fit=np.clip(np.divide(d,a,out=np.zeros(2),where=a>0),RATES[0],RATES[-1]); target=np.log(fit[1]/fit[0]); fitted.append(target); event_fractions.append(delta.mean())
                        dn=d+sd*rng.normal(size=2); an=a+sd*rng.normal(size=2)
                        separate,joint=population(dn,an,sd)
                        for k,ci in zip(vals,(separate,joint,finite_cohort(dn,an,sd),wald(dn,an,sd,False),wald(dn,an,sd,True))):
                            if ci is None: vals[k].append([0.,0.,0.,1.,0.]); continue
                            lo,hi=ci; lim=np.log(RATES[-1]/RATES[0])
                            vals[k].append([float(lo<=TRUE_BETA<=hi),float(lo<=target<=hi),hi-lo,0.,float(lo<=-lim+1e-10 or hi>=lim-1e-10)])
                    for k,v in vals.items():
                        rows.append(dict(shape=shape,baseline=baseline,n=n,rho=rho,method=k,metrics=np.mean(v,axis=0).tolist(),event_fraction=float(np.mean(event_fractions)),finite_target_mean=float(np.mean(fitted))))
    return dict(seed=20261128,repetitions=reps,alpha=ALPHA,rate_bounds=[float(RATES[0]),float(RATES[-1])],cells=len(RATES)-1,metrics=['population_coverage','finite_target_coverage','mean_hull_width_empty_zero','empty_fraction','touch_full_hull_boundary'],results=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--repetitions',type=int,default=256); args=p.parse_args()
    Path(__file__).with_name('inference-results.json').write_text(json.dumps(run(args.repetitions),indent=2)+'\n')
