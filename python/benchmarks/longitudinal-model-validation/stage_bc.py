"""Shared Stage B/C fixtures and NONPRIVATE conditional Gaussian reference.

No private likelihood mechanism is implemented here. All occupancies, loadings
and visits may be private. Use only synthetic/public data for these references.
"""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import block_diag, cho_factor, cho_solve
from scipy.optimize import minimize

T, N = 8, 8
BETA_A = np.array([.2, .6, -.4])
BETA_B = np.array([.2, .1, .6, .2, -.4, -.15])
B_REGIMES = {'interior': (.65, .5, np.array([[.5,.1],[.1,.25]])),
             'near': (.65, .03, np.diag([.5,.01]))}
C_REGIMES = {'interior': (-np.log(.65), .5, .5),
             'slow': (-np.log(.85), .5, .5),
             'offgrid': (.52, .03, .02)}

@dataclass
class Fixture:
    Z: list
    times: list
    loadings: list
    sizes: np.ndarray
    beta: np.ndarray
    stage: str
    theta: tuple  # correlation/decay, individual variance, shared covariance


def root(G):
    w, U = np.linalg.eigh(G)
    if w.min() < -1e-12:
        raise ValueError('shared covariance is not PSD')
    return U * np.sqrt(np.maximum(w, 0))


def generate_b(seed, groups, regime='interior', loading='tanh'):
    rng = np.random.Generator(np.random.PCG64(seed))
    sizes = rng.integers(4,9,groups); m = sizes.sum()
    ids = np.repeat(np.arange(groups), sizes)
    x = rng.normal(size=(m,1)) + rng.normal(size=(m,T))
    xb = np.broadcast_to(x.mean(1,keepdims=True),x.shape); xw=x-xb
    t=np.arange(T,dtype=float); b=np.broadcast_to((t-3.5)/np.sqrt(5.25),x.shape)
    X=np.stack([np.ones_like(x),b,xw,b*xw,xb,b*xb],axis=-1)
    ell=np.tanh(x)
    if loading=='zero': ell=np.zeros_like(x)
    elif loading=='collinear': ell=.8+.01*ell
    elif loading!='tanh': raise ValueError(loading)
    L=np.stack([np.ones_like(x),ell],axis=-1)
    phi, vi, G = B_REGIMES[regime]
    a=rng.normal(size=(groups,2))@root(G).T
    individual=rng.normal(size=(m,1))*np.sqrt(vi)
    e=rng.normal(size=(m,T))@np.linalg.cholesky(phi**np.abs(t[:,None]-t)).T
    y=X@BETA_B+np.einsum('itr,ir->it',L,a[ids])+individual+e
    return Fixture(list(np.concatenate([X,y[...,None]],axis=-1)),[t.copy() for _ in range(m)],list(L),sizes,BETA_B.copy(),'B',(phi,vi,G.copy()))


def generate_c(seed, groups, regime='interior'):
    rng=np.random.Generator(np.random.PCG64(seed));sizes=rng.integers(4,9,groups);m=sizes.sum();ids=np.repeat(np.arange(groups),sizes)
    # Freeze schedule draw order before drawing any covariates/effects.
    times=[]
    for k in rng.integers(4,9,m):
        t=np.sort(rng.choice(T,size=k,replace=False))+rng.uniform(-.2,.2,size=k)
        times.append(t)
    u=rng.normal(size=m); a=rng.normal(size=groups); individual=rng.normal(size=m)
    decay,vi,vg=C_REGIMES[regime];Z=[];L=[]
    for i,t in enumerate(times):
        x=u[i]+rng.normal(size=len(t));X=np.column_stack([np.ones(len(t)),x-x.mean(),np.full(len(t),x.mean())])
        e=np.linalg.cholesky(np.exp(-decay*np.abs(t[:,None]-t)))@rng.normal(size=len(t))
        y=X@BETA_A+np.sqrt(vg)*a[ids[i]]+np.sqrt(vi)*individual[i]+e
        Z.append(np.column_stack([X,y]));L.append(np.ones((len(t),1)))
    return Fixture(Z,times,L,sizes,BETA_A.copy(),'C',(decay,vi,np.array([[vg]])))


def generate_bc(seed, groups, regime='interior', loading='tanh', all_visits=False):
    rng=np.random.Generator(np.random.PCG64(seed));sizes=rng.integers(4,9,groups);m=sizes.sum();ids=np.repeat(np.arange(groups),sizes)
    times=[]
    for k in rng.integers(4,9,m):
        if all_visits:k=T
        times.append(np.sort(rng.choice(T,size=k,replace=False))+rng.uniform(-.2,.2,size=k))
    u=rng.normal(size=m);G=np.array([[.5,.1],[.1,.25]]);vi=.5
    decay=-np.log({'interior':.65,'slow':.85}[regime]);a=rng.normal(size=(groups,2))@root(G).T;individual=rng.normal(size=m)*np.sqrt(vi)
    Z=[];L=[]
    for i,t in enumerate(times):
        x=u[i]+rng.normal(size=len(t));w=x-x.mean();b=(t-3.5)/np.sqrt(5.25);xb=np.full(len(t),x.mean());X=np.column_stack([np.ones(len(t)),b,w,b*w,xb,b*xb]);ell=np.tanh(x)
        if loading=='zero':ell=np.zeros_like(x)
        elif loading=='collinear':ell=.8+.01*ell
        elif loading!='tanh':raise ValueError(loading)
        D=np.column_stack([np.ones(len(t)),ell]);e=np.linalg.cholesky(np.exp(-decay*np.abs(t[:,None]-t)))@rng.normal(size=len(t));y=X@BETA_B+D@a[ids[i]]+individual[i]+e
        Z.append(np.column_stack([X,y]));L.append(D)
    return Fixture(Z,times,L,sizes,BETA_B.copy(),'BC',(decay,vi,G))

def clip(data, radius):
    out=[]; frac=[]
    for z in data.Z:
        # Keep only literal intercept public. B's time column is clipped.
        f=min(1.,np.sqrt(radius**2-len(z))/max(np.linalg.norm(z[:,1:]),1e-100))
        zc=z.copy();zc[:,1:]*=f;out.append(zc);frac.append(f<1)
    return Fixture(out,data.times,data.loadings,data.sizes,data.beta,data.stage,data.theta),float(np.mean(frac))


def person_shape(t, corr, vi, stage):
    dt=np.abs(t[:,None]-t)
    R=np.exp(-corr*dt) if stage in ('C','BC') else corr**dt.astype(int)
    return R+vi


def blocks(data):
    j=0
    for n in data.sizes:
        yield data.Z[j:j+n], data.times[j:j+n],data.loadings[j:j+n]
        j+=n


def quadratic(data, theta, method='woodbury'):
    """Exact normalized covariance quadratic and logdet, internal nonprivate only.

    theta=(corr/decay, vi/sigma2, G/sigma2); works at singular G.
    """
    corr,vi,G=theta; Q=np.zeros((len(data.beta)+1,)*2);ld=0.
    if method not in ('woodbury','dense'): raise ValueError(method)
    for Z,ts,L in blocks(data):
        A=[person_shape(t,corr,vi,data.stage) for t in ts]
        if method=='dense':
            zz=np.concatenate(Z);ll=np.concatenate(L)
            V=block_diag(*A)+ll@G@ll.T
            cf=cho_factor(V,lower=True);Q+=zz.T@cho_solve(cf,zz);ld+=2*np.log(np.diag(cf[0])).sum()
        else:
            S=root(G);H=np.eye(len(G));C=np.zeros((len(G),len(data.beta)+1))
            for z,l,a in zip(Z,L,A):
                cf=cho_factor(a,lower=True);v=l@S
                p=cho_solve(cf,z);w=cho_solve(cf,v)
                Q+=z.T@p;C+=v.T@p;H+=v.T@w;ld+=2*np.log(np.diag(cf[0])).sum()
            cf=cho_factor(H,lower=True);Q-=C.T@cho_solve(cf,C);ld+=2*np.log(np.diag(cf[0])).sum()
    return Q,ld


def profile(data,theta,reml=False,method='woodbury'):
    Q,ld=quadratic(data,theta,method);p=len(data.beta);n=sum(map(len,data.Z));D=Q[:-1,:-1];b=np.linalg.solve(D,Q[:-1,-1]);rss=Q[-1,-1]-b@Q[:-1,-1];df=n-p if reml else n
    if rss<=0 or np.linalg.slogdet(D)[0]<=0: raise ValueError('rank deficient design or nonpositive residual')
    s=rss/df;obj=df*(1+np.log(s))+ld+(np.linalg.slogdet(D)[1] if reml else 0)
    return obj,b,s


def unpack(x,stage):
    if stage=='C':return x[0],x[1],np.array([[x[2]]])
    l=np.array([[x[2],0.],[x[3],x[4]]]);return x[0],x[1],l@l.T


def reference(data,reml=False):
    """Bounded multi-start local optimizer; not a global certificate.

    B uses lower-triangular PSD factor, including zero diagonals; C uses raw
    nonnegative shared ratio. Factor-coordinate KKT is not raw PSD KKT.
    """
    if data.stage in ('B','BC'):
        bounds=[((.02,3) if data.stage=='BC' else (-.95,.95)),(0,20),(0,np.sqrt(20)),(-np.sqrt(20),np.sqrt(20)),(0,np.sqrt(20))]
        starts=[(.4,.2,.7,0,.5),(0,0,.1,0,.1),(.8,1,1,.3,1)]
    else:
        bounds=[(.02,3),(0,20),(0,20)];starts=[(.4,.2,.5),(.15,0,.1),(1,1,1)]
    if data.stage=='BC': starts=[(.4,.2,.7,0,.5),(.15,0,.1,0,.1),(1,1,1,.3,1)]
    def fun(x):return profile(data,unpack(x,data.stage),reml)[0]
    fits=[minimize(fun,x,method='L-BFGS-B',bounds=bounds,options={'ftol':1e-10,'maxiter':200}) for x in starts]
    fit=min(fits,key=lambda f:f.fun);th=unpack(fit.x,data.stage);obj,b,s=profile(data,th,reml)
    return dict(objective=obj,beta=b,scale=s,corr=th[0],individual=s*th[1],shared=s*th[2],success=bool(fit.success),start_objectives=[f.fun for f in fits])


def predict_rms(test,beta):
    e=np.concatenate([z[:,:-1]@(beta-test.beta) for z in test.Z]);return np.sqrt(np.mean(e**2))


def verify():
    import stage_a as a
    maxq=maxld=maxobj=0.;cases=0
    # Regression to the independent Stage A reference (regular intercept only).
    z,s=a.generate(42,7,a.REGIMES['A1']);t=[np.arange(T,dtype=float)]*len(z)
    d=Fixture(list(z),t,[np.ones((T,1))]*len(z),s,a.BETA,'B',(.65,.5,np.array([[.5]])))
    for phi,vi,vg in [(0,0,0),(.65,.5,.5),(-.4,.1,1)]:
        Q,ld=quadratic(d,(phi,vi,np.array([[vg]])));qa,la=a.quad(a.stats(z,s),(phi,vi,vg))
        np.testing.assert_allclose(Q,qa,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(ld,la,rtol=1e-10,atol=1e-10)
    for seed in [200000,200001,200002]:
        fixtures=[generate_b(seed,7,r,l) for r in B_REGIMES for l in ['tanh','zero','collinear']]+[generate_c(seed,7,r) for r in C_REGIMES]
        for d in fixtures:
            assert np.all((d.sizes>=4)&(d.sizes<=8))
            for z,t,l in zip(d.Z,d.times,d.loadings):
                assert np.all(z[:,0]==1);assert len(t)<=8;assert np.max(abs(l))<=1
                if d.stage=='C':assert np.min(np.diff(t))>=.6-1e-12 and t[0]>=-.2 and t[-1]<=7.2
                else:assert np.allclose(z[:,2].sum(),0,atol=1e-12)
            for radius in [2.5*np.sqrt(T),4*np.sqrt(T)]:
                dc,_=clip(d,radius)
                assert max(np.linalg.norm(z) for z in dc.Z)<=radius+1e-12
                assert all(np.array_equal(z[:,0],zc[:,0]) for z,zc in zip(d.Z,dc.Z))
                assert all(np.array_equal(l,lc) for l,lc in zip(d.loadings,dc.loadings))
                rank=len(d.theta[2]);corr=d.theta[0]
                for th in [d.theta,(corr,0,np.zeros((rank,rank))),(corr,.1,np.ones((rank,rank))*.5)]:
                    q,l=quadratic(dc,th);qd,ld=quadratic(dc,th,'dense')
                    maxq=max(maxq,np.max(abs(q-qd)));maxld=max(maxld,abs(l-ld));np.testing.assert_allclose(q,qd,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(l,ld,rtol=1e-10,atol=1e-10)
                    for rem in [False,True]:
                        p=profile(dc,th,rem);pd=profile(dc,th,rem,'dense');maxobj=max(maxobj,abs(p[0]-pd[0]));np.testing.assert_allclose(p[0],pd[0],rtol=1e-10,atol=1e-10);np.testing.assert_allclose(p[1],pd[1],rtol=1e-10,atol=1e-10)
                    cases+=1
    print('Stage A reduction and',cases,'B/C dense vs Woodbury checks passed',maxq,maxld,maxobj)


def diagnostic(reps=24):
    for name,gen,regs in [('B',generate_b,B_REGIMES),('C',generate_c,C_REGIMES)]:
        for reg in regs:
            for groups in [32,256]:
                losses=[]; shifts=[]; clips=[]
                for j in range(reps):
                    d=gen(200000+j,groups,reg);test=gen(300000+j,64,reg);dc,fr=clip(d,4*np.sqrt(T));clips.append(fr)
                    rank=len(d.theta[2]);ind=(0 if name=='B' else 3,0,np.zeros((rank,rank)))
                    # C independence is exact with OLS separately, not finite decay 3.
                    def ols(f):
                        z=np.concatenate(f.Z);return np.linalg.lstsq(z[:,:-1],z[:,-1],rcond=None)[0]
                    bs=[ols(d),profile(d,d.theta)[1],ols(dc),profile(dc,d.theta)[1]]
                    losses.append([predict_rms(test,b)**2 for b in bs]);shifts.append([np.linalg.norm(bs[2]-bs[0])**2,np.linalg.norm(bs[3]-bs[1])**2])
                L=np.array(losses);delta=L[:,1]-L[:,0];print(name,reg,groups,'clip',round(np.mean(clips),4),'pred RMSE raw OLS/GLS clipped OLS/GLS',np.round(np.sqrt(L.mean(0)),5),'raw GLS-OLS paired delta/se',round(delta.mean(),7),round(delta.std(ddof=1)/np.sqrt(reps),7),'clip shift',np.round(np.sqrt(np.mean(shifts,0)),5),flush=True)

if __name__=='__main__':
    verify();diagnostic()
