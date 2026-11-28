"""Public-design overidentified IV inference; ideal Gaussian noise only."""
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq


def threshold(q, delta):
    # Chernoff bound for squared norm of an identity-proxy sub-Gaussian vector.
    return q * brentq(lambda r: q*(r-1-np.log(r))/2 + np.log(delta), 1, 1000)


def regions(B,C,sampling,sb2,sc2,delta):
    """Score-set joint coverage and coordinate projection (whole R if non-PD)."""
    p=B.shape[-1]; k=threshold(B.shape[-2],delta)
    Q=np.swapaxes(B,-1,-2)@B-k*sb2*np.eye(p)
    b=np.einsum('rqp,rq->rp',B,C)
    c=np.sum(C*C,axis=1)-k*(sampling+sc2)
    good=np.linalg.eigvalsh(Q)[:,0]>0
    lo=np.full(len(B),-np.inf);hi=np.full(len(B),np.inf)
    inv=np.linalg.inv(Q[good]); center=np.einsum('rij,rj->ri',inv,b[good]); radius=np.einsum('ri,ri->r',b[good],center)-c[good]
    half=np.sqrt(np.maximum(0,radius)*inv[:,0,0]);lo[good]=center[:,0]-half;hi[good]=center[:,0]+half
    lo[np.flatnonzero(good)[radius<0]]=np.inf; hi[np.flatnonzero(good)[radius<0]]=-np.inf
    return lo,hi


def stats(lo,hi,beta):
    bounded=np.isfinite(lo)&np.isfinite(hi)&(lo<=hi)
    return np.array([np.mean((lo<=beta)&(beta<=hi)),np.mean(np.isinf(lo)&(lo<0)),np.mean(lo>hi),np.median((hi-lo)[bounded]) if bounded.any() else np.nan])


def run(reps=2000):
    rng=np.random.default_rng(731288); rows=[]
    for q,n,kappa,rho,beta_norm,orientation in itertools.product((4,8),(128,512,2048),(.02,.1,.4),(.25,2.),(0.,.75),('aligned','orthogonal')):
        p=2; m=n//q
        U=np.zeros((q,p));U[:p if orientation=='aligned' else 0]=np.eye(p) if orientation=='aligned' else np.empty((0,p))
        if orientation=='orthogonal':U[-p:]=np.eye(p)
        direction=np.ones(p)/np.sqrt(p); beta=beta_norm*direction
        V=2*rng.binomial(m,.5,size=(reps,q))-m; W=2*rng.binomial(m,.5,size=(reps,q))-m
        # x = kappa*U[j] + .3*v*direction, y=x@beta+.15*v+.1*w.
        # Every row is bounded; E[y-x@beta | z]=0 but x is endogenous.
        B=m*kappa*U[None,:,:]+.3*V[:,:,None]*direction
        C=B@beta+.15*V+.1*W
        zb=rng.normal(size=B.shape);zc=rng.normal(size=C.shape)
        sampling=m*(.15**2+.1**2) # exact public sub-Gaussian variance proxy
        result={}
        for a in (.5,.25):
            sb2=2/(rho*a);sc2=2/(rho*(1-a)) # replacement bound for two cross blocks
            BB=B+np.sqrt(sb2)*zb;CC=C+np.sqrt(sc2)*zc
            for name,idx,delta in [('full',slice(None),.05),('projected',slice(0,p),.05)]:
                lo,hi=regions(BB[:,idx],CC[:,idx],sampling,sb2,sc2,delta)
                result[f'{a}-{name}']=stats(lo,hi,beta[0]).tolist()
            lo,hi=regions(BB,CC,sampling,sb2,sc2,.025)
            lp,hp=regions(BB[:,:p],CC[:,:p],sampling,sb2,sc2,.025)
            result[f'{a}-intersection']=stats(np.maximum(lo,lp),np.minimum(hi,hp),beta[0]).tolist()
        rows.append(dict(q=q,n=n,strength=kappa,rho=rho,beta=beta_norm,orientation=orientation,result=result))
    return rows

if __name__=='__main__':
    rows=run();Path(__file__).with_name('results.json').write_text(json.dumps(rows,indent=2))
    for orientation in ('aligned','orthogonal'):
        for strength in (.02,.1,.4):
            subset=[r for r in rows if r['orientation']==orientation and r['strength']==strength]
            print(orientation,strength)
            for k in subset[0]['result']:
                vals=np.array([r['result'][k] for r in subset]); print(k,np.round(np.nanmedian(vals,axis=0),4))
    print('configs',len(rows),'replicates',len(rows)*2000)
