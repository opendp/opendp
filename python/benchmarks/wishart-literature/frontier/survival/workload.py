"""Public workload design and covariance-aware reconstruction, research only."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag, cholesky, eigh, solve_triangular
from scipy.optimize import minimize, nnls

from benchmark import estimates


def design(t):
    eye = np.eye(t)
    p = np.triu(np.ones((t, t)))
    risk = np.hstack((p, p))
    w = np.eye(2*t) + risk.T @ risk / t

    def evaluate(d):
        s = np.sqrt(d)
        eig, u = eigh(s[:, None] * w * s[None, :])
        h = ((u * np.sqrt(eig)) @ u.T) / s[:, None] / s[None, :]
        return d.sum() - 2*np.sqrt(eig).sum(), 1-np.diag(h), h

    res = minimize(lambda d: evaluate(d)[:2], np.diag(w).copy(),
                   jac=True, method='L-BFGS-B', bounds=[(1e-8, None)]*(2*t),
                   options={'ftol': 1e-13, 'gtol': 1e-8, 'maxiter': 500})
    val, _, h = evaluate(res.x)
    h /= np.diag(h).max()
    levels = np.vstack([np.repeat(np.eye(t//k), k, axis=1)
                        for k in (2**j for j in range(t.bit_length()))])
    tree = levels.T @ levels / t.bit_length()
    designs = {'identity': np.eye(2*t), 'tree': block_diag(tree, tree),
               'half-tree': block_diag((eye+tree)/2, (eye+tree)/2),
               'optimized': h}
    scores = {}
    for name, info in designs.items():
        assert np.diag(info).max() <= 1+1e-10
        cov = np.linalg.inv(info)
        scores[name] = dict(objective=float(np.sum(w*cov)),
                            leaf=float(np.trace(cov)/(2*t)),
                            risk=float(np.trace(risk@cov@risk.T)/t))
    scores['certificate'] = dict(dual_lower=float(-val),
        relative_gap=float((scores['optimized']['objective']+val)/(-val)),
        solver_success=bool(res.success))
    return designs, scores


def run(reps):
    rng = np.random.default_rng(20261129)
    summary, results = {}, []
    for t in (16, 64, 128):
        designs, summary[t] = design(t)
        factors = {k: cholesky(v, lower=False) for k,v in designs.items()}
        grid = 2*np.arange(1,t+1)/t
        truth = (np.exp(-grid)+np.exp(-2*grid))/2
        for n in (256, 2048):
            for rho in (.05,.5):
                for cr in (.25,2.):
                    values = {(k,m): [] for k in designs for m in ('clip','gls')}
                    for _ in range(reps):
                        group = rng.integers(0,2,n)
                        event = rng.exponential(1/2.**group)
                        censor = rng.exponential(1/cr,n)
                        time = np.minimum(np.minimum(event,censor),2.)
                        cause = (event<=np.minimum(censor,2.)).astype(int)
                        idx = np.minimum((time*t/2).astype(int),t-1)
                        hist = np.zeros((2,2,t))
                        np.add.at(hist,(group,cause,idx),1.)
                        km0,na0,b0 = estimates(hist)
                        noise = rng.normal(size=(2,2*t))/np.sqrt(2*rho)
                        for k,a in factors.items():
                            noisy = hist.reshape(2,-1)+solve_triangular(a,noise.T).T
                            for m in ('clip','gls'):
                                fit = np.maximum(noisy,0) if m=='clip' else np.stack([
                                    nnls(a,a@row,maxiter=20*t)[0] for row in noisy])
                                km,na,b = estimates(fit.reshape(2,2,t))
                                values[k,m].append([np.mean((km-km0)**2),
                                    np.mean((na-na0)**2),(b-b0)**2,
                                    np.mean((km-truth)**2),(b-np.log(2))**2,
                                    np.mean(km-truth),b-np.log(2)])
                    for (k,m),v in values.items():
                        results.append(dict(t=t,n=n,rho=rho,censor=cr,design=k,
                                            repair=m,metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261129,repetitions=reps,linear=summary,results=results,
        metrics=['km_disagreement','na_disagreement','beta_disagreement',
                 'km_population','beta_population','km_bias','beta_bias'])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--repetitions',type=int,default=32)
    args=parser.parse_args()
    Path(__file__).with_name('workload-results.json').write_text(
        json.dumps(run(args.repetitions),indent=2)+'\n')
