"""Numerical sanity checks, not proofs or certified calibration."""
import numpy as np
import weighted as w


def test_diameter():
    rng=np.random.default_rng(883)
    for ks,ends in [([2,4],[-1.,1.]),([2,3,4],[-1.,.23]),([2],[-1.,.2])]:
        for _ in range(20):
            a=rng.uniform(.01,1,len(ks)+1); d=w.diameter(a,ks,ends)
            x=w.clip(rng.normal(size=(2000,4))*rng.random((2000,1)))
            y=w.clip(rng.normal(size=(2000,4))*rng.random((2000,1)))
            p=rng.choice(ends,len(x)); q=rng.choice(ends,len(x))
            c=np.sum(x*y,axis=1); r=np.sum(x*x,axis=1); s=np.sum(y*y,axis=1)
            v=a[0]*(p*p*r+q*q*s-2*p*q*c)+sum(ak*(r**k+s**k-2*c**k) for k,ak in zip(ks,a[1:]))
            assert v.max()<=d+1e-10
            assert np.max(w.rows(np.linspace(-1,1,20001),ks,ends)@a)<=d+1e-10


if __name__=='__main__':
    test_diameter()
    print('60 randomized geometry checks passed (120,000 ball pairs)')
