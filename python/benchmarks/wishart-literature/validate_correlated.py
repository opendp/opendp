"""Independent validation of a simple rational correlated inference design."""
import itertools
import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits

from correlated_regression import baseline, corner_matrix, data, evaluate, moments, perturbations, scalar


def simple(d):
    # Rounded low-dimensional design, normalized using the exact corner map.
    p = np.array([4., 2., 6., 2., 3., 12., 14., 3., -3., -5.])
    return p / max(corner_matrix(d) @ p)


def main():
    rng = np.random.default_rng(2987421)
    ratios = []; by_dimension = {}; evaluations = 0
    for d in (2,4,8,16,32):
        pert=perturbations(d); base=baseline(d); candidate=simple(d); local=[]
        assert min(np.linalg.eigvalsh(scalar(candidate))) > 0
        assert max(corner_matrix(d) @ candidate) <= 1+1e-12
        for n,rho,energy,signal,spike,shift in itertools.product((256,4096),(.1,1.,8.),(.15,.7),(.1,.7,2.5),(False,True),(0.,.35)):
            a=[];b=[]
            for _ in range(4):
                x,y=data(rng,n,d,energy,signal,spike,shift); g,c,q=moments(x,y)
                standard=rng.normal(size=len(pert[0]))
                a.append(evaluate(rng,g,c,q,base,pert,rho,standard)); b.append(evaluate(rng,g,c,q,candidate,pert,rho,standard)); evaluations+=2
            local.append(np.mean(b,axis=0)/np.maximum(np.mean(a,axis=0),1e-15))
        ratios.extend(local); by_dimension[d]={'median':np.median(local,axis=0).tolist(),'p90':np.quantile(local,.9,axis=0).tolist()}
        print(d,by_dimension[d],flush=True)
    out={'evaluations':evaluations,'configurations':len(ratios),'metrics':['prediction','slopes','intercept','residual_variance','r_squared'],'median':np.median(ratios,axis=0).tolist(),'p90':np.quantile(ratios,.9,axis=0).tolist(),'by_dimension':by_dimension}
    Path(__file__).with_name('simple-results.json').write_text(json.dumps(out,indent=2)+'\n');print(out)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
