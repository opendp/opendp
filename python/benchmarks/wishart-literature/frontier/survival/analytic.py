"""Fixed polynomial Cox features and directional transition calibration."""
import argparse
import itertools
import json
from pathlib import Path
import numpy as np
from numpy.polynomial.chebyshev import chebvander
from blocks import GRID, SHIFTS, states, counts
from compressed import workload, design, calibration, hull


def features(p,y,scale):
    p,y=np.broadcast_arrays(p,y)
    return np.concatenate(((y-p)[...,None],
        (4*p*(1-p))[...,None]*chebvander(2*p-1,len(scale)-2)),axis=-1)*scale


def analytic_design(k,rank=5):
    nodes=(1+np.cos((np.arange(rank-1)+.5)*np.pi/(rank-1)))/2
    h=SHIFTS[:,None,None]
    beta=np.where(h>0,GRID[None,1:,None],GRID[None,:-1,None])
    residual=(h*nodes-np.log1p(nodes*np.expm1(beta+h))+np.log1p(nodes*np.expm1(beta)))/(4*nodes*(1-nodes))
    v=chebvander(2*nodes-1,rank-2)
    raw=np.concatenate((np.broadcast_to(h,(len(SHIFTS),len(GRID)-1,1)),residual@np.linalg.inv(v.T)),axis=-1)
    scale=np.sqrt(np.sqrt(np.mean((raw/np.abs(h))**2,axis=(0,1))))
    a,b,y=np.array(states(k)).T; p=b/(a+b); c=4*p*(1-p)
    A=features(p,y,scale).T; d=raw/scale
    err=np.maximum(0,np.max((d@A-workload(k))/c,axis=-1))
    d[:,:,1]-=err/scale[1]
    assert np.max(d@A-workload(k))<1e-11
    return A,d,scale,float(err.max())


def support(k,A,directions):
    """Exact directional maximum over addition changes, in real arithmetic."""
    table=np.zeros((k+1,k+1,2,len(A)))
    for j,(a,b,y) in enumerate(states(k)):
        table[a,b,y]=A[:,j]
    best=np.zeros(len(directions))
    for z in (0,1):
        prev=None
        for s in range(k):
            b=np.arange(s+1); a=s-b
            new=table[a+1-z,b+z]
            cur=np.maximum(0,new[:,z]@directions.T)
            if s:
                old=table[a,b]
                for y in (0,1):
                    ix=np.arange(y,s+y)
                    gain=(new[ix,y]-old[ix,y])@directions.T
                    cur[ix]=np.maximum(cur[ix],prev+np.maximum(gain,0))
            best=np.maximum(best,cur.max(axis=0)); prev=cur
    return best


def net(rank,m=2):
    u=np.array(list(itertools.product(range(-m,m+1),repeat=rank)),float)
    u=u[np.max(np.abs(u),axis=1)==m]
    return u/np.linalg.norm(u,axis=1)[:,None]


def bound(k,A):
    maximum=float(support(k,A,net(len(A))).max())
    cos2=1-(len(A)-1)/16
    assert cos2>0
    return maximum**2/cos2,maximum**2


def check():
    for k in (2,3,4):
        A,d,scale,e=analytic_design(k)
        actual,_=calibration(k,[A]); upper,lower=bound(k,A)
        assert lower<=actual[0]+1e-10 and actual[0]<=upper+1e-10
        u=net(len(scale))[:9]; expected=np.zeros(len(u))
        for n in range(2,k+1):
            for seq in itertools.product(range(4),repeat=n):
                g=np.array(seq)//2; event=np.array(seq)%2
                gg=np.pad(g,(0,k-n),constant_values=-1); dd=np.pad(event,(0,k-n)).astype(bool)
                tt=np.pad(np.arange(n,dtype=float),(0,k-n),constant_values=np.inf)
                full=A@counts(gg,tt,dd,k)
                for j in range(n):
                    g2=gg.copy(); d2=dd.copy(); t2=tt.copy()
                    g2[j]=-1; d2[j]=False; t2[j]=np.inf
                    expected=np.maximum(expected,u@(full-A@counts(g2,t2,d2,k)))
        np.testing.assert_allclose(support(k,A,u),expected,atol=1e-10)


def run(reps):
    check(); rng=np.random.default_rng(20261128); models={}; meta={}; rows=[]
    for k in (2,4,8,16,32,64):
        A,d,scale,err=analytic_design(k); upper,lower=bound(k,A)
        models[k]={'analytic':(A,d,upper)}
        meta[k]={'analytic':dict(upper=upper,lower=lower,scale=scale.tolist(),envelope=err,
            variance_factor=float(upper*np.mean(np.sum(d*d,axis=-1))))}
        if k<=32:
            w=workload(k); B,c,e=design(k,5,w)
            ub,lb=bound(k,B)
            meta[k]['svd']=dict(upper=ub,lower=lb,envelope=e,variance_factor=float(ub*np.mean(np.sum(c*c,axis=-1))))
            models[k]['svd']=(B,c,ub)
            if k<=8:
                exact,_=calibration(k,[A,B]); meta[k]['analytic']['exact']=float(exact[0]); meta[k]['svd']['exact']=float(exact[1])
                assert lb<=exact[1]+1e-10 and exact[1]<=ub+1e-10
                models[k]['svd-exact']=(B,c,float(exact[1]))
        print(k,meta[k],flush=True)
    for shape,base,n,rho in itertools.product((1.,2.),(.12,.8),(256,2048),(.05,.5,2.)):
        vals={}
        for _ in range(reps):
            g=rng.integers(0,2,n); rate=base*2.**g
            fail=(rng.exponential(size=n)/rate)**(1/shape); censor=rng.exponential(1/np.where(g==0,.3,2.))
            time=np.minimum(np.minimum(fail,censor),1.); event=fail<=np.minimum(censor,1.)
            for k,m in models.items():
                hist=counts(g,time,event,k)
                for name,(A,d,s) in m.items():
                    for mode in ('private','nonprivate'):
                        var=s*(1+1e-10)/(2*rho) if mode=='private' else 0.
                        z=A@hist+np.sqrt(var)*rng.normal(size=len(A)) if var else A@hist
                        ci=hull(z,d,var*np.sum(d*d,axis=-1)/2)
                        v=[0.,0.,1.] if ci is None else [float(ci[0]<=np.log(2)<=ci[1]),ci[1]-ci[0],0.]
                        vals.setdefault((k,name,mode),[]).append(v)
        for (k,name,mode),v in vals.items():
            rows.append(dict(shape=shape,baseline=base,n=n,rho=rho,k=k,design=name,mode=mode,metrics=np.mean(v,axis=0).tolist()))
    return dict(seed=20261128,repetitions=reps,calibration=meta,metrics=['coverage','width_empty_zero','empty_fraction'],results=rows)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--repetitions',type=int,default=32); args=p.parse_args()
    Path(__file__).with_name('analytic-results.json').write_text(json.dumps(run(args.repetitions),indent=2)+'\n')
