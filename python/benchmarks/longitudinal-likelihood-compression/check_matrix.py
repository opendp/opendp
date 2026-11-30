import numpy as np

def run(seed=781, reps=300):
    rng=np.random.default_rng(seed); N=32; eps=.03
    lo=eps/(1-eps); hi=N/(2*np.sqrt(eps)); ks=np.r_[0,np.geomspace(lo,hi,int(np.ceil(np.log2(hi/lo)))+1)]
    knots=np.array([0,1,2,4,8,16,32]); worst=0.; exact_err=0.; det_err=0.
    for _ in range(reps):
        n=int(rng.integers(1,17)); T=5; r=3; d=4
        G=rng.normal(size=(T,T)); A=np.eye(T)+G@G.T; U=rng.normal(size=(T,r)); Z=rng.normal(size=(n,T,d))
        V=rng.normal(size=(r,r)); P,_=np.linalg.qr(V); eig=10.**rng.uniform(-6,6,size=r); eig[rng.random(r)<.2]=0
        H=U.T@np.linalg.solve(A,U); ev,P0=np.linalg.eigh(H); Hm=(P0/np.sqrt(ev))@P0.T; Hp=(P0*np.sqrt(ev))@P0.T
        Lam=Hm@(P*eig)@P.T@Hm
        b=np.einsum('rt,itd->ird',P.T@Hm@U.T@np.linalg.inv(A),Z); S=b.sum(axis=0)
        base=np.einsum('itd,tu,iue->de',Z,np.linalg.inv(A),Z)
        k=np.divide(1,eig,out=np.full(r,np.inf),where=eig>0)
        exact=base-(S.T/(n+k))@S
        mat=base.copy()
        for i,k0 in enumerate(k):
            if k0>=ks[-1]: c=ks[-1]/k0/(n+ks[-1])
            else:
                j=np.searchsorted(ks,k0,side='right'); l,h=ks[j-1:j+1]; w=(k0-l)/(h-l); c=(1-w)/(n+l)+w/(n+h)
            mat-=c*np.outer(S[i],S[i])
        dense=np.kron(np.eye(n),A)+np.kron(np.ones((n,n)),U@Lam@U.T); zz=Z.reshape(n*T,d)
        ref=zz.T@np.linalg.solve(dense,zz); exact_err=max(exact_err,np.linalg.norm(ref-exact)/np.linalg.norm(exact))
        e,Q=np.linalg.eigh(exact); C=(Q/np.sqrt(e))@Q.T
        worst=max(worst,max(abs(np.linalg.eigvalsh(C@(mat-exact)@C))))
        f=lambda x: np.log1p(x*eig).sum(); true=f(n); approx=np.interp(n,knots,[f(x) for x in knots]);det_err=max(det_err,abs(approx-true)/max(true,1e-100))
        assert abs(np.linalg.slogdet(dense)[1]-n*np.linalg.slogdet(A)[1]-true)<1e-6
    assert exact_err<1e-6 and worst<=eps+1e-9 and det_err<.029438
    print('exact max relative',exact_err,'relative PSD worst',worst,'relative determinant worst',det_err)
if __name__=='__main__':run()
