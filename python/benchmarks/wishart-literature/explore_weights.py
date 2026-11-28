"""Paired idealized Wishart regression weight and intercept experiment."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from wishart_floor import gordon_floor, fourth_floor, rotation

def solve(g,c,floor):
    l,v=np.linalg.eigh(g); return v@((v.T@c)/np.maximum(l,floor))

def trial(rng,d,n,eps,spike,fixed,intercept,signal,mean):
    w=np.geomspace(1,.03,d) if spike else np.ones(d)
    x=(rng.normal(size=(n,d))*np.sqrt(w/w.sum())*.65+mean*np.eye(d)[0])@rotation(rng,d).T
    x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
    beta=rng.normal(size=d); beta*=signal/np.linalg.norm(beta)
    y=np.clip(x@beta+.2*intercept+rng.normal(scale=.1,size=n),-1,1)
    X=np.column_stack((x,np.ones(n))) if intercept else x
    oracle=np.linalg.lstsq(X,y,rcond=None)[0]; p=X.shape[1]
    u,v=rng.normal(size=(2,p+1,p+2)); W=u@v.T; W=W+W.T
    Z=np.column_stack((X,y)); G=Z.T@Z
    floor=min(gordon_floor(p,.05),fourth_floor(p,.05)); loss={}
    def record(name,theta): loss[name]=float(np.mean((X@(theta-oracle))**2))
    for alpha,gamma in itertools.product((.5,.75,1.,1.25),(.25,.5,.75,1.) if intercept else (.5,)):
        q=(2 if fixed else 1)*(1+alpha**2+gamma**2*intercept)/(2*eps)
        scales=np.array([1.]*d+([gamma] if intercept else [])+[alpha]); A=G*scales[:,None]*scales[None,:]+q*W
        if fixed and intercept: A[-2,-2]=n*gamma**2
        g=A[:p,:p]; c=A[:p,p]/alpha
        theta=solve(g,c,q*floor*(2/math.sqrt(3) if fixed and intercept else 1))
        if intercept: theta[-1]*=gamma
        record(f'a{alpha}g{gamma}',theta)
        if intercept and alpha==.75 and gamma==.5:
            count=max(1,g[-1,-1]/gamma**2); mu=g[:-1,-1]/gamma/count; mu/=max(1,np.linalg.norm(mu)); my=np.clip(c[-1]/gamma/count,-1,1)
            slopes=solve(g[:-1,:-1]-count*np.outer(mu,mu),c[:-1]-count*mu*my,q*floor)
            record('centered',np.r_[slopes,my-mu@slopes])
            record('intercept_only',np.r_[theta[:-1],my-mu@theta[:-1]])
    return loss

def main():
    rng=np.random.default_rng(29841); groups=defaultdict(list)
    for config in itertools.product((2,4,8,16,32,64),(256,2048),(.25,1,4),(False,True),(False,True),(False,True),(.35,1.),(0.,.4)):
        for j in range(4): groups[config].append(trial(rng,*config))
    def summarize(pred):
        res=defaultdict(list)
        for c,values in groups.items():
            if not pred(c): continue
            baseline=np.mean([v['a0.75g0.5'] for v in values])
            for name in values[0]: res[name].append(np.mean([v[name] for v in values])/baseline)
        return {k:[round(float(np.median(v)),4),round(float(np.quantile(v,.9)),4),int(np.sum(np.array(v)<1)),len(v)] for k,v in sorted(res.items(),key=lambda x:np.median(x[1]))}
    result={'intercept':summarize(lambda c:c[5]),'no_intercept':summarize(lambda c:not c[5]),'fixed_intercept':summarize(lambda c:c[5] and c[4]),'private_intercept':summarize(lambda c:c[5] and not c[4]),'weak_signal':summarize(lambda c:c[5] and c[6]==.35),'strong_signal':summarize(lambda c:c[5] and c[6]==1.)}
    print(json.dumps(result,indent=2)); Path('weight-results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':
    with threadpool_limits(limits=1): main()
