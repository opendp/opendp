"""Ideal Gaussian research simulations; not a production DP implementation."""
import json
import numpy as np


def symnoise(z, d):
    i, j = np.triu_indices(d)
    out = np.zeros((d, d))
    out[i, j] = z / np.where(i == j, 1., np.sqrt(2.))
    out[j, i] = out[i, j]
    return out


def score(r, model):
    if model == 'huber':
        return np.clip(r, -1., 1.), (np.abs(r) < 1.).astype(float), 1.
    h, tau = .5, .5
    m = max(tau, 1-tau)
    return (tau - np.clip((h-r)/(2*h), 0, 1))/m, (np.abs(r)<h).astype(float), 2*h*m


def gd(x, y, model, rho, steps, rng, start=None):
    n, d = x.shape  # nominal n and d are public design constants here
    beta = np.zeros(d) if start is None else start.copy()
    for _ in range(steps):
        a, _, k = score(y-x@beta, model)
        beta += (.6*d/n)*k*(x.T@a + rng.normal(size=d)*np.sqrt(steps/(2*rho)))
        beta *= min(1., 4*np.sqrt(d)/max(np.linalg.norm(beta), 1e-30))
    return beta


def local(x, y, model, beta, rho, rng):
    n, d = x.shape
    a, b, k = score(y-x@beta, model)
    s = x.T@a
    H = (x.T*b)@x
    M = (x.T*(a*a))@x
    lam = .5
    zs = rng.normal(size=d)
    zm = rng.normal(size=(2, d*(d+1)//2))
    s = s + zs/np.sqrt(2*rho*lam)
    out = []
    for P in [(1-lam)*np.eye(2)/2, (1-lam)*np.array([[1., -.5], [-.5, 1.]])]:
        Z = np.linalg.cholesky(np.linalg.inv(2*rho*P))@zm
        Hn, Mn = H+symnoise(Z[0], d), M+symnoise(Z[1], d)
        e, V = np.linalg.eigh(Hn)
        # Public spectral floor and trust radius; no raw-data-dependent stopping.
        step = k*V@((V.T@s)/np.maximum(e, .1*n/d))
        step *= min(1., np.sqrt(d)/max(np.linalg.norm(step), 1e-30))
        out.append((beta+step, np.linalg.norm(Hn-H, 'fro')**2,
                    np.linalg.norm((Hn-Mn)-(H-M), 'fro')**2))
    return out


def data(n, d, design, rng):
    x = rng.normal(size=(n, d)); x /= np.linalg.norm(x, axis=1)[:,None]
    beta = np.ones(d)
    err = rng.normal(size=n)
    if design == 'heavy': err = rng.standard_t(2, size=n)
    if design == 'hetero': err *= .3+2*np.abs(x[:,0])*np.sqrt(d)
    if design in ('contam', 'leverage'):
        bad = rng.random(n)<.1
        if design == 'leverage':
            x[bad] = 0; x[bad,0] = 1
        err[bad] += 12
    return x, x@beta+err, beta


def run(reps=80):
    rng = np.random.default_rng(20261128)
    result = []
    for model in ('huber', 'median'):
        for n in (400, 2000):
            for d in (4, 16):
                for design in ('clean','heavy','hetero','contam','leverage'):
                    rows = []
                    for _ in range(reps):
                        x,y,beta = data(n,d,design,rng)
                        pilot = gd(x,y,model,.5,8,rng)
                        base, improved = local(x,y,model,pilot,.5,rng)
                        iterative = gd(x,y,model,1.,32,rng)
                        extra = gd(x,y,model,.5,8,rng,pilot)
                        def mse(b): return np.sum((b-beta)**2)/d
                        rows.append([mse(pilot),mse(base[0]),mse(improved[0]),mse(iterative),mse(extra),base[1],improved[1],base[2],improved[2]])
                    v = np.mean(rows,axis=0)
                    result.append(dict(model=model,n=n,d=d,design=design,
                        pilot=v[0],local_independent=v[1],local_joint=v[2],iterative=v[3],continued=v[4],
                        hessian_ratio=v[6]/v[5],contrast_ratio=v[8]/v[7]))
    return result


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
