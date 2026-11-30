"""Whole-person ideal Gaussian comparison of direct and adaptive spectral Grams."""
import argparse
import json
import numpy as np

T = 8
D = T - 1
BETA = .6
RHO = (.1, 1., 10., 100.)
NAMES = ['OLS', 'public capped', 'oracle capped', 'oracle stack', 'private pilot', 'adaptive stack']


def ar(phi):
    return phi ** np.abs(np.arange(T)[:, None] - np.arange(T))


# Fixed public basis, not the true residual covariance eigenbasis.
E = np.linalg.qr(np.column_stack([np.ones(T), np.eye(T)[:, :D]]))[0][:, 1:]
_, U = np.linalg.eigh(E.T @ ar(.65) @ E)
B = E @ U
PUBLIC_R = np.diag(B.T @ ar(.65) @ B)
PUBLIC_C = np.full(D, T / D)


def capped(c, r, gamma):
    ix = np.argsort(r)
    cs, rs = c[ix], r[ix]
    h = (gamma + np.cumsum(cs * rs)) / np.cumsum(cs)
    k = np.flatnonzero(h <= np.r_[rs[1:], np.inf])[0]
    return np.minimum(1., h[k] / r)


def stack_weights(c, r, gamma):
    w = c / (c * r + gamma)
    return w / w.max()


def noise(rng, shape):
    a = rng.normal(size=(*shape, 2, 2))
    return (a + a.swapaxes(-1, -2)) / 2


def fit(q, sd):
    return q[0, 1] / max(q[0, 0], 2 * sd, 1e-10)


def combine(M, w):
    return np.einsum('j,jab->ab', w, M)


def pilot_spectrum(M, m, sd):
    b = np.clip(fit(M.sum(0), sd * np.sqrt(D)), -2., 2.)
    # Public clipping of pilot estimates, not additional access to data.
    c = np.clip(M[:, 0, 0] / m, .05, 8.)
    v = np.array([-b, 1.])
    r = np.clip(np.einsum('a,jab,b->j', v, M, v) / m, .05, 8.)
    return c, r


def moments(seed, m, phi, c, radius):
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(m, D)) * np.sqrt(c)
    # Actual residual covariance can be non-diagonal in the public basis.
    raw_e = rng.normal(size=(m, T)) @ np.linalg.cholesky(ar(phi)).T
    y = BETA * (x @ B.T) + raw_e + rng.normal(size=(m, 1)) * np.sqrt(.5)
    y += np.repeat(rng.normal(size=m // 6), 6)[:, None] * np.sqrt(.5)
    z = rng.normal(size=(m, 1))
    y += .2 - .4 * z
    energy = np.sum(x*x, axis=1) + T * z[:, 0]**2 + np.sum(y*y, axis=1)
    scale = np.minimum(1., np.sqrt(radius**2 - T) / np.sqrt(np.maximum(energy, 1e-100)))
    modes = np.stack([x, y @ B], axis=-1)
    raw = np.einsum('ija,ijb->jab', modes, modes)
    modes *= scale[:, None, None]
    clipped = np.einsum('ija,ijb->jab', modes, modes)
    return raw, clipped, np.mean(scale < 1)


def run(trials):
    rows = []
    for phi in [-.5, .2, .85]:
        r = np.diag(B.T @ ar(phi) @ B)
        for alignment in ['flat', 'high']:
            c = np.ones(D)
            if alignment == 'high': c[-1] = 12.
            c *= T / c.sum()
            for m in [192, 1536]:
                for factor in [2.5, 4.]:
                    R = factor * np.sqrt(T)
                    loss = np.empty((trials, len(RHO), len(NAMES)))
                    rawloss = np.empty((trials, len(RHO), 3))
                    clips = []
                    for j in range(trials):
                        raw, M, f = moments(101000+j, m, phi, c, R)
                        clips.append(f)
                        rng = np.random.default_rng(102000+j)
                        e = noise(rng, ())
                        es = noise(rng, (D,))
                        ep = noise(rng, (D,))
                        for i, rho in enumerate(RHO):
                            sd = R**2 / np.sqrt(2*rho)
                            gamma = .5 * R**4 / (2*rho*m)  # coefficient-free reference
                            wo = capped(c, r, gamma)
                            wp = capped(PUBLIC_C, PUBLIC_R, gamma)
                            ws = stack_weights(c, r, gamma)
                            # One joint mode stack, sensitivity R^2; same noisy stack
                            # used for pilot and fit. Data-dependent weights are postprocessing.
                            N = M + sd * es
                            ch, rh = pilot_spectrum(N, m, sd)
                            wa = stack_weights(ch, rh, gamma)
                            # Separate adaptive query: 1/4 pilot, 3/4 final.
                            pilot_sd = 2 * sd
                            cp, rp = pilot_spectrum(M + pilot_sd * ep, m, pilot_sd)
                            wf = capped(cp, rp, gamma / .75)
                            sf = sd / np.sqrt(.75)
                            estimates = [fit(combine(M, np.ones(D)) + sd*e, sd),
                                fit(combine(M, wp) + sd*e, sd),
                                fit(combine(M, wo) + sd*e, sd),
                                fit(combine(N, ws), sd*np.linalg.norm(ws)),
                                fit(combine(M, wf) + sf*e, sf),
                                fit(combine(N, wa), sd*np.linalg.norm(wa))]
                            loss[j,i] = (np.asarray(estimates)-BETA)**2
                            rawloss[j,i] = [(fit(combine(raw,w),0)-BETA)**2 for w in [np.ones(D), wo, ws]]
                    for i,rho in enumerate(RHO):
                        L = loss[:,i]; delta = L-L[:,[0]]
                        rows.append(dict(phi=phi, alignment=alignment, m=m, radius=factor, rho=rho,
                            clip=float(np.mean(clips)), rmse=np.sqrt(L.mean(0)).tolist(),
                            raw_rmse=np.sqrt(rawloss[:,i].mean(0)).tolist(),
                            paired_delta=delta.mean(0).tolist(), paired_se=(delta.std(0,ddof=1)/np.sqrt(trials)).tolist()))
    return rows


def summarize(rows):
    for rho in RHO:
        a = np.array([r['rmse'] for r in rows if r['rho']==rho]); print(rho, 'median ratios', np.round(np.median(a/a[:,[0]],axis=0),3))
    a = np.array([r['rmse'] for r in rows]); ratios = a/a[:,[0]]
    print('wins/ties/losses', np.sum(ratios<1-1e-10,axis=0), np.sum(abs(ratios-1)<=1e-10,axis=0), np.sum(ratios>1+1e-10,axis=0))
    print('median ratios',np.round(np.median(ratios,axis=0),4),'worst ratios',np.round(ratios.max(0),3))
    for r in rows:
        if r['m']==1536 and r['radius']==4 and r['rho'] in [1.,10.] and r['alignment']=='high':
            print(r['phi'],r['rho'],'rmse',np.round(r['rmse'],5),'paired',np.round(r['paired_delta'],7),'se',np.round(r['paired_se'],7))


if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('--trials',type=int,default=64);p.add_argument('--output',default='adaptive_results.json');args=p.parse_args()
    rows=run(args.trials);summarize(rows)
    with open(args.output,'w') as f: json.dump(dict(trials=args.trials,names=NAMES,rows=rows),f,indent=2)
