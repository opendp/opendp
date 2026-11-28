"""Fixed-size multivariate Gaussian moments, synthetic research."""
import itertools,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from multivariate import maps,data,evaluate


def fixed_maps(d,q):
    dg,dc,dq,lengths=maps(d,q)
    def convert(x):
        return np.concatenate((x[:-3], (x[-3]-x[-2])[None], -x[-1:]))
    return convert(dg),convert(dc),convert(dq),lengths[:-1]+[2]


def corner_bound(K):
    return max((1+u+v)**2+(1+a+b)**2+np.array([u-a,v-b])@K@np.array([u-a,v-b])
               for u,v,a,b in itertools.product((0,1),repeat=4))


def specs(d,q,rho,K):
    dg,dc,dq,lengths=fixed_maps(d,q)
    H=(np.diag([1/d,1/q])+K)/18
    precisions=np.repeat(np.array([1,1,2,2,2])/18,lengths[:-1])
    L=np.linalg.solve(np.linalg.cholesky(H).T,np.eye(2))/np.sqrt(2*rho)
    def transform(m):
        return np.concatenate((m[:-2]/np.sqrt(2*rho*precisions).reshape((-1,)+(1,)*(m.ndim-1)),np.einsum('ki,k...->i...',L,m[-2:])))
    dg,dc,dq=map(transform,(dg,dc,dq))
    floor=np.sqrt(2*np.linalg.eigvalsh(np.sum(dg@dg,axis=0))[-1]*np.log((d+1)/.05))
    return dg,dc,dq,floor


def main():
    rng=np.random.default_rng(382644); ks=[np.zeros((2,2)),4*np.eye(2),np.array([[4.5,-.5],[-.5,4.5]])]
    assert all(corner_bound(k)==18 for k in ks)
    rows=[]
    for d,q in itertools.product((2,8,16),(2,4,8)):
        for rho in (.25,2.):
            models=[specs(d,q,rho,k) for k in ks]
            for n,signal,weak,shift in itertools.product((128,1024),(.2,1.5),(False,True),(0.,.35)):
                loss=[]
                for _ in range(8):
                    G,C,Q=data(rng,n,d,q,signal,weak,shift); b=np.linalg.solve(G,C); R=(Q-C.T@b)/n
                    z=rng.normal(size=len(models[0][0])); loss.append([evaluate(G,C,Q,(b,R),m,z) for m in models])
                l=np.mean(loss,axis=0);rows.append(dict(d=d,q=q,rho=rho,n=n,signal=signal,weak=weak,shift=shift,ratios=(l/np.maximum(l[0],1e-18)).tolist()))
        print(d,q,flush=True)
    a=np.array([r['ratios'] for r in rows]);out=dict(configurations=len(rows),evaluations=len(rows)*8*3,metrics=['prediction','intercept','residual_covariance','residual_trace'],designs=['augmented','deficits','correlated_deficits'],median=np.median(a,axis=0).tolist(),p90=np.quantile(a,.9,axis=0).tolist(),wins=np.mean(a<1-1e-10,axis=0).tolist(),rows=rows)
    Path(__file__).with_name('replacement-results.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='rows'})

if __name__=='__main__':
    with threadpool_limits(limits=1): main()
