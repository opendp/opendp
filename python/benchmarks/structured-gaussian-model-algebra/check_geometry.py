import numpy as np
from scipy.optimize import minimize_scalar

rng = np.random.default_rng(291129)


def symvec(a):
    n = a.shape[-1]
    i, j = np.triu_indices(n)
    return a[..., i, j] * np.where(i == j, 1, np.sqrt(2))


def moment(z, k):
    return np.einsum("ta,itv,vb->iab", z, k, z)


def norm2(m, T, O):
    d = m.shape[-1]
    t = np.trace(m, axis1=1, axis2=2) / np.sqrt(d)
    m = m - t[:, None, None] * np.eye(d) / np.sqrt(d)
    return np.einsum("ij,iab,jab->", T, m, m) + t @ O @ t


def precision(k):
    a = rng.normal(size=(k, k))
    return a @ a.T + .1 * np.eye(k)


max_gap = 0.
max_ratio = 0.
count = 0
for n in range(2, 9):
    for d in [1, 2, 5]:
        for _ in range(12):
            k = 4
            c = rng.normal(size=(n, k))
            T, O = precision(k), precision(k)
            q = np.linalg.qr(rng.normal(size=(n, n)))[0]
            kernels = np.einsum("ti,ik,vi->ktv", q, c, q)
            t, o = c @ T @ c.T, c @ O @ c.T
            a = (1 - 1 / d) * np.diag(t) + np.diag(o) / d
            cross = (o - t) / d
            cross = cross + (t if d == 1 else np.minimum(0, t))
            candidates = a[:, None] + a[None, :] - 2 * cross
            bound = max(a.max(), candidates.max())
            add = a.max()
            i, j = np.unravel_index(np.argmax(candidates), candidates.shape)
            z = q[:, i, None] * np.eye(d)[0]
            y = q[:, j, None] * np.eye(d)[int(d > 1 and t[i, j] >= 0)]
            actual = norm2(moment(z, kernels) - moment(y, kernels), T, O)
            max_gap = max(max_gap, abs(actual - candidates[i, j]) / max(1, bound))
            assert np.isclose(actual, candidates[i, j])
            for _ in range(40):
                z, y = rng.normal(size=(2, n, d))
                z *= rng.random() ** .2 / np.linalg.norm(z)
                y *= rng.random() ** .2 / np.linalg.norm(y)
                m, h = moment(z, kernels), moment(y, kernels)
                assert norm2(m, T, O) <= add * (1 + 1e-12)
                ratio = norm2(m - h, T, O) / bound
                max_ratio = max(max_ratio, ratio)
                count += 1
                assert ratio <= 1 + 1e-12
print("commuting: configurations", 7 * 3 * 12, "random pairs", count,
      "max witness relative gap", max_gap, "max sampled ratio", max_ratio)

# Sampled inverse evaluations: numerical rank is diagnostic only.
for n in range(2, 11):
    A = np.diag(np.arange(1, n + 1))
    B = 3 * np.eye(n) + np.eye(n, k=1) + np.eye(n, k=-1)
    mats = []
    for _ in range(10 * n * (n + 1) // 2):
        x, y = np.exp(rng.uniform(-3, 3, 2))
        V = A + x * np.eye(n) + y * B
        mats.append(symvec(np.linalg.inv(V)))
    sv = np.linalg.svd(mats, compute_uv=False)
    print("pencil", n, "rank at 1e-12", sum(sv > sv[0] * 1e-12),
          "expected", n * (n + 1) // 2, "relative sigma_min", sv[-1] / sv[0])

# Two-ball witness with noncommuting operators and degenerate contact.
gaps = []
for n in range(2, 9):
    for _ in range(30):
        H = rng.normal(size=(n, n))
        J = rng.normal(size=(n, n))
        A, B = H @ H.T, J @ J.T

        def f(w):
            return np.linalg.eigvalsh(A / (1 - w) + B / w)[-1]

        res = minimize_scalar(f, bounds=(1e-9, 1 - 1e-9), method="bounded",
                              options={"xatol": 1e-13})
        _, u = np.linalg.eigh(A / (1 - res.x) + B / res.x)
        u = u[:, -1]
        X = H.T @ u
        X /= np.linalg.norm(X)
        Y = J.T @ u
        Y /= np.linalg.norm(Y)
        val = np.linalg.norm(H @ X + J @ Y) ** 2
        gaps.append((res.fun - val) / res.fun)
        assert val <= res.fun * (1 + 1e-12)
print("two-ball random cases", len(gaps), "max relative numerical optimum/witness gap",
      max(gaps))
A, B = np.diag([4., 1]), np.diag([1., 4])
u = np.ones(2) / np.sqrt(2)
assert np.isclose((np.sqrt(u @ A @ u) + np.sqrt(u @ B @ u)) ** 2, 10)
print("two-ball degenerate witness: 10")
