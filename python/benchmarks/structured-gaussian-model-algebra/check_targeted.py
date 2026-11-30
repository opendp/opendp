import numpy as np
from scipy.optimize import minimize

rng = np.random.default_rng(291132)


def gls(H, J, a):
    U = np.linalg.solve(H, J)
    return U @ np.linalg.solve(J.T @ U, a)


def solve(S, J, a, C, gamma):
    m, p = J.shape
    n = len(C)
    l0 = gls(S, J, a)
    z0 = np.r_[l0, np.max((C @ l0)**2)]
    def f(z):
        return z[:-1] @ S @ z[:-1] + gamma*z[-1]
    def df(z):
        return np.r_[2*S @ z[:-1], gamma]
    eq = np.c_[J.T, np.zeros(p)]
    def slack(z):
        return z[-1] - (C @ z[:-1])**2
    def dslack(z):
        return np.c_[-2*(C @ z[:-1])[:, None]*C, np.ones(n)]
    primal = minimize(f, z0, jac=df, method='SLSQP',
        constraints=[{'type':'eq','fun':lambda z:eq@z-a,'jac':lambda z:eq},
                     {'type':'ineq','fun':slack,'jac':dslack}],
        options={'ftol':1e-11,'maxiter':500})
    # Use an actual feasible l and recompute its max change rather than trusting t.
    l = primal.x[:-1]
    l += J @ np.linalg.solve(J.T @ J, a-J.T@l)
    upper = l@S@l + gamma*np.max((C@l)**2)
    def dual(w):
        H = S + gamma*C.T@(w[:,None]*C)
        l = gls(H,J,a)
        return -(l@H@l), -gamma*(C@l)**2
    dualfit = minimize(dual, np.ones(n)/n, jac=True, method='SLSQP',
        bounds=[(0,1)]*n,
        constraints=[{'type':'eq','fun':lambda w:w.sum()-1,'jac':lambda w:np.ones(n)}],
        options={'ftol':1e-12,'maxiter':500})
    w = np.maximum(dualfit.x,0); w/=w.sum()
    lower = -dual(w)[0]
    baseline = l0@S@l0 + gamma*np.max((C@l0)**2)
    return upper, lower, baseline, primal.success, dualfit.success

ratios=[]; improvements=[]; failures=0
for m in range(3,9):
    for trial in range(10):
        B=rng.normal(size=(m,m)); S=B@B.T+.5*np.eye(m)
        J=rng.normal(size=(m,2)); a=np.array([1.,0.])
        C=rng.normal(size=(2*m+4,m))
        for gamma in [.1,1.,10.]:
            u,l,b,ps,ds=solve(S,J,a,C,gamma)
            failures += not(ps and ds)
            ratios.append(u/l); improvements.append(b/u)
            assert u/l>=1-1e-8 and u/l<1.00001
print('cases',len(ratios),'solver status failures',failures)
print('max upper/lower',max(ratios))
print('sampling GLS risk / targeted risk min median max',np.min(improvements),np.median(improvements),np.max(improvements))
for g in [.1,1.,3.,10.]:
    u,l,b,ps,ds=solve(np.diag([1.,4.]),np.ones((2,1)),np.ones(1),np.eye(2),g)
    w=max(.5,4/(5+g))
    exact=w*w+4*(1-w)**2+g*w*w
    assert np.isclose(u,exact,rtol=1e-8)
    print('toy gamma',g,'weight',w,'exact risk',exact,'GLS ratio',b/u)
