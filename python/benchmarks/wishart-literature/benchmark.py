"""Idealized synthetic utility benchmarks; never use on private data."""
import itertools
import json
import math
import time
from pathlib import Path
import numpy as np
from numba import njit
from threadpoolctl import threadpool_limits

@njit
def logp(x,i,v,full):
    if full and v < 0: return -np.inf
    p=-abs(v)
    for j in range(len(x)):
        if j!=i:
            gap=abs(v-x[j])
            if gap==0: return -np.inf
            p+=np.log(gap)
            if full: p+=np.log(v+x[j])
    return p

@njit
def chain(d,seed,full):
    np.random.seed(seed)
    x=np.linspace(.1,2*d,d) if full else np.linspace(-d,d,d)
    x*=np.exp(np.random.normal(0,.5)); out=np.empty((64,d))
    for t in range(800+64*30):
        for i in np.random.permutation(d):
            v=x[i]; h=logp(x,i,v,full)-np.random.exponential()
            lo=x[i-1] if i else (0. if full else v-1)
            hi=x[i+1] if i<d-1 else v+1
            if i==0 and not full:
                while logp(x,i,lo,full)>h: lo=v+2*(lo-v)
            if i==d-1:
                while logp(x,i,hi,full)>h: hi=v+2*(hi-v)
            while True:
                z=np.random.uniform(lo,hi)
                if logp(x,i,z,full)>=h:
                    x[i]=z; break
                if z<v: lo=z
                else: hi=z
        if t>=800 and (t-800)%30==0: out[(t-800)//30]=x
    return out

def haar(r,d):
    q,t=np.linalg.qr(r.normal(size=(d,d))); return q*np.sign(np.diag(t))

def rhat(x):
    x=np.concatenate(np.split(x,2,axis=1)); n=x.shape[1]
    return float(np.sqrt((n-1)/n+x.mean(1).var(ddof=1)/x.var(1,ddof=1).mean()))

def bank(r,d,full=False):
    a=np.stack([chain(d,int(r.integers(2**31)),full) for _ in range(8)])
    radius=np.abs(a).sum(-1); diag=dict(d=d,full=full,radius_ratio=float(radius.mean()/(d*d if full else d*(d+1)/2)),rhat=[rhat(v) for v in (radius,np.abs(a).max(-1),np.linalg.norm(a,axis=-1),a.sum(-1))])
    zs=[]
    for v in a.reshape(-1,d):
        q=haar(r,d); z=(q*v)@(haar(r,d) if full else q).T; zs.append(z if full else (z+z.T)/2)
    return np.array(zs),diag

def wishart(r,d):
    u,v=r.normal(size=(2,d,d+1)); z=u@v.T; return (z+z.T)/2

def sym(r,d,lap=False):
    i,j=np.triu_indices(d); v=(r.laplace if lap else r.normal)(size=len(i)); v[i!=j]/=np.sqrt(2)
    z=np.zeros((d,d)); z[i,j]=z[j,i]=v; return z

def project(g,e):
    l,u=np.linalg.eigh(g); p=np.maximum(l,0)
    if p.sum()>e: p=np.maximum(p-np.max((np.cumsum(p[::-1])-e)/np.arange(1,len(p)+1)),0)
    return p,u

def sensitivity(d,f,a,b=0.,c=0.,e=0.,h=1.,deficit=0.,count=0.):
    if not f: return math.hypot(e,count,max(deficit,math.hypot(a*math.sqrt(1+(h*h-1)/d),b,c)))
    A,B,C=a*a,b*b,c*c
    def mx(w): return 2*(w-A) if w>=2*A else w*w/(2*A)
    return math.sqrt(2*(A+B+C)+max(mx(B+C),4*e*e+mx(abs(B-C))))

def geometric(r,s):
    p=-np.expm1(-1/s); return int(r.geometric(p)-r.geometric(p))

def moments(r,x,f,m,B,method,noise):
    n,d=x.shape; g=x.T@x; s=x.sum(0); e=np.trace(g); k=2 if f else 1
    if method in ('wishart','nuclear_swap'):
        b=k*(1+.25*m)/(B*(1 if f else .95)); z=b*noise(d+int(m)); count=n if f else n+geometric(r,k/(.05*B))
        t=e+r.laplace(scale=b) if f else count-(n-e+r.laplace(scale=b))
        g+=z[:d,:d]; g+=np.eye(d)*(max(0,t)-np.trace(g))/d
        return s+2*z[:d,d] if m else np.zeros(d),g,count
    if method=='gaussian':
        gu=np.sqrt(2) if f else 1; su=k; K=(1+int(m))/.95
        h=np.sqrt(d+1) if f else np.sqrt(1+d*(K-1-int(m))); df=0 if f else np.sqrt(K)
        sd=sensitivity(d,f,1/gu,b=1/su if m else 0,h=h,deficit=df)/np.sqrt(2*B)
        z=sym(r,d)*sd; t=e+np.trace(z)*gu/h
        if not f: t=max(0,t); count=round(t+max(0,n-e+r.normal(scale=sd/df)))
        else: count=n
        g+=z*gu; g+=np.eye(d)*(t-np.trace(g))/d
        return s+r.normal(scale=sd*su,size=d) if m else np.zeros(d),g,count
    # Split Analyze Gauss / entrywise Laplace, common reconstruction.
    reserve=0 if f else .05; gb=B*(1-reserve)/(2 if m else 1); gu=np.sqrt(2) if f else 1
    if method=='analyze_gauss':
        g+=sym(r,d)*gu/np.sqrt(2*gb); s+=r.normal(scale=k/np.sqrt(2*gb),size=d) if m else 0
        count=n if f else round(n+r.normal(scale=1/np.sqrt(2*B*reserve)))
    else:
        g+=sym(r,d,True)*np.sqrt(d*(d+1)/2)*gu/gb; s+=r.laplace(scale=k*np.sqrt(d)/gb,size=d) if m else 0
        count=n if f else n+geometric(r,1/(B*reserve))
    return s if m else np.zeros(d),g,count

def pca(r,x,f,m,B,method,noise):
    s,g,n=moments(r,x,f,m,B,method,noise); n=max(3,n); d=x.shape[1]; e=np.clip(np.trace(g),0,n)
    mu=s/n; norm=np.linalg.norm(mu); lim=np.sqrt(e/n)
    if norm>lim: mu*=lim/norm
    l,u=project(g-n*np.outer(mu,mu),max(0,e-n*mu@mu)); p=u[:,-3:]@u[:,-3:].T
    tm=x.mean(0) if m else np.zeros(d); xc=x-tm; cov=xc.T@xc/(len(x)-1); tl,tu=np.linalg.eigh(cov); tp=tu[:,-3:]@tu[:,-3:].T
    return [np.mean(np.sum(((x-mu)@p+mu-((x-tm)@tp+tm))**2,1)),np.linalg.norm(p-tp,'fro'),np.linalg.norm(mu-tm),np.linalg.norm((u*l/(n-1))@u.T-cov,'fro'),abs(l.sum()/(n-1)-tl.sum()),np.linalg.norm(l/(n-1)-tl),abs(n-len(x))]

def gf(d,s,p=.05): return s*min(np.sqrt(2*d)+np.sqrt(-2*np.log(p)),np.sqrt((d+1)*np.log(d/p)))
def wf(d,q,restore):
    t=np.sqrt(2*np.log(80)); m=d+2
    return q*((np.sqrt(m)+np.sqrt(d)+t)**2-max(0,np.sqrt(m)-np.sqrt(d)-t)**2)*(2/np.sqrt(3) if restore else 1)
def solve(g,c,f):
    l,u=np.linalg.eigh(g); return u@((u.T@c)/np.maximum(l,f))

def regression(r,x,y,f,m,B,method,noise,lap_floor):
    n,d=x.shape; k=2 if f else 1; X=np.column_stack((x,np.ones(n))) if m else x; p=X.shape[1]; g=X.T@X; c=X.T@y
    if method in ('wishart','nuclear_swap','wishart_empirical','nuclear_empirical'):
        Z=np.column_stack((x,np.full(n,.5),.75*y)) if m else np.column_stack((x,.75*y)); b=k*(1+.75**2+.25*m)/B
        a=Z.T@Z+b*noise(p+1); g=a[:p,:p].copy(); c=a[:p,p]/.75
        if f and m: g[-1,-1]=n*.25
        floor=b*lap_floor[p,f and m,method] if method.endswith("_empirical") else wf(p,b/2,f and m)
        theta=solve(g,c,floor)
        if m: theta[-1]*=.5
        return theta
    R=np.sqrt(1+int(m)); gu=R**2*(np.sqrt(2) if f else 1); cu=k*R
    if method=='gaussian':
        delta=sensitivity(d,f,1/gu,b=np.sqrt(2)/gu if m else 0,c=1/cu,e=1/cu if m else 0,count=1/gu if m and not f else 0)
        sd=delta/np.sqrt(2*B); g+=sym(r,p)*sd*gu; c+=r.normal(scale=sd*cu,size=p)
        if f and m: g[-1,-1]=n
        return solve(g,c,gf(p,sd*gu))
    if method=='laplace':
        sd=(np.sqrt(p*(p+1)/2)+np.sqrt(p))/B; g+=sym(r,p,True)*sd*gu; c+=r.laplace(scale=sd*cu,size=p)
        if f and m: g[-1,-1]=n
        return solve(g,c,sd*gu*lap_floor[p,f and m])
    # AdaSSP-style three equal rho allocations, adapted to svec Gaussian noise.
    sd=1/np.sqrt(2*B/3); lower=max(0,np.linalg.eigvalsh(g)[0]+r.normal(scale=R**2*sd)-R**2*sd*np.sqrt(2*np.log(40)))
    ridge=max(0,gf(p,sd*gu,.025)-lower); g+=sym(r,p)*sd*gu; c+=r.normal(scale=sd*cu,size=p)
    return np.linalg.solve(g+ridge*np.eye(p),c)

def main():
    r=np.random.default_rng(20261128); dims=[4,8,16,32,64]; banks={}; diagnostics=[]; raw=[]; noise_raw=[]; cov_raw=[]; floors={}
    chain(2,1,False) # JIT warmup
    for d in sorted({d+i for d in dims for i in (0,1,2)}):
        banks[d],diag=bank(r,d); diagnostics.append(diag); print(diag,flush=True)
        for restore in (False,True):
            norms=[]
            for _ in range(512):
                z=sym(r,d,True)
                if restore: z[-1,-1]=0
                norms.append(np.linalg.norm(z,2))
            floors[d,restore]=np.quantile(norms,.95)
            # Independent public simulations for the alternate regression floors.
    for p in sorted(banks):
        if p+1 not in banks: continue
        for restore in (False,True):
            for method in ('wishart_empirical','nuclear_empirical'):
                samples=(wishart(r,p+1) for _ in range(512)) if method=='wishart_empirical' else banks[p+1][:256]
                norms=[]
                for z in samples:
                    z=z[:p,:p].copy()
                    if restore: z[-1,-1]=0
                    norms.append(np.linalg.norm(z,2))
                floors[p,restore,method]=np.quantile(norms,.95)
    for d in dims:
        full,diag=bank(r,d,True); diagnostics.append(diag); print(diag,flush=True)
        for trial in range(256):
            z=full[trial]
            for name,z in [('wishart',wishart(r,d)),('nuclear_symmetric',banks[d][trial]),('nuclear_full',z),('nuclear_full_symmetrized',(z+z.T)/2)]:
                noise_raw.append([d,trial,name,np.linalg.norm(z,2)/d,np.linalg.norm(z,'fro')/d**1.5])
        for n,B,spike,trial in itertools.product((256,2048),(.25,1.,4.),(False,True),range(16)):
            w=np.geomspace(1,.03,d) if spike else np.ones(d); x=(r.normal(size=(n,d))*np.sqrt(w/w.sum())*.65+.25*np.eye(d)[0])@haar(r,d).T; x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
            beta=r.normal(size=d); beta/=np.linalg.norm(beta); y=np.clip(x@beta+.2+r.normal(scale=.1,size=n),-1,1)
            # Published nuclear-ball projection, using full square noise and SVD.
            G=x.T@x; Z=G+4/B*full[r.integers(len(full))]; u,s,v=np.linalg.svd(Z,full_matrices=False); cap=max(0,2*np.trace(G)+r.laplace(scale=10/B))
            if s.sum()>cap: s=np.maximum(s-np.max((np.cumsum(s)-cap)/np.arange(1,d+1)),0)
            C=(u*s)@v; C=(C+C.T)/2; cov_raw.append([d,n,B,spike,trial,np.linalg.norm(C-G,'fro')/n])
            for f,m in itertools.product((False,True),repeat=2):
                X=np.column_stack((x,np.ones(n))) if m else x; oracle=np.linalg.lstsq(X,y,rcond=None)[0]
                for task,methods in [('pca',('wishart','nuclear_swap','laplace','gaussian','analyze_gauss')),('regression',('wishart','nuclear_swap','wishart_empirical','nuclear_empirical','laplace','gaussian','adassp'))]:
                    for method in methods:
                        noise=lambda p: banks[p][r.integers(256,len(banks[p]))] if method.startswith('nuclear') else wishart(r,p)
                        start=time.perf_counter()
                        if task=='pca': loss=pca(r,x,f,m,B,method,noise)
                        else: loss=[np.mean((X@(regression(r,x,y,f,m,B,method,noise,floors)-oracle))**2)]
                        raw.append([task,d,n,B,spike,trial,f,m,method,loss,time.perf_counter()-start])
        print('completed',d,flush=True)
    Path('results.json').write_text(json.dumps(dict(raw=raw,noise=noise_raw,diagnostics=diagnostics,covariance_paper=cov_raw),separators=(',',':')))

if __name__=='__main__':
    with threadpool_limits(limits=1): main()
