import numpy as np
from scipy.special import expit
from scipy.optimize import minimize

rng = np.random.default_rng(291143)
M = 2.0
rho = 1.0

def ball(x):
    return x / max(1., np.linalg.norm(x)/M)

def loss_grad(X,y,t,family):
    r = X @ t - y
    if family == 'ridge': return .5*r*r, r
    if family == 'huber':
        c=.5; a=np.abs(r)
        return np.where(a<=c,.5*r*r,c*(a-.5*c)), np.clip(r,-c,c)
    if family == 'logistic':
        u=X@t
        return np.logaddexp(0,u)-y*u, expit(u)-y
    raise ValueError(family)

def solve(X,y,n0,lam,family):
    def fun(t):
        v,g=loss_grad(X,y,t,family)
        return v.sum()/n0 + lam*np.dot(t,t)/2, X.T@g/n0 + lam*t
    z=minimize(fun,np.zeros(X.shape[1]),jac=True,method='SLSQP',
       constraints=[{'type':'ineq','fun':lambda t:M*M-t@t,'jac':lambda t:-2*t}],
       options={'ftol':1e-13,'maxiter':200})
    t=ball(z.x); v,g=fun(t)
    residual=np.linalg.norm(g)
    if np.linalg.norm(t)>=M-1e-9:
        # Diagnostic, not a certified KKT residual.
        residual=np.linalg.norm(t-ball(t-g))
    return t,residual,z.success

def dataset(n,d,family):
    X=rng.normal(size=(n,d));X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
    true=np.zeros(d);true[:min(d,2)]=[.8,-.6][:min(d,2)]
    if family=='logistic': y=rng.binomial(1,expit(X@true))
    else:
        e=rng.normal(0,.2,n)
        if family=='huber':e+=rng.binomial(1,.1,n)*rng.normal(0,3,n)
        y=X@true+e
        if family=='ridge':y=np.clip(y,-1,1)
    return X,y,true

# Exact-minimizer bound diagnostics under actual additions; numerical solve
# is not a certified stable transformation.
worst=0.; maxres=0.;fail=0
for family,B in [('ridge',M+1),('huber',.5),('logistic',1.)]:
    for lam in [.02,.2]:
        for _ in range(50):
            X,y,_=dataset(65,4,family)
            a,ra,sa=solve(X[:-1],y[:-1],64,lam,family)
            b,rb,sb=solve(X,y,64,lam,family)
            maxres=max(maxres,ra,rb);fail+=not(sa and sb)
            q=np.linalg.norm(a-b)/(B/(64*lam));worst=max(worst,q)
            assert q<=1+1e-6
print('adjacent',300,'max ratio',worst,'max projected stationarity diagnostic',maxres,'non-success flags',fail)

# Simple research competitors, not implementations of opendp-models.
# Target: same regularized constrained sample minimizer, matched ideal rho.
# At n<=2*n0 gradient Lipschitz bound <=2*L+lam.
for family,B,L in [('ridge',M+1,1.),('huber',.5,1.),('logistic',1.,.25)]:
    for n in [128,2048]:
        for lam in [.02,.2]:
            d=4; rows=[]
            for rep in range(40):
                X,y,true=dataset(n,d,family); oracle,_,_=solve(X,y,n,lam,family)
                direct=ball(oracle+rng.normal(size=d)*B/(n*lam*np.sqrt(2*rho)))
                t=np.zeros(d); steps=24
                for k in range(steps):
                    _,g=loss_grad(X,y,t,family)
                    grad=X.T@g/n+lam*t+rng.normal(size=d)*B/(n*np.sqrt(2*rho/steps))
                    t=ball(t-grad/(2*L+lam))
                # Geometric budget allocation from public contraction bound.
                u=np.zeros(d); steps2=96; eta=1/(2*L+lam); q=1-eta*lam
                budget=q**np.arange(steps2-1,-1,-1);budget*=rho/budget.sum()
                for r in budget:
                    _,g=loss_grad(X,y,u,family)
                    grad=X.T@g/n+lam*u+rng.normal(size=d)*B/(n*np.sqrt(2*r))
                    u=ball(u-eta*grad)
                # Joint Gram/cross with radius sqrt(2); isometric noise.
                gram=None
                if family=='ridge':
                    A=X.T@X/n; c=X.T@y/n; noise=rng.normal(size=(d,d));noise=(noise+noise.T)/2
                    A+=noise/(n*np.sqrt(rho));c+=rng.normal(size=d)/(n*np.sqrt(rho))
                    ev,U=np.linalg.eigh(A);A=(U*np.maximum(ev,0))@U.T+lam*np.eye(d)
                    z=np.linalg.solve(A,c)
                    if np.linalg.norm(z)>M:
                        from scipy.optimize import brentq
                        lag=brentq(lambda u:np.linalg.norm(np.linalg.solve(A+u*np.eye(d),c))-M,0.,max(1.,np.linalg.norm(c)/M))
                        z=np.linalg.solve(A+lag*np.eye(d),c)
                    gram=z
                err=[np.sum((z-oracle)**2) for z in [direct,t,u]]
                if gram is not None:err.append(np.sum((gram-oracle)**2))
                rows.append(err)
            print(family,n,lam,'sample-target MSE direct/equal24/geometric96'+('/gram' if family=='ridge' else ''),np.mean(rows,axis=0))
