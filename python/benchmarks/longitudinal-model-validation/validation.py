"""Research only: ideal Gaussian zCDP; one trajectory add/remove."""
import argparse
import numpy as np
from scipy.optimize import minimize, nnls


def simulate(seed, groups, T, phi, vi, vg, n=8):
    rng = np.random.default_rng(seed)
    sizes = rng.integers(max(2,n//2), n+1, groups)
    ids = np.repeat(np.arange(groups), sizes)
    m = len(ids)
    x = rng.normal(size=(m,T)) + rng.normal(size=(m,1))
    between = np.broadcast_to(x.mean(1,keepdims=True), x.shape)
    X = np.stack([np.ones_like(x), x-between, between], -1)
    beta = np.array([.2,.6,-.4])
    R = phi**np.abs(np.arange(T)[:,None]-np.arange(T))
    y = X@beta + rng.normal(size=groups)[ids,None]*np.sqrt(vg) + rng.normal(size=(m,1))*np.sqrt(vi) + rng.normal(size=(m,T))@np.linalg.cholesky(R).T
    return np.concatenate([X,y[...,None]],axis=-1), ids, beta


def clip(Z, radius):
    # Preserve the public intercept; clip all remaining columns jointly.
    out = Z.copy()
    norm = np.linalg.norm(Z[:,:,1:],axis=(1,2))
    f = np.minimum(1, np.sqrt(radius**2-Z.shape[1])/np.maximum(norm,1e-100))
    out[:,:,1:] *= f[:,None,None]
    return out, np.mean(f<1)


def sufficient(Z, ids):
    T = Z.shape[1]
    raw = np.einsum('ita,iub->tuab', Z,Z)
    sizes = np.bincount(ids)
    sums = np.zeros((len(sizes),T,Z.shape[-1]))
    np.add.at(sums, ids, Z)
    by_size = [(n, np.einsum('ita,iub->tuab', sums[sizes==n], sums[sizes==n]), np.sum(sizes==n)) for n in np.unique(sizes)]
    return raw, by_size, len(Z), T


def shape(T, theta):
    phi, vi, vg = theta
    A = phi**np.abs(np.arange(T)[:,None]-np.arange(T)) + vi
    P = np.linalg.inv(A)
    v = P.sum(1)
    return P, v, v.sum(), np.linalg.slogdet(A)[1]


def quadratic(stats, theta):
    raw, by_size, m, T = stats
    P,v,a,ld = shape(T,theta)
    Q = np.einsum('tu,tuab->ab',P,raw)
    det = m*ld
    for n,B,g in by_size:
        w = theta[2]/(1+n*theta[2]*a)
        Q -= w*np.einsum('t,u,tuab->ab',v,v,B)
        det += g*np.log1p(n*theta[2]*a)
    return Q,det


def profile(Q, ld, N, reml):
    G = Q[:-1,:-1]
    beta = np.linalg.solve(G,Q[:-1,-1])
    rss = Q[-1,-1]-Q[:-1,-1]@beta
    df = N-len(beta) if reml else N
    if rss<=0 or df<=0 or np.linalg.slogdet(G)[0]<=0:
        raise ValueError('invalid reference Gram')
    scale = rss/df
    return df*(1+np.log(scale))+ld+(np.linalg.slogdet(G)[1] if reml else 0), beta, scale


def reference(stats, reml=False):
    N=stats[2]*stats[3]
    def fun(theta): return profile(*quadratic(stats,theta),N,reml)[0]
    fits=[minimize(fun,s,bounds=[(-.9,.95),(0,20),(0,20)],method='L-BFGS-B',options={'ftol':1e-11,'gtol':1e-6}) for s in [(0,.1,.1),(.6,1,1),(-.3,0,0)]]
    fit=min(fits,key=lambda f:f.fun)
    _,b,s=profile(*quadratic(stats,fit.x),N,reml)
    return b,np.array([fit.x[0],s,s*fit.x[1],s*fit.x[2]]),fit.success


def symmetric_noise(rng, d, sd):
    a=rng.normal(size=(d,d))*sd
    return (a+a.T)/2  # svec off-diagonal SD = sd, matrix entry SD = sd/sqrt(2)


def noisy(Q, rng, sensitivity, rho):
    return Q+symmetric_noise(rng,len(Q),sensitivity/np.sqrt(2*rho))


def slope(Q, floor):
    G=Q[:-1,:-1]
    w,U=np.linalg.eigh(G)
    return (U/np.maximum(w,floor))@U.T@Q[:-1,-1]


def private_gls(stats, theta, radius, rho, rng, cap):
    Q,_=quadratic(stats,theta)
    P,v,a,_=shape(stats[3],theta)
    k=1/(theta[2]*a) if theta[2]>0 else np.inf
    n=np.arange(cap)
    D=np.max((2*n+abs(1-n*n/(n+k)))/(n+k+1)) if np.isfinite(k) else 0
    sensitivity=radius**2*(np.linalg.norm(P,2)+v@v/a*D)
    return slope(noisy(Q,rng,sensitivity,rho), 2*sensitivity/np.sqrt(2*rho))


def compact(Z, ids, radius, rho, rng):
    m,T,d=Z.shape
    Q=[]
    for h in range(3):
        A=np.einsum('ita,itb->ab',Z[:,:T-h],Z[:,h:])
        Q.append((A+A.T)/2)
    # orthonormal temporal lag kernels, noise rescaled to physical lag sums
    scales=[np.sqrt(T),np.sqrt((T-1)/2),np.sqrt((T-2)/2)]
    Q=[noisy(q,rng,radius**2*s,.4*rho) for q,s in zip(Q,scales)]
    b=slope(Q[0],2*radius**2*scales[0]/np.sqrt(.8*rho))
    u=Z.sum(1)/np.sqrt(T)
    sizes=np.bincount(ids); D=np.zeros((d,d))
    for g,n in enumerate(sizes):
        a=u[ids==g]; S=a.sum(0); D+=(np.outer(S,S)-a.T@a)/n
    D=noisy(D,rng,3*radius**2,.4*rho)
    count,ng=np.array([m,len(sizes)])+rng.normal(size=2)/np.sqrt(.2*rho)
    v=np.r_[-b,1.]
    c=np.array([v@q@v/max(count,1)/(T-h) for h,q in enumerate(Q)])
    grid=np.linspace(-.9,.95,38)
    fits=[]
    for phi in grid:
        A=np.stack([phi**np.arange(3),np.ones(3)],axis=1)
        params,err=nnls(A,c)
        fits.append((err,phi,*params))
    _,phi,s,total=min(fits)
    vg=np.clip(v@D@v/(T*max(count-ng,1)),0,total)
    return b,np.array([phi,s,total-vg,vg])


def verify():
    Z,ids,_=simulate(123,4,5,.4,.2,.5,4)
    st=sufficient(Z,ids); theta=(.4,.2,.5); T=Z.shape[1]
    A=.4**np.abs(np.arange(T)[:,None]-np.arange(T))+.2
    V=np.kron(np.eye(len(Z)),A)+.5*np.kron(ids[:,None]==ids[None,:],np.ones((T,T)))
    flat=Z.reshape(-1,Z.shape[-1]); Q,ld=quadratic(st,theta)
    np.testing.assert_allclose(Q,flat.T@np.linalg.solve(V,flat),rtol=1e-10,atol=1e-10)
    np.testing.assert_allclose(ld,np.linalg.slogdet(V)[1],rtol=1e-10)
    # Direct dense likelihood including REML design determinant.
    for rem in [False,True]:
        b,c,ok=reference(st,rem)
        assert ok
        th=(c[0],c[2]/c[1],c[3]/c[1]); q,l=quadratic(st,th)
        np.testing.assert_allclose(profile(q,l,len(flat),rem)[1],b)
    print('dense quadratic/logdet and ML/REML smoke checks passed')


def run(trials):
    print('groups phi vi vg rho clip ML REML OLS compact FGLS oracle (slope RMSE) | REML/compact covariance RMSE')
    for groups in [32,256]:
        for phi,vi,vg in [(0.,0.,0.),(.65,.5,.5)]:
            for rho in [.1,1.,10.]:
                losses=[]; cov=[]; clipping=[]; success=[]
                T=8; radius=np.sqrt(T)*4
                for seed in range(trials):
                    raw,ids,b=simulate(9000+seed,groups,T,phi,vi,vg)
                    Z,frac=clip(raw,radius); clipping.append(frac)
                    st=sufficient(Z,ids); rng=np.random.default_rng(12000+seed)
                    ml,_,ok1=reference(st); rem,cv,ok2=reference(st,True); success.append(ok1 and ok2)
                    ols=private_gls(st,(0,0,0),radius,rho,rng,8)
                    mom,c=compact(Z,ids,radius,rho,rng)
                    _,pilot=compact(Z,ids,radius,.5*rho,rng)
                    th=(pilot[0],min(20,pilot[2]/max(pilot[1],.05)),min(20,pilot[3]/max(pilot[1],.05)))
                    fgls=private_gls(st,th,radius,.5*rho,rng,8)
                    oracle=private_gls(st,(phi,vi,vg),radius,rho,rng,8)
                    losses.append([np.sum((a[1:]-b[1:])**2) for a in [ml,rem,ols,mom,fgls,oracle]])
                    cov.append([(a-np.array([phi,1,vi,vg]))**2 for a in [cv,c]])
                print(groups,phi,vi,vg,rho,round(np.mean(clipping),4),np.round(np.sqrt(np.mean(losses,axis=0)),3),'|',np.round(np.sqrt(np.mean(cov,axis=0)),3).tolist(),'opt',sum(success),'/',trials,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--trials',type=int,default=12);a=p.parse_args()
    verify();run(a.trials)
