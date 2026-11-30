import numpy as np
from scipy.linalg import null_space

# Source normalized feature/response bounds, literal intercept retained.
P = 3
D = P + 1
R = np.sqrt(2.)
units = np.r_[np.full(P, R), 1.]
tri = np.triu_indices(D)
factors = np.where(tri[0] == tri[1], 1., np.sqrt(2.))
K = len(factors)

def svec(A):
    return A[..., tri[0], tri[1]] * factors

def unsvec(x):
    A = np.zeros((*x.shape[:-1], D, D))
    A[..., tri[0], tri[1]] = x / factors
    A[..., tri[1], tri[0]] = x / factors
    return A

# The source five-dimensional scalar precision, in orthonormal trace axes.
J = np.stack([svec(np.diag(np.r_[np.ones(P)/np.sqrt(P), 0.])),
              svec(np.diag(np.r_[np.zeros(P), 1.]))], axis=1)
Q = null_space(J.T)
a = np.sqrt(P)
V = np.array([[2.,-a,-1.,-a,-1.], [0.,a,-1.,0.,0.],
              [0.,0.,0.,a,-1.], [0.,a,-1.,a,-1.]])
F = np.linalg.cholesky(np.eye(5)+V.T@V).T
assert np.allclose(Q@Q.T+J@J.T, np.eye(K))

def scatter(Z):
    mu = Z.mean(axis=1)
    C = Z-mu[:,None,:]
    W = np.einsum('gmi,gmj->gij',C,C)/Z.shape[1]
    B = np.einsum('gi,gj->gij',mu,mu)
    return W,B

def psd(A):
    v,U = np.linalg.eigh(A)
    return (U*np.maximum(v,0.)[...,None,:]) @ np.swapaxes(U,-1,-2)

def spectral_floor(sd):
    return sd * R**2 * min(np.sqrt(2*P)+np.sqrt(-2*np.log(.05)),
                           np.sqrt((P+1)*np.log(P/.05)))

def decode(W,B,c,sizes,floor,repair=True):
    # W is pooled raw within scatter divided by max size. B is the sum
    # of normalized between scatters, separately for each size.
    M = max(sizes)
    w = np.asarray(sizes)/M
    if repair:
        W,B,c = psd(W),psd(B),np.maximum(c,0.)
        if len(sizes)==1: c=np.maximum(c,1.)  # exact source count floor
    n = max(1., w@c)  # normalized row count; balanced = source count floor
    grid = (np.geomspace(1.,256.,65)-1.)/M
    ratio = 1.+grid[:,None]*sizes
    A = W[None,:,:]+np.einsum('gm,mij->gij',w[None,:]/ratio,B)
    A = A*units[:,None]*units[None,:]
    e,U = np.linalg.eigh(A[:,:P,:P])
    coeff = np.einsum('gij,gj->gi',U,np.einsum('gji,gj->gi',U,A[:,:P,P])/np.maximum(e,floor))
    r = np.c_[-coeff,np.ones(len(grid))]
    s = np.maximum(np.finfo(float).eps,np.einsum('gi,gij,gj->g',r,A,r)/n)
    obj = M*n*np.log(s)+np.log(ratio)@c
    i = np.argmin(obj)
    return np.r_[coeff[i],s[i],s[i]*grid[i]]

rng = np.random.default_rng(291153)
# Exact group likelihood identity versus dense GLS at arbitrary ratios.
max_id = max_logdet = max_atom = 0.
for i in range(300):
    m = int(rng.integers(2,17))
    X = rng.normal(size=(1,m,P-1)); X/=np.maximum(1.,np.linalg.norm(X,axis=-1,keepdims=True))
    Z = np.concatenate([X,np.ones((1,m,1)),rng.uniform(-1,1,(1,m,1))],axis=-1)/units
    W,B = scatter(Z); W,B = W[0],B[0]
    l = np.exp(rng.uniform(-5,5)); C=np.eye(m)+l*np.ones((m,m))
    G = Z[0].T@np.linalg.solve(C,Z[0])
    max_id = max(max_id,np.max(np.abs(G-m*(W+B/(1+m*l)))))
    max_logdet = max(max_logdet,abs(np.linalg.slogdet(C)[1]-np.log1p(m*l)))
    scalar = np.r_[1.,svec(W)@J,svec(B)@J]
    norm = np.sum((F@scalar)**2)+np.sum((svec(W)@Q)**2)+np.sum((svec(B)@Q)**2)
    max_atom = max(max_atom,norm)
    assert norm <= 5+1e-10
assert max_id<1e-9 and max_logdet<1e-9
print('300 identities: max Gram discrepancy',max_id,'logdet discrepancy',max_logdet,'max atom squared',max_atom)
# Analytic scalar convex bound checked at nine energy-simplex vertices.
for wx,bx in [(0.,0.),(1.,0.),(0.,1.)]:
    for wy,by in [(0.,0.),(1.,0.),(0.,1.)]:
        x = np.array([1.,wx/a,wy,bx/a,by])
        bound = 1+(wx+wy)**2+(bx+by)**2+np.sum((V@x)**2)
        assert abs(bound-5)<1e-12

truth = np.array([.4,-.25,.15]); sig=.2
reps=40
print('design groups rho tau | full/pool coefficient displacement, scientific prediction, sigma2 error, tau2 error, paired coefficient and variance SEs')
for support in [np.array([4]),np.arange(4,9)]:
    M=max(support); w=support/M; S=w@w; k=len(support)
    for ng in [64,512]:
        for rho in [.25,2.]:
            for tau in [0.,.2]:
                rows=[]; sd=np.sqrt(5/(2*rho)); fl=spectral_floor(sd*np.sqrt(S))
                for rep in range(reps):
                    counts=rng.multinomial(ng,np.full(k,1/k))
                    W=np.zeros((k,K)); B=W.copy()
                    for j,(m,c) in enumerate(zip(support,counts)):
                        X=rng.normal(size=(c,m,P-1)); X/=np.maximum(1.,np.linalg.norm(X,axis=-1,keepdims=True))
                        X=np.concatenate([X,np.ones((c,m,1))],axis=-1)
                        y=np.clip(X@truth+rng.normal(0,tau,(c,1))+rng.normal(0,sig,(c,m)),-1,1)
                        Z=np.concatenate([X,y[...,None]],axis=-1)/units
                        Wg,Bg=scatter(Z); W[j]=svec(Wg.sum(axis=0));B[j]=svec(Bg.sum(axis=0))
                    oracle=decode(unsvec(w@W),unsvec(B),counts,support,1e-12,False)
                    scal=np.linalg.solve(F,rng.normal(size=(5,k))).T*sd
                    nw=rng.normal(size=(k,K-2))*sd; nb=rng.normal(size=(k,K-2))*sd
                    count=counts+scal[:,0]
                    Bn=B+scal[:,3:]@J.T+nb@Q.T
                    # Same scalar draws and B draws. Pool only within nontrace
                    # coordinates: full variance S*sd^2, direct variance sd^2.
                    trace=(w@scal[:,1:3])@J.T
                    complement=(w@nw)@Q.T
                    Wfull=w@W+trace+complement
                    Wpool=w@W+trace+complement/np.sqrt(S)
                    f=decode(unsvec(Wfull),unsvec(Bn),count,support,fl)
                    p=decode(unsvec(Wpool),unsvec(Bn),count,support,fl)
                    if k==1: assert np.array_equal(f,p)
                    xt=rng.normal(size=(256,P-1));xt/=np.maximum(1.,np.linalg.norm(xt,axis=-1,keepdims=True));xt=np.c_[xt,np.ones(len(xt))]
                    rows.append([[np.sum((v[:P]-oracle[:P])**2),np.mean((xt@(v[:P]-truth))**2),
                                  (v[P]-sig**2)**2,(v[P+1]-tau**2)**2,
                                  (v[P]-oracle[P])**2,(v[P+1]-oracle[P+1])**2] for v in [f,p]])
                e=np.array(rows); diff=e[:,1,:]-e[:,0,:]; se=diff.std(axis=0,ddof=1)/np.sqrt(reps)
                print(k,ng,rho,tau,'means',np.array2string(e.mean(axis=0),precision=7),'paired diff',np.array2string(diff.mean(axis=0),precision=7),'SE',np.array2string(se,precision=7),flush=True)
