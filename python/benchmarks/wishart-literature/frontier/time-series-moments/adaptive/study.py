"""Ideal Gaussian AR(1) martingale score inference, event replacement."""
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp

# Query order C,G,U,D,E. Squared weighted sensitivity exactly 16.
WEIGHTS = np.array([1., 8., 1/8, 1/8, 1/4])


def moments(x):
    a, b = x[..., :-1], x[..., 1:]
    return np.stack([np.sum(v, axis=-1) for v in
                     (a*b, a*a, a*a*b*b, (a**3-a)*b, a**4-a*a)], axis=-1)


def e_log(noisy, variance, beta):
    # Use a public mixture of signs and relative bets, independent of data.
    beta = np.asarray(beta)[None, :, None]
    radius = 1 + np.abs(beta)
    lam = np.array([s*2.**(-k) for k in range(1, 13) for s in (-1, 1)])[None, None, :] / radius
    c = (-np.log1p(-np.abs(lam)*radius)-np.abs(lam)*radius)/radius**2
    coeff = np.stack(np.broadcast_arrays(lam+2*c*beta, -lam*beta-c*beta**2,
                                        -c, 2*c*beta, -c*beta**2), axis=-1)
    log_e = np.einsum('ri,abki->rbk', noisy, coeff)-.5*np.sum(coeff**2*variance, axis=-1)
    return logsumexp(log_e, axis=-1)-np.log(lam.shape[-1])


def hoeffding_accept(noisy, variance, beta, n, alpha=.05):
    beta = np.asarray(beta)[None, :]
    s = noisy[:, 0, None]-beta*noisy[:, 1, None]
    proxy = (n-1)*(1+np.abs(beta))**2+variance[0]+beta**2*variance[1]
    return s*s <= 2*np.log(2/alpha)*proxy


def simulate(rng, n, beta, scale, hetero, reps):
    x = np.empty((reps, n))
    x[:, 0] = rng.uniform(-1, 1, reps)
    for t in range(1, n):
        a = x[:, t-1]
        amp = scale*(1-abs(beta))*(.25+.75*np.abs(a) if hetero else 1.)
        x[:, t] = beta*a + amp*rng.choice((-1.,1.), reps)
    return x


def summary(accepted, truth, grid):
    nonempty = accepted.any(axis=1)
    lo = grid[np.argmax(accepted, axis=1)]
    hi = grid[-1-np.argmax(accepted[:, ::-1], axis=1)]
    return dict(coverage=float(truth.mean()), whole_grid=float(accepted.all(axis=1).mean()),
                empty=float((~nonempty).mean()), median_hull_width=float(np.median(np.where(nonempty, hi-lo, 0.))))


def run(reps=256):
    rng = np.random.default_rng(728412)
    grid = np.linspace(-.99, .99, 100)
    rows = []
    for n, beta, scale, hetero in itertools.product((128,512,2048,8192), (0.,.5,.9), (.35,.9), (False,True)):
        m = moments(simulate(rng,n,beta,scale,hetero,reps))
        noise = rng.normal(size=m.shape)
        for rho in (.25,2.):
            variance = 8/(rho*WEIGHTS)
            noisy = m + noise*np.sqrt(variance)
            e_grid = e_log(noisy,variance,grid) <= np.log(20.)
            e_truth = e_log(noisy,variance,[beta])[:,0] <= np.log(20.)
            h_grid = hoeffding_accept(noisy,variance,grid,n)
            h_truth = hoeffding_accept(noisy,variance,[beta],n)[:,0]
            rows.append(dict(n=n,beta=beta,scale=scale,hetero=hetero,rho=rho,
                             adaptive=summary(e_grid,e_truth,grid),
                             hoeffding=summary(h_grid,h_truth,grid)))
    return dict(reps=reps,rows=rows)


if __name__ == '__main__':
    output = run()
    Path(__file__).with_name('results.json').write_text(json.dumps(output,indent=2)+'\n')
    for n in (128,512,2048,8192):
        rows = [r for r in output['rows'] if r['n']==n]
        print(n,[(method, np.mean([r[method]['coverage'] for r in rows]),
                  np.mean([r[method]['whole_grid'] for r in rows]),
                  np.median([r[method]['median_hull_width'] for r in rows]))
                 for method in ('hoeffding','adaptive')])
