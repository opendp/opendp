"""Numerical checks of BLOCK_INNOVATIONS.md; not privacy certification."""
import numpy as np

from check import reduced


def main():
    rng = np.random.default_rng(882)
    for k in range(500):
        n, p, r, d = rng.integers(1, 10, size=4)
        A = rng.integers(-1, 2, size=(n, p)).astype(float)
        F = rng.integers(-1, 2, size=(r, p)).astype(float)
        Z = rng.normal(size=(n, d))
        Y = rng.normal(size=(r, d))
        if k % 3 == 0:
            A[:, p // 2:] = 0
        if k % 5 == 0:
            F[:, p // 2:] = 0
        Ap = np.linalg.pinv(A)
        N = np.eye(p) - Ap @ A
        U, s, _ = np.linalg.svd(F @ N, full_matrices=True)
        C = U[:, np.count_nonzero(s > 1e-9):]
        V = F @ Ap
        E = C.T @ (Y - V @ Z)
        S = np.eye(C.shape[1]) + C.T @ V @ V.T @ C
        expected = E.T @ np.linalg.solve(S, E)
        actual = (
            reduced(np.vstack([A, F]), np.vstack([Z, Y]))
            - reduced(A, Z)
        )
        assert np.allclose(expected, actual, atol=1e-8), k
    print("500 block additions passed")
    for t in [1, 2, 4, 8]:
        for k in [1, 4, 16, 64]:
            n = 2 * t - 1
            I = np.eye(n + 1)
            A = np.repeat(I[:-1] - I[1:], k, axis=0)
            a = I[0] - I[-1]
            v = np.linalg.pinv(A.T) @ a
            kap = (1 + np.linalg.norm(v, 1))**2 / (1 + v @ v)
            assert np.allclose(kap, 4 * t * t / (1 + (2 * t - 1) / k))
        print(t, kap, 4 * t * t)


if __name__ == "__main__":
    main()
