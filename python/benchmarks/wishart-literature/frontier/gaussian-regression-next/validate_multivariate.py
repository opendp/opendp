"""Independent check of a rounded candidate; no certified finite-sample utility claim."""
import itertools,json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from multivariate import corners,scalar,designs,maps,data,prepare,evaluate


def simple(d,q):
    # Round the training optimizers' pattern. Units are arbitrary before normalization.
    p=np.array([min(1.,2/np.sqrt(q)),1.25,2.5,2/np.sqrt(q),2.25,1.5,5.,8.,1.25,-1.25,-2.])
    p/=max(corners(d,q)@p)
    assert np.linalg.eigvalsh(scalar(p)).min()>0
    return p


def main():
    rng=np.random.default_rng(173199);rows=[];evaluations=0
    for d,q in itertools.product((3,8,12),(2,3,6)):
        pert=maps(d,q);ds=designs(d,q);ds['simple']=simple(d,q)
        specs={(k,rho):prepare(p,pert,rho) for k,p in ds.items() for rho in (.1,1.,8.)}
        for n,rho,s,w,a in itertools.product((256,2048),(.1,1.,8.),(0.,.8,2.5),(False,True),(0.,.4)):
            losses=[]
            for _ in range(4):
                g,c,Q=data(rng,n,d,q,s,w,a);b=np.linalg.solve(g,c);oracle=(b,(Q-c.T@b)/n);z=rng.normal(size=len(pert[0]));losses.append([evaluate(g,c,Q,oracle,specs[k,rho],z) for k in ds]);evaluations+=len(ds)
            loss=np.mean(losses,axis=0);rows.append(dict(d=d,q=q,n=n,rho=rho,signal=s,weak=w,shift=a,ratios=(loss/np.maximum(loss[0],1e-15)).tolist(),simple_vs_deficit=(loss[2]/np.maximum(loss[1],1e-15)).tolist()))
        print('complete',d,q,flush=True)
    out=dict(evaluations=evaluations,configurations=len(rows),metrics=['prediction','intercept','residual_covariance','residual_trace'],designs=['augmented','deficits','simple'],rows=rows)
    Path(__file__).with_name('multivariate-validation.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
