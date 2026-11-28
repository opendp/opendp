"""Independent paired validation of Gaussian cross-product weighting."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from optimize import rotation, sensitivity, gf, solve, aggregate


def compare(r,d,n,B,spike,energy,radius,signal,fixed,intercept):
    spectrum=np.geomspace(1,.01,d) if spike else np.ones(d)
    rot=rotation(r,d); beta=r.normal(size=d); beta*=signal/np.linalg.norm(beta)
    def data(size):
        x=(r.normal(size=(size,d))*np.sqrt(spectrum/spectrum.sum())*energy+.3*np.eye(d)[0])@rot.T
        x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
        return x
    x=data(n); test=data(512); y=np.clip(x@beta+.3*intercept+r.normal(scale=.1,size=n),-1,1)
    X=x*radius; T=test*radius
    if intercept: X=np.column_stack((X,np.ones(n))); T=np.column_stack((T,np.ones(len(T))))
    p=X.shape[1]; G=X.T@X; cross=X.T@y; oracle=np.linalg.lstsq(X,y,rcond=None)[0]
    Z=r.normal(size=(p,p)); Z=(Z+Z.T)/2; v=r.normal(size=p); R=math.hypot(radius,int(intercept))
    gu=R**2*(math.sqrt(2) if fixed else 1); cu=R*(2 if fixed else 1); out={}
    for w in (1.,1.15,1.25,math.sqrt(2),1.6,2.):
        a=radius**2/gu; b=math.sqrt(2)*radius/gu if intercept else 0.; c=w*radius/cu; e=w/cu if intercept else 0.
        delta=sensitivity(a,b,c,e) if fixed else math.hypot(a,b,c,e,1/gu if intercept else 0.)
        sd=delta/math.sqrt(2*B); g=G+sd*gu*Z; q=cross+sd*cu/w*v
        if fixed and intercept: g[-1,-1]=n
        theta=solve(g,q,gf(p,sd*gu))
        out['base' if w==1 else f'w{w:.3g}']=np.array([np.mean((T@(theta-oracle))**2)])
    return out


def main():
    r=np.random.default_rng(834022); groups=defaultdict(lambda:defaultdict(list))
    for cfg in itertools.product((2,8,32),(256,4096),(.25,2.),(False,True),(.2,.9),(.1,1.,4.),(.2,.8,2.,5.),(False,True),(False,True)):
        for _ in range(4):
            for m,v in compare(r,*cfg).items(): groups[cfg][m].append(v)
    def summarize(predicate):
        ratios=defaultdict(list)
        for k,v in groups.items():
            if not predicate(k): continue
            for m,a in v.items(): ratios[m].append(float(np.mean(a)/np.mean(v['base'])))
        return {m:[float(np.median(v)),float(np.quantile(v,.9)),int(np.sum(np.array(v)<1)),len(v)] for m,v in ratios.items()}
    out=dict(configurations=len(groups),evaluations=len(groups)*4*6,all=summarize(lambda k:True),by_signal={str(s):summarize(lambda k:k[6]==s) for s in (.2,.8,2.,5.)},by_radius={str(s):summarize(lambda k:k[5]==s) for s in (.1,1.,4.)},by_intercept={str(s):summarize(lambda k:k[-1]==s) for s in (False,True)},by_size={str(s):summarize(lambda k:k[1]==s) for s in (256,4096)})
    Path(__file__).with_name('regression-validation.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1): main()
