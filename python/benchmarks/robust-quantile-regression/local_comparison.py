"""Compare Huber Newton and IRLS after a common private pilot (ideal Gaussian)."""
import json
import numpy as np
from study import data, gd, symnoise


def run(reps=100):
    rng = np.random.default_rng(20261129)
    results = []
    for n in (400, 2000):
        for d in (4, 16):
            for design in ('clean', 'heavy', 'hetero', 'contam', 'leverage'):
                errors = []
                for _ in range(reps):
                    x, y, truth = data(n, d, design, rng)
                    pilot = gd(x, y, 'huber', .5, 8, rng)
                    r = y - x @ pilot
                    a = np.clip(r, -1, 1)
                    s = x.T @ a + np.sqrt(2) * rng.normal(size=d)
                    z = np.sqrt(2) * symnoise(rng.normal(size=d*(d+1)//2), d)
                    b = (np.abs(r) < 1).astype(float)
                    w = 1 / np.maximum(1, np.abs(r))
                    def update(weight, noise):
                        g = (x.T * weight) @ x + noise
                        e, v = np.linalg.eigh(g)
                        step = v @ ((v.T @ s) / np.maximum(e, .1*n/d))
                        return pilot + step * min(1., np.sqrt(d)/max(np.linalg.norm(step), 1e-30))
                    # At continuation rho=.5, score precision .5: matrix
                    # variance 8/3 with meat, 2 without; same score draws.
                    fits = [pilot, update(b, z*np.sqrt(4/3)), update(b, z),
                            update(w, z), gd(x, y, 'huber', .5, 8, rng, pilot)]
                    errors.append([np.mean((fit-truth)**2) for fit in fits])
                results.append(dict(n=n,d=d,design=design,
                                    mse=dict(zip(('pilot','newton_meat','newton','irls','gradient'),np.mean(errors,axis=0)))))
    return results


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
