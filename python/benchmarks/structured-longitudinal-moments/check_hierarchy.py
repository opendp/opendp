"""Ideal arithmetic numerical checks for person-private hierarchy."""
import numpy as np

rng=np.random.default_rng(2911)
max_add=max_rep=max_interp=0.
for n in (0,1,2,3,10,100):
    for k in (0.,.01,1.,10.,100.):
        def F(s,n):
            return np.outer(s,s)/(n+k) if n else np.zeros((len(s),len(s)))
        a=(2*n+abs(1-n*n/(n+k)))/(n+k+1) if n else 1/(1+k)
        for sign in (-1,1):
            s=np.array([n,0.,0.]); x=np.array([sign,0.,0.])
            if sign==(1 if n==0 or 1-n*n/(n+k)>=0 else -1):
                assert np.isclose(np.linalg.norm(F(s+x,n+1)-F(s,n)),a)
        for _ in range(100):
            z=rng.normal(size=(3,3))
            z/=np.maximum(1,np.linalg.norm(z,axis=1,keepdims=True))
            s=n*z[0]; x,y=z[1:]
            max_add=max(max_add,np.linalg.norm(F(s+x,n+1)-F(s,n))/a)
            assert np.linalg.norm(F(s+x,n+1)-F(s,n))<=a+1e-10
            if n:
                s=(n-1)*z[0]
                b=4*(n-1)/(n+k) if n>1 else np.sqrt(2)/(1+k)
                r=np.linalg.norm(F(s+x,n)-F(s+y,n))/b
                max_rep=max(max_rep,r)
                assert r<=1+1e-10
        if n>1:
            s=np.array([n-1.,0.,0.]); x=np.array([1.,0.,0.])
            assert np.isclose(np.linalg.norm(F(s+x,n)-F(s-x,n)),4*(n-1)/(n+k))

N=1000; eps=.03; kmin=eps/(1-eps); kmax=N/(2*np.sqrt(eps))
knots=np.geomspace(kmin,kmax,int(np.ceil(np.log(kmax/kmin)/np.log(2)))+1)
for _ in range(10000):
    n=int(rng.integers(1,N+1)); k=10**rng.uniform(-8,8)
    exact=k/(n+k)
    if k<knots[0]:
        approx=k/knots[0]*knots[0]/(n+knots[0])
    elif k>knots[-1]:
        h=knots[-1]/k
        approx=h*knots[-1]/(n+knots[-1])+1-h
    else:
        j=np.searchsorted(knots,k); a,b=knots[j-1:j+1]
        t=(k-a)/(b-a)
        approx=(1-t)*a/(n+a)+t*b/(n+b)
    err=abs(approx/exact-1)
    max_interp=max(max_interp,err)
    assert err<=eps+1e-12
print('3000 add, 2500 replacement, 10000 interpolation checks; max ratios',
      max_add,max_rep,max_interp,'knots',len(knots))
