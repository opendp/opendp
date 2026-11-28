"""Ideal event-private AR(p) coordinate-score inference with free corrections."""
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp


def design(p):
    m = p + 1
    pairs = list(itertools.combinations_with_replacement(range(m), 2))
    S = p * m / 2
    weights = np.array([8*S/m if j == k else 1. for j, k in pairs]
                       + [1/(24*(m+1))]*(p*len(pairs)))
    return pairs, weights, 16*S


def moments(x, p):
    # Columns are present observation followed by p predictable lags.
    z = np.lib.stride_tricks.sliding_window_view(x, p+1, axis=-1)[..., ::-1]
    pairs, _, _ = design(p)
    products = np.stack([z[..., j]*z[..., k] for j, k in pairs], axis=-1)
    return np.concatenate([products.sum(axis=-2)] +
                          [(products*(z[..., i, None]**2-1)).sum(axis=-2)
                           for i in range(1, p+1)], axis=-1)


def score_coordinates(beta):
    beta = np.atleast_2d(beta)
    p = beta.shape[-1]
    pairs, weights, _ = design(p)
    q = len(pairs)
    v = np.column_stack([np.ones(len(beta)), -beta])
    residual = np.stack([(1 if j == k else 2)*v[:, j]*v[:, k]
                         for j, k in pairs], axis=-1)
    S = np.zeros((len(beta), p, len(weights)))
    Q = np.zeros_like(S)
    for i in range(1, p+1):
        for j in range(p+1):
            S[:, i-1, pairs.index(tuple(sorted((i, j))))] = v[:, j]
        Q[:, i-1, :q] = residual
        Q[:, i-1, i*q:(i+1)*q] = residual
    return S, Q


def accept(noisy, variance, beta, n, alpha=.05):
    # Process candidate coefficients in small batches to limit memory.
    beta = np.atleast_2d(beta)
    p = beta.shape[-1]
    out_h, out_e = [], []
    for b in np.array_split(beta, max(1, (len(beta)+31)//32)):
        s, q = score_coordinates(b)
        radius = 1+np.abs(b).sum(axis=-1)
        score = np.einsum('rd,bid->rbi', noisy, s)
        proxy = (n-p)*radius[:, None]**2+np.sum(s*s*variance, axis=-1)
        out_h.append(np.all(score**2 <= 2*np.log(2*p/alpha)*proxy, axis=-1))
        relative = np.array([sign*2.**(-k) for k in range(1,13) for sign in (-1,1)])
        lam = relative[None, :]/radius[:, None]
        c = (-np.log1p(-abs(relative))-abs(relative))[None,:]/radius[:,None]**2
        coeff = lam[:,None,:,None]*s[:,:,None,:]-c[:,None,:,None]*q[:,:,None,:]
        corr = .5*np.sum(coeff*coeff*variance, axis=-1)
        logs = np.einsum('rd,bikd->rbik', noisy, coeff, optimize=True)-corr
        log_e = logsumexp(logs, axis=(-1,-2))-np.log(p*len(relative))
        out_e.append(log_e <= np.log(1/alpha))
    return np.concatenate(out_h, axis=1), np.concatenate(out_e, axis=1)


def simulate(rng, n, beta, amplitude, hetero, reps):
    p = len(beta)
    x = np.empty((reps,n))
    x[:,:p] = rng.uniform(-1,1,(reps,p))
    for t in range(p,n):
        a = x[:,t-p:t][:,::-1]
        amp = amplitude*(1-np.abs(beta).sum())
        if hetero:
            amp = amp*(.25+.75*np.abs(a[:,0]))
        x[:,t] = a@beta+amp*rng.choice((-1.,1.),reps)
    return x


def summarize(acceptance, covered, grid):
    widths = np.zeros(len(acceptance))
    for i, a in enumerate(acceptance):
        if a.any():
            widths[i] = np.ptp(grid[a,0])
    return dict(coverage=float(covered.mean()), whole_grid=float(acceptance.all(axis=1).mean()),
                empty=float((~acceptance.any(axis=1)).mean()),
                median_first_coordinate_hull=float(np.median(widths)))


def run(reps=96):
    rng = np.random.default_rng(42119)
    grid = np.array([(a,b) for a,b in itertools.product(np.linspace(-.9,.9,19), repeat=2)
                     if abs(a)+abs(b)<=.95+1e-12])
    rows = []
    for n, beta, hetero in itertools.product((256,1024,4096,8192),
                                             ((.2,.1),(.5,-.2),(.7,.2)), (False,True)):
        beta = np.array(beta)
        data = simulate(rng,n,beta,.9,hetero,reps)
        m = moments(data,2)
        _, weights, delta2 = design(2)
        noise = rng.normal(size=m.shape)
        for rho in (.25,2.):
            var = delta2/(2*rho*weights)
            noisy = m+noise*np.sqrt(var)
            h,e = accept(noisy,var,grid,n)
            ht,et = accept(noisy,var,beta,n)
            rows.append(dict(n=n,beta=beta.tolist(),hetero=hetero,rho=rho,
                             hoeffding=summarize(h,ht[:,0],grid), adaptive=summarize(e,et[:,0],grid)))
    return dict(reps=reps,grid_size=len(grid),rows=rows)


if __name__ == '__main__':
    output = run()
    Path(__file__).with_name('results.json').write_text(json.dumps(output,indent=2)+'\n')
    for n in (256,1024,4096,8192):
        rows = [r for r in output['rows'] if r['n']==n]
        print(n,[(method, np.mean([r[method]['coverage'] for r in rows]),
                  np.mean([r[method]['whole_grid'] for r in rows]),
                  np.median([r[method]['median_first_coordinate_hull'] for r in rows]))
                 for method in ('hoeffding','adaptive')])
