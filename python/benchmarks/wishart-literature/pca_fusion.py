"""Compare linear fusion of already-private Wishart PCA trace/count observations."""
import itertools, json
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from shared_refinements import wishart, rotation


def metrics(x,g,s,n,mean):
    N,d=x.shape; n=max(3,round(n)); e=np.clip(np.trace(g),0,n)
    mu=s/n if mean else np.zeros(d); norm=np.linalg.norm(mu)
    if norm>np.sqrt(e/n): mu*=np.sqrt(e/n)/norm
    l,v=np.linalg.eigh(g-n*np.outer(mu,mu)); l=np.maximum(l,0); cap=max(0,e-n*mu@mu)
    if l.sum()>cap: l=np.maximum(l-np.max((np.cumsum(l[::-1])-cap)/np.arange(1,d+1)),0)
    k=min(3,d); p=v[:,-k:]@v[:,-k:].T
    tm=x.mean(0) if mean else np.zeros(d); xc=x-tm; cov=xc.T@xc/(N-1); tl,tv=np.linalg.eigh(cov); tp=tv[:,-k:]@tv[:,-k:].T
    return np.array([np.mean(np.sum(((x-mu)@p+mu-((x-tm)@tp+tm))**2,axis=1)),np.linalg.norm((v*l/(n-1))@v.T-cov,'fro'),abs(l.sum()/(n-1)-tl.sum()),np.linalg.norm(mu-tm)**2,(n-N)**2,(e-np.trace(x.T@x))**2])


def fuse(t,D,c,vt,vd,vc):
    if c is None: return t,t+D
    r=(c-t-D)/(vt+vd+vc)
    return t+vt*r,c-vc*r


def main():
    r=np.random.default_rng(20261128); groups=defaultdict(lambda:defaultdict(list)); evaluations=0
    for d,n,eps,spike,energy,mean,trial in itertools.product((2,4,8,16,32,64),(128,1024),(.25,1.,4.),(False,True),(.35,.8),(False,True),range(16)):
        w=np.geomspace(1,.03,d) if spike else np.ones(d); x=(r.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rotation(r,d).T
        x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True)); G=x.T@x; E=np.trace(G); S=x.sum(0); z=wishart(r,d+mean); ell=r.laplace(); s0=20/eps; prob=-np.expm1(-1/s0); C=n+int(r.geometric(prob)-r.geometric(prob)); V=2*np.exp(-1/s0)/prob**2; K=1+.25*mean
        for method,b in [('baseline',K/(.95*eps)),('fusion',K/(.95*eps)),('no_separate',K/eps)]:
            g=G+b*z[:d,:d]; t=np.trace(g); D=n-E+b*ell; vd=2*b*b; vt=d*(d+mean+1)*b*b
            if method=='baseline': count=C; e=C-D
            else:
                count=C if method=='fusion' else None; vc=V if method=='fusion' else 0.
                if mean:
                    cmat=n+4*b*z[-1,-1]; vmat=16*(d+2)*b*b
                    if count is None: count,vc=cmat,vmat
                    else: count,vc=(vmat*count+vc*cmat)/(vc+vmat),vc*vmat/(vc+vmat)
                e,count=fuse(t,D,count,vt,vd,vc)
            g+=np.eye(d)*(max(0,e)-t)/d
            sums=S+2*b*z[:d,d] if mean else None
            groups[(d,n,eps,spike,energy,mean)][method].append(metrics(x,g,sums,count,mean)); evaluations+=1
    out={}; names=['affine','covariance','trace','mean_squared','count_squared','energy_squared']
    for mean in (False,True):
        out[str(mean)]={}
        for method in ('fusion','no_separate'):
            rows=[]; bydim=defaultdict(list)
            for key,v in groups.items():
                if key[-1]!=mean: continue
                base=np.mean(v['baseline'],axis=0); a=np.mean(v[method],axis=0); ratio=np.divide(a,base,out=np.full_like(a,np.nan),where=base>1e-20); rows.append(ratio); bydim[key[0]].append(ratio)
            out[str(mean)][method]={m:{'median':float(np.nanmedian(z)), 'p90':float(np.nanquantile(z,.9)),'wins':int(np.sum(z<1-1e-10)), 'configs':int(np.isfinite(z).sum()), 'by_dimension':{str(d):float(np.nanmedian(np.array(v)[:,j])) for d,v in bydim.items()}} for j,(m,z) in enumerate(zip(names,np.array(rows).T)) if mean or m!='mean_squared'}
    result=dict(evaluations=evaluations,summary=out); Path(__file__).with_name('pca-fusion-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1): main()
