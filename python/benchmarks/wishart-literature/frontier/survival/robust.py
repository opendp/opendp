"""Ideal Gaussian count-free inference for a bounded event/exposure mean ratio."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.special import logsumexp
from scipy.stats import norm

ALPHA = .05
RATES = np.geomspace(.01, 8., 401)
LOG_LIMIT = np.log(1/ALPHA)
H = np.array([-2., -1., -.5, -.25, -.125, .125, .25, .5, 1., 2.])
# A public mixture over positive and negative fractions of the safe bet range.
F = np.array([.015625,.03125,.0625,.125,.25,.5,.75,.875])[:,None]


def coefficients(kind):
    if kind == 'robust':
        lam = np.vstack((F/RATES, -F*np.ones_like(RATES)))
        return np.log1p(lam), np.log1p(-lam*RATES)
    if kind == 'likelihood':
        return H[:,None]*np.ones_like(RATES), -np.expm1(H)[:,None]*RATES
    raise ValueError(kind)


def cell_loge(d,a,sd,coeff):
    h,b = coeff
    # Each coefficient is monotone on a candidate-rate cell. Lower bound
    # each concave quadratic separately; retain the full cell, not only nodes.
    u=h*d-sd**2*h*h/2
    v=b*a-sd**2*b*b/2
    return logsumexp(np.minimum(u[:,:-1],u[:,1:])+
                     np.minimum(v[:,:-1],v[:,1:]),axis=0)-np.log(len(h))


def joint_hull(g):
    order=np.argsort(g[1]); low=np.minimum.accumulate(order); high=np.maximum.accumulate(order)
    pos=np.searchsorted(g[1][order],LOG_LIMIT-g[0],side='right')-1
    i=np.flatnonzero(pos>=0)
    if not len(i): return None
    return (float(np.min(np.log(RATES[low[pos[i]]]/RATES[i+1]))),
            float(np.max(np.log(RATES[high[pos[i]]+1]/RATES[i]))))


def wald(d,a,sd):
    dd,aa=np.maximum(d,.5),np.maximum(a,.5)
    rate=np.clip(dd/aa,RATES[0],RATES[-1]); b=np.log(rate[1]/rate[0])
    rad=norm.ppf(.975)*np.sqrt(np.sum(1/dd)+sd**2*np.sum(1/dd**2+1/aa**2))
    lim=np.log(RATES[-1]/RATES[0]); return max(-lim,b-rad),min(lim,b+rad)


def target_rates(shape,baseline):
    out=[]
    for r,c in [(baseline,.3),(2*baseline,2.)]:
        surv=lambda t: np.exp(-r*t**shape-c*t)
        a=quad(surv,0,1,epsabs=1e-12)[0]
        d=quad(lambda t:shape*r*t**(shape-1)*surv(t),0,1,epsabs=1e-12)[0]
        out.append(d/a)
    return out


def check():
    # Check the record-level inequality over a dense mesh; proof is analytic.
    tau=np.linspace(0,1,201)
    for r in (.01,.12,.8,8.):
        for lam in (-.875,-.25,.25/r,.875/r):
            for delta in (0,1):
                assert np.all(np.exp(np.log1p(lam)*delta+np.log1p(-lam*r)*tau)
                              <=1+lam*(delta-r*tau)+1e-12)
    rng=np.random.default_rng(8)
    for _ in range(10):
        d,a=rng.normal(10,20,2); sd=3.
        for kind in ('robust','likelihood'):
            coeff=coefficients(kind); g=cell_loge(d,a,sd,coeff)
            r=np.sqrt(RATES[:-1]*RATES[1:]);
            if kind=='robust':
                lam=np.vstack((F/r,-F*np.ones_like(r))); h,b=np.log1p(lam),np.log1p(-lam*r)
            else: h,b=H[:,None],-np.expm1(H)[:,None]*r
            mid=logsumexp(h*d+b*a-sd**2*(h*h+b*b)/2,axis=0)-np.log(len(h))
            assert np.all(g<=mid+1e-10)
    np.testing.assert_allclose(target_rates(1.,.8),[.8,1.6])


def run(reps):
    check(); rng=np.random.default_rng(20261128); rows=[]
    coeff={k:coefficients(k) for k in ('robust','likelihood')}
    for shape in (1.,2.):
        for baseline in (.12,.8):
            rr=target_rates(shape,baseline); target=np.log(rr[1]/rr[0]); assert min(rr)>=RATES[0] and max(rr)<=RATES[-1]
            for n in (256,2048):
                for rho in (.05,.5,2.):
                    sd=1/np.sqrt(rho)
                    vals={k:[] for k in ('robust','likelihood','robust-nonprivate','wald-noise')}
                    for _ in range(reps):
                        g=rng.integers(0,2,n); rate=baseline*2.**g
                        event=(rng.exponential(size=n)/rate)**(1/shape)
                        censor=rng.exponential(1/np.where(g==0,.3,2.))
                        time=np.minimum(np.minimum(event,censor),1.); delta=event<=np.minimum(censor,1.)
                        d=np.bincount(g,weights=delta,minlength=2); a=np.bincount(g,weights=time,minlength=2)
                        dn=d+sd*rng.normal(size=2); an=a+sd*rng.normal(size=2)
                        cis={k:joint_hull([cell_loge(dn[i],an[i],sd,coeff[k]) for i in range(2)]) for k in coeff}
                        cis['robust-nonprivate']=joint_hull([cell_loge(d[i],a[i],0,coeff['robust']) for i in range(2)])
                        cis['wald-noise']=wald(dn,an,sd)
                        for k,ci in cis.items():
                            if ci is None: vals[k].append([0.,0.,0.,1.]); continue
                            lo,hi=ci; vals[k].append([float(lo<=target<=hi),float(lo<=np.log(2)<=hi),hi-lo,0.])
                    for k,v in vals.items():
                        rows.append(dict(shape=shape,baseline=baseline,n=n,rho=rho,method=k,target=float(target),metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,alpha=ALPHA,rate_bounds=[.01,8.],cells=len(RATES)-1,
                metrics=['working_target_coverage','structural_log_hr_coverage','mean_width_empty_zero','empty_fraction'],results=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--repetitions',type=int,default=256); args=p.parse_args()
    Path(__file__).with_name('robust-results.json').write_text(json.dumps(run(args.repetitions),indent=2)+'\n')
