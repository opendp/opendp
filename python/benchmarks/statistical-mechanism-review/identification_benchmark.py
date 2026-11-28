"""Ideal bounded Bernoulli confidence-set length diagnostics."""
import numpy as np
from scipy.integrate import simpson
from scipy.optimize import brentq
from scipy.special import ndtr
from scipy.stats import binom

ALPHA = .05
GRID = np.linspace(-1, 1, 401)

def compare(n, kappa, rho):
    k = np.arange(n + 1)
    sd = 1 / np.sqrt(2 * rho)
    w0 = binom.pmf(k, n, .5)

    def cdf(y, weights):
        return np.dot(weights, ndtr((y - k) / sd))

    rows = []
    for theta in GRID:
        p = (1 + kappa * theta) / 2
        w = binom.pmf(k, n, p)

        def quantile(prob):
            return brentq(lambda y: cdf(y, w) - prob, -12 * sd, n + 12 * sd)

        lo, hi = quantile(ALPHA / 2), quantile(1 - ALPHA / 2)
        equal = cdf(hi, w0) - cdf(lo, w0)
        private_np = (1 - cdf(quantile(ALPHA), w0) if theta > 0
                      else cdf(quantile(1 - ALPHA), w0) if theta < 0
                      else 1 - ALPHA)
        tv = .5 * np.abs(w - w0).sum()
        coupling = binom.pmf(k, n, abs(kappa * theta) / 2)
        tv_noise = np.dot(coupling, 2 * ndtr(k / (2 * sd)) - 1)
        rows.append((max(0, 1 - ALPHA - tv),
                     max(0, 1 - ALPHA - min(tv, tv_noise)),
                     private_np, equal))
    p = (1 + kappa * GRID[200:]) / 2
    q = binom.ppf(ALPHA, n, p)
    fraction = (ALPHA - binom.cdf(q - 1, n, p)) / binom.pmf(q, n, p)
    accept = 1 - binom.cdf(q - 1, n, .5) - fraction * binom.pmf(q, n, .5)
    nonprivate_np = simpson(accept, x=GRID[200:])
    raw_tv, combined_tv, private_np, equal = simpson(rows, x=GRID, axis=0) / 2
    return raw_tv, combined_tv, nonprivate_np, private_np, equal

if __name__ == "__main__":
    for n in (128, 1024):
        for kappa in (.03, .15, .4):
            print(n, kappa, .1, *compare(n, kappa, .1))
    for rho in (.001, 1):
        print(128, .15, rho, *compare(128, .15, rho))
