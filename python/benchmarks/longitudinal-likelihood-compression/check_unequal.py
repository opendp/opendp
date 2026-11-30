"""Synthetic unequal-design identity, approximation, and sensitivity checks."""
import numpy as np


def stats(D, Z):
    r = D.shape[2]; d = Z.shape[2]; n = len(D)
    if n == 0:
        return np.zeros((r,d)), np.zeros((d,d)), np.zeros((r,r))
    H = np.einsum('itr,its->rs',D,D)
    B = np.einsum('itr,itd->rd',D,Z)
    M = np.linalg.solve(H,B)
    E = Z-D@M
    return M,np.einsum('itd,ite->de',E,E),H


def invroot(A):
    e,U=np.linalg.eigh(A)
    return (U/np.sqrt(e))@U.T


def anchors(N,eps):
    lo=eps/(1-eps); hi=max(lo,N/(2*np.sqrt(eps)))
    return np.r_[0,np.geomspace(lo,hi,int(np.ceil(np.log2(hi/lo)))+1)]


def interp(k,n,ks):
    if k>=ks[-1]:return ks[-1]/k/(n+ks[-1])
    j=np.searchsorted(ks,k,side='right'); a,b=ks[j-1:j+1]
    w=(k-a)/(b-a)
    return (1-w)/(n+a)+w/(n+b)


def run(seed=61937,reps=500):
    rng=np.random.default_rng(seed); N=32; eps=.03; ks=anchors(N,eps)
    knots=np.array([0,1,2,4,8,16,32]); de=0.; worst=np.zeros((3,6))
    for j,K in enumerate((1.05,1.25,2.)):
        c=np.sqrt(K)*(1+np.sqrt(K)); wbound=(1+np.sqrt(K))**2
        center=(1+K)/2; delta=(K-1)/(K+1)
        for _ in range(reps):
            n=int(rng.integers(1,17)); t=5;r=3;d=4
            D=[]
            for i in range(n):
                Q,_=np.linalg.qr(rng.normal(size=(t,r))); P,_=np.linalg.qr(rng.normal(size=(r,r)))
                D.append((Q*np.sqrt(rng.uniform(1,K,r)))@P.T)
            D=np.array(D); Z=rng.normal(size=(n,t,d)); Z/=np.linalg.norm(Z,axis=(1,2))[:,None,None]
            P,_=np.linalg.qr(rng.normal(size=(r,r))); lam=10**rng.uniform(-5,5,r);lam[rng.random(r)<.2]=0;L=(P*lam)@P.T
            M,W,H=stats(D,Z); X=D.reshape(-1,r); Y=Z.reshape(-1,d)
            V=np.eye(n*t)+X@L@X.T; Qexact=Y.T@np.linalg.solve(V,Y)
            exact=W+M.T@np.linalg.solve(L+np.linalg.inv(H),M)
            ref=W+M.T@np.linalg.solve(L+np.eye(r)/(n*center),M)
            S=P.T@M; k=np.divide(1,center*lam,out=np.full(r,np.inf),where=lam>0)
            weights=np.array([n*center*(1-n*interp(a,n,ks)) for a in k])
            approx=W+(S.T*weights)@S
            C=invroot(exact)
            rel=lambda Q:max(abs(np.linalg.eigvalsh(C@(Q-exact)@C)))
            lower=(1-eps)/(1+delta);upper=(1+eps)/(1-delta)
            ev=np.linalg.eigvalsh(C@approx@C)
            assert ev.min()>=lower-1e-8 and ev.max()<=upper+1e-8
            det=np.linalg.slogdet(V)[1]
            f=lambda x:np.log1p(x*center*lam).sum()
            dh=np.interp(n,knots,[f(x) for x in knots])
            if det>1e-8:
                assert dh/det>= (1-((np.sqrt(2)-1)/(np.sqrt(2)+1))**2)/(1+delta)-1e-7
                assert dh/det<=1/(1-delta)+1e-7
                de=max(de,abs(dh-det)/det)
            M0,W0,H0=stats(D[:-1],Z[:-1]); dw=W-W0
            assert np.linalg.eigvalsh(dw).min()>-1e-9
            a=np.linalg.norm(dw); v=M.ravel(); v0=M0.ravel()
            arr=np.array([n*n/(n+s)*np.outer(v,v) - ((n-1)**2/(n-1+s)*np.outer(v0,v0) if n>1 else 0) for s in ks])
            dif=arr-np.concatenate([arr[1:],np.zeros_like(arr[:1])]); radius=np.linalg.norm(dif)
            assert a<=wbound+1e-9 and radius<=1+2*c+1e-9
            worst[j]=np.maximum(worst[j],[rel(ref),rel(approx),a/wbound,radius/(1+2*c),np.linalg.norm(exact-Qexact)/np.linalg.norm(Qexact),abs(dh-det)/max(det,1e-8)])
    print('columns ref_psd_error anchor_psd_error within_bound_ratio difference_bound_ratio dense_error det_error')
    for K,row in zip((1.05,1.25,2.),worst):print(K,*row)
    print('max det relative error',de)


if __name__=='__main__':run()
