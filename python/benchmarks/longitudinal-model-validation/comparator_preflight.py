"""TASK-012 source-contract checks, not a private utility benchmark.

Narrow case: unknown count, unweighted row add/remove, no intercept.
Idealized equations of pinned opendp-models main; no native DP call.
"""
import importlib.util
import numpy as np
from scipy.optimize import minimize, check_grad
from scipy.special import expit
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.datasets import load_diabetes, load_breast_cancer


def clip(x, radius):
    x = np.asarray(x, dtype=float)
    return x * np.minimum(1, radius / np.maximum(np.linalg.norm(x, axis=1), 1e-100))[:, None]


def svec(M):
    i, j = np.triu_indices(len(M))
    return M[i, j] * np.where(i == j, 1, np.sqrt(2))


def spectral_floor(d, sd, failure=.05):
    return sd * min(np.sqrt(2*d) + np.sqrt(-2*np.log(failure)),
                    np.sqrt((d+1)*np.log(d/failure)))


def symnoise(rng, d):
    a = rng.normal(size=(d,d))
    return (a+a.T)/2


def ridge_equation(X, y, alpha, R, Y, rho, rng):
    # Source unknown-size no-intercept Gram and cross precision both 1.
    sd = 1/np.sqrt(rho) if rho else 0.
    d = X.shape[1]
    Q = X.T@X + R**2*sd*symnoise(rng,d)
    c = X.T@y + R*Y*sd*rng.normal(size=d)
    w,U=np.linalg.eigh(Q)
    Q = (U*np.maximum(w,max(np.finfo(float).tiny,spectral_floor(d,R**2*sd))))@U.T
    return np.linalg.solve(Q+alpha*np.eye(d),c)


def score(X,y,b,family,epsilon=1.):
    if family=='logistic':
        p=expit(X@b)
        return p*(1-p),y-p,.25,1.
    r=y-X@b
    return epsilon/np.maximum(epsilon,abs(r)),np.clip(r,-epsilon,epsilon),1.,epsilon


def adaptive_step(X,y,b,alpha,R,rho,rng,family,epsilon=1.,step_bound=1.):
    w,r,hmax,rmax=score(X,y,b,family,epsilon)
    sd=1/np.sqrt(rho) if rho else 0.
    d=len(b)
    H=X.T@(w[:,None]*X)+hmax*R**2*sd*symnoise(rng,d)
    g=X.T@r-alpha*b+R*rmax*sd*rng.normal(size=d)
    vals,U=np.linalg.eigh(H)
    H=(U*np.maximum(vals,max(np.finfo(float).eps,spectral_floor(d,hmax*R**2*sd))))@U.T
    delta=np.linalg.solve(H+alpha*np.eye(d),g)
    return b+delta*min(1.,step_bound/max(np.linalg.norm(delta),1e-100))


def objective(X,y,b,alpha,family,epsilon=1.):
    if family=='logistic':
        t=X@b
        loss=np.logaddexp(0,t)-y*t
    else:
        r=abs(y-X@b)
        loss=np.where(r<=epsilon,.5*r*r,epsilon*(r-.5*epsilon))
    return loss.sum()+.5*alpha*(b@b)


def main():
    for m in ('opendp','opendp_models','numpy','scipy','sklearn'):
        print(m, bool(importlib.util.find_spec(m)))
    for fn in (load_diabetes,load_breast_cancer):
        X,y=fn(return_X_y=True)
        print('packaged public dataset',fn.__name__,X.shape,y.shape)
    rng=np.random.default_rng(712012)
    X=clip(rng.normal(size=(128,5)),1.); y=np.clip(X@rng.normal(size=5)+rng.normal(size=128),-1.,1.)
    target=(rng.random(len(X))<expit(X@rng.normal(size=5))).astype(float)
    worst_ridge=worst_log=worst_hub=worst_grad=0.; max_radius=0.
    for alpha in (.4,4.,40.):
        b=ridge_equation(X,y,alpha,1.,1.,0.,rng)
        ref=Ridge(alpha=alpha,fit_intercept=False).fit(X,y).coef_
        worst_ridge=max(worst_ridge,np.max(abs(b-ref)))
        np.testing.assert_allclose(b,ref,rtol=1e-10,atol=1e-10)
        for family,t in [('logistic',target),('huber',y)]:
            b=np.zeros(X.shape[1]); eps=.5
            grad=lambda z: -X.T@score(X,t,z,family,eps)[1]+alpha*z
            obj=lambda z: objective(X,t,z,alpha,family,eps)
            for _ in range(100):
                b=adaptive_step(X,t,b,alpha,1.,0.,rng,family,eps)
            ref=minimize(obj,np.zeros(len(b)),jac=grad,method='BFGS',options={'gtol':1e-10})
            np.testing.assert_allclose(b,ref.x,atol=1e-7,rtol=1e-7)
            assert np.linalg.norm(grad(b))<1e-8
            if family=='logistic':
                sk=LogisticRegression(C=1/alpha,fit_intercept=False,tol=1e-12,max_iter=1000).fit(X,t).coef_[0]
                worst_log=max(worst_log,np.max(abs(b-sk)))
                np.testing.assert_allclose(b,sk,atol=1e-7,rtol=1e-7)
            else:worst_hub=max(worst_hub,np.max(abs(b-ref.x)))
            worst_grad=max(worst_grad,check_grad(obj,grad,rng.normal(size=len(b))))
    # Actual normalized row atoms; no fixed-count or weighted encoding claimed.
    for _ in range(1000):
        x=clip(rng.normal(size=(1,5)),1.)[0];b=rng.normal(size=5)*4
        for family,t in [('logistic',np.array([rng.integers(2)])),('huber',np.array([rng.uniform(-1,1)]))]:
            w,r,hmax,rmax=score(x[None],t,b,family,.5)
            atom=np.r_[svec(np.outer(x,x)*w[0]/hmax),x*r[0]/rmax]
            max_radius=max(max_radius,np.linalg.norm(atom))
            assert np.linalg.norm(atom)<=np.sqrt(2)+1e-12
    print('max ridge/sklearn discrepancy',worst_ridge)
    print('max logistic/sklearn discrepancy',worst_log)
    print('max Huber/SciPy discrepancy',worst_hub)
    print('max finite-difference gradient diagnostic',worst_grad)
    print('2000 normalized local score/curvature checks, max norm',max_radius,'safe',np.sqrt(2))
    print('No noisy utility comparison or native mechanism executed.')


if __name__=='__main__':main()
