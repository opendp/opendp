"""Ideal Gaussian mechanisms on a public grid; not deployment samplers."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq


def covariances(t, rho):
    """Covariances in cause-major (censor, event) histogram coordinates."""
    eye = np.eye(t)
    z = np.zeros_like(eye)
    prefix = np.triu(np.ones((t, t)))
    # y=(risk, events), x=(censor, events), y=A x.
    a = np.block([[prefix, prefix], [z, eye]])
    ai = np.linalg.inv(a)
    # w=(all exits, events)=B x.
    b = np.block([[eye, eye], [z, eye]])
    bi = np.linalg.inv(b)
    v = np.vstack([eye, -eye])
    h = (np.eye(2*t) + v @ v.T) / 2
    rows = [np.repeat(np.eye(t//k), k, axis=1)
            for k in (2**j for j in range(t.bit_length()))]
    tree = np.vstack(rows)
    info = tree.T @ tree / t.bit_length()
    ti = np.linalg.inv(info)
    out = {
        'risk-iid': (t+1) * ai @ ai.T,
        'exit-event-iid': 2 * bi @ bi.T,
        'exit-event-amplified': bi @ np.linalg.inv(h) @ bi.T,
        'marked-histogram': np.eye(2*t),
        'marked-tree': np.block([[ti, z], [z, ti]]),
    }
    # Every atom is a histogram basis vector, including in either stratum.
    for cov in out.values():
        assert np.max(np.diag(np.linalg.inv(cov))) <= 1 + 1e-9
    diff = out['exit-event-iid'] - out['exit-event-amplified']
    assert np.linalg.eigvalsh(diff).min() >= -1e-9
    return {k: v/(2*rho) for k, v in out.items()}


def estimates(hist):
    # Same feasible postprocessor for all strategies; introduces bias.
    hist = np.maximum(hist, 0)
    risk = np.cumsum(hist.sum(axis=1)[:, ::-1], axis=1)[:, ::-1]
    events = hist[:, 1]
    r, d = risk.sum(axis=0), events.sum(axis=0)
    hazard = np.divide(d, r, out=np.zeros_like(d), where=r > 0)
    km = np.cumprod(1-hazard)
    na = np.cumsum(hazard)
    def score(beta):
        den = risk[0] + np.exp(beta)*risk[1]
        p = np.divide(np.exp(beta)*risk[1], den,
                      out=np.zeros_like(den), where=den > 0)
        return events[1].sum() - d @ p
    if score(-4) <= 0:
        beta = -4.
    elif score(4) >= 0:
        beta = 4.
    else:
        beta = brentq(score, -4, 4)
    return km, na, beta


def run(reps):
    rng = np.random.default_rng(20261128)
    results = []
    beta = np.log(2.)
    for t in (16, 64, 128):
        horizon = 2.
        grid = horizon * np.arange(1, t+1)/t
        truth = (np.exp(-grid) + np.exp(-2*grid))/2
        for rho in (.05, .5):
            covs = covariances(t, rho)
            factors = {k: np.linalg.cholesky(v) for k, v in covs.items()}
            for n in (256, 2048):
                for censor_rate in (.25, 2.):
                    values = {k: [] for k in ('nonprivate', *factors)}
                    for _ in range(reps):
                        group = rng.integers(0, 2, n)
                        event = rng.exponential(1/np.exp(beta*group))
                        censor = rng.exponential(1/censor_rate, n)
                        observed = np.minimum(np.minimum(event, censor), horizon)
                        cause = (event <= np.minimum(censor, horizon)).astype(int)
                        idx = np.minimum((observed*t/horizon).astype(int), t-1)
                        hist = np.zeros((2, 2, t))
                        np.add.at(hist, (group, cause, idx), 1.)
                        km0, na0, b0 = estimates(hist)
                        for k in values:
                            noisy = hist if k == 'nonprivate' else hist + (
                                rng.normal(size=(2, 2*t)) @ factors[k].T
                            ).reshape(2, 2, t)
                            km, na, b = estimates(noisy)
                            values[k].append([
                                np.mean((km-km0)**2), np.mean((km-truth)**2),
                                np.mean((na-na0)**2), (b-b0)**2, (b-beta)**2,
                                b-beta, np.mean(km-truth), cause.mean(),
                            ])
                    for k, rows in values.items():
                        results.append(dict(t=t, rho=rho, n=n, censor_rate=censor_rate,
                            method=k, metrics=np.mean(rows, axis=0).tolist()))
    return dict(seed=20261128, repetitions=reps,
        metrics=['km_privacy_mse', 'km_population_mse', 'na_privacy_mse',
                 'beta_privacy_mse', 'beta_population_mse', 'beta_bias',
                 'km_bias', 'observed_event_fraction'], results=results)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--repetitions', type=int, default=48)
    args = parser.parse_args()
    result = run(args.repetitions)
    Path(__file__).with_name('results.json').write_text(json.dumps(result, indent=2)+'\n')
