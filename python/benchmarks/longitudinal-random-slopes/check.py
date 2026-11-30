"""Independent verification of public-basis rank and matrix-anchor identity."""
import numpy as np
from study import ar, kernels, weights, setup


def main():
    rng=np.random.default_rng(291119)
    errs=np.zeros(4)
    ks=setup()[8]
    for t in [8,16,32,64]:
        x=np.linspace(-1,1,t)
        bases=[np.stack([x**j for j in range(4)],1),np.stack([x**0,np.sin(np.pi*x),np.cos(np.pi*x)],1),np.stack([x**0,x,x*x,np.maximum(x,0)**2],1)]
        for basis,rank in zip(bases,[23,17,30]):
            b=np.linalg.qr(basis)[0]; U,W=kernels(b); r=b.shape[1]; assert len(U)==rank
            for _ in range(12):
                n=int(rng.integers(1,6)); p=rng.uniform(-.8,.85); a0=rng.normal(size=(r,r)); g0=a0@a0.T/r; a1=rng.normal(size=(r,r)); g1=a1@a1.T/r
                a=ar(t,p)+b@g0@b.T; c=b@g1@b.T; ai=np.linalg.inv(a)
                recon=np.einsum('k,ktu->tu',np.einsum('ktu,tu->k',U,ai),U)
                errs[0]=max(errs[0],np.linalg.norm(recon-ai)/np.linalg.norm(ai))
                h=b.T@ai@b; e,v=np.linalg.eigh(h); hs=(v*np.sqrt(e))@v.T; hi=(v/np.sqrt(e))@v.T
                lam,o=np.linalg.eigh(hs@g1@hs); rows=o.T@hi@b.T@ai
                z=rng.normal(size=(n,t,3)); zz=z.reshape(n*t,3); s=z.sum(axis=0); V=np.kron(np.eye(n),a)+np.kron(np.ones((n,n)),c)
                dense=zz.T@np.linalg.solve(V,zz); base=np.einsum('nta,tu,nub->ab',z,ai,z); q=base.copy(); approx=base.copy()
                for l,row in zip(lam,rows):
                    w=row@s; outer=np.outer(w,w); k=1/l
                    q-=outer/(n+k); approx-=outer*(weights(k,ks)@(1/(n+ks)))
                ld=n*np.linalg.slogdet(a)[1]+np.log1p(n*lam).sum()
                errs[1]=max(errs[1],np.linalg.norm(q-dense)/np.linalg.norm(dense)); errs[2]=max(errs[2],abs(ld-np.linalg.slogdet(V)[1])/max(1,abs(ld)))
                e,v=np.linalg.eigh(q); qi=(v/np.sqrt(e))@v.T; errs[3]=max(errs[3],np.linalg.norm(qi@(approx-q)@qi,2))
    print('144 configurations; maxima',errs)
    assert max(errs[:3])<1e-10 and errs[3]<.03


if __name__=='__main__':
    main()
