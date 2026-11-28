import numpy as np


def bound(r, R=1.):
    return (r*R**2)**2+2*r*R**2+r-1 if r>=2 else 0.


def amplification(t, R=1.):
    if t<=2: return 0.
    return (t-1)/(t-2)*((2*t-1)*R**4+2*R**2+1)


def main():
    rng=np.random.default_rng(34829)
    cases=0
    for t in [2,3,4,8,16,32]:
        for d in [1,2,5]:
            for r in range(1,t+1):
                for rep in range(12):
                    idx=rng.choice(t,r,replace=False)
                    E=np.eye(t)[idx]
                    Z=rng.normal(size=(r,d)); Z/=np.maximum(1,np.linalg.norm(Z,axis=1,keepdims=True))
                    if rep==0: Z[:]=0; Z[:r//2,0]=1; Z[r//2:,0]=-1
                    C=np.eye(r)-np.ones((r,r))/r
                    A=Z.T@C@Z; B=Z.T@C@E; L=E.T@C@E
                    a=np.trace(A); l=np.trace(L)
                    assert np.allclose(np.linalg.norm(B)**2,a)
                    assert np.allclose(L@L,L) and np.allclose(l,r-1)
                    q=np.linalg.norm(A)**2+2*np.linalg.norm(B)**2+np.linalg.norm(L)**2
                    assert q<=bound(r)+1e-8
                    if rep==0 and r%2==0: assert np.isclose(q,bound(r))
                    L0=L-l/(t-1)*(np.eye(t)-np.ones((t,t))/t)
                    assert np.isclose(np.linalg.norm(L0)**2,(r-1)*(t-r)/(t-1))
                    assert q+amplification(t)*np.linalg.norm(L0)**2<=bound(t)+1e-8
                    if r==t:
                        # Count coordinate sqrt(t-1)*m, with a redundant deficit.
                        assert q+(t*t+2*t)*(1-a/t)**2<=bound(t)+1e-8
                    cases+=1
    print(cases,'geometry checks passed')
    # Near equality of amplified bound when r=t-1 even.
    for t in [3,5,9,17]:
        r=t-1
        q=bound(r); traceless=(r-1)*(t-r)/(t-1)
        assert np.isclose(q+amplification(t)*traceless,bound(t))
    print('4 amplification envelope equality checks passed')


if __name__=='__main__': main()
