"""Ideal numerical checks for gated rank-deficient grouped likelihoods."""
import numpy as np


def encode(D, Y, c, K, ks, knots):
    n, t, r = D.shape
    d = Y.shape[-1]
    if not n:
        return (np.zeros((d,d)), np.zeros((len(ks),r*d,r*d)),
                np.zeros(len(knots)-1), 0., np.zeros((d,d)), 0.)
    H = np.einsum('itr,its->rs',D,D)
    G = np.einsum('itd,ite->de',Y,Y)
    gate = np.clip(np.linalg.eigvalsh(H)[0]/(n*c)-1,0,1)
    B = np.zeros((len(ks),r*d,r*d))
    ramp = gate*np.clip(n-knots[:-1],0,np.diff(knots))
    if gate == 0:
        return G,B,ramp,gate,G,0.
    M = np.linalg.solve(H,np.einsum('itr,itd->rd',D,Y))
    E = Y-D@M
    W = np.einsum('itd,ite->de',E,E)
    z = (np.sqrt(c)*M).ravel()
    B = gate*(n*n/(n+ks))[:,None,None]*np.outer(z,z)
    F = B-np.concatenate([B[1:],np.zeros_like(B[:1])])
    return gate*W+(1-gate)*G,F,ramp,gate,G,0.


def interpolate(k,ks):
    a = np.zeros(len(ks))
    if k>=ks[-1]:
        a[-1]=ks[-1]/k
    else:
        j=np.searchsorted(ks,k,side='right')
        a[j]=(k-ks[j-1])/(ks[j]-ks[j-1]);a[j-1]=1-a[j]
    return a


def run(seed=8719,reps=1800):
    rng=np.random.default_rng(seed); c=.08; K=1.; R=1.; N=64; eps=.03
    lo=eps/(1-eps);hi=N/(2*np.sqrt(eps))
    ks=np.r_[0,np.geomspace(lo,hi,int(np.ceil(np.log2(hi/lo)))+1)]
    knots=np.array([0,1,2,4,8,16,32,64]); delta=(K-c)/(K+c)
    href=(K+c)/2; a=(1-eps)/(1+delta); b=(1+eps)/(1-delta)
    wb=(1+np.sqrt(K/c))**2; ab=1+2*np.sqrt(K/c)*(1+np.sqrt(K/c)); eta=K/c
    bound=np.array([wb+eta,ab+eta,1+eta]); max_ratio=np.zeros(3); states=np.zeros(3,int); crossings=0; lower=1e9; upper=0.
    for j in range(reps):
        n=int(rng.integers(1,40)); r=3; t=1; d=2
        # Every person has rank <=1 information; some groups have a null direction.
        X=rng.normal(size=(n,t,r)); X[...,0]*=10**rng.uniform(-1.7,.2)
        X/=np.maximum(1,np.linalg.norm(X,axis=(1,2),keepdims=True))
        if j%7==0:X[...,0]=0
        Y=rng.normal(size=(n,t,d)); Y/=np.maximum(1,np.linalg.norm(Y,axis=(1,2),keepdims=True))
        base,F,counts,g,G,_=encode(X,Y,c,K,ks,knots)
        base0,F0,counts0,g0,_,_=encode(X[:-1],Y[:-1],c,K,ks,knots)
        max_ratio=np.maximum(max_ratio,np.array([np.linalg.norm(base-base0),np.linalg.norm(F-F0),np.linalg.norm(counts-counts0)])/bound)
        crossings+=((g==0)!=(g0==0));states[0 if g==0 else (2 if g==1 else 1)]+=1
        P,_=np.linalg.qr(rng.normal(size=(r,r)));lam=10**rng.uniform(-3,3,r);lam[rng.random(r)<.2]=0;L=(P*lam)@P.T
        XX=X.reshape(-1,r);YY=Y.reshape(-1,d);V=np.eye(n*t)+XX@L@XX.T
        Q=YY.T@np.linalg.solve(V,YY)
        B=np.cumsum(F[::-1],axis=0)[::-1].reshape(len(ks),r,d,r,d)
        approx=base.copy()
        for l in range(r):
            k=1/(href*lam[l]) if lam[l] else np.inf
            w=interpolate(k,ks); T=B[0]-np.einsum('k,kiajb->iajb',w,B)
            approx+=href/c*np.einsum('i,j,iajb->ab',P[:,l],P[:,l],T)
        low=approx-a*Q; high=b*Q+(1-g)*(G-Q)-approx
        lower=min(lower,np.linalg.eigvalsh(low).min());upper=min(upper,np.linalg.eigvalsh(high).min())
        assert np.linalg.eigvalsh(low).min()>=-1e-8 and np.linalg.eigvalsh(high).min()>=-1e-8
        assert np.all(max_ratio<=1+1e-10)
        det=np.linalg.slogdet(V)[1]; f=lambda x: np.log1p(x*href*lam).sum()
        decoded=np.diff([f(x) for x in knots])/np.diff(knots)@counts
        ed=((np.sqrt(2)-1)/(np.sqrt(2)+1))**2
        assert decoded >= g*(1-ed)/(1+delta)*det-1e-8
        assert decoded <= g/(1-delta)*det+1e-8
    print('groups inactive/partial/full',states,'gate-zero crossings',crossings)
    print('max change/bound base, anchors, ramp',max_ratio)
    print('minimum PSD slacks (negative roundoff permitted)',lower,upper)
    for n in (10,100,1000,10000):
        q0=n/2; q1=2*n/3
        print('counterexample n',n,'Q before',q0,'Q after',q1,'gap',q1-q0)


if __name__=='__main__':run()
