import itertools
import math
import numpy as np
from scipy.special import expit
from numpy.polynomial import Chebyshev, Polynomial

rng = np.random.default_rng(291146)

def basis(d, j):
    inds = list(itertools.combinations_with_replacement(range(d), j))
    exps = np.array([np.bincount(i, minlength=d) for i in inds])
    coeff = np.array([np.sqrt(math.factorial(j) / math.prod(math.factorial(int(k)) for k in e)) for e in exps])
    return exps, coeff

def feat(x, exps, coeff):
    return np.prod(np.asarray(x)[..., None, :] ** exps, axis=-1) * coeff

def dfeat(x, exps, coeff):
    d = len(x)
    out = []
    for k in range(d):
        e = exps.copy()
        e[:, k] = np.maximum(e[:, k]-1,0)
        out.append(np.prod(x[None,:]**e,axis=-1)*coeff*exps[:,k])
    return np.array(out).T

# Exact coordinate inner products, derivative norm and covariance identities.
max_kernel=max_grad=0.
checks=0
for d in (2,4,8):
    for j in (1,2,3,4,6):
        e,c=basis(d,j)
        for _ in range(20):
            u,v=rng.normal(size=(2,d)); u/=max(1,np.linalg.norm(u)); v/=max(1,np.linalg.norm(v))
            f,g=feat(u,e,c),feat(v,e,c)
            max_kernel=max(max_kernel,abs(f@g-(u@v)**j))
            df=dfeat(u,e,c); r=np.linalg.norm(u)
            true=j*r**(2*j-2)*np.eye(d)
            if j>1: true+=j*(j-1)*r**(2*j-4)*np.outer(u,u)
            max_grad=max(max_grad,np.max(abs(df.T@df-true)))
            assert np.allclose(df.T@df,true,atol=1e-10)
            assert np.isclose(f@g,(u@v)**j,atol=1e-10)
            checks+=1
print('identity checks',checks,'max kernel discrepancy',max_kernel,'max derivative Gram discrepancy',max_grad)

# Deterministic approximation/noise tradeoff. Approximate log cosh(t/2),
# then add the exact linear term -t/2. Chebyshev fit on public interval [-R,R].
# Use exact analytic coefficient derivatives, with grid error only diagnostic.
for R in (1.,2.,4.,8.):
    grid=np.linspace(-R,R,40001)
    for J in (2,4,6,8):
        poly=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),J,domain=[-R,R]).convert(kind=Polynomial)
        coeff=poly.coef.copy(); coeff[1::2]=0
        a=np.r_[-.5,coeff[2:J+1:2]]; degrees=np.r_[1,np.arange(2,J+1,2)]
        c=np.abs(a)*degrees*R**(degrees-1)
        # Axial fixed-candidate variance is sum c_j^2 / w_j^2 / (2rho).
        # w_j^2 proportional to c_j minimizes this variance at ||theta||=R.
        w2=c/c.sum()
        p=Polynomial(coeff)
        err=np.max(np.abs(p.deriv()(grid)-.5*np.tanh(grid/2)))
        dims=sum(math.comb(4+int(j)-1,int(j)) for j in degrees)
        print('R',R,'degree',J,'d4 coords',dims,'deriv grid err',f'{err:.8g}','axial sd rho1',f'{c.sum()/np.sqrt(2):.8g}','weights squared',np.round(w2,6))

# Small source-equation comparison, no native OpenDP. All polynomial releases
# are alternatives, not simultaneous outputs. Use a public ball for polynomial
# approximation; show source comparator as-is and projected as postprocessing.
from scipy.optimize import minimize
import time

def ball(t,R):
    return t/max(1,np.linalg.norm(t)/R)

def fit(fun,d,R):
    res=minimize(fun,np.zeros(d),jac=True,method='SLSQP',constraints=[{'type':'ineq','fun':lambda t:R*R-t@t,'jac':lambda t:-2*t}],options={'maxiter':100,'ftol':1e-11})
    t=ball(res.x,R)
    return t,res.success,np.linalg.norm(t-ball(t-fun(t)[1],R))

def log_fun(U,lam):
    def fun(t):
        s=U@t
        return np.logaddexp(0,-s).mean()+lam*t@t/2,-U.T@expit(-s)/len(U)+lam*t
    return fun

def source(U,lam,rho):
    n,d=U.shape; t=np.zeros(d); sd=np.sqrt(10/rho); hs=.25*sd
    floor=hs*min(np.sqrt(2*d)+np.sqrt(-2*np.log(.05)),np.sqrt((d+1)*np.log(d/.05)))
    for _ in range(10):
        p=expit(-U@t); H=U.T@((p*(1-p))[:,None]*U)
        z=rng.normal(size=(d,d)); H+=hs*(z+z.T)/2
        ev,V=np.linalg.eigh(H); H=(V*np.maximum(ev,floor))@V.T+n*lam*np.eye(d)
        g=U.T@p-n*lam*t+sd*rng.normal(size=d)
        t+=ball(np.linalg.solve(H,g),1.)
    return t

rng=np.random.default_rng(291147)
d=4;rho=1.;lam=.01; reps=40
for R in (2.,4.):
    # Fixed public polynomial degrees and precision; no raw-data-dependent tuning.
    models={}
    for J in (2,4,6):
        pol=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),J,domain=[-R,R]).convert(kind=Polynomial)
        deg=np.r_[1,np.arange(2,J+1,2)]
        a=np.r_[-.5,pol.coef[2:J+1:2]]
        c=np.abs(a)*deg*R**(deg-1); w=np.sqrt(c/c.sum())
        models[J]=(a,w,[basis(d,int(j)) for j in deg])
    for n in (128,2048):
        errors=[]; flags=[]; residuals=[]; source_boundary=0; start=time.perf_counter()
        for rep in range(reps):
            X=rng.normal(size=(n,d)); X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
            true=np.array([.8*R,0,0,0]); y=2*rng.binomial(1,expit(X@true))-1; U=y[:,None]*X
            xt=rng.normal(size=(512,d));xt/=np.maximum(1,np.linalg.norm(xt,axis=1,keepdims=True)); pt=expit(xt@true)
            oracle,ok,stat=fit(log_fun(U,lam),d,R); assert ok
            s=source(U,lam,rho); source_boundary+=np.linalg.norm(s)>R; sc=ball(s,R)
            # Errors relative to constrained sample oracle and scientific probability.
            fits=[s,sc,oracle]
            for J,(a,w,bs) in models.items():
                M=[feat(U,e,c).sum(axis=0) for e,c in bs]
                for noisy in (False,True):
                    Q=[m+(rng.normal(size=len(m))/(np.sqrt(2*rho)*wj) if noisy else 0) for m,wj in zip(M,w)]
                    def fun(t):
                        val=lam*t@t/2; grad=lam*t.copy()
                        for aj,q,(e,c) in zip(a,Q,bs):
                            val+=aj*(q@feat(t,e,c))/n
                            grad+=aj*(q@dfeat(t,e,c))/n
                        return val,grad
                    b,ok,stat=fit(fun,d,R); flags.append(not ok);residuals.append(stat); fits.append(b)
            errors.append([[np.sum((b-oracle)**2),np.mean((expit(xt@b)-pt)**2)] for b in fits])
        err=np.array(errors); means=err.mean(axis=0)
        # Noisy poly degree 4 at index 6, compare with capped source at index 1.
        paired=err[:,6,0]-err[:,1,0]
        print('FIT R,n',R,n,'source beyond R',source_boundary,'failed polynomial solves',sum(flags),'max projected residual',max(residuals),'elapsed',round(time.perf_counter()-start,3))
        print('  methods source,source_cap,oracle,2_exact,2_noisy,4_exact,4_noisy,6_exact,6_noisy')
        print('  sample MSE',np.round(means[:,0],8))
        print('  probability MSE',np.round(means[:,1],8))
        print('  paired degree4-source_cap sample MSE diff,SE',paired.mean(),paired.std(ddof=1)/np.sqrt(reps))
