"""Fixed-marginal conditional logistic score/curvature checks (ideal arithmetic)."""
import numpy as np
from scipy.special import expit


def ratio(v,R):
    p=expit(-R*v);p0=expit(R);a=1-p0;h=p*(1-p)
    # H-Cg = h*zz^T + a*p*v*ee^T; for r=1
    # Stable equivalent of squared norm, using squared inner product v^2.
    num=(h+a*p*v)**2-2*h*a*p*v*(1-v*v)
    return num/(p0*p0-p*p)


def main():
    rng=np.random.default_rng(389);z=rng.normal(size=(100000,3));z/=np.linalg.norm(z,axis=1,keepdims=True);z*=rng.random((len(z),1))**(1/3)
    v=z[:,0];r2=np.sum(z*z,axis=1)
    for R in [.1,.5,1.,2.,4.]:
        p0=expit(R);a=1-p0;p=expit(-R*v);h=p*(1-p)
        K=.5+R/(6*np.sqrt(3))+a*(p0+R/4)
        c=p0*p0*a*R/2
        num=h*h*r2*r2+a*a*p*p*v*v+2*h*a*p*v**3
        slack=p0*p0-p*p*r2
        assert np.all(num<=K*K/c*slack+1e-12)
        M=np.max(ratio(np.linspace(-1+1e-7,1,100001),R));bound=K*K/c
        near=a/R # limit of ratio at v=-1: 2h^2(1-v^2) leading, denominator 2p0^2*a*R*(v+1) -> 2*a/R
        near*=2
        print(R,'grid lower bound on M',M,'near limit',near,'analytic upper',bound,'sample max',np.max(num/slack))

if __name__=='__main__':main()
