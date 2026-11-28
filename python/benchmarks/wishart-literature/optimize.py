"""Paired offline moment-strategy search. Synthetic data only; not DP code."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
def fuse(t,D,c,vt,vd,vc):
    if c is None: return t,t+D
    r=(c-t-D)/(vt+vd+vc)
    return t+vt*r,c-vc*r


def rotation(r,d):
    q,t=np.linalg.qr(r.normal(size=(d,d))); return q*np.sign(np.diag(t))


def wishart(r,d):
    u,v=r.normal(size=(2,d,d+1)); w=u@v.T; return (w+w.T)/2


def gf(p,s):
    return s*min(math.sqrt(2*p)+math.sqrt(-2*math.log(.05)),math.sqrt((p+1)*math.log(p/.05)))


def solve(g,c,f):
    l,u=np.linalg.eigh(g); return u@((u.T@c)/np.maximum(l,f))


def sensitivity(a,b,c,e):
    A,B,C=a*a,b*b,c*c
    def mx(w): return 2*(w-A) if w>=2*A else w*w/(2*A)
    return math.sqrt(2*(A+B+C)+max(mx(B+C),4*e*e+mx(abs(B-C))))


def truth(x,mean):
    n,d=x.shape; G=x.T@x; S=x.sum(0); mu=S/n if mean else np.zeros(d)
    cov=(G-n*np.outer(mu,mu))/(n-1); l,u=np.linalg.eigh(cov); k=min(3,d)
    return n,d,G,S,mu,cov,l,u[:,-k:]@u[:,-k:].T,mean


def metrics(truth,g,s,N):
    n,d,G,S,mu0,cov,l0,P0,mean=truth
    N=max(3,round(N)); e=np.clip(np.trace(g),0,N)
    mu=s/N if mean else np.zeros(d); norm=np.linalg.norm(mu)
    if norm>math.sqrt(e/N): mu*=math.sqrt(e/N)/norm
    l,u=np.linalg.eigh(g-N*np.outer(mu,mu)); l=np.maximum(l,0)
    cap=max(0,e-N*(mu@mu))
    if l.sum()>cap: l=np.maximum(l-np.max((np.cumsum(l[::-1])-cap)/np.arange(1,d+1)),0)
    k=min(3,d); P=u[:,-k:]@u[:,-k:].T
    M=P-P0; v=mu-mu@P-mu0+mu0@P0
    affine=np.sum(M*(G@M))/n+2*(S@M@v)/n+v@v
    return np.array([max(0,affine),np.linalg.norm((u*l/(N-1))@u.T-cov,'fro'),abs(l.sum()/(N-1)-l0.sum()),np.linalg.norm(mu-mu0)**2,(N-n)**2,(e-np.trace(G))**2])


def optimal_c(a,b,w):
    # Minimize Var(E)+w*Var(N) at fixed diagonal information a,b.
    A=b+w*(a+b)
    return 2*w*a*b/(A+math.sqrt(max(0,A*A-4*w*w*a*b)))


def gauss(r,x,B,mean):
    n,d=x.shape; G=x.T@x; E=np.trace(G); S=x.sum(0); D=n-E
    z=r.normal(size=(d,d)); z=(z+z.T)/2; z-=np.eye(d)*np.trace(z)/d
    v=r.normal(size=d); q=r.normal(size=2); sd=1/math.sqrt(2*B)
    oracle=truth(x,mean); base_a=.05+.95/((1+int(mean))*d); out={}
    for a,w in itertools.product(sorted({base_a,.025,.05,.1,.2,.35,.5}),(0.,1.,4.,16.)):
        t=(1-a)/(1-1/d+int(mean)); c=optimal_c(a,1.,w)
        # H=R.T@R; upper Cholesky gives noise R^-1 q.
        dt=q[1]/math.sqrt(1-c*c/a); et=q[0]/math.sqrt(a)-c*dt/a
        energy=max(0,E+sd*et); count=energy+max(0,D+sd*dt)
        g=G+sd*z/math.sqrt(t)+np.eye(d)*(energy-E)/d
        name='base' if w==0 and a==base_a else f'corr{w:g}' if a==base_a else f'a{a:g}-w{w:g}'
        out[name]=metrics(oracle,g,S+sd*v/math.sqrt(t),count)
    return out


def wish(r,x,B,mean):
    n,d=x.shape; G=x.T@x; E=np.trace(G); S=x.sum(0)
    z=wishart(r,d+int(mean)); ell=r.laplace(); uniform=r.uniform(size=2); out={}; oracle=truth(x,mean)
    for gamma,reserve in itertools.product((.35,.5,2**-.5,1.) if mean else (.5,), (0.,.025,.05,.1,.2,.4)):
        b=(1+gamma**2*mean)/(B*(1-reserve)); g=G+b*z[:d,:d]; T=np.trace(g); D=n-E+b*ell
        vt=d*(d+int(mean)+1)*b*b; vd=2*b*b
        if reserve:
            s=1/(reserve*B); C=n+np.floor(-s*np.log(uniform[0]))-np.floor(-s*np.log(uniform[1])); vc=2*math.exp(-1/s)/(-math.expm1(-1/s))**2
        else: C=None; vc=0.
        sums=S+b*z[:d,d]/gamma if mean else S
        if reserve==.05 and gamma==.5:
            out['base']=metrics(oracle,g+np.eye(d)*(max(0,C-D)-T)/d,sums,C)
        if mean:
            cm=n+b*z[-1,-1]/gamma**2; vm=(d+2)*b*b/gamma**4
            if C is None: C,vc=cm,vm
            else: C,vc=(vm*C+vc*cm)/(vc+vm),vc*vm/(vc+vm)
        en,count=fuse(T,D,C,vt,vd,vc)
        out[f'g{gamma:.3g}-r{reserve:g}']=metrics(oracle,g+np.eye(d)*(max(0,en)-T)/d,sums,count)
    return out


def regression(r,x,y,B,fixed,intercept):
    n,d=x.shape; X=np.column_stack((x,np.ones(n))) if intercept else x; p=X.shape[1]
    G=X.T@X; cross=X.T@y; oracle=np.linalg.lstsq(X,y,rcond=None)[0]
    Z=r.normal(size=(p,p)); Z=(Z+Z.T)/2; v=r.normal(size=p); R=math.sqrt(1+int(intercept))
    gu=R**2*(math.sqrt(2) if fixed else 1); cu=R*(2 if fixed else 1); out={}
    for w in (.5,2**-.5,1.,math.sqrt(2),2.,3.):
        a=1/gu; b=math.sqrt(2)/gu if intercept else 0.; c=w/cu; e=c if intercept else 0.
        delta=sensitivity(a,b,c,e) if fixed else math.hypot(a,b,c,e,1/gu if intercept else 0.)
        sd=delta/math.sqrt(2*B); g=G+sd*gu*Z; q=cross+sd*cu/w*v
        if fixed and intercept: g[-1,-1]=n
        theta=solve(g,q,gf(p,sd*gu))
        out['base' if w==1 else f'w{w:.3g}']=np.array([np.mean((X@(theta-oracle))**2)])
    return out


def aggregate(groups, names):
    rows={}
    for config,methods in groups.items():
        base=np.mean(methods['base'],axis=0)
        rows[config]={m:np.divide(np.mean(v,axis=0),base,out=np.full_like(base,np.nan),where=base>1e-20) for m,v in methods.items()}
    def summary(sub):
        ans={}
        for method in sorted({m for r in sub for m in r}):
            v=np.array([r[method] for r in sub if method in r]); ans[method]={}
            for j,name in enumerate(names):
                a=v[:,j]; a=a[np.isfinite(a)]
                if len(a): ans[method][name]=[float(np.median(a)),float(np.quantile(a,.9)),int(np.sum(a<1-1e-10)),len(a)]
        return ans
    return {'all':summary(list(rows.values())), 'by_dimension':{str(d):summary([v for k,v in rows.items() if k[0]==d]) for d in sorted({k[0] for k in rows})}, 'by_flag':{str(f):summary([v for k,v in rows.items() if k[-1]==f]) for f in (False,True)}, 'by_signal':{str(s):summary([v for k,v in rows.items() if k[5]==s]) for s in (.35,1.)} if len(next(iter(rows)))==8 else {}}


def main():
    r=np.random.default_rng(20261130); groups={t:defaultdict(lambda:defaultdict(list)) for t in ('gaussian_pca','wishart_pca','gaussian_lr')}; evaluations=defaultdict(int)
    for d,n,B,spike,energy,trial in itertools.product((2,4,8,16,32,64),(128,1024),(.25,1.,4.),(False,True),(.35,.8),range(4)):
        w=np.geomspace(1,.03,d) if spike else np.ones(d)
        x=(r.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rotation(r,d).T; x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True)); key=(d,n,B,spike,energy)
        def record(task,config,values):
            for m,v in values.items(): groups[task][config][m].append(v)
            evaluations[task]+=len(values)
        for mean in (False,True):
            record('gaussian_pca',(*key,mean),gauss(r,x,B,mean)); record('wishart_pca',(*key,mean),wish(r,x,B,mean))
        for signal in (.35,1.):
            beta=r.normal(size=d); beta*=signal/np.linalg.norm(beta)
            for fixed,intercept in itertools.product((False,True),repeat=2):
                y=np.clip(x@beta+.2*intercept+r.normal(scale=.1,size=n),-1,1)
                record('gaussian_lr',(*key,signal,fixed,intercept),regression(r,x,y,B,fixed,intercept))
        if n==1024 and B==4 and spike and energy==.8 and trial==3: print('completed',d,flush=True)
    names=['affine','covariance','trace','mean_squared','count_squared','energy_squared']
    result=dict(seed=20261130,evaluations=dict(evaluations),configurations={t:len(v) for t,v in groups.items()},summary={t:aggregate(g,names if t.endswith('pca') else ['mse']) for t,g in groups.items()})
    Path(__file__).with_name('optimization-results.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    with threadpool_limits(limits=1): main()
