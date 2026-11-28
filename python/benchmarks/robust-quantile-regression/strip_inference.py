"""Ideal Gaussian, public parameter grid, iid rows with private count."""
import json
import numpy as np
from scipy.special import logsumexp
TRUE=np.array([.25,1.25]); ETA=.1


def haar(grid):
    L=2**int(np.ceil(np.log2(2*len(grid)+1))); J=int(np.log2(L)); H=[]
    for w in (2**j for j in range(1,J+1)):
        for i in range(0,L,w):
            h=np.zeros(L); h[i:i+w//2]=1; h[i+w//2:i+w]=-1; H.append(h)
    H=np.array(H); F=(np.arange(L)[None,:]<np.arange(1,2*len(grid)+1)[:,None]).astype(float)
    R=(F@H.T)/np.sum(H*H,axis=1); q=F.mean(1)-.5
    assert np.allclose(R@H+F.mean(1)[:,None],F)
    assert np.allclose(np.sum(H*H,axis=0),J)
    return F,R,q,J


def hist(y,grid,L):
    i=np.searchsorted(grid,y,side='left'); eq=(i<len(grid))&(y==grid[np.minimum(i,len(grid)-1)])
    return np.bincount(2*i+eq,minlength=L)


def logbet(Z,N,var,coef,countvar,nom):
    out=[]
    for d in np.minimum(np.array([.5,1.,2.,4.])/np.sqrt(nom),.49):
        w=np.log((.5+d)/(.5-d)); c=.5*np.log1p(-4*d*d)
        correction=.5*(w*w*var+countvar*np.sum((w*coef+c)**2,axis=-1))
        out.append(w*Z+c*N-correction[...,None])
    return logsumexp(out,axis=0)-np.log(len(out))


def select(k,g,A):
    out=[]
    for s in (0,1):
        ix=np.arange(A)*2+(3 if s else 0)
        sl=slice(1,None) if bool(s)==bool(g) else slice(None,-1)
        out.append((1 if s==0 else -1)*k[ix,sl])
    return np.array(out)


def prepare(x,y,a,b):
    F,R,q,J=haar(a); L=F.shape[1]; reps=x.shape[1]; raw=[]; ns=[]; histograms=[]
    for g in (0,1):
        counts=np.zeros((len(b),L,reps)); N=np.zeros(reps)
        for r in range(reps):
            mask=(x[:,r]>=0)==bool(g); xx=x[mask,r]; yy=y[mask,r]; N[r]=len(xx)
            for j,bj in enumerate(b): counts[j,:,r]=hist(yy-bj*xx,a,L)
        k=np.einsum('il,jlr->ijr',F,counts)-N/2
        z=select(k,g,len(a)-1)
        # Check exact corner envelopes on original rows, including ties.
        for i,j in [(0,0),(len(a)//2,len(b)//2),(len(a)-2,len(b)-2)]:
            for r in range(min(3,reps)):
                mask=(x[:,r]>=0)==bool(g); xx=x[mask,r]; yy=y[mask,r]
                # Evaluate comparisons in the same residual coordinates as the histogram.
                l=a[i]; u=a[i+1]; bl=b[j if g else j+1]; bu=b[j+1 if g else j]
                assert z[0,i,j,r]==np.sum(yy-bl*xx<l)-N[r]/2
                assert z[1,i,j,r]==N[r]/2-np.sum(yy-bu*xx<=u)
        raw.append(z); ns.append(N); histograms.append(counts)
    return np.array(raw),np.array(ns),(F,R,q,J)


def release(raw,ns,design,b,rho,rng,method):
    F,R,q,J=design; A,B=raw.shape[2:4]; reps=raw.shape[-1]
    cv=0 if rho==0 else 1/(2*rho*ETA); nt=ns+rng.normal(size=ns.shape)*np.sqrt(cv)
    if method=='direct':
        rv=0 if rho==0 else A*B/2/(2*rho*(1-ETA))
        return raw+rng.normal(size=raw.shape)*np.sqrt(rv),nt,np.full(raw.shape[:-1],rv),np.zeros(raw.shape[:-1]),cv
    rv=len(b)*J/(2*rho*(1-ETA)); obs=np.empty_like(raw); var=np.empty(raw.shape[:-1]); coef=np.empty_like(var)
    for g in (0,1):
        z=rng.normal(size=(len(b),R.shape[1],reps))*np.sqrt(rv)
        noise=np.einsum('il,jlr->ijr',R,z)+q[:,None,None]*(nt[g]-ns[g])
        obs[g]=raw[g]+select(noise,g,A); vv=rv*np.sum(R*R,axis=1)
        for s in (0,1):
            ix=np.arange(A)*2+(3 if s else 0); var[g,s]=vv[ix,None]; coef[g,s]=(1 if s==0 else -1)*q[ix,None]
    return obs,nt,var,coef,cv


def accept(obs,nt,var,coef,cv,nom,alpha,mode):
    e=[]
    if mode=='group':
        for g in (0,1):
            for s in (0,1): e.append(logbet(obs[g,s],nt[g],var[g,s],coef[g,s,...,None],cv,nom/2))
    else:
        for s,t in [(0,0),(1,1),(1,0),(0,1)]:
            e.append(logbet(obs[0,s]+obs[1,t],nt.sum(0),var[0,s]+var[1,t],np.stack([coef[0,s],coef[1,t]],axis=-1),cv,nom))
    return np.max(e,axis=0)<np.log(4/alpha)


def summarize(ok,a,b,design):
    cover=[]; width=[]; empty=[]; point=[]
    vertices=TRUE+np.array([[-1,0],[1,0],[0,-1],[0,1]]) if design=='flat' else TRUE[None,:]
    for r in range(ok.shape[-1]):
        i,j=np.where(ok[:,:,r]); empty.append(not len(i))
        if not len(i): width.append([0,0]); cover.append(False); point.append(False); continue
        low=np.array([a[i.min()],b[j.min()]]); high=np.array([a[i.max()+1],b[j.max()+1]])
        width.append(high-low); cover.append(np.all((vertices>=low-1e-12)&(vertices<=high+1e-12)))
        point.append(all(np.any(ok[:,:,r]&((a[:-1]<=v[0]+1e-12)&(a[1:]>=v[0]-1e-12))[:,None]&((b[:-1]<=v[1]+1e-12)&(b[1:]>=v[1]-1e-12))[None,:]) for v in vertices))
    return dict(hull_coverage=float(np.mean(cover)),vertex_cell_coverage=float(np.mean(point)),width=np.mean(width,axis=0).tolist(),empty=float(np.mean(empty)))


def coarse(x,y,a,b,rho,rng,nom,alpha):
    grid=np.linspace(-5,5,161); F,R,q,J=haar(grid); L=F.shape[1]; reps=x.shape[1]; cv=(J+1)/(2*rho); e=[]
    for xl,xu in [(-1,-.5),(.5,1)]:
        counts=np.stack([hist(y[(x[:,r]>=xl)&(x[:,r]<=xu),r],grid,L) for r in range(reps)],axis=1); N=counts.sum(0)
        nt=N+rng.normal(size=reps)*np.sqrt(cv); rank=F@counts-N/2+R@(rng.normal(size=(L-1,reps))*np.sqrt(cv))+q[:,None]*(nt-N)
        vals=np.stack([av[:,None]+bv[None,:]*xx for av in (a[:-1],a[1:]) for bv in (b[:-1],b[1:]) for xx in (xl,xu)])
        for s,t in [(0,vals.min(0)),(1,vals.max(0))]:
            idx=np.searchsorted(grid,t,side='right')-1 if s==0 else np.searchsorted(grid,t,side='left'); valid=(idx>=0)&(idx<len(grid)); ix=2*np.clip(idx,0,len(grid)-1)+s; sgn=1 if s==0 else -1
            val=logbet(sgn*rank[ix],nt,cv*np.sum(R[ix]**2,axis=-1),sgn*q[ix,...,None],cv,nom/4); e.append(np.where(valid[...,None],val,-np.inf))
    return np.max(e,axis=0)<np.log(4/alpha)


def run(reps=100):
    rng=np.random.default_rng(20261128); rows=[]; noise=[]
    for K in (20,40):
        a=np.linspace(-2,2,K+1); b=np.linspace(-3,3,K+1); F,R,q,J=haar(a)
        noise.append(dict(K=K,direct_rank_sensitivity2=K*K/2,ordered_rank_sensitivity2=len(b)*J,mean_contrast_var_ratio=float(len(b)*J*np.mean(np.sum(R*R,axis=1))/(K*K/2))))
        for n in (500,2000):
            for design in ('normal','hetero','atom','flat'):
                x=rng.uniform(-1,1,size=(n,reps)); err=rng.normal(size=x.shape)
                if design=='hetero': err*=.4+np.abs(x)
                elif design=='atom': err[rng.random(x.shape)<.4]=0
                elif design=='flat': err=rng.choice([-1.,1.],size=x.shape)
                y=TRUE[0]+TRUE[1]*x+err; alpha=.05/4
                raw,ns,info=prepare(x,y,a,b)
                D=release(raw,ns,info,b,0,rng,'direct')
                rows.append(dict(K=K,n=n,design=design,rho=0,method='nonprivate',**summarize(accept(*D,n,alpha,'pooled'),a,b,design)))
                for rho in (.1,1.):
                    D=release(raw,ns,info,b,rho,rng,'direct'); O=release(raw,ns,info,b,rho,rng,'ordered')
                    for name,data,mode in [('direct',D,'pooled'),('ordered',O,'pooled'),('ordered_group',O,'group')]:
                        rows.append(dict(K=K,n=n,design=design,rho=rho,method=name,**summarize(accept(*data,n,alpha,mode),a,b,design)))
                    rows.append(dict(K=K,n=n,design=design,rho=rho,method='coarse',**summarize(coarse(x,y,a,b,rho,rng,n,alpha),a,b,design)))
    return dict(reps=reps,noise=noise,rows=rows)

if __name__=='__main__': print(json.dumps(run(),indent=2))
