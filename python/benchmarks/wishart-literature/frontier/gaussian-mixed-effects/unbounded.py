"""No group-size cap: exact finite-grid GLS and compressed tail research."""
import itertools
import json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from user_addition import allocate
from unequal import err

L=np.r_[0.,np.geomspace(.002,128,25)]
R2=2.; C=R2+1; D=2*np.sqrt(R2*(4*R2+2))


def concave_sum(f,triple):
    l0,l1,linf=triple; T=min(l1,l0*linf); h=min(l0,T)
    q,s=divmod(T,h) if h else (0,0)
    return (h-s)*f(q)+s*f(q+1)


def grid_scales(triple,rho):
    T=min(triple[1],triple[0]*triple[2])
    A=T*np.sqrt(C*C+(len(L)-1)*(4*R2)**2)
    B=np.linalg.norm(concave_sum(lambda r:np.log1p(L[1:]*r),triple))
    return A/np.sqrt(2*rho*.9),B/np.sqrt(2*rho*.1)


def knots(K):return 2**np.arange(int(np.log2(K))+1)


def weights(m,k,rec):
    m=np.asarray(m);w=np.stack([np.interp(m,k,e) for e in np.eye(len(k))],axis=-1)
    w=np.where(m[...,None]>0,w,0.)
    if rec:
        t=np.maximum(1-k[-1]/np.maximum(m,1),0.);w[...,-1]-=t
        w=np.concatenate((w,t[...,None]),axis=-1)
    return w


def tail_scales(k,triple,rho,rec):
    l0,l1,linf=triple;T=min(l1,l0*linf);K=k[-1];mult=np.sqrt(np.r_[k,K] if rec else k)
    n=np.arange(K+1);a=weights(n,k,rec)*mult;b=np.zeros(min(linf,T)+1)
    for r in range(1,len(b)):
        v=weights(n+r,k,rec)*mult
        bound=np.minimum(C*np.sqrt(np.sum(a*a+v*v,axis=1)),np.linalg.norm(np.minimum(a,v)*(D*r/(n+r))[:,None]+C*np.abs(v-a),axis=1))
        tail_bound=min(C*np.sqrt(2*K),np.sqrt(K)*r/(K+r)*(D+C*np.sqrt(2))) if rec else 0.
        b[r]=max(bound.max(),tail_bound)
    B=allocate(b,l0,l1);H=concave_sum(lambda r:np.log1p(r/K),triple)
    return 4*R2*T/np.sqrt(2*rho*.4),C*T/np.sqrt(2*rho*.15),B/np.sqrt(2*rho*.4)/mult,H/np.sqrt(2*rho*.05)


def gls(W,B,m):
    f=m/(1+L[:,None]*m);Q=np.einsum('rk,kij->rij',f,B);Q[:,:-1,:-1]+=W
    return Q,np.log1p(L[:,None]*m)@B[:,-1,-1]


def tail_stats(B,m,k,rec):
    return np.einsum('ki,iab->kab',weights(m,k,rec).T,B),np.maximum(np.log(m/k[-1]),0)@B[:,-1,-1]


def coeff(k,rec):
    f=k/(1+L[:,None]*k);g=np.log1p(L[:,None]*k)
    if rec:
        use=L[1:]*k[-1]>=.25;f=np.column_stack((f,f[:,-1]));g=np.column_stack((g,g[:,-1]))
        f[1:,-1]=np.where(use,1/L[1:],f[1:,-1]);g[1:,-1]=np.where(use,np.log(L[1:]*k[-1]),g[1:,-1])
    return f,g


def decode(W,G0,B,H,k,rec):
    f,g=coeff(k,rec);Q=np.einsum('rk,kij->rij',f,B);Q[:,:-1,:-1]+=W;Q[0]=G0
    J=g@B[:,-1,-1];J[1:]+=H;J[0]=0
    return Q,J


def fit(Q,J,n,scale):
    d=Q.shape[-1]-2;p=d+1;ix=[*range(d),d+1,d];M=Q[:,ix][:,:,ix]
    l,u=np.linalg.eigh(M);M=(u*np.maximum(l[:,None,:],0))@u.swapaxes(-1,-2)
    G=M[:,:p,:p];C=M[:,:p,p];V=M[:,p,p];l,u=np.linalg.eigh(G)
    floor=np.maximum(1e-10,scale*(np.sqrt(2*p)+np.sqrt(2*np.log(20))))
    beta=np.einsum('rij,rj->ri',u,np.einsum('rji,rj->ri',u,C)/np.maximum(l,floor[:,None]))
    rss=V-2*np.sum(beta*C,axis=1)+np.einsum('ri,rij,rj->r',beta,G,beta)
    n=max(1.,n);sig=np.maximum(rss/n,1e-12);j=np.argmin(n*np.log(sig)+J)
    return beta[j],sig[j],L[j]*sig[j]


def symmetric(rng,shape):
    z=rng.normal(size=shape);return (z+z.swapaxes(-1,-2))/2


def moments(z):
    if not len(z):return np.zeros((z.shape[1],)*2),np.zeros((1,z.shape[1]+1,z.shape[1]+1)),np.array([1])
    mu=z.mean(0);v=np.r_[mu,1.];u=z-mu
    return u.T@u,np.outer(v,v)[None],np.array([len(z)])


def data(rng,N,d,tau,large):
    # Simulation-only cap, never used in calibration.
    sizes=np.clip(np.rint(rng.lognormal(np.log(32 if large else 8),1.2,N)),1,1024).astype(int)
    m,counts=np.unique(sizes,return_counts=True);W=np.zeros((d+1,d+1));B=np.zeros((len(m),d+2,d+2));beta=rng.normal(size=d);beta*=.55/np.linalg.norm(beta)
    for i,(s,n) in enumerate(zip(m,counts)):
        x=.6*(np.sqrt(.5)*rng.normal(size=(n,s,d))+np.sqrt(.5)*rng.normal(size=(n,1,d)))/np.sqrt(d)
        x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True));y=np.clip(x@beta+.15+tau*rng.normal(size=(n,1))+.12*rng.normal(size=(n,s)),-1,1)
        z=np.concatenate((x,y[...,None]),axis=-1);mu=z.mean(1);v=np.column_stack((mu,np.ones(n)));B[i]=v.T@v
        c=(z-mu[:,None]).reshape(-1,d+1);W+=c.T@c
    return W,B,m


DESIGNS={'tail-32':(32,False),'tail-128':(128,False),'tail-512':(512,False),'reciprocal-128':(128,True),'reciprocal-512':(512,True)}


def validate():
    rng=np.random.default_rng(78722);checks=0
    for n,r in itertools.product((0,1,2,8,31,32,33,127,128,129,511,512,513,1024,4096),(1,2,4,8)):
        scales={name:tail_scales(knots(K),(1,r,r),.5,rec) for name,(K,rec) in DESIGNS.items()}
        for _ in range(8):
            z=rng.normal(size=(n+r,3));z[:,:2]/=np.maximum(1,np.linalg.norm(z[:,:2],axis=1,keepdims=True));z[:,2]=np.clip(z[:,2],-1,1)
            a=moments(z[:n]);b=moments(z);Qa,Ja=gls(*a);Qb,Jb=gls(*b);delta=Qb-Qa
            assert np.linalg.eigvalsh(delta).min()>=-1e-9
            assert np.all(np.linalg.norm(delta,axis=(1,2))<=r*np.r_[C,np.full(len(L)-1,4*R2)]+1e-9)
            assert np.all(Jb-Ja<=np.log1p(L*r)+1e-9)
            assert np.linalg.norm(b[0]-a[0])<=4*R2*r+1e-9
            for name,(K,rec) in DESIGNS.items():
                k=knots(K);Ba,Ha=tail_stats(a[1],a[2],k,rec);Bb,Hb=tail_stats(b[1],b[2],k,rec);sw,sg,sb,sh=scales[name]
                assert np.linalg.norm((Bb-Ba)/sb[:,None,None])<=np.sqrt(.4)+1e-9
                assert abs(Hb-Ha)<=sh*np.sqrt(.05)+1e-9
                Qh,Jh=decode(b[0],Qb[0],Bb,Hb,k,rec);m=n+r;x=L[1:]*K
                if m<=K:low=np.full_like(x,((np.sqrt(2)-1)/(np.sqrt(2)+1))**2);high=np.zeros_like(x);ll=.059661;lh=0.
                elif rec:
                    use=x>=.25;low=np.where(use,0.,1/(1+x));high=np.where(use,1/(4*x*(1+x)),0.);ll=np.where(use,np.log1p(1/x),0.);lh=np.where(use,0.,np.log1p(1/x))
                else:low=1/(1+x);high=np.zeros_like(x);ll=0.;lh=np.log1p(1/x)
                assert np.linalg.eigvalsh(Qh[1:]-(1-low[:,None,None])*Qb[1:]).min()>=-1e-8
                assert np.linalg.eigvalsh((1+high[:,None,None])*Qb[1:]-Qh[1:]).min()>=-1e-8
                assert np.all(Jh[1:]-Jb[1:]<=lh+1e-9) and np.all(Jb[1:]-Jh[1:]<=ll+1e-9)
            checks+=1
    return checks


def run(reps=4):
    checks=validate();rng=np.random.default_rng(77831);rows=[]
    for N,d,rho,tau,triple,large in itertools.product((128,512,2048),(2,8),(.25,2.),(0.,.15),((1,1,1),(2,8,4)),(False,True)):
        scales={name:tail_scales(knots(K),triple,rho,rec) for name,(K,rec) in DESIGNS.items()};sq,sj=grid_scales(triple,rho)
        loss={k:[] for k in ('grid',*DESIGNS)};approx={k:[] for k in DESIGNS}
        for _ in range(reps):
            W,B,m=data(rng,N,d,tau,large);Q,J=gls(W,B,m);n=Q[0,-1,-1];truth=fit(Q,J,n,np.zeros(len(L)));ix=[*range(d),d+1];G=Q[0][np.ix_(ix,ix)]/n
            zq=symmetric(rng,Q.shape);zj=rng.normal(size=len(L)-1);Qn=Q+sq*zq;Jn=J.copy();Jn[1:]+=sj*zj
            loss['grid'].append(err(fit(Qn,Jn,Qn[0,-1,-1],np.full(len(L),sq)),truth,G))
            zw=symmetric(rng,W.shape);zg=zq[0];zb=symmetric(rng,(len(knots(512))+1,*B.shape[1:]));zh=rng.normal()
            for name,(K,rec) in DESIGNS.items():
                k=knots(K);sw,sg,sb,sh=scales[name];Bk,H=tail_stats(B,m,k,rec);Qh,Jh=decode(W,Q[0],Bk,H,k,rec)
                approx[name].append(err(fit(Qh,Jh,n,np.zeros(len(L))),truth,G))
                Q0=Q[0]+sg*zg;Bn=Bk+sb[:,None,None]*zb[:len(sb)];Qh,Jh=decode(W+sw*zw,Q0,Bn,H+sh*zh,k,rec)
                f,_=coeff(k,rec);floor=np.sqrt(sw**2+np.sum((f*sb)**2,axis=1));floor[0]=sg
                loss[name].append(err(fit(Qh,Jh,Q0[-1,-1],floor),truth,G))
        rows.append(dict(N=N,d=d,rho=rho,tau=tau,triple=triple,large=large,mse={k:np.mean(v,0).tolist() for k,v in loss.items()},approx={k:np.mean(v,0).tolist() for k,v in approx.items()}))
    def summary(rs):
        base=np.array([r['mse']['grid'] for r in rs]);return {k:dict(median=np.median(np.array([r['mse'][k] for r in rs])/np.maximum(base,1e-20),0).tolist(),wins=np.sum(np.array([r['mse'][k] for r in rs])<base,0).tolist(),approx_median=np.median([r['approx'][k] for r in rs],0).tolist()) for k in DESIGNS}
    return dict(configurations=len(rows),reps=reps,evaluations=len(rows)*reps*len(loss),sampled_pairs=checks,metrics=['prediction','within_variance','random_intercept_variance','total_variance'],overall=summary(rows),by_large={str(x):summary([r for r in rows if r['large']==x]) for x in (False,True)},by_tau={str(x):summary([r for r in rows if r['tau']==x]) for x in (0.,.15)},rows=rows)

if __name__=='__main__':
    with threadpool_limits(limits=1):out=run()
    Path(__file__).with_name('unbounded-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
