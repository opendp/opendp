import itertools
import math
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import minimize
from scipy.special import expit

# Fixed orthonormal frame, first r coordinates axial.
def basis(d,j,r=None,K=None):
    inds=list(itertools.combinations_with_replacement(range(d),j))
    if r is not None:
        inds=[i for i in inds if sum(x>=r for x in i)<=K]
    e=np.array([np.bincount(i,minlength=d) for i in inds])
    c=np.array([math.sqrt(math.factorial(j)/math.prod(math.factorial(int(k)) for k in row)) for row in e])
    return e,c

def feat(x,e,c):
    return np.prod(np.asarray(x)[...,None,:]**e,axis=-1)*c

def grad(x,e,c):
    D=np.eye(len(x),dtype=int)
    exp=np.maximum(e[:,None,:]-D[None,:,:],0)
    return np.prod(x[None,None,:]**exp,axis=-1)*c[:,None]*e

rng=np.random.default_rng(291149)
err_kernel=err_energy=err_value=err_grad=err_hess=0.
checks=0; max_bound_ratio=0.
for d,r in [(3,1),(4,2),(7,1),(7,3)]:
    e,c=basis(d,4,r,2)
    for _ in range(100):
        u,v=rng.normal(size=(2,d)); u/=max(1,np.linalg.norm(u));v/=max(1,np.linalg.norm(v))
        a=u[:r]@v[:r]; b=u[r:]@v[r:]
        p=a**4+4*a**3*b+6*a*a*b*b
        actual=feat(u,e,c)@feat(v,e,c)
        err_kernel=max(err_kernel,abs(actual-p)); assert abs(actual-p)<1e-12
        q=u[:r]@u[:r];s=u[r:]@u[r:]
        actual=feat(u,e,c)@feat(u,e,c)
        err_energy=max(err_energy,abs(actual-(q**4+4*q**3*s+6*q*q*s*s)))
        assert actual<=1+1e-12
        t=rng.normal(size=d);t[:r]*=2/max(1,np.linalg.norm(t[:r]));t[r:]*=.6/max(1,np.linalg.norm(t[r:]))
        A=u[:r]@t[:r];B=u[r:]@t[r:]
        rem=4*A*B**3+B**4
        ev=(u@t)**4-feat(u,e,c)@feat(t,e,c)
        eg=4*(u@t)**3*u-grad(t,e,c).T@feat(u,e,c)
        exact=np.r_[4*B**3*u[:r],(12*A*B**2+4*B**3)*u[r:]]
        err_value=max(err_value,abs(ev-rem));err_grad=max(err_grad,np.max(np.abs(eg-exact)))
        assert abs(ev-rem)<1e-11; assert np.allclose(eg,exact,atol=1e-11)
        R=np.linalg.norm(t[:r]);S=np.linalg.norm(t[r:]); bound=math.hypot(4*S**3,12*R*S*S+4*S**3)
        if bound>0: max_bound_ratio=max(max_bound_ratio,np.linalg.norm(eg)/bound)
        assert np.linalg.norm(eg)<=bound+1e-11
        t[r:]=0
        # Exact value, gradient and Hessian at the public subspace. Hessian
        # checked directly via second monomial derivatives, not differences.
        D=np.eye(d,dtype=int)
        H=np.zeros((d,d));f=feat(u,e,c)
        for i,j in itertools.product(range(d),repeat=2):
            power=np.maximum(e-D[i]-D[j],0)
            H[i,j]=f@(c*e[:,i]*(e[:,j]-(i==j))*np.prod(t**power,axis=-1))
        exactH=12*(u@t)**2*np.outer(u,u)
        err_hess=max(err_hess,np.max(np.abs(H-exactH)))
        assert np.allclose(H,exactH,atol=1e-11)
        checks+=1
print('identity checks',checks,'kernel',err_kernel,'energy',err_energy,'value',err_value,'gradient',err_grad,'Hessian',err_hess,'max gradient bound ratio',max_bound_ratio)

# Compare exact/full and selected quartic dictionaries with matched projected
# Gaussian noise. Synthetic constrained sample target, known public axis.
# This is a within-polynomial approximation experiment, not a comparison to
# source adaptive moments or a claim of global optimality of a local decoder.
rng=np.random.default_rng(291150)
d=6;r=1;R=3.;rho=1.;lam=.02;reps=6
poly=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),4,domain=[-R,R]).convert(kind=Polynomial)
a=np.array([-.5,poly.coef[2],poly.coef[4]])
c=np.abs(a)*np.array([1,2*R,4*R**3]);p=c/c.sum()
bs=[basis(d,j) for j in [1,2,4]]
mask=bs[-1][0][:,r:].sum(axis=1)<=2
small=bs[:2]+[(bs[-1][0][mask],bs[-1][1][mask])]
print('d6 full and selected coordinates',sum(len(b[0]) for b in bs),sum(len(b[0]) for b in small),'weights',p)

def fit(fun,cap):
    # common constraint ||theta||<=R, ||transverse||<=cap
    def ball(t):
        t=t.copy();t[1:]/=max(1,np.linalg.norm(t[1:])/cap);t/=max(1,np.linalg.norm(t)/R);return t
    z=minimize(fun,np.zeros(d),jac=True,method='SLSQP',constraints=[{'type':'ineq','fun':lambda t:R*R-t@t,'jac':lambda t:-2*t},{'type':'ineq','fun':lambda t:cap*cap-t[1:]@t[1:],'jac':lambda t:np.r_[0.,-2*t[1:]]}],options={'ftol':1e-11,'maxiter':100})
    return ball(z.x),z.success

def moment_obj(Q,bb,n):
    def obj(t):
        val=lam*t@t/2; g=lam*t.copy()
        for aj,q,(e,c) in zip(a,Q,bb):
            val+=aj*(q@feat(t,e,c))/n;g+=aj*(q@grad(t,e,c))/n
        return val,g
    return obj

for n in [128,512]:
    for angle in [0.,30.,60.]:
        cap=1.2; th=np.zeros(d);th[:2]=2*np.array([np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))]);rows=[];flags=0
        for k in range(reps):
            X=rng.normal(size=(n,d));X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True));U=X*(2*rng.binomial(1,expit(X@th))-1)[:,None]
            xt=rng.normal(size=(256,d));xt/=np.maximum(1,np.linalg.norm(xt,axis=1,keepdims=True));pt=expit(xt@th)
            M=[feat(U,e,c).sum(axis=0) for e,c in bs]; Q=[m+rng.normal(size=len(m))/np.sqrt(2*rho*pi) for m,pi in zip(M,p)]
            sub=lambda v:v[:2]+[v[-1][mask]]
            def true_obj(t):return np.logaddexp(0,-U@t).mean()+lam*t@t/2,-U.T@expit(-U@t)/n+lam*t
            oracle,ok=fit(true_obj,cap);flags+=not ok
            methods=[]
            for m,b in [(M,bs),(sub(M),small),(Q,bs),(sub(Q),small)]:
                z,ok=fit(moment_obj(m,b,n),cap);flags+=not ok;methods.append(z)
            rows.append([[np.sum((z-oracle)**2),np.mean((expit(xt@z)-pt)**2)] for z in methods]+[[0,np.mean((expit(xt@oracle)-pt)**2)]])
        A=np.array(rows);m=A.mean(axis=0); diff=A[:,3,0]-A[:,2,0]
        print('FIT',n,angle,'cap',cap,'failures',flags,'sample MSE',m[:,0],'prediction',m[:,1],'paired selected minus full noisy',diff.mean(),diff.std(ddof=1)/np.sqrt(reps))
