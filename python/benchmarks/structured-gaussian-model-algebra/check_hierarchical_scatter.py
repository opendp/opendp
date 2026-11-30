import numpy as np

rng = np.random.default_rng(291152)

# Each node has one edge to an earlier parent (root: fixed zero boundary).
# The actual weighted rows have separate bounded feature/target blocks.
def raw_state(parent, edge, node, w, Z):
    k = len(parent)
    D = np.eye(k)[node]
    A = D.T @ (w[:, None] * D)
    for v, p in enumerate(parent):
        a = np.eye(k)[v] - (np.eye(k)[p] if p >= 0 else 0)
        A += edge[v] * np.outer(a, a)
    b = D.T @ (w[:, None] * Z)
    T = Z.T @ (w[:, None] * Z)
    return A, b, T


def tree_state(parent, edge, node, w, Z):
    k = len(parent)
    d = Z.shape[1]
    mass = np.zeros(k)
    s = np.zeros((k, d))
    P = np.zeros((k, d, d))
    C = np.zeros_like(P)
    for v, wi, zi in zip(node, w, Z):
        mass[v] += wi
        s[v] += wi * zi
        P[v] += wi * np.outer(zi, zi)
    out = np.zeros((d, d))
    for v in range(k - 1, -1, -1):
        M = mass[v]
        if M:
            mu = s[v] / M
            C[v] += P[v] - np.outer(s[v], s[v]) / M
            eta = M * edge[v] / (M + edge[v]) if np.isfinite(edge[v]) else M
            Q = eta * np.outer(mu, mu)
        else:
            mu = np.zeros(d)
            eta = 0.
            Q = np.zeros((d, d))
        p = parent[v]
        if p < 0:
            out += C[v] + Q
        else:
            mass[p] += eta
            s[p] += eta * mu
            P[p] += Q
            C[p] += C[v]
    return out


def ball(n, d):
    Z = rng.normal(size=(n, d))
    return Z / np.maximum(1, np.linalg.norm(Z, axis=1, keepdims=True))


def selected_norm(A, p):
    return np.sqrt(np.sum(A[:p, :p] ** 2) + 2 * np.sum(A[:p, p:] ** 2))


max_tree = max_update = max_pair = max_h = max_selected = 0.
min_h = 1.
for i in range(500):
    k = int(rng.integers(1, 13))
    parent = np.array([-1] + [int(rng.integers(-1, j)) for j in range(1, k)])
    edge = np.exp(rng.uniform(-5, 5, k))
    n = int(rng.integers(0, 50)); p, q = 3, 2
    Z = np.c_[ball(n, p), ball(n, q)]
    node = rng.integers(k, size=n); w = rng.uniform(0, 1, n)
    A, b, T = raw_state(parent, edge, node, w, Z)
    G = T - b.T @ np.linalg.solve(A, b)
    Gtree = tree_state(parent, edge, node, w, Z)
    err = np.max(np.abs(Gtree - G)); max_tree = max(max_tree, err)
    assert err < 1e-9
    j = int(rng.integers(k)); wi = rng.uniform(0, 1); z = np.r_[ball(1, p)[0], ball(1, q)[0]]
    a = np.linalg.solve(A, np.eye(k)[j])
    h = w * a[node]
    min_h = min(min_h, h.min(initial=0)); max_h = max(max_h, h.sum())
    assert h.min(initial=0) >= -1e-10 and h.sum() <= 1 + 1e-10
    innovation = z - h @ Z
    inc = wi / (1 + wi * a[j]) * np.outer(innovation, innovation)
    Gnew = tree_state(parent, edge, np.r_[node, j], np.r_[w, wi], np.vstack([Z, z]))
    err = np.max(np.abs(Gnew - G - inc)); max_update = max(max_update, err)
    assert err < 1e-9
    raw_inc = wi * np.outer(z, z)
    mode = inc / 2 - raw_inc
    # reviewer common-mode geometry with actual separate bounded blocks
    m = max(np.linalg.norm(mode[:p, :p]), np.linalg.norm(mode[:p, p:]), np.linalg.norm(mode[p:, p:]))
    max_pair = max(max_pair, m); assert m <= 1 + 1e-10
    max_selected = max(max_selected, selected_norm(inc, p)/(4*np.sqrt(3)))
    assert selected_norm(inc, p) <= 4*np.sqrt(3) + 1e-9
print('500 tree checks: max tree error',max_tree,'max update error',max_update,'min h',min_h,'max sum h',max_h,'max mode block norm',max_pair,'max selected ratio',max_selected)

# exact specialization to ordinary / fixed effects / balanced known-ratio GLS.
max_special = 0.
for i in range(200):
    ng = int(rng.integers(1, 8)); m = int(rng.integers(2, 9)); d = 5
    Z = np.c_[ball(ng*m, d-1), ball(ng*m, 1)]
    Zg = Z.reshape(ng, m, d)
    B = m * Zg.mean(axis=1).T @ Zg.mean(axis=1)
    W = Z.T @ Z - B
    parent = np.full(ng, -1); node = np.repeat(np.arange(ng), m); w = np.ones(ng*m)
    for lam, ref in [(0., W), (np.inf, W+B), (1.7, W+B/(1+m/1.7))]:
        G = tree_state(parent, np.full(ng, lam), node, w, Z)
        err = np.max(np.abs(G-ref)); max_special=max(max_special,err); assert err < 1e-9
print('600 exact specialization checks: max error',max_special)

# Compare known-ratio coefficient-only reconstruction on group adjacency.
# Source-style balanced workload (count,W/m,B/m) with actual trace/count factor.
# A fixed public ratio is granted to both; no claim about unknown variance fits.
def svec(A):
    i,j = np.triu_indices(len(A)); return A[i,j] * np.where(i==j, 1., np.sqrt(2.))

def unsvec(v,d):
    i,j=np.triu_indices(d); A=np.zeros((d,d)); A[i,j]=v/np.where(i==j,1.,np.sqrt(2.)); A[j,i]=A[i,j]; return A

def psd(A):
    ev,V=np.linalg.eigh(A); return (V*np.maximum(ev,0))@V.T

def floor(d,sd):
    return sd * min(np.sqrt(2*d)+np.sqrt(-2*np.log(.05)), np.sqrt((d+1)*np.log(d/.05)))

def solve(A,b,f):
    ev,V=np.linalg.eigh(A); return V@((V.T@b)/np.maximum(ev,f))

p=3;d=p+1;m=4;D=d*(d+1)//2; ix=np.cumsum([0,1,D,D]);
# source scalar trace precision: embedding 5 orthonormal directions (count, Wx, Wy, Bx, By)
J=np.zeros((1+2*D,5)); J[0,0]=1
for block in range(2):
    for j, E in enumerate([np.diag(np.r_[np.ones(p)/np.sqrt(p),0]), np.diag(np.r_[np.zeros(p),1])]):
        J[1+block*D:1+(block+1)*D,1+2*block+j]=svec(E)
a,b=np.sqrt(p),1.
v=np.array([[2,-a,-b,-a,-b],[0,a,-b,0,0],[0,0,0,a,-b],[0,a,-b,a,-b]])
H=np.eye(1+2*D)+J@(v.T@v)@J.T
F=np.linalg.cholesky(H).T
assert np.max(np.abs(J.T@J-np.eye(5)))<1e-12
truth=np.array([.4,-.25,.15]); reps=80
print('known-ratio coefficient comparison: source repair vs direct selected; sample MSE and prediction MSE; paired direct-source sample difference/SE')
for ng in [32,256]:
    for rho in [.1,1.]:
        for ratio in [1.,5.]:
            arr=[]
            sd_src=np.sqrt(5/(2*rho)); sd_dir=np.sqrt(3/(2*rho))
            for rep in range(reps):
                X=ball(ng*m,p).reshape(ng,m,p)
                eps=rng.normal(0,.08,(ng,m)); rand=rng.normal(0,.08*np.sqrt((ratio-1)/m),(ng,1))
                y=np.clip(X@truth+eps+rand,-1,1)
                Z=np.concatenate([X,y[...,None]],axis=-1)
                M=Z.mean(axis=1); B=M.T@M; C=Z-M[:,None,:]; W=C.reshape(-1,d).T@C.reshape(-1,d)/m
                T=W+B/ratio; oracle=solve(T[:p,:p],T[:p,p],1e-12)
                noise=sd_src*np.linalg.solve(F,rng.normal(size=1+2*D))
                Wt=psd(W+unsvec(noise[1:1+D],d)); Bt=psd(B+unsvec(noise[1+D:],d)); Tt=Wt+Bt/ratio
                src=solve(Tt[:p,:p],Tt[:p,p],floor(p,sd_src))
                # direct: selected feature Gram in svec, cross scaled by sqrt(2).
                G=T[:p,:p]+unsvec(rng.normal(size=p*(p+1)//2)*sd_dir,p)
                c=T[:p,p]+rng.normal(size=p)*sd_dir/np.sqrt(2)
                direct=solve(G,c,floor(p,sd_dir))
                # same floor control, not a different release.
                src_common=solve(Tt[:p,:p],Tt[:p,p],floor(p,sd_dir))
                test=ball(256,p)
                arr.append([[np.sum((t-oracle)**2),np.mean((test@(t-truth))**2)] for t in [src,direct,src_common]])
            E=np.array(arr); mean=E.mean(axis=0); diff=E[:,1,0]-E[:,0,0]
            print(ng,rho,ratio,'sample',mean[:,0],'pred',mean[:,1],'paired',diff.mean(),diff.std(ddof=1)/np.sqrt(reps))
