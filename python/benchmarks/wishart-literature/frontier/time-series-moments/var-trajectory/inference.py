"""Fixed-horizon directional VAR(1) inference for the public beta*I submodel."""
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp
from study import gram, mechanism, simulate


def coordinates(E, d, beta):
    # Public submodel: B=beta*I. General VAR requires nuisance projection.
    directions = list(np.eye(d))
    for j,k in itertools.combinations(range(d),2):
        for sign in (-1,1):
            u=np.zeros(d); u[j]=1/np.sqrt(2); u[k]=sign/np.sqrt(2)
            directions.append(u)
    u=np.array(directions)
    g=np.einsum('ai,kij,aj->ak',u,E[:,d:,d:],u)
    c=np.einsum('ai,kij,aj->ak',u,E[:,d:,:d],u)
    return c[None,:,:]-np.atleast_1d(beta)[:,None,None]*g[None,:,:],g


def log_test(noisy, E, var, beta, n, t, predictable):
    """Gaussian MGF-corrected mixtures; input in orthogonal Gram coordinates."""
    d=E.shape[-1]//2
    s,g=coordinates(E,d,beta)
    score_var=np.sum(s*s*var,axis=-1)
    L=t-1
    rates=np.array([.0001,.001,.01,.1,1.])
    lam=np.sqrt(2*np.log(20)/(n/L*rates+score_var[...,None]))
    lam=(lam[:,:,None,:]*np.array([-1,1])[None,None,:,None]).reshape(len(s),len(g),-1)
    if predictable:
        a=lam[...,None]*s[:,:,None,:]-(lam**2/(2*L))[...,None]*g[None,:,None,:]
        loge=np.einsum('rk,bauk->rbau',noisy,a)-.5*np.sum(a*a*var,axis=-1)
    else:
        a=lam[...,None]*s[:,:,None,:]
        loge=np.einsum('rk,bauk->rbau',noisy,a)-.5*np.sum(a*a*var,axis=-1)-lam**2*n/(2*L)
    return logsumexp(loge,axis=(-1,-2))-np.log(lam.shape[1]*lam.shape[2])


def summary(accepted,truth,grid):
    widths=[np.ptp(grid[a]) if a.any() else 0. for a in accepted]
    return dict(coverage=float(truth.mean()),whole=float(accepted.all(axis=1).mean()),empty=float((~accepted.any(axis=1)).mean()),width=float(np.median(widths)))


def run(reps=128):
    rng=np.random.default_rng(55542); grid=np.linspace(-.95,.95,191); rows=[]
    for adjacency in ('event','trajectory'):
        sizes=(256,1024,4096) if adjacency=='event' else (32,128,512)
        for beta,size,hetero in itertools.product((.2,.5,.85),sizes,(False,True)):
            n,t=(1,size) if adjacency=='event' else (size,32)
            # Process paths in batches to limit peak memory.
            G=[]
            for r in range(0,reps,16):
                batch=min(16,reps-r)
                x,_=simulate(rng,batch*n,t,2,(beta,),hetero)
                G.extend([gram(x[i*n:(i+1)*n],1) for i in range(batch)])
            G=np.array(G)
            E,_=mechanism(2,1,t,adjacency,1.,False)
            m=np.einsum('rij,kij->rk',G,E); z=rng.normal(size=m.shape)
            for rho in (.25,2.):
                row=dict(adjacency=adjacency,beta=beta,size=size,hetero=hetero,rho=rho)
                for enhanced in (False,True):
                    E,v=mechanism(2,1,t,adjacency,rho,enhanced)
                    noisy=m+z*np.sqrt(v)
                    for pred in (False,True):
                        a=log_test(noisy,E,v,grid,n,t,pred)<=np.log(20)
                        truth=log_test(noisy,E,v,[beta],n,t,pred)[:,0]<=np.log(20)
                        row[('enhanced' if enhanced else 'baseline')+('_predictable' if pred else '_public')]=summary(a,truth,grid)
                rows.append(row)
    return dict(reps=reps,grid_size=len(grid),rows=rows)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=128)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('inference-results.json').write_text(json.dumps(result,indent=2)+'\n')
    methods=['baseline_public','baseline_predictable','enhanced_predictable']
    for adjacency in ('event','trajectory'):
        for size in sorted(set(r['size'] for r in result['rows'] if r['adjacency']==adjacency)):
            rows=[r for r in result['rows'] if r['adjacency']==adjacency and r['size']==size]
            print(adjacency,size,[(k,round(np.median([r[k]['width'] for r in rows]),4),round(np.mean([r[k]['whole'] for r in rows]),4),round(min(r[k]['coverage'] for r in rows),4)) for k in methods])
