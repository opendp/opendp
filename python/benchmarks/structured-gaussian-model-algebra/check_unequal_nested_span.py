import numpy as np
from scipy.linalg import null_space

rng = np.random.default_rng(291155)


def svec(A):
    i, j = np.triu_indices(A.shape[-1])
    return A[..., i, j] * np.where(i == j, 1., np.sqrt(2.))


def root_basis(m, n):
    """Orthonormal diagonal plus weighted-incidence offdiagonal space."""
    r = len(m)
    v = np.sqrt(n)
    i, j = np.triu_indices(r, 1)
    C = np.zeros((len(i), r))
    C[np.arange(len(i)), i] = np.sqrt(2.) * v[i] * v[j] / (m[i] - m[j])
    C[np.arange(len(i)), j] = -C[np.arange(len(i)), i]
    # Drop final vertex (constant vectors form the kernel).
    U = np.linalg.qr(C[:, :-1], mode='reduced')[0] if r > 1 else np.zeros((0, 0))
    H = np.zeros((2*r-1, r, r))
    H[np.arange(r), np.arange(r), np.arange(r)] = 1.
    H[r:, i, j] = U.T / np.sqrt(2.)
    H[r:, j, i] = U.T / np.sqrt(2.)
    return H


def project(H, K):
    return np.einsum('hij,ij->h', H, K)


def ball(n, d):
    X = rng.normal(size=(n, d))
    return X / np.maximum(1., np.linalg.norm(X, axis=1, keepdims=True))


# Verify actual unequal subgroup design, root span, all quadratic contrasts,
# determinant, and the generalized count/trace encoder radius on the actual row domain.
max_gram = max_det = max_kernel = max_ortho = max_atom = max_compress = 0.
for trial in range(300):
    r = int(rng.integers(1, 6))
    m = np.sort(rng.choice(np.arange(1, 10), r, replace=False))
    k = rng.integers(1, 4, r)
    n = m*k; N = n.sum(); p, q = 3, 2; d = p+q
    Z = np.c_[ball(N, p), ball(N, q)]
    # In half the fixtures the normalized feature block contains a literal intercept.
    if trial % 2:
        Z[:, :p] = np.c_[ball(N, p-1), np.ones(N)] / np.sqrt(2.)
    D = np.zeros((N, k.sum())); Y = []; modes = []; W = np.zeros((d, d)); at = group = 0
    for mi, ki in zip(m, k):
        rows = Z[at:at+mi*ki].reshape(ki, mi, d)
        b = rows.mean(axis=1); h = b.mean(axis=0)
        C = rows - b[:, None, :]
        W += C.reshape(-1, d).T @ C.reshape(-1, d)
        if ki > 1: modes.append((mi, mi*(b-h).T@(b-h)/N))
        Y.append(np.sqrt(mi*ki)*h)
        for j in range(ki): D[at+j*mi:at+(j+1)*mi,group+j] = 1.
        at += mi*ki; group += ki
    Y = np.array(Y); W /= N
    H = root_basis(m, n)
    max_ortho = max(max_ortho, np.max(np.abs(np.einsum('hij,kij->hk', H,H)-np.eye(len(H)))))
    T = np.einsum('ia,hij,jb->hab', Y,H,Y)/N
    # T is the isometric quotient of the full rank-one root atom.
    rawroot = np.outer(Y.ravel(), Y.ravel())/N
    assert np.sum(T*T) <= np.sum(rawroot*rawroot)+1e-11
    max_compress = max(max_compress, np.sum(T*T)-np.sum(rawroot*rawroot))
    u = np.r_[np.trace(W[:p,:p]), [np.trace(A[:p,:p]) for _,A in modes],np.sum(Y[:,:p]**2)/N]
    v = np.r_[np.trace(W[p:,p:]), [np.trace(A[p:,p:]) for _,A in modes],np.sum(Y[:,p:]**2)/N]
    energy = 1+np.sum(W*W)+sum(np.sum(A*A) for _,A in modes)+np.sum(T*T)+(2-u.sum()-v.sum())**2+np.sum((u-v)**2)+(u.sum()-v.sum())**2
    max_atom=max(max_atom,energy); assert energy<=5+1e-10
    assert np.allclose(sum(T[:r]), Y.T@Y/N, atol=1e-12)
    # root trace axes lie in the quotient; its precision can be retained exactly.
    for cols in [slice(0,p),slice(p,d)]:
        assert np.isclose(np.trace(sum(T[:r])[cols,cols]), np.sum(Y[:,cols]**2)/N)
    for _ in range(4):
        a,b = np.exp(rng.uniform(-5,5,2))
        C = np.eye(N)+a*(D@D.T)+b*np.ones((N,N))
        f = 1/(1+a*m); vv = np.sqrt(n)
        root = np.diag(f)-b*np.outer(f*vv,f*vv)/(1+b*(n@f))
        coeff=project(H,root)
        reconstructed=np.einsum('h,hij->ij',coeff,H)
        max_kernel=max(max_kernel,np.max(abs(root-reconstructed)))
        assert np.allclose(root,reconstructed,atol=1e-11)
        G = N*(W+sum(A/(1+a*mi) for mi,A in modes)+np.einsum('h,hab->ab',coeff,T))
        ld = (k-1)@np.log1p(a*m)+np.sum(np.log1p(a*m))+np.log1p(b*(n@f))
        max_gram=max(max_gram,np.max(abs(G-Z.T@np.linalg.solve(C,Z))))
        max_det=max(max_det,abs(ld-np.linalg.slogdet(C)[1]))
        assert np.allclose(G,Z.T@np.linalg.solve(C,Z),atol=1e-9)
        assert abs(ld-np.linalg.slogdet(C)[1])<1e-9
print('300 shapes, 1200 covariance comparisons:', 'gram',max_gram,'logdet',max_det,'root kernel',max_kernel,'basis orthogonality',max_ortho,'max encoded atom squared',max_atom,'positive compression excess',max_compress)

# Matched Gaussian experiment: a full root svec Gaussian is projected into
# the exact quotient; verify decoder values on every public ratio grid point.
# This is ideal arithmetic, no PSD repair or fitted-risk comparison.
max_contrast = max_covariance = max_trace = 0.
for r in [1,2,3,5,8]:
    m=np.arange(1,r+1); n=m*np.arange(2,r+2); d=4; p=3
    H=root_basis(m,n)
    B=[]
    for i in range(d):
        for j in range(i,d):
            A=np.zeros((d,d)); A[i,j]=A[j,i]=1. if i==j else 1/np.sqrt(2.)
            B.append(A)
    B=np.array(B)
    R=np.array([svec(np.kron(h,e)) for h in H for e in B])
    max_covariance=max(max_covariance,np.max(abs(R@R.T-np.eye(len(R)))))
    # root scalar trace axes are exactly contained in the quotient.
    for A in [np.diag(np.r_[np.ones(p),0.]),np.diag(np.r_[np.zeros(p),1.])]:
        tr=svec(np.kron(np.eye(r),A)); max_trace=max(max_trace,np.linalg.norm(tr-R.T@(R@tr)))
    for i in range(20):
        noise=rng.normal(size=R.shape[1]); projected=R@noise
        for a in [0.,.03,.3,3.,30.]:
            for b in [0.,.1,1.,10.]:
                v=rng.normal(size=d); K=np.linalg.inv(np.diag(1+a*m)+b*np.outer(np.sqrt(n),np.sqrt(n)))
                c=svec(np.kron(K,np.outer(v,v)))
                err=abs(c@noise-(R@c)@projected); max_contrast=max(max_contrast,err)
                assert err<1e-9
    print('root classes',r,'raw coordinates',R.shape[1],'quotient coordinates',R.shape[0])
print('2000 matched Gaussian contrast checks: max error',max_contrast,'projected covariance identity error',max_covariance,'trace residual',max_trace)
