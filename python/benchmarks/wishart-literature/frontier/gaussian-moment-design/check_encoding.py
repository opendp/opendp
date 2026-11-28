"""Independent algebra/numerical checks of normalized regression encoding."""
import math
import numpy as np


def check():
    rng = np.random.default_rng(20261128)
    for d in (1, 2, 4, 16, 64):
        for fixed in (False, True):
            for intercept in (False, True):
                p = d + intercept
                gu = (1 + intercept) * (math.sqrt(2) if fixed and p > 1 else 1)
                cu = (2 if fixed else 1) * math.sqrt(1 + intercept)
                a, c = 1 / gu, 1 / cu
                b = math.sqrt(2) * a if intercept else 0
                e = c if intercept else 0
                h, mix, cw, deficit = 1., 0., 1., 0.
                if fixed and d > 1:
                    h = math.sqrt(1+d*(1+(b/a)**2+(c/a)**2))
                elif not fixed and intercept:
                    deficit = math.hypot(a,b,c)
                    k2 = (deficit/a)**2
                    h2 = 1+d*k2
                    h, mix, cw = math.sqrt(h2), d*k2/h2, math.sqrt(1+k2/h2)
                def query(x,y):
                    z=np.r_[x,1.] if intercept else x
                    g=np.outer(z,z)/gu; E=np.trace(g[:d,:d]); i=np.arange(d)
                    g[i,i]+=((h-1)*E-h*mix/gu)/d
                    if intercept: g[-1,-1]*=cw
                    if fixed and intercept:g[-1,-1]=0
                    return g,z*y/cu
                def squared(g,c):return np.sum(g*g)+c@c
                def mx(w): return 2*(w-a*a) if w>=2*a*a else w*w/(2*a*a)
                if fixed:
                    if d==1 and not intercept:
                        v=(c/a)**2/(1+math.sqrt(1-2*(c/a)**2))
                        delta2=max(4*c*c,(a*(1-v*v))**2+(c*(1+v))**2)
                    else:delta2=2*(a*a+b*b+c*c)+max(mx(b*b+c*c),4*e*e+mx(abs(b*b-c*c)))
                else:delta2=e*e+(a*a if intercept else 0)+max(deficit**2,a*a+b*b+c*c)
                for _ in range(300):
                    x,x2=rng.normal(size=(2,d)); x*=rng.random()**.3/np.linalg.norm(x);x2*=rng.random()**.3/np.linalg.norm(x2)
                    y,y2=rng.uniform(-1,1,size=2)
                    g,v=query(x,y)
                    if fixed:
                        g2,v2=query(x2,y2);actual=squared(g-g2,v-v2)
                    else:actual=squared(g,v)
                    assert actual<=delta2+1e-12,(d,fixed,intercept,actual,delta2)
                    # Decode one record, restoring public count where applicable.
                    if fixed and intercept:g[-1,-1]=1/gu
                    old=np.trace(g[:d,:d]); E=old/h
                    if intercept:g[-1,-1]/=cw; E+=mix*g[-1,-1]
                    g[np.arange(d),np.arange(d)]+=(E-old)/d
                    z=np.r_[x,1.] if intercept else x
                    np.testing.assert_allclose(g*gu,np.outer(z,z),atol=2e-14)
                    np.testing.assert_allclose(v*cu,z*y,atol=2e-14)
                # Gram trace/count encoding is a covariance contraction.
                if intercept and not fixed:
                    F=np.array([[h,-h*mix/math.sqrt(d)],[0,cw]])
                    expected=np.eye(2)+(deficit/a)**2*np.outer([-math.sqrt(d),1],[-math.sqrt(d),1])
                    np.testing.assert_allclose(F.T@F,expected,atol=2e-12)
                    assert np.linalg.eigvalsh(F.T@F).min()>=1-1e-12
    print('6,000 randomized adjacency and decoding checks; covariance factorization checks passed')

if __name__=='__main__':check()
