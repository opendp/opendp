"""Real-arithmetic theory checks, not a certified mechanism."""
import numpy as np


def reduced(A, Z):
    E = Z - A @ np.linalg.lstsq(A, Z, rcond=None)[0]
    return E.T @ E


def incidence(edges, p):
    A = np.zeros((len(edges), p))
    for k, (i, j) in enumerate(edges):
        A[k, i] = 1
        A[k, j] = -1
    return A


def main():
    rng = np.random.default_rng(482)
    for n in [3, 7, 15, 31, 63, 127]:
        A = incidence([(i, i + 1) for i in range(n)], n + 1)
        a = incidence([(0, n)], n + 1)[0]
        v = np.linalg.pinv(A.T) @ a
        Z = -np.sign(v)[:, None]
        delta = reduced(np.vstack([A, a]), np.vstack([Z, [[1]]])) - reduced(A, Z)
        assert np.allclose(delta, n + 1)
        print(n, float(delta[0, 0]))
    for _ in range(300):
        m, t = rng.integers(2, 9, size=2)
        edges = [(int(rng.integers(m)), m + int(rng.integers(t))) for _ in range(20)]
        A = incidence(edges, m + t)
        a = incidence([(int(rng.integers(m)), m + int(rng.integers(t)))], m + t)[0]
        Z = rng.normal(size=(len(A), 3))
        Z /= np.maximum(1, np.linalg.norm(Z, axis=1, keepdims=True))
        z = rng.normal(size=3)
        z /= max(1, np.linalg.norm(z))
        v = np.linalg.pinv(A.T) @ a
        actual = reduced(np.vstack([A, a]), np.vstack([Z, z])) - reduced(A, Z)
        if np.linalg.norm(A.T @ v - a) > 1e-8:
            expected = np.zeros((3, 3))
        else:
            e = z - v @ Z
            expected = np.outer(e, e) / (1 + v @ v)
            assert np.linalg.norm(v, 1) <= 2 * min(m, t) - 1 + 1e-8
            assert np.linalg.norm(actual) <= (1 + np.linalg.norm(v, 1))**2 / (1 + v @ v) + 1e-8
        assert np.allclose(actual, expected, atol=1e-8)
    print("300 randomized graph checks passed")


if __name__ == "__main__":
    main()
