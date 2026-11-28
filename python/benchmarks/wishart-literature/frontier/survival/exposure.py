"""Ideal Gaussian polynomial risk/exposure releases; scalar covariates."""
import argparse
import json
from math import factorial
from pathlib import Path

import numpy as np

R = 1.5
BETA = .7
HORIZON = 2.
GRID = np.linspace(-R, R, 301)


def feature(p):
    k = np.arange(p + 1)
    weights = np.array([R**i / factorial(i) for i in k])
    scale = np.sqrt(weights)
    theta = GRID / R
    eval_ = scale[:, None] * theta[None, :] ** k[:, None]
    derivative = np.zeros_like(eval_)
    derivative[1:] = (k[1:] * scale[1:] / R)[:, None] * theta[None, :] ** (k[1:, None] - 1)
    return scale, eval_, derivative


def fit(risk, derivative, events, event_x):
    # Public floor (one quarter of one unit of exposure at the minimum weight).
    # A deliberately simple nonlinear repair, not exact likelihood maximization.
    d = np.maximum(np.atleast_1d(events), 0.)
    sx = np.clip(event_x, -d.sum(), d.sum())
    mean = np.clip(derivative / np.maximum(risk, .25 * np.exp(-R)), -1., 1.)
    score = sx - d @ np.atleast_2d(mean)
    # Integrate the repaired score; a global grid maximum avoids choosing an
    # arbitrary root when repair makes the score nonmonotonic.
    objective = np.r_[0., np.cumsum((score[1:] + score[:-1]) / 2)]
    return GRID[np.argmax(objective)]


def exact_fit(x, time, delta, t=None, exposure=False):
    w = np.exp(x[:, None] * GRID)
    if exposure:
        a = time / HORIZON
        return fit(a @ w, (a*x) @ w, delta.sum(), delta @ x)
    if t is None:
        order = np.argsort(time)[::-1]
        x, w, delta = x[order], w[order], delta[order]
        return fit(np.cumsum(w, axis=0), np.cumsum(x[:, None]*w, axis=0), delta, delta @ x)
    idx = np.minimum((time*t/HORIZON).astype(int), t-1)
    at_risk = (np.arange(t)[:, None] <= idx[None, :]).astype(float)
    d = np.bincount(idx, weights=delta, minlength=t)
    return fit(at_risk @ w, at_risk @ (x[:, None]*w), d, delta @ x)


def tree_factor(t):
    assert t > 0 and t & (t-1) == 0
    a = np.vstack([np.repeat(np.eye(t//k), k, axis=1)
                   for k in (2**j for j in range(t.bit_length()))])
    h = a.T @ a / t.bit_length()
    assert np.allclose(np.diag(h), 1.)
    return np.linalg.cholesky(np.linalg.inv(h))


def run(reps, p):
    rng = np.random.default_rng(20261128)
    scale, ev, der = feature(p)
    sensitivity = float(scale @ scale + 2)
    # Independently check the exact norm certificate on the scalar domain.
    xcheck = np.linspace(-1., 1., 1001)
    phi = scale[None, :] * xcheck[:, None] ** np.arange(p+1)
    assert np.max(np.sum(phi**2, axis=1) + 1 + xcheck**2) <= sensitivity + 1e-12
    assert np.isclose(np.sum(phi[-1]**2) + 2, sensitivity)
    results = []
    methods = ('exposure_exact', 'exposure_poly', 'exposure_private',
               'cox_continuous', 'cox_binned', 'cox_poly', 'cox_iid', 'cox_tree')
    for t in (16, 64):
        tree = tree_factor(t)
        for shape in (1., 2.):
            for n in (256, 2048):
                for rho in (.05, .5):
                    vals = {k: [] for k in methods}
                    sigma = np.sqrt(sensitivity/(2*rho))
                    for _ in range(reps):
                        x = rng.uniform(-1., 1., n)
                        event = (rng.exponential(size=n)*np.exp(-BETA*x))**(1/shape)
                        censor = rng.exponential(2., size=n)
                        time = np.minimum(np.minimum(event, censor), HORIZON)
                        delta = (event <= np.minimum(censor, HORIZON)).astype(float)
                        phi = scale[None, :] * x[:, None]**np.arange(p+1)
                        m = (time/HORIZON) @ phi
                        d, sx = delta.sum(), delta @ x
                        b_e = exact_fit(x, time, delta, exposure=True)
                        b_c = exact_fit(x, time, delta)
                        b_b = exact_fit(x, time, delta, t=t)
                        b_ep = fit(m @ ev, m @ der, d, sx)
                        noisy_m = m + sigma*rng.normal(size=p+1)
                        b_en = fit(noisy_m @ ev, noisy_m @ der,
                                   d+sigma*rng.normal(), sx+sigma*rng.normal())
                        idx = np.minimum((time*t/HORIZON).astype(int), t-1)
                        hist = np.zeros((t, p+1))
                        np.add.at(hist, idx, phi)
                        dhist = np.bincount(idx, weights=delta, minlength=t)
                        def cox(h, dh, s):
                            r = np.cumsum(h[::-1], axis=0)[::-1]
                            return fit(r @ ev, r @ der, dh, s)
                        b_cp = cox(hist, dhist, sx)
                        z = rng.normal(size=(t,p+2))
                        z_s = rng.normal()
                        private = []
                        for factor in (np.eye(t), tree):
                            noise = sigma * (factor @ z)
                            private.append(cox(hist+noise[:,:-1], dhist+noise[:,-1], sx+sigma*z_s))
                        bs = [b_e,b_ep,b_en,b_c,b_b,b_cp,*private]
                        refs = [b_e,b_e,b_e,b_c,b_c,b_b,b_b,b_b]
                        for k,b,ref in zip(methods,bs,refs):
                            vals[k].append([(b-BETA)**2,b-BETA,(b-ref)**2,abs(b)==R])
                    for k,v in vals.items():
                        results.append(dict(t=t,shape=shape,n=n,rho=rho,method=k,
                                            metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,degree=p,parameter_bound=R,
                normalized_sensitivity_squared=sensitivity,results=results,
                metrics=['population_mse','population_bias','reference_mse','boundary_fraction'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repetitions',type=int,default=32)
    parser.add_argument('--degree',type=int,default=6)
    args = parser.parse_args()
    if args.degree < 1:
        parser.error('degree must be positive')
    Path(__file__).with_name('exposure-results.json').write_text(
        json.dumps(run(args.repetitions,args.degree),indent=2)+'\n')
