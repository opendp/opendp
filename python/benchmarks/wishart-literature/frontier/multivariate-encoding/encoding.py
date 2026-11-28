"""Ideal-arithmetic structured multivariate Gaussian release (research only)."""
import math

import numpy as np


def _householder(diagonal):
    """Isometry whose first coordinate is trace / sqrt(d); self-inverse."""
    d = len(diagonal)
    if d == 1:
        return diagonal.copy()
    v = np.full(d, -1 / math.sqrt(d))
    v[0] += 1
    return diagonal - v * (2 * (v @ diagonal) / (v @ v))


def _split(matrix):
    d = len(matrix)
    diagonal = _householder(matrix.diagonal())
    return np.r_[diagonal[1:], math.sqrt(2) * matrix[np.triu_indices(d, 1)]], diagonal[0]


def _join(values, trace, d):
    out = np.diag(_householder(np.r_[trace, values[:d-1]]))
    upper = np.triu_indices(d, 1)
    out[upper] = values[d-1:] / math.sqrt(2)
    out[(upper[1], upper[0])] = out[upper]
    return out


class Encoding:
    """Orthogonal svec blocks and a 2- or 3-dimensional scalar factor.

    Inputs are unit-L2-bounded feature and response rows, and all outputs
    are in normalized solver coordinates. fixed_size is a public count or
    None. Information matrices are before sensitivity normalization.
    """
    def __init__(self, d, q, fixed_size=None, strategy="contrast", information=None):
        if min(d, q) < 1 or strategy not in ("augmented", "deficits", "contrast"):
            raise ValueError("invalid dimensions or strategy")
        self.d, self.q, self.fixed_size = d, q, fixed_size
        fixed = fixed_size is not None
        self.sensitivity2 = 18 if fixed else 9
        self.H = np.eye(2 if fixed else 3)
        a, b = np.array([math.sqrt(d), 0]), np.array([0, math.sqrt(q)])
        if fixed:
            if strategy != "augmented":
                self.H += 4 * (np.outer(a, a) + np.outer(b, b))
            if strategy == "contrast":
                self.H += .5 * np.outer(a-b, a-b)
        else:
            a, b = np.r_[a, 0], np.r_[b, 0]
            count = np.array([0., 0., 1.])
            if strategy != "augmented":
                self.H += 4 * (np.outer(count-a, count-a) + np.outer(count-b, count-b))
            if strategy == "contrast":
                self.H += np.outer(a-b, a-b)
        self.weights = np.array([1., 1., 2., 2., 2.])
        if information is not None:
            # An externally calibrated invariant design, for the offline comparison.
            if fixed:
                raise ValueError("external designs in this study require a private count")
            self.weights, self.H = information
            self.sensitivity2 = max(
                self.weights @ np.array([(1-1/d)*u, (1-1/q)*v, u*v, u, v])
                + np.array([u/math.sqrt(d),v/math.sqrt(q),1]) @ self.H
                @ np.array([u/math.sqrt(d),v/math.sqrt(q),1])
                for u in (0,1) for v in (0,1)
            )
        self.factor = np.linalg.cholesky(self.H).T
        self.lengths = [d*(d+1)//2-1, q*(q+1)//2-1, d*q, d, q]
        self.cuts = np.cumsum([0]+self.lengths)
        self.size = self.cuts[-1] + len(self.H)
        self.scales = np.sqrt(np.repeat(self.weights, self.lengths))

    def encode(self, G, C, Q):
        d = self.d
        X, E = _split(G[:d, :d])
        Y, F = _split(Q)
        z = np.array([E, F] if self.fixed_size is not None else [E, F, G[-1, -1]])
        return np.r_[self.scales * np.r_[X, Y, C[:d].ravel(), G[:d, -1], C[-1]],
                     self.factor @ z]

    def decode(self, release):
        d, q = self.d, self.q
        X, Y, cross, S, R = np.split(release[:self.cuts[-1]] / self.scales, self.cuts[1:-1])
        scalar = release[self.cuts[-1]:]
        z = np.linalg.solve(self.factor, scalar)
        G = np.empty((d+1,d+1))
        G[:d,:d] = _join(X, z[0], d)
        G[:d,-1] = G[-1,:d] = S
        G[-1,-1] = self.fixed_size if self.fixed_size is not None else z[2]
        C = np.vstack((cross.reshape(d,q), R))
        return G, C, _join(Y,z[1],q)

    def noise_scale(self, rho):
        return math.sqrt(self.sensitivity2/(2*rho))

    def gram_variance(self, rho):
        """Exact diagonal E[N_G²] in normalized augmented coordinates."""
        d = self.d
        s2 = self.noise_scale(rho)**2
        cov = s2*np.linalg.inv(self.H)
        # Trace coordinate is E/sqrt(d), so noise on each diagonal is z/sqrt(d).
        upper = s2*((d+1)/2-1/d)/self.weights[0]+s2/self.weights[3]+cov[0,0]/d
        lower = d*s2/self.weights[3] + (cov[2,2] if self.fixed_size is None else 0)
        return np.r_[np.full(d,upper),lower]

    def floor(self, rho, delta=.05):
        """One-sided spectral bound: matrix series or isotropic comparison."""
        p = self.d+1
        s2 = self.noise_scale(rho)**2
        idx = [0,2] if self.fixed_size is None else [0]
        cov = s2*np.linalg.inv(self.H)[np.ix_(idx,idx)]
        largest = max(s2/self.weights[0], 2*s2/self.weights[3], np.linalg.eigvalsh(cov)[-1])
        return min(math.sqrt(2*max(self.gram_variance(rho))*math.log(p/delta)),
                   math.sqrt(largest)*(math.sqrt(2*p)+math.sqrt(-2*math.log(delta))))
