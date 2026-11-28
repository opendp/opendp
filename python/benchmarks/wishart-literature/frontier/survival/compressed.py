"""Public low-rank Cox likelihood workloads and finite block calibration."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.special import logsumexp
from blocks import ALPHA, GRID, SHIFTS, states, counts


def workload(k):
    a,b,y = np.array(states(k)).T
    odds = np.log(b/a)
    h = SHIFTS[:,None,None]
    end = np.where(h>0,GRID[None,1:,None],GRID[None,:-1,None])
    t = end + odds[None,None,:]
    return h*y - (np.logaddexp(0,t+h)-np.logaddexp(0,t))


def design(k,rank,w):
    a,b,_ = np.array(states(k)).T
    c = 4*a*b/(a+b)**2
    v0 = c/np.linalg.norm(c)
    w2 = (w/np.abs(SHIFTS[:,None,None])).reshape(-1,len(c))
    residual = w2-(w2@v0)[:,None]*v0
    _,s,v = np.linalg.svd(residual,full_matrices=False)
    r = min(rank-1,int(np.sum(s>s[0]*1e-12)))
    basis = np.vstack((v0,v[:r]))
    scale = np.sqrt(np.sqrt(np.mean((w2@basis.T)**2,axis=0)))
    A = scale[:,None]*basis
    decoder = w@basis.T/scale
    err = np.maximum(0,np.max((decoder@A-w)/c,axis=-1))
    decoder[:,:,0] -= err*np.linalg.norm(c)/scale[0]
    assert np.max(decoder@A-w) < 1e-12
    return A,decoder,float(err.max())


def calibration(k,strategies):
    """Exhaust every ordered group/mark history and deletion, including vacancies."""
    widths = [len(a) for a in strategies]
    full = np.concatenate(strategies,axis=0)
    lookup = np.zeros((k+1,k+1,2,len(full)))
    for col,(a,b,y) in enumerate(states(k)):
        lookup[a,b,y] = full[:,col]
    splits = np.cumsum(widths)[:-1]
    maxima = np.zeros(len(strategies))
    count = 0
    def hist(g,d):
        a = np.cumsum((g==0)[:,::-1],axis=1)[:,::-1]
        b = np.cumsum((g==1)[:,::-1],axis=1)[:,::-1]
        return (lookup[a,b,g]*d[:,:,None]).sum(axis=1)
    for n in range(2,k+1):
        for start in range(0,4**n,2048):
            seq = (np.arange(start,min(start+2048,4**n))[:,None]//4**np.arange(n))%4
            g,d = seq//2,seq%2
            before = hist(g,d)
            for j in range(n):
                keep = np.arange(n)!=j
                diff = before-hist(g[:,keep],d[:,keep])
                for i,part in enumerate(np.split(diff,splits,axis=1)):
                    maxima[i] = max(maxima[i],np.max(np.sum(part*part,axis=1)))
                count += len(seq)
    return maxima,count


def hull(z,c,variance):
    e = np.einsum('hbd,d->hb',c,z)-variance
    ok = np.flatnonzero(logsumexp(e,axis=0)-np.log(len(SHIFTS))<=np.log(1/ALPHA))
    return None if not len(ok) else (GRID[ok[0]],GRID[ok[-1]+1])


def run(reps):
    rng = np.random.default_rng(20261128)
    models,meta,rows = {},{},[]
    for k in (2,4,8):
        w = workload(k)
        m = {'histogram':(np.eye(w.shape[-1]),w,0.)}
        for r in (3,5): m[f'compact-{r}'] = design(k,r,w)
        sens,num = calibration(k,[x[0] for x in m.values()])
        np.testing.assert_allclose(sens[0],2*k-3)
        meta[k] = {'enumerated_deletions':num,'designs':{}}
        models[k] = {}
        for (name,(a,c,err)),s in zip(m.items(),sens):
            s = float(s)*(1+1e-10)
            models[k][name] = a,c,s,np.sum(c*c,axis=-1)
            meta[k]['designs'][name] = dict(dim=len(a),sensitivity_squared=s,
                 max_envelope_per_curvature=err,mean_variance_factor=float(s*np.mean(np.sum(c*c,axis=-1))))
        print('calibrated',k,meta[k],flush=True)
    for shape,base,n,rho in itertools.product((1.,2.),(.12,.8),(256,2048),(.05,.5,2.)):
        vals = {}
        for _ in range(reps):
            g=rng.integers(0,2,n); rate=base*2.**g
            fail=(rng.exponential(size=n)/rate)**(1/shape)
            censor=rng.exponential(1/np.where(g==0,.3,2.))
            time=np.minimum(np.minimum(fail,censor),1.); event=fail<=np.minimum(censor,1.)
            for k,m in models.items():
                hist=counts(g,time,event,k)
                for name,(a,c,s,sq) in m.items():
                    for mode in ('private','nonprivate'):
                        var=s/(2*rho) if mode=='private' else 0.
                        z=a@hist+np.sqrt(var)*rng.normal(size=len(a)) if var else a@hist
                        ci=hull(z,c,var*sq/2)
                        v=[0.,0.,1.] if ci is None else [float(ci[0]<=np.log(2)<=ci[1]),ci[1]-ci[0],0.]
                        vals.setdefault((k,name,mode),[]).append(v)
        for (k,name,mode),v in vals.items():
            rows.append(dict(shape=shape,baseline=base,n=n,rho=rho,k=k,design=name,mode=mode,metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,calibration=meta,metrics=['coverage','width_empty_zero','empty_fraction'],results=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--repetitions',type=int,default=32); args=p.parse_args()
    Path(__file__).with_name('compressed-results.json').write_text(json.dumps(run(args.repetitions),indent=2)+'\n')
