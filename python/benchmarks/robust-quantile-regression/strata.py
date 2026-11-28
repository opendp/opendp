"""Three public feature strata, conditional sampling counts and parallel Gaussian release."""
import json
import numpy as np
from quantile_atoms import strategy, hist, exact_intervals


def project(lo,hi):
    l,m,r=lo;L,M,R=hi
    a=np.maximum(m,(l+r)/2);b=np.minimum(M,(L+R)/2)
    z=np.clip((r+L)/2,a,b);lower=np.maximum(r-z,z-L)
    z=np.clip((R+l)/2,a,b);upper=np.minimum(R-z,z-l)
    valid=(a<=b)&np.all(lo<=hi,axis=0)
    return np.where(valid,a,np.inf),np.where(valid,b,-np.inf),np.where(valid,lower,np.inf),np.where(valid,upper,-np.inf)


def run(reps=500):
    rng=np.random.default_rng(20261129);grid=np.linspace(-4,4,129);F,B,R,J=strategy(grid);rows=[]
    for n in (200,1000):
        for design in ('normal','atom','flat','mixed'):
            raw=[]
            for x in (-1,0,1):
                if design=='flat' or (design=='mixed' and x!=0):e=rng.choice([-1.,1.],size=(n,reps))
                else:
                    e=rng.normal(size=(n,reps))
                    if design in ('atom','mixed'):e[rng.random(e.shape)<.4]=0
                y=.5*x+e
                raw.append(F@np.stack([hist(y[:,i],grid,F.shape[1]) for i in range(reps)],axis=1))
            true=((-1,1),(-.5,1.5)) if design=='flat' else (((0,0),(-.5,1.5)) if design=='mixed' else ((0,0),(.5,.5)))
            for rho in (0,.01,1.):
                nv=0 if rho==0 else J/(2*rho);sd=np.sqrt(nv*np.sum(R*R,axis=1))
                bands=[exact_intervals(grid,y+R@(rng.normal(size=(R.shape[1],reps))*np.sqrt(nv)),sd,n,.05/3) for y in raw]
                lo,hi=np.array(bands).transpose(1,0,2);a,b,c,d=project(lo,hi);valid=a<=b
                # Full polygon containment is checked via all stratum ranges.
                centers=np.array([-.5,0,.5]);radius=np.ones(3) if design=='flat' else (np.array([1,0,1]) if design=='mixed' else np.zeros(3))
                cover=np.all((lo<= (centers-radius)[:,None])&(hi>= (centers+radius)[:,None]),axis=0)
                rows.append(dict(n_per_stratum=n,design=design,rho=rho,full_set_coverage=float(cover.mean()),intercept_width=float(np.mean(np.where(valid,b-a,0))),slope_width=float(np.mean(np.where(valid,d-c,0))),empty=float(np.mean(~valid))))
    return dict(reps=reps,rows=rows)


if __name__=='__main__':print(json.dumps(run(),indent=2))
