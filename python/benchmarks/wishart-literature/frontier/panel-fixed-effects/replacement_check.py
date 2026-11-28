"""Numerical checks for FIXED_OCCUPANCY.md, not privacy certification."""
import numpy as np


def projection(A):
    P = np.eye(len(A)) - A @ np.linalg.pinv(A)
    return (P + P.T) / 2


def clip(z):
    return z / np.maximum(1, np.linalg.norm(z, axis=-1, keepdims=True))


def reduced(A, Z):
    E = Z - A @ np.linalg.lstsq(A, Z, rcond=None)[0]
    return E.T @ E


def main():
    rng = np.random.default_rng(463)
    max_ratio = 0.0
    for k in range(400):
        n, p, d = rng.integers(2, 18, size=3)
        A = np.column_stack([np.ones(n), rng.integers(-2, 3, size=(n, p))])
        P = projection(A)
        i = int(rng.integers(n))
        w = P[i].copy()
        w[i] = 0
        ell = np.linalg.norm(w, 1)
        if P[i, i] < 1e-10:
            assert ell < 1e-8
            continue
        assert ell >= P[i, i] - 1e-8
        Z = clip(rng.normal(size=(n, d)))
        Y = Z.copy()
        Y[i] = clip(rng.normal(size=d))
        diff = Y.T @ P @ Y - Z.T @ P @ Z
        max_ratio = max(max_ratio, np.linalg.norm(diff) / (4 * ell))
        assert np.linalg.norm(diff) <= 4 * ell + 1e-8
        Z = np.sign(w)[:, None]
        Z[i] = -1
        Y = Z.copy()
        Y[i] = 1
        assert np.allclose(Y.T @ P @ Y - Z.T @ P @ Z, 4 * ell)
    print('400 public-design cases; random maximum/bound:', max_ratio)
    for m in [2, 3, 8, 32]:
        for t in [2, 3, 7]:
            P = np.kron(np.eye(m) - 1/m, np.eye(t) - 1/t)
            ell = np.sum(np.abs(P[0, 1:]))
            assert np.allclose(ell, 3 * (1-1/m) * (1-1/t))
    print('12 complete panel formulas passed')
    for t in [1, 2, 4, 8]:
        for k in [1, 4, 16, 64]:
            n = 2*t-1
            I = np.eye(n+1)
            A = np.repeat(I[:-1]-I[1:], k, axis=0)
            a = I[0]-I[-1]
            v = np.linalg.pinv(A.T) @ a
            h = v @ v
            ell = np.linalg.norm(v, 1)/(1+h)
            assert np.allclose(ell, n/(1+n/k))
            assert np.allclose((1+np.linalg.norm(v,1))**2/(1+h), 4*t*t/(1+n/k))
    print('16 parallel paths passed')
    for k in range(500):
        n,p,r,d = rng.integers(1,10,size=4)
        A = rng.integers(-1,2,size=(n,p)).astype(float)
        F = rng.integers(-1,2,size=(r,p)).astype(float)
        Z = rng.normal(size=(n,d)); Y = rng.normal(size=(r,d))
        if k%3==0: A[:,p//2:]=0
        if k%5==0: F[:,p//2:]=0
        Ap=np.linalg.pinv(A); N=np.eye(p)-Ap@A
        U,s,_=np.linalg.svd(F@N,full_matrices=True)
        C=U[:,np.count_nonzero(s>1e-9):]; V=F@Ap
        E=C.T@(Y-V@Z); S=np.eye(C.shape[1])+C.T@V@V.T@C
        actual=reduced(np.vstack([A,F]),np.vstack([Z,Y]))-reduced(A,Z)
        assert np.allclose(actual,E.T@np.linalg.solve(S,E),atol=1e-8)
    print('500 block additions passed')


if __name__ == '__main__':
    main()
