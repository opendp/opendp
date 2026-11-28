"""Variable-size user add/remove: pooled scatter and interpolated group means.
Ideal real arithmetic bounds and synthetic evaluation, not a native mechanism.
"""
import itertools
import json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from unequal import L, err


def weights(knots):
    m = np.arange(1, knots[-1]+1)
    w = np.array([np.interp(m, knots, e) for e in np.eye(len(knots))]).T
    np.testing.assert_allclose(w @ knots, m)
    return np.vstack((np.zeros(len(knots)), w))


def scatter_bound(n,r,R2):
    # Unnormalized within-scatter increment is PSD.
    if n >= r:
        return 4*R2*n*r/(n+r)
    return R2*(n+r)


def group_bounds(knots,cap,R2=2.,power=0.):
    """Per-group envelopes for normalized pooled scatter and all between blocks."""
    M=knots[-1]; w=weights(knots)*knots**power; C=1+R2
    bounds=np.zeros((cap+1,2))
    for r in range(1,cap+1):
        for n in range(M-r+1):
            W=scatter_bound(n,r,R2)/M
            if not n:
                B=C*np.linalg.norm(w[r])
            else:
                a,b=w[n],w[n+r]
                # Bound ||B_new-B_old|| using the difference of the group means.
                D=2*np.sqrt(R2*(4*R2+2))*r/(n+r)
                B=min(C*np.sqrt(a@a+b@b),
                      np.linalg.norm(np.minimum(a,b)*D+np.abs(a-b)*C))
            bounds[r]=np.maximum(bounds[r],[W,B])
    return bounds


def allocate(values,L0,L1):
    """Exact max of a separable envelope subject to all three integer caps."""
    cap=len(values)-1; T=min(L1,L0*cap)
    best=np.full(T+1,-np.inf);best[0]=0.
    for _ in range(min(L0,T)):
        nxt=best.copy()
        for r in range(1,min(cap,T)+1):
            nxt[r:]=np.maximum(nxt[r:],best[:-r]+values[r])
        best=nxt
    return best.max()


def calibration(knots,triple,power=0.):
    l0,l1,linf=triple; cap=min(linf,knots[-1]); b=group_bounds(knots,cap,power=power)
    A,B=[allocate(b[:,i],l0,l1) for i in range(2)]
    # Public equal noise-budget split; preserve both useful blocks.
    return A,B


def validate():
    rng=np.random.default_rng(713); samples=0
    for knots,power in itertools.product((np.arange(1,17),np.array([1,2,4,8,16])),(0.,.5,1.)):
        w=weights(knots)*knots**power; M=knots[-1]; b=group_bounds(knots,8,power=power)
        for n in range(M):
            for r in range(1,min(8,M-n)+1):
                for _ in range(20):
                    z=rng.normal(size=(n+r,3));z[:,:2]/=np.maximum(1,np.linalg.norm(z[:,:2],axis=1,keepdims=True));z[:,2]=np.clip(z[:,2],-1,1)
                    def query(x):
                        if not len(x):return np.zeros((3,3)),np.zeros((len(knots),4,4))
                        mu=x.mean(0);v=np.r_[mu,1.];c=x-mu
                        return c.T@c/M,w[len(x),:,None,None]*np.outer(v,v)
                    old,new=query(z[:n]),query(z)
                    diff=np.array([np.linalg.norm(a-c) for a,c in zip(new,old)])
                    assert np.all(diff<=b[r]+1e-12),(n,r,diff,b[r]); samples+=1
    for l0,l1,linf in itertools.product(range(1,5),range(1,9),range(1,5)):
        vals=group_bounds(np.array([1,2,4,8]),linf)
        for v in vals.T:
            brute=max(sum(v[r] for r in rs) for rs in itertools.product(range(linf+1),repeat=l0) if sum(rs)<=l1)
            np.testing.assert_allclose(allocate(v,l0,l1),brute)
    return samples


def data(rng,N,d,tau,M):
    sizes=np.arange(1,M+1); counts=rng.multinomial(N,np.ones(M)/M)
    W=np.zeros((d+1,d+1)); B=np.zeros((M+1,d+2,d+2)); beta=rng.normal(size=d);beta*=.55/np.linalg.norm(beta)
    for m,n in zip(sizes,counts):
        if not n:continue
        x=.6*(np.sqrt(.5)*rng.normal(size=(n,m,d))+np.sqrt(.5)*rng.normal(size=(n,1,d)))/np.sqrt(d)
        x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True));y=np.clip(x@beta+.15+tau*rng.normal(size=(n,1))+.12*rng.normal(size=(n,m)),-1,1)
        z=np.concatenate((x,y[...,None]),axis=-1);mu=z.mean(1);v=np.column_stack((mu,np.ones(n)));B[m]=v.T@v
        c=(z-mu[:,None]).reshape(-1,d+1);W+=c.T@c
    return W,B


def fit(W,B,knots,sw,sb):
    # Existing unequal-size reconstruction with direct pooled within scatter.
    B=B.copy();d=W.shape[0]-1;p=d+1;c=B[:,-1,-1];y=np.sort(c)[::-1]
    c=np.maximum(c-max((np.cumsum(y)-max(1,c.sum()))/np.arange(1,len(c)+1)),0);B[:,-1,-1]=c;n=knots@c
    V=np.zeros((p+1,p+1));V[:-1,:-1]=W;w=knots/(1+L[:,None]*knots);M=V+np.einsum('rk,kij->rij',w,B);ix=[*range(d),d+1,d];M=M[:,ix][:,:,ix]
    l,u=np.linalg.eigh(M);M=(u*np.maximum(l[:,None,:],0))@u.swapaxes(-1,-2);G=M[:,:p,:p];C=M[:,:p,p];Q=M[:,p,p];l,u=np.linalg.eigh(G)
    floor=np.sqrt(sw**2+np.sum((w*sb)**2,axis=1))*(np.sqrt(2*p)+np.sqrt(2*np.log(20)))
    theta=np.einsum('rij,rj->ri',u,np.einsum('rji,rj->ri',u,C)/np.maximum(l,np.maximum(floor[:,None],1e-10)))
    rss=Q-2*np.sum(theta*C,1)+np.einsum('ri,rij,rj->r',theta,G,theta);sig=np.maximum(rss/n,1e-12);j=np.argmin(n*np.log(sig)+np.log1p(L[:,None]*knots)@c);return theta[j],sig[j],L[j]*sig[j]


def run(reps=6):
    checks=validate();rng=np.random.default_rng(46125);rows=[];M=32;exact=np.arange(1,M+1);soft=np.array([1,2,4,8,16,32]);triples=[(1,1,1),(2,3,2),(2,8,4)]; schemes={'exact':exact,'soft':soft};weights_by={k:weights(v) for k,v in schemes.items()}
    for N,d,rho,tau,triple in itertools.product((128,512,2048),(2,8),(.25,2.),(.05,.2),triples):
        # Baseline: both pooled W and between moments bounded by whole group replacement,
        # independent of row counts. W/M per group PSD trace<=R²; difference under addition
        # is PSD with trace<=R². B difference between nonnegative PSD blocks <=sqrt(2)*3.
        l0,l1,linf=triple;h=min(l0,l1);coarse=(2*h,3*np.sqrt(2)*h)
        specs={'exact-coarse':(exact,*coarse,0.),'soft-coarse':(soft,*coarse,0.),
               'exact-user':(exact,*calibration(exact,triple),0.), 'soft-user':(soft,*calibration(soft,triple),0.),
               'soft-sqrt':(soft,*calibration(soft,triple,.5),.5), 'soft-size':(soft,*calibration(soft,triple,1.),1.)}
        loss={k:[] for k in specs}
        for _ in range(reps):
            W,B=data(rng,N,d,tau,M);truth=fit(W,B[1:],exact,0,0);G=W.copy();G+=np.einsum('k,kij->ij',exact,B[1:,:-1,:-1]);P=np.einsum('k,kij->ij',exact,B[1:]);P[:-1,:-1]=G;ix=[*range(d),d+1];G=P[np.ix_(ix,ix)]/P[-1,-1]
            zw=rng.normal(size=W.shape);zw=(zw+zw.T)/2;zb=rng.normal(size=B.shape);zb=(zb+zb.swapaxes(-1,-2))/2
            for k,(knots,A,C,power) in specs.items():
                sw=M*A/np.sqrt(rho);sb=C/np.sqrt(rho)/knots**power;BB=np.einsum('ik,iab->kab',weights_by[k.split('-')[0]],B)
                est=fit(W+sw*zw,BB+sb[:,None,None]*zb[knots],knots,sw,sb);loss[k].append(err(est,truth,G))
        rows.append(dict(N=N,d=d,rho=rho,tau=tau,triple=triple,noise_envelopes={k:[float(A),float(C)] for k,(_,A,C,_) in specs.items()},mse={k:np.mean(v,0).tolist() for k,v in loss.items()}))
    def summarize(rs):
        base=np.array([x['mse']['exact-coarse'] for x in rs]);return {k:dict(median=np.median(np.array([x['mse'][k] for x in rs])/np.maximum(base,1e-20),0).tolist(),wins=np.sum(np.array([x['mse'][k] for x in rs])<base,0).tolist()) for k in specs if k!='exact-coarse'}
    return dict(configurations=len(rows),reps=reps,evaluations=len(rows)*reps*len(specs),sampled_checks=checks,metrics=['prediction','within_variance','random_intercept_variance','total_variance'],overall=summarize(rows),by_triple={str(t):summarize([r for r in rows if r['triple']==t]) for t in triples},rows=rows)

if __name__=='__main__':
    with threadpool_limits(limits=1):out=run()
    Path(__file__).with_name('user-addition-results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
