"""Ideal Gaussian median inference on continuous x in [-1,1]."""
import json
import numpy as np
from scipy.special import logsumexp, ndtri
from scipy.stats import binom
G=np.linspace(-4,4,129); A=.05; TRUE=np.array([.25,1.25]); BOX=np.array([[-2.,-3.],[2.,-3.],[2.,3.],[-2.,3.]])

def strategy():
    L=512; J=9; H=[np.ones(L)]
    for w in (2**j for j in range(1,J+1)):
        for i in range(0,L,w):
            h=np.zeros(L);h[i:i+w//2]=1;h[i+w//2:i+w]=-1;H.append(h)
    H=np.array(H);F=(np.arange(L)[None,:]<np.arange(1,2*len(G)+1)[:,None]).astype(float)
    R=(F@H.T)/np.sum(H*H,axis=1);rn=np.zeros(L);rn[0]=1
    assert np.allclose(R@H,F) and np.allclose(np.sum(H*H,axis=0),J+1)
    return F,R,rn,J

def hist(y,L):
    i=np.searchsorted(G,y,side='left');eq=(i<len(G))&(y==G[np.minimum(i,len(G)-1)])
    return np.bincount(2*i+eq,minlength=L)

def interval(low,high):
    # Consecutive singleton knots and open intervals; report hull.
    # Left overflow always satisfies the lower-rank condition; right overflow
    # always satisfies the upper-rank condition. Do not truncate the target.
    l=np.min(np.where(low[1:],np.repeat(G,2)[:-1,None],np.inf),axis=0)
    u=np.max(np.where(high[:-1],np.repeat(G,2)[1:,None],-np.inf),axis=0)
    return np.where(low[0],-np.inf,np.minimum(l,G[-1])),np.where(high[-1],np.inf,np.maximum(u,G[0]))

def exact(obs,N,alpha):
    k=binom.ppf(alpha/2,N,.5).astype(int);k-=binom.cdf(k,N,.5)>alpha/2
    return interval(obs>k,obs<N-k)

def private(obs,N,R,rn,nv,nom,alpha):
    ds=np.minimum(np.array([.5,1.,2.,4.])/np.sqrt(max(1,nom)),.49);pos=[];neg=[]
    for d in ds:
        w=np.log((.5+d)/(.5-d));v=np.log1p(-2*d)
        a=w*R+v*rn;b=-w*R+(w+v)*rn
        pos.append(w*obs+v*N-.5*nv*np.sum(a*a,axis=1)[:,None]);neg.append(-w*obs+(w+v)*N-.5*nv*np.sum(b*b,axis=1)[:,None])
    return interval(logsumexp(neg,axis=0)-np.log(len(ds))<np.log(2/alpha),logsumexp(pos,axis=0)-np.log(len(ds))<np.log(2/alpha))

def count_bound(obs,N,R,rn,nv,alpha):
    upper=np.maximum(0,N+ndtri(1-alpha/3)*np.sqrt(nv));center=obs-.5*N
    var=nv*np.sum((R-.5*rn)**2,axis=1)[:,None];bound=np.sqrt(2*np.log(3/alpha)*(upper/4+var))
    return interval(center>-bound,center<bound)

def clip(poly,a,b):
    if len(poly)==0:return poly
    out=[];prev=poly[-1];fp=a@prev-b
    for cur in poly:
        fc=a@cur-b
        if (fc<=1e-12)!=(fp<=1e-12):out.append(prev+(cur-prev)*fp/(fp-fc))
        if fc<=1e-12:out.append(cur)
        prev,fp=cur,fc
    return np.array(out).reshape(-1,2)

def region(lo,hi,edges,pilot):
    if np.any(lo>hi):return np.empty((0,2))
    polys=[]
    for sign in (-1,1):
        p=clip(BOX.copy(),np.array([0.,-sign]),-sign*pilot[1])
        for j,(xl,xu) in enumerate(edges):
            xmin,xmax=(xl,xu) if sign==1 else (xu,xl)
            a=np.array([1.,xmin]);p=clip(p,a,hi[j]+a@pilot) if np.isfinite(hi[j]) else p
            a=np.array([-1.,-xmax]);p=clip(p,a,-lo[j]+a@pilot) if np.isfinite(lo[j]) else p
            if len(p)==0:break
        if len(p):polys.append(p)
    return np.concatenate(polys) if polys else np.empty((0,2))

def covers(lo,hi,edges,pilot,design):
    if np.any(lo>hi):return False
    vertices=TRUE+np.array([[0,0]]) if design!='flat' else TRUE+np.array([[-1,0],[1,0],[0,-1],[0,1]])
    if design=='flat':
        delta=pilot[1]-TRUE[1]
        if abs(delta)<=1:
            vertices=np.vstack([vertices,[TRUE[0]-(1-abs(delta)),pilot[1]],[TRUE[0]+(1-abs(delta)),pilot[1]]])
    for beta in vertices:
        q=beta-pilot;v=q[0]+q[1]*edges
        if np.any(np.max(v,axis=1)<lo-1e-10) or np.any(np.min(v,axis=1)>hi+1e-10):return False
    return True

def sample(n,reps,design,rng):
    x=rng.uniform(-1,1,size=(n,reps));e=rng.normal(size=(n,reps))
    if design=='hetero':e*=.4+np.abs(x)
    elif design=='atom':e[rng.random(e.shape)<.4]=0
    elif design=='flat':e=rng.choice([-1.,1.],size=e.shape)
    return x,TRUE[0]+TRUE[1]*x+e

def private_pilot(x,y,rho,rng,nominal_n,steps=16):
    # sign score norm <=sqrt(2); nominal pilot n public.
    _,reps=x.shape;beta=np.zeros((reps,2));sd=np.sqrt(steps/rho)
    for _ in range(steps):
        a=np.where(y<beta[:,0]+x*beta[:,1],-1.,1.)
        s=np.stack([a.sum(0),(a*x).sum(0)],axis=1)+rng.normal(size=beta.shape)*sd
        beta+=s*np.array([.8,2.4])/nominal_n;beta=np.clip(beta,[-2,-3],[2,3])
    return beta

def run(reps=30):
    rng=np.random.default_rng(20261128);F,R,rn,J=strategy();L=F.shape[1];rows=[]
    for n in (400,2000):
        for design in ('normal','hetero','atom','flat'):
            x,y=sample(n,reps,design,rng);xp,yp=sample(n//2,reps,design,rng)
            for rho in (.1,1.):
                pilot=private_pilot(xp,yp,rho,rng,n//2)
                for partition in ('2','4','8','16','tails25','tails50'):
                    if partition.startswith('tails'):
                        gap=int(partition[5:])/100
                        edges=np.array([[-1,-gap],[gap,1]])
                    else:
                        e=np.linspace(-1,1,int(partition)+1);edges=np.column_stack([e[:-1],e[1:]])
                    m=len(edges);bins=np.full(x.shape,-1,dtype=int)
                    for j,(l,u) in enumerate(edges):bins[(x>=l)&(x<u)]=j
                    for ref,offset in [('raw',np.zeros_like(pilot)),('pilot',pilot)]:
                        resid=y-offset[:,0]-x*offset[:,1]; exacts=[];ev=[];cb=[]
                        for j in range(m):
                            counts=np.stack([hist(resid[bins[:,i]==j,i],L) for i in range(reps)],axis=1)
                            raw=F@counts;N=counts.sum(0);exacts.append(exact(raw,N,A/m))
                            nv=(J+1)/(2*rho);noise=rng.normal(size=(L,reps))*np.sqrt(nv)
                            obs=raw+R@noise;Nt=N+rn@noise
                            ev.append(private(obs,Nt,R,rn,nv,n/m,A/m));cb.append(count_bound(obs,Nt,R,rn,nv,A/m))
                        for method,bands in [('nonprivate',exacts),('evalue',ev),('count_bound',cb)]:
                            lo,hi=np.array(bands).transpose(1,0,2);widths=[];cover=[];empty=0
                            for i in range(reps):
                                p=region(lo[:,i],hi[:,i],edges,offset[i]);empty+=not len(p)
                                widths.append(np.ptp(p,axis=0) if len(p) else [0,0]);cover.append(covers(lo[:,i],hi[:,i],edges,offset[i],design))
                            rows.append(dict(n=n,design=design,rho=rho,partition=partition,bins=m,reference=ref,method=method,coverage=float(np.mean(cover)),width=np.mean(widths,axis=0).tolist(),empty=empty/reps,pilot_mse=float(np.mean((pilot-TRUE)**2))))
    return dict(reps=reps,rows=rows)

if __name__=='__main__':print(json.dumps(run(),indent=2))
