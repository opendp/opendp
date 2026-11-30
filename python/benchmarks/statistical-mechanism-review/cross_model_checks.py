import math
import numpy as np

B = 1 << 16

def logistic_check():
    rng = np.random.default_rng(3601)
    bad = total = 0
    max_ratio = 0.
    for d in (1, 4, 32):
        for pilot in (0., .3, 2., 20., 100.):
            x = rng.normal(size=(1000,d))
            x /= np.maximum(1., np.linalg.norm(x,axis=1,keepdims=True))
            y = rng.integers(0,2,size=len(x))
            w = rng.random(len(x)); w[:100] = 1.
            p = 1/(1+np.exp(-pilot*x[:,0]))
            h = 4*p*(1-p); s = y-p
            c = np.floor(B*np.sqrt(w)).astype(np.int64)
            k = np.trunc(c[:,None]*x).astype(np.int64)
            g = np.trunc(c[:,None]*np.sqrt(h[:,None])*x).astype(np.int64)
            a = np.trunc(c*s).astype(np.int64)
            for ci,ki,gi,ai in zip(c,k,g,a):
                ci,ai=int(ci),int(ai)
                n = sum(int(t)**2 for t in ki); m = sum(int(t)**2 for t in gi)
                val=m*m+n*ai*ai
                valid=0<=ci<=B and n<=ci*ci and m<=ci*ci and abs(ai)<=ci and 100*val<=129*B**4
                bad+=not valid; total+=1
                if not valid: val=0 # zero all selected atoms together
                assert 100*val<=129*B**4
                max_ratio=max(max_ratio,val/B**4)
    print('logistic total',total,'fallback',bad,'max realized squared norm',max_ratio)
    print('variance ratio',1.29/2,'std ratio',math.sqrt(1.29/2))

def iv_check():
    rng=np.random.default_rng(3602)
    err_cross=err_gram=err_iso=0.
    for m,k in [(4,1),(10,3),(24,6)]:
        Q=np.linalg.qr(rng.normal(size=(m,k)))[0].T
        E=np.eye(m*m).reshape(m*m,m,m)
        # Orthonormal symmetric basis, Frobenius isometry.
        basis=[]
        for i in range(m):
            for j in range(i,m):
                a=np.zeros((m,m)); a[i,j]=a[j,i]=1 if i==j else 1/math.sqrt(2)
                basis.append(a)
        def svec(a):
            i,j=np.triu_indices(a.shape[-1]); return a[...,i,j]*np.where(i==j,1.,math.sqrt(2))
        P=np.stack([svec(Q@a@Q.T) for a in basis],axis=1)
        err_iso=max(err_iso,np.max(np.abs(P@P.T-np.eye(k*(k+1)//2))))
        for _ in range(20):
            z=rng.normal(size=(60,m)); x=rng.normal(size=(60,3)); zq=z@Q.T
            err_cross=max(err_cross,np.max(np.abs(Q@(z.T@x)-zq.T@x)))
            err_gram=max(err_gram,np.max(np.abs(Q@(z.T@z)@Q.T-zq.T@zq)))
    print('projection max residuals',err_cross,err_gram,err_iso)

if __name__=='__main__':
    logistic_check(); iv_check()
