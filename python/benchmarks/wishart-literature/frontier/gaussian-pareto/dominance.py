"""Paired public synthetic Gaussian moment precision study (idealized arithmetic)."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits


def sens2(A,B,C,D,fixed,N=0):
    if not fixed: return A+B+C+D+N
    def mx(w): return 2*(w-A) if w>=2*A else w*w/(2*A)
    return 2*(A+B+C)+max(mx(B+C),4*D+mx(abs(B-C)))


def sym(r,p):
    z=r.normal(size=(p,p)); return (z+z.T)/2


def lr(r,x,test,y,rho,R,fixed,intercept):
    n,d=x.shape; p=d+int(intercept)
    X=np.column_stack((R*x,np.ones(n))) if intercept else R*x
    T=np.column_stack((R*test,np.ones(len(test)))) if intercept else R*test
    G=X.T@X; c=X.T@y; oracle=np.linalg.lstsq(X,y,rcond=None)[0]
    gu=(R*R+intercept)*(math.sqrt(2) if fixed else 1); cu=math.hypot(R,int(intercept))*(2 if fixed else 1)
    A=R**4/gu**2; B=2*R**2/gu**2 if intercept else 0; C=R**2/cu**2; D=1/cu**2 if intercept else 0; N=1/gu**2 if intercept and not fixed else 0
    sd=math.sqrt(sens2(A,B,C,D,fixed,N)/(2*rho)); sigma=sd*gu
    g=G+sigma*sym(r,p); c=c+sd*cu*r.normal(size=p)
    if fixed and intercept:g[-1,-1]=n
    E=np.trace(G[:d,:d])/R**2; et=np.trace(g[:d,:d])/R**2; ve=d*sd**2/A; vd=sd**2/(A+B+C)
    if fixed:
        eh=(vd*et+ve*(E+math.sqrt(vd)*r.normal()))/(ve+vd); nh=n
    else:
        vn=sd**2/N; ct=g[-1,-1]; deficit=n-E+math.sqrt(vd)*r.normal(); residual=(ct-et-deficit)/(ve+vd+vn)
        eh=et+ve*residual; nh=ct-vn*residual
    h=g.copy(); h[:d,:d]+=np.eye(d)*(eh-et)*R**2/d
    if not fixed:h[-1,-1]=nh
    floor=sigma*min(math.sqrt(2*p)+math.sqrt(-2*math.log(.05)),math.sqrt((p+1)*math.log(p/.05)))
    out=[]
    for matrix in (g,h):
        l,u=np.linalg.eigh(matrix); theta=u@((u.T@c)/np.maximum(l,floor))
        out.append([np.mean((T@(theta-oracle))**2),(np.trace(matrix[:d,:d])/R**2-E)**2,(matrix[-1,-1]-n)**2 if not fixed else 0])
    return out


def pca(r,x,rho):
    n,d=x.shape; G=x.T@x; s=x.sum(0); mu=s/n; cov=G/n-np.outer(mu,mu); k=min(3,d-1)
    l,u=np.linalg.eigh(cov); P=u[:,-k:]@u[:,-k:].T
    A=.5; B=.25; sd=math.sqrt(sens2(A,B,0,0,True)/(2*rho)); T=A*(1+1/d); E=np.trace(G)
    z=sym(r,d); z-=np.eye(d)*np.trace(z)/d; v=r.normal(); noisy_s=s+sd/math.sqrt(B)*r.normal(size=d)
    out=[]
    for t in (T,T+B):
        et=E+sd/math.sqrt(t)*v; e=np.clip(et,0,n); m=noisy_s/n; norm=np.linalg.norm(m)
        if norm>math.sqrt(e/n):m*=math.sqrt(e/n)/norm
        g=G+sd/math.sqrt(A)*z+np.eye(d)*(et-E)/d-n*np.outer(m,m); vals,U=np.linalg.eigh(g); pos=np.maximum(vals,0); cap=max(0,e-n*m@m)
        if pos.sum()>cap:pos=np.maximum(pos-np.max((np.cumsum(pos[::-1])-cap)/np.arange(1,d+1)),0)
        H=(U*pos/n)@U.T; Q=U[:,-k:]@U[:,-k:].T
        out.append([np.linalg.norm(Q-P,'fro')**2,np.linalg.norm(H-cov,'fro')**2,(np.trace(H)-np.trace(cov))**2,(et-E)**2])
    return out


def summarize(groups,names):
    out={}
    for name,pred in [('all',lambda k:True)]+[(f'd={d}',lambda k,d=d:k[0]==d) for d in (2,4,8,32)]:
        a=[]
        for k,v in groups.items():
            if pred(k):
                base,new=np.mean(v,axis=0);a.append(np.divide(new,base,out=np.full_like(base,np.nan),where=base>1e-20))
        out[name]={}
        for metric,v in zip(names,np.array(a).T):
            v=v[np.isfinite(v)]
            if len(v):out[name][metric]=dict(median=float(np.median(v)),p90=float(np.quantile(v,.9)),wins=int(np.sum(v<1-1e-12)),configurations=len(v))
    return out


def main():
    rng=np.random.default_rng(184302); groups={k:defaultdict(list) for k in ('fixed_pca','fixed_lr','private_count_lr')}
    for d,n,rho,spike,energy,trial in itertools.product((2,4,8,32),(128,1024),(.25,2.),(False,True),(.3,.85),range(4)):
        w=np.geomspace(1,.03,d) if spike else np.ones(d); rot,_=np.linalg.qr(rng.normal(size=(d,d)))
        def data(n):
            a=(rng.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rot.T
            return a/np.maximum(1,np.linalg.norm(a,axis=1,keepdims=True))
        x=data(n); test=data(256); key=(d,n,rho,spike,energy); groups['fixed_pca'][key].append(pca(rng,x,rho))
        for signal,R,intercept in itertools.product((.3,2.),(.25,1.,4.),(False,True)):
            beta=rng.normal(size=d);beta*=signal/np.linalg.norm(beta);y=np.clip(x@beta+.2*intercept+rng.normal(scale=.1,size=n),-1,1);cfg=(*key,signal,R,intercept)
            groups['fixed_lr'][cfg].append(lr(rng,x,test,y,rho,R,True,intercept))
            if intercept:groups['private_count_lr'][cfg].append(lr(rng,x,test,y,rho,R,False,True))
    result=dict(configurations={k:len(v) for k,v in groups.items()},evaluations={k:2*sum(map(len,v.values())) for k,v in groups.items()},summary={k:summarize(v,['subspace_squared','covariance_squared','trace_squared','raw_energy_squared'] if k=='fixed_pca' else ['prediction_mse','energy_squared','count_squared']) for k,v in groups.items()})
    Path(__file__).with_name('dominance-results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['evaluations']); print({k:v['all'] for k,v in result['summary'].items()})


if __name__=='__main__':
    with threadpool_limits(limits=1): main()
