"""Ideal Gaussian fixed-pilot study: shared exact grid versus adaptive local release."""
import json
import numpy as np


def encoding(grid):
    # Ordered slots: negative overflow, negative finite cells reversed,
    # positive finite cells, positive overflow. Each finite cell has 3 slots.
    edges = np.r_[0., grid]
    k = len(grid)
    l = 2 * (3*k+1)
    L = 2**int(np.ceil(np.log2(l)))
    score = np.zeros((k,L)); bread = score.copy(); meat = score.copy()
    for j,c in enumerate(grid):
        for i in range(k):
            u,v = edges[i:i+2]
            p,q = min(u/c,1), min(v/c,1)
            for sign,ids in [(-1,np.arange(1+3*(k-1-i),4+3*(k-1-i))[::-1]),(1,np.arange(1+3*k+3*i,4+3*k+3*i))]:
                score[j,ids] = sign*np.array([p,(p+q)/2,q])
                meat[j,ids] = [p*p,p*q,q*q]
                bread[j,ids] = float(v<=c)
        score[j,0],score[j,l-1]=-1,1
        meat[j,[0,l-1]]=1
    root=np.r_[np.ones(l),np.zeros(L-l)]
    H=[np.ones(L)]
    for w in [2**i for i in range(1,int(np.log2(L))+1)]:
        for i in range(0,L,w):
            z=np.zeros(L);z[i:i+w//2]=1;z[i+w//2:i+w]=-1;H.append(z)
    H=np.array(H)
    W=np.vstack([score,bread,meat,root])
    R=(W@H.T)/np.sum(H*H,axis=1)
    assert np.allclose(R@H,W)
    return W,H,R,l


def symcoords(x):
    d=x.shape[1]; i,j=np.triu_indices(d)
    return x[:,i]*x[:,j]*np.where(i==j,1,np.sqrt(2))


def unsym(v,d):
    i,j=np.triu_indices(d); a=np.zeros(v.shape[:-1]+(d,d));a[...,i,j]=v/np.where(i==j,1,np.sqrt(2));a[...,j,i]=a[...,i,j];return a


def summaries(x,r,grid,L):
    k=len(grid);m=symcoords(x); a=np.abs(r); b=np.searchsorted(grid,a,side='right');out=np.zeros((L,m.shape[1])); finite=b<k
    edges=np.r_[0,grid]; i=b[finite]; t=(a[finite]-edges[i])/(edges[i+1]-edges[i]); pos=r[finite]>=0
    ids=np.where(pos,1+3*k+3*i,1+3*(k-1-i))
    for j,w in enumerate([(1-t)**2,2*t*(1-t),t*t]):
        np.add.at(out,ids+np.where(pos,j,2-j),m[finite]*w[:,None])
    np.add.at(out,np.where(r[~finite]>=0,6*k+1,0),m[~finite]);return out


def choose(count,total,grid):
    # Gaussian-calibrated 1.345 * median(|r|)/Phi^-1(.75), snapped to grid.
    # First crossing of noisy cumulative counts (no raw n).
    idx=np.flatnonzero(count>=max(total,1)/2)
    med=grid[idx[0]] if len(idx) else grid[-1]
    return int(np.argmin(np.abs(grid-1.345*med/.67448975)))


def step(beta,s,g,c,n):
    d=len(beta);e,V=np.linalg.eigh(g);z=c*V@((V.T@s)/np.maximum(e,.03*n/d));return beta+z*min(1.,1/max(np.linalg.norm(z),1e-30))


def run(reps=40):
    rng=np.random.default_rng(20261128);rows=[];noise=[]
    for k in (7,31,127):
        grid=np.geomspace(.25,4,k);W,H,R,l=encoding(grid);L=H.shape[1];J=int(np.log2(L));
        noise.append(dict(k=k,slots=L,cell=np.mean(np.sum(W[:k]**2,axis=1))/2,haar=(J+1)*np.mean(np.sum(R[:k]**2,axis=1))/2))
        for n in (500,2000):
            for d in (4,16):
                for design in ('normal','heavy','contam'):
                    vals={key:[] for key in ('pilot','oracle','cell','haar','adaptive')}
                    for _ in range(reps):
                        u=rng.normal(size=(n,d-1));u/=np.linalg.norm(u,axis=1)[:,None];x=np.column_stack([np.ones(n),u])/np.sqrt(2);truth=np.ones(d);beta=truth.copy();beta[1]+=.4
                        err=rng.normal(size=n) if design!='heavy' else rng.standard_t(2,size=n)
                        if design=='contam':err+=12*(rng.random(n)<.1)
                        y=x@truth+err;r=y-x@beta;Q=summaries(x,r,grid,L); exact=W@Q;m=Q.shape[1]
                        # Exact grid reconstruction check including score, bread and meat.
                        a=np.clip(r[:,None]/grid,-1,1);b=np.abs(r[:,None])<grid
                        ex=unsym(exact,d)
                        assert np.allclose(np.sqrt(2)*ex[:k,0,:],a.T@x)
                        assert np.allclose(2*ex[k:2*k,0,0],b.sum(axis=0))
                        assert np.allclose(ex[2*k:3*k],np.einsum('nk,ni,nj->kij',a*a,x,x))
                        oracle_j=choose(2*ex[k:2*k,0,0],2*ex[-1,0,0],grid)
                        def record(key,j,s,g,meat):
                            fit=step(beta,s,g,grid[j],n); v=np.mean((fit-truth)**2); berr=np.linalg.norm(g-ex[k+j]);merr=np.linalg.norm(meat-ex[2*k+j]);vals[key].append([v,abs(np.log(grid[j]/grid[oracle_j])),berr**2,merr**2])
                        vals['pilot'].append([np.mean((beta-truth)**2),0,0,0]);record('oracle',oracle_j,np.sqrt(2)*ex[oracle_j,0,:],ex[k+oracle_j],ex[2*k+oracle_j]);
                        for key,pert in [('cell',W@rng.normal(size=(L,m))/np.sqrt(2)),('haar',R@rng.normal(size=(L,m))*np.sqrt((J+1)/2))]:
                            obs=unsym(exact+pert,d);j=choose(2*obs[k:2*k,0,0],2*obs[-1,0,0],grid);record(key,j,np.sqrt(2)*obs[j,0,:],obs[k+j],obs[2*k+j])
                        # Dedicated scalar scale histogram rho=.2, then exact local score/bread/meat rho=.8.
                        counts=np.bincount(np.searchsorted(grid,np.abs(r),side='right'),minlength=k+1)+rng.normal(size=k+1)/np.sqrt(.4)
                        j=choose(np.cumsum(counts)[:-1],counts.sum(),grid)
                        s=np.sqrt(2)*ex[j,0,:]+rng.normal(size=d)/np.sqrt(.8)
                        P=.5*np.array([[1,-.5],[-.5,1]]);Z=np.linalg.cholesky(np.linalg.inv(1.6*P))@rng.normal(size=(2,m));g,meat=ex[[k+j,2*k+j]]+unsym(Z,d);record('adaptive',j,s,g,meat)
                    rows.append(dict(k=k,n=n,d=d,design=design,metrics={key:np.mean(v,axis=0).tolist() for key,v in vals.items()}))
    return dict(noise=noise,rows=rows)


if __name__=='__main__':
    print(json.dumps(run(),indent=2))
