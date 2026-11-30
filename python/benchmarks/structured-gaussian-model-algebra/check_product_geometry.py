import numpy as np

rng = np.random.default_rng(291130)


def psd(n):
    a = rng.normal(size=(n, n))
    return a @ a.T + .1 * np.eye(n)


def rank_one_mixture(S):
    # Return (probability, unit direction) for a trace-one density.
    a, U = np.linalg.eigh(S)
    a = np.maximum(a, 0)
    a /= a.sum()
    for i in range(len(a)):
        yield a[i]**2, U[:, i]
        for j in range(i):
            for sign in [-1, 1]:
                yield a[i]*a[j], (U[:, i]+sign*U[:, j])/np.sqrt(2)


def self_quad(S, K, T, D):
    q = np.einsum('iab,bc,jcd,da->ij', K, S, K, S)
    e = np.einsum('iab,ba->i', K, S)
    return np.sum(T*q) + e @ D @ e


max_deficit = 0.
min_slack = np.inf
for n in range(2, 9):
    for _ in range(50):
        k = 4
        K = rng.normal(size=(k,n,n))
        K = (K+K.transpose(0,2,1))/2
        T, D = psd(k), psd(k)
        Z = rng.normal(size=(n, 3))
        S = Z @ Z.T / np.sum(Z*Z)
        mix = list(rank_one_mixture(S))
        assert np.isclose(sum(p for p,u in mix), 1)
        assert np.allclose(sum(p*np.outer(u,u) for p,u in mix), S)
        lhs = sum(p*self_quad(np.outer(u,u),K,T,D) for p,u in mix)
        rhs = self_quad(S,K,T,D)
        min_slack = min(min_slack, lhs-rhs)
        max_deficit = max(max_deficit, rhs-lhs)
        assert lhs >= rhs-1e-10*max(1,abs(lhs),abs(rhs))
print('mixtures',350,'minimum slack',min_slack,'maximum violation',max_deficit)

# Two independently bounded feature blocks, one fixed public intercept,
# full within/cross moment stack with arbitrary invariant PSD factors.
min_gain = np.inf
corner_gain = np.inf
for case in range(150):
    n=3+case%3
    k=3
    dims=[2,3]
    K=rng.normal(size=(k,n,n)); K=(K+K.transpose(0,2,1))/2
    T=[psd(k) for _ in dims]
    D=[psd(k) for _ in dims]
    O=psd(1+2*k)
    # add enough diagonal to each trace block to ensure O_aa >= T_a
    for a in range(2):
        sl=slice(1+a*k,1+(a+1)*k)
        O[sl,sl]+=T[a]+D[a]
    C=psd(k)
    a0=rng.normal(size=n); a0/=np.linalg.norm(a0)
    L=[psd(k) for _ in dims]
    A=np.einsum('ijk,k->ij',K,a0)
    def f(S):
        e=[np.einsum('iab,ba->i',K,s) for s in S]
        v=np.r_[1.,e[0]/np.sqrt(dims[0]),e[1]/np.sqrt(dims[1])]
        val=v@O@v
        for j,s in enumerate(S):
            val+=self_quad(s,K,T[j],-T[j]/dims[j])+np.sum(L[j]*(A@s@A.T))
        val+=np.sum(C*np.einsum('iab,bc,jcd,da->ij',K,S[0],K,S[1]))
        return val
    S=[]
    for d in dims:
        z=rng.normal(size=(n,d)); z*=np.sqrt(rng.uniform(.1,1))/np.linalg.norm(z)
        S.append(z@z.T)
    original=f(S)
    for j in range(2):
        e=np.trace(S[j]); mix=list(rank_one_mixture(S[j]/e))
        vals=[]
        for p,u in mix:
            Q=S.copy(); Q[j]=e*np.outer(u,u); vals.append((f(Q),Q,p))
        avg=sum(v*p for v,q,p in vals)
        min_gain=min(min_gain,avg-f(S))
        assert avg>=f(S)-1e-9
        S=max(vals,key=lambda v:v[0])[1]
    assert f(S)>=original-1e-9
    for j in range(2):
        q=S[j]/np.trace(S[j]); opts=[S.copy(),S.copy()]; opts[0][j]=q*0;opts[1][j]=q
        nxt=max(opts,key=f);corner_gain=min(corner_gain,f(nxt)-f(S));S=nxt
    assert f(S)>=original-1e-9
print('product cases',150,'minimum mixture gain',min_gain,'minimum corner gain',corner_gain)
