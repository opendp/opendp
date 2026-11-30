import numpy as np
rng=np.random.default_rng(291136)

def basis(r):
    out=[]
    for i in range(r):
        for j in range(i,r):
            a=np.zeros((r,r))
            a[i,j]=a[j,i]=1 if i==j else 1/np.sqrt(2)
            out.append(a)
    return np.array(out)

def reshuffle(t):
    return (t.transpose(0,2,1,3)+t.transpose(0,2,3,1))/2

err=0.; eigerr=0.; directerr=0.; worst=0.; trials=0
for r in range(1,9):
    E=basis(r); k=len(E)
    def lift(m): return np.einsum('iab,ij,jcd->abcd',E,m,E)
    def lower(t): return np.einsum('iab,abcd,jcd->ij',E,t,E)
    for _ in range(20):
        m=rng.normal(size=(k,k));m=(m+m.T)/2
        t=lift(m);c=reshuffle(t)
        err=max(err,np.linalg.norm(2*reshuffle(c)-t-c) / max(1,np.linalg.norm(t)))
        assert np.allclose(2*reshuffle(c)-c,t)
        assert np.linalg.norm(c)<=np.linalg.norm(t)+1e-10
    # Eigenvalue test on symmetric operators up through r=5.
    if r<=5:
        F=basis(k)
        K=np.array([np.einsum('aij,ij->a',F,lower(reshuffle(lift(f)))) for f in F])
        ev=np.linalg.eigvalsh(K)
        a=r*(r+1)*(r+2)*(r+3)//24
        expected=np.r_[np.full(len(F)-a,-.5),np.ones(a)]
        eigerr=max(eigerr,np.max(np.abs(ev-expected)))
        assert np.allclose(ev,expected)
    for _ in range(30):
        n=int(rng.integers(1,8));H=rng.normal(size=(n+1,r,r));H=H@H.transpose(0,2,1);H/=np.trace(H,axis1=1,axis2=2)[:,None,None]
        h=np.einsum('iab,nab->ni',E,H)
        def pair(v):return (np.outer(v.sum(0),v.sum(0))-v.T@v)/len(v)
        m=pair(h); C=lower(reshuffle(lift(m)))
        direct=np.zeros_like(C)
        for i in range(n+1):
            for j in range(n+1):
                if i!=j:
                    direct+=np.einsum('iab,bc,jcd,da->ij',E,H[i],E,H[j])/(n+1)
        directerr=max(directerr,np.linalg.norm(C-direct))
        assert np.allclose(C,direct)
        old=lower(reshuffle(lift(pair(h[:-1])))); radius=np.sqrt(4*n*n+(n-1)**2)/(n+1)
        worst=max(worst,np.linalg.norm(C-old)/radius); trials+=1
        assert np.linalg.norm(C-old)<=radius+1e-10
print('ranks 1..8, inverse tests',160,'max residual',err,'eigenvalue error',eigerr,'direct operator residual',directerr,'pair checks',trials,'max sensitivity ratio',worst)
