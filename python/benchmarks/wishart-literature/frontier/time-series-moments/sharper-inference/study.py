"""Sharper fixed-horizon AR score tests on the existing compact release."""
import argparse
import importlib.util
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp

# Same directory layout as the repository; no copied moment encoder.
source = Path(__file__).resolve().parent.parent / 'compact-scores' / 'study.py'
spec = importlib.util.spec_from_file_location('compact_scores', source)
compact = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compact)

RATES = np.array([.0001, .001, .01, .1, 1.])
SIGNS = np.array([-1., 1.])


def lower_radius(beta):
    """Maximum of -sign*r_i over bounded predictor and outcome values."""
    A = 1 + np.abs(beta).sum(axis=1, keepdims=True) - np.abs(beta)
    B = beta[..., None] * SIGNS
    A = A[..., None]
    u = np.minimum(1., A / np.maximum(-2*B, A))
    return A*u+B*u*u


def bet_sizes(n, variance, radius):
    """Public model-family grid; no observed statistics enter bet selection."""
    return np.minimum(.8/radius[..., None],
                      np.sqrt(2*np.log(20)/(n*RATES+variance[..., None])))


def predictable_coordinates(beta):
    """Public coordinate and two-sparse directions with unit L1 norm."""
    p = beta.shape[1]
    pairs, _, w, _ = compact.design(p, True)
    dirs = list(np.eye(p))
    for i,j in itertools.combinations(range(p), 2):
        for sign in SIGNS:
            a = np.zeros(p); a[i] = .5; a[j] = .5*sign
            dirs.append(a)
    dirs = np.array(dirs)
    s,_,_ = compact.coordinates(beta, True, 2*p+1)
    scores = np.einsum('ui,bid->bud', dirs,s)
    g = np.zeros((len(dirs),len(w)))
    for a,(j,k) in enumerate(pairs):
        if j:
            g[:,a] = dirs[:,j-1]*dirs[:,k-1]*(1 if j==k else 2)
    return scores,g


def log_tests(noisy, var, beta, n):
    beta = np.atleast_2d(beta)
    p = beta.shape[1]
    outputs = [[],[],[]]
    for b in np.array_split(beta, max(1,(len(beta)+31)//32)):
        s,q,o = compact.coordinates(b,True,n)
        # One-sided score bound, with a public sample-size/noise-aware bet grid.
        R = lower_radius(b)
        vs = np.sum(s*s*var, axis=-1)
        lam = bet_sizes(n-p,vs[...,None],R)*SIGNS[None,None,:,None]
        t = np.abs(lam)*R[...,None]
        c = (-np.log1p(-t)-t)/R[...,None]**2
        a = lam[...,None]*s[:,:,None,None,:]-c[...,None]*q[:,:,None,None,:]
        logs = np.einsum('rd,bikld->rbikl',noisy,a,optimize=True)-.5*np.sum(a*a*var,axis=-1)-c*o[:,:,None,None]
        adaptive = logsumexp(logs,axis=(-1,-2,-3))-np.log(p*len(SIGNS)*len(RATES))
        # Conditional Hoeffding: the predictable proxy is sum (a^T lag)^2,
        # reconstructible from G, including dense two-sparse directions.
        s,g = predictable_coordinates(b)
        vs = np.sum(s*s*var,axis=-1)
        lam = np.sqrt(2*np.log(20)/((n-p)*RATES+vs[...,None]))
        lam = lam[:,:,None,:]*SIGNS[None,None,:,None]
        c = lam**2/2
        a = lam[...,None]*s[:,:,None,None,:]-c[...,None]*g[None,:,None,None,:]
        logs = np.einsum('rd,bikld->rbikl',noisy,a,optimize=True)-.5*np.sum(a*a*var,axis=-1)
        predictable = logsumexp(logs,axis=(-1,-2,-3))-np.log(len(g)*len(SIGNS)*len(RATES))
        outputs[0].append(adaptive)
        outputs[1].append(predictable)
        outputs[2].append(np.logaddexp(adaptive,predictable)-np.log(2))
    return [np.concatenate(parts,axis=1) for parts in outputs]


def run(reps=128):
    rng = np.random.default_rng(611882)
    grid = np.array([(a,b) for a,b in itertools.product(np.linspace(-.9,.9,19),repeat=2)
                     if abs(a)+abs(b)<=.95+1e-12])
    rows = []
    for n,beta,hetero in itertools.product((256,1024,4096,8192),
                                          ((.2,.1),(.5,-.2),(.7,.2)),(False,True)):
        beta = np.array(beta)
        m = compact.moments(compact.simulate(rng,n,beta,hetero,reps),2,True)
        noise = rng.normal(size=m.shape)
        for rho in (.25,2.):
            _,_,w,d2 = compact.design(2,True)
            var = d2/(2*rho*w)
            noisy = m+noise*np.sqrt(var)
            row = dict(n=n,beta=beta.tolist(),hetero=hetero,rho=rho)
            row['original'] = compact.summary(compact.accept(noisy,var,grid,n,True),
                                              compact.accept(noisy,var,beta,n,True)[:,0],grid)
            for name,g,t in zip(('adaptive','predictable','combined'),log_tests(noisy,var,grid,n),
                                log_tests(noisy,var,beta,n)):
                row[name] = compact.summary(g<=np.log(20),t[:,0]<=np.log(20),grid)
            rows.append(row)
    return dict(reps=reps,grid_size=len(grid),rows=rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=128)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for n in (256,1024,4096,8192):
        rows=[r for r in result['rows'] if r['n']==n]
        print(n,[(k,round(np.mean([r[k]['whole'] for r in rows]),4),round(np.median([r[k]['width'] for r in rows]),4),round(min(r[k]['coverage'] for r in rows),4)) for k in ('original','adaptive','predictable','combined')])
