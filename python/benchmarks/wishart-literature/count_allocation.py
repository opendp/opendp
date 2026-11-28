"""Public covariance-dominance criterion for Wishart PCA count allocation."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from optimize import rotation, wishart, truth, metrics, fuse, aggregate


def allocation(d, eps, mean, reserve=.05, gamma=.5):
    """Return 0 if omitting the count draw dominates the reserved strategy.

    Compare the two best linear unbiased covariance matrices, before clipping.
    """
    K=1+gamma**2*mean; m=d+int(mean)+1
    # Count variance using trace plus deficit and, if present, augmented diagonal.
    V0=(K/eps)**2/(1/(d*m+2)+(gamma**4/m if mean else 0))
    lam=reserve*eps
    Vsep=2*math.exp(-lam)/(-math.expm1(-lam))**2
    return 0. if V0 <= reserve*(2-reserve)*Vsep else reserve


def compare(r,x,eps,mean):
    n,d=x.shape; G=x.T@x; E=np.trace(G); S=x.sum(0); oracle=truth(x,mean)
    z=wishart(r,d+int(mean)); ell=r.laplace(); uniform=r.uniform(size=2); out={}
    gamma=.5
    for reserve in (0.,.05):
        b=(1+gamma**2*mean)/(eps*(1-reserve)); g=G+b*z[:d,:d]; T=np.trace(g); D=n-E+b*ell
        vt=d*(d+int(mean)+1)*b*b; vd=2*b*b
        if reserve:
            s=1/(reserve*eps); C=n+np.floor(-s*np.log(uniform[0]))-np.floor(-s*np.log(uniform[1])); vc=2*math.exp(-1/s)/(-math.expm1(-1/s))**2
        else: C=None; vc=0.
        sums=S+b*z[:d,d]/gamma if mean else S
        if reserve:
            out['base']=metrics(oracle,g+np.eye(d)*(max(0,C-D)-T)/d,sums,C)
        if mean:
            cm=n+b*z[-1,-1]/gamma**2; vm=(d+2)*b*b/gamma**4
            if C is None: C,vc=cm,vm
            else: C,vc=(vm*C+vc*cm)/(vc+vm),vc*vm/(vc+vm)
        en,count=fuse(T,D,C,vt,vd,vc)
        out['fused' if reserve else 'omit']=metrics(oracle,g+np.eye(d)*(max(0,en)-T)/d,sums,count)
    out['auto']=out['omit' if allocation(d,eps,mean)==0 else 'fused']
    return out


def main():
    rng=np.random.default_rng(3028402); groups=defaultdict(lambda:defaultdict(list))
    for d,n,B,spike,energy,mean in itertools.product((1,2,4,8,16,32,64),(128,1024),(.05,.25,1.,4.,16.,64.),(False,True),(.2,.9),(False,True)):
        for j in range(12):
            w=np.geomspace(1,.03,d) if spike else np.ones(d); x=(rng.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rotation(rng,d).T; x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
            for m,v in compare(rng,x,B,mean).items(): groups[d,n,B,spike,energy,mean][m].append(v)
    names=['affine','covariance','trace','mean_squared','count_squared','energy_squared']
    out=dict(configurations=len(groups),evaluations=3*len(groups)*12,versus_original=aggregate(groups,names),versus_fused=aggregate({k:{'base':v['fused'],'auto':v['auto'],'omit':v['omit']} for k,v in groups.items()},names),omit_grid={str(mean):{str(B):[d for d in (1,2,4,8,16,32,64) if allocation(d,B,mean)==0] for B in (.05,.25,1.,4.,16.,64.)} for mean in (False,True)})
    Path(__file__).with_name('count-allocation-results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1): main()
