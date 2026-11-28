"""Paired Gaussian PCA scalar correlation experiment; not private code."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from dominance import sym


def experiment(r,x,rho,mean):
    n,d=x.shape; G=x.T@x; E=np.trace(G); D=n-E; s=x.sum(0); mu=s/n if mean else np.zeros(d)
    cov=(G-n*np.outer(mu,mu))/(n-1); l,U=np.linalg.eigh(cov); k=min(3,d-1); P=U[:,-k:]@U[:,-k:].T
    z=sym(r,d); z-=np.eye(d)*np.trace(z)/d
    A=.95/(1+int(mean)); a=.05+A/d; sigma=1/math.sqrt(2*rho)
    noisy_s=s+sigma/math.sqrt(A)*r.normal(size=d) if mean else np.zeros(d)
    q1,q2=r.normal(size=2); out={}
    for corr in (-.5,-.25,0.,.25,.5):
        # corr is the normalized off-diagonal of the information matrix.
        v1=q1/math.sqrt(1-corr*corr); v2=q2-corr*v1
        et=max(0,E+sigma*v1/math.sqrt(a)); df=max(0,D+sigma*v2); count=max(2,k,round(et+df)); en=min(count,et)
        m=noisy_s/count; norm=np.linalg.norm(m)
        if norm>math.sqrt(en/count):m*=math.sqrt(en/count)/norm
        g=G+sigma/math.sqrt(A)*z+np.eye(d)*(et-E)/d-count*np.outer(m,m); vals,U=np.linalg.eigh(g); pos=np.maximum(vals,0); cap=max(0,en-count*m@m)
        if pos.sum()>cap:pos=np.maximum(pos-np.max((np.cumsum(pos[::-1])-cap)/np.arange(1,d+1)),0)
        H=(U*pos/(count-1))@U.T; Q=U[:,-k:]@U[:,-k:].T
        out[corr]=np.array([np.linalg.norm(H-cov,'fro')**2,(np.trace(H)-np.trace(cov))**2,np.linalg.norm(m-mu)**2,(count-n)**2,np.linalg.norm(Q-P,'fro')**2,(et/count-E/n)**2])
    return out


def main():
    r=np.random.default_rng(144328); groups=defaultdict(lambda:defaultdict(list))
    for d,n,rho,spike,energy,mean,trial in itertools.product((2,4,8,32,64),(128,1024),(.25,2.),(False,True),(.2,.9),(False,True),range(8)):
        w=np.geomspace(1,.03,d) if spike else np.ones(d); rot,_=np.linalg.qr(r.normal(size=(d,d))); X=(r.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rot.T; X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
        for m,loss in experiment(r,X,rho,mean).items(): groups[d,n,rho,spike,energy,mean][m].append(loss)
    result={}; names=['covariance_mse','total_variance_mse','mean_mse','count_mse','subspace_mse','normalized_energy_mse']
    for mean in (False,True):
        result[str(mean)]={}
        for m in (-.5,-.25,.25,.5):
            a=[]
            for k,v in groups.items():
                if k[-1]!=mean:continue
                base=np.mean(v[0.],axis=0); new=np.mean(v[m],axis=0); a.append(np.divide(new,base,out=np.full_like(base,np.nan),where=base>1e-20))
            result[str(mean)][str(m)]={}
            for metric,v in zip(names,np.array(a).T):
                v=v[np.isfinite(v)]
                if len(v):result[str(mean)][str(m)][metric]=dict(median=float(np.median(v)),p90=float(np.quantile(v,.9)),wins=int(np.sum(v<1-1e-12)),configurations=len(v))
    out=dict(configurations=len(groups),evaluations=len(groups)*8*5,summary=result)
    Path(__file__).with_name('correlation-results.json').write_text(json.dumps(out,indent=2)+'\n');print(out['configurations'],out['evaluations']);print(json.dumps(result,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
