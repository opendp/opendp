import numpy as np
from scipy.special import expit

rng = np.random.default_rng(291144)
R=4.; rho=1.; lam=.02
knots=np.linspace(0,1,5); h=knots[1]-knots[0]
# Zero knot need not be measured: tanh(t*0/2)=0.
ks=knots[1:]
search=np.linspace(-R,R,1601)
score_nodes=np.linspace(-R,R,9)

def hats(v):
    return np.maximum(0.,1-np.abs(np.abs(v)[...,None]-knots)/h)

def atom(v):
    return np.concatenate([v[...,None],np.abs(v)[...,None]*hats(v)[...,1:]],axis=-1)

# Joint geometry for arbitrary positive semidefinite precision blocks on
# axial and transverse copies. Verify equality against actual 3D ball atoms.
vv=np.linspace(-1.,1.,20001); f=np.c_[np.ones(len(vv)),np.sign(vv)[:,None]*hats(vv)[:,1:]]
maxratio=0.
for _ in range(100):
    A=rng.normal(size=(5,5)); A=A.T@A
    B=rng.normal(size=(5,5)); B=B.T@B
    # This dense-grid max is a diagnostic, not a certified supremum.
    vals=vv**2*np.einsum('ni,ij,nj->n',f,A,f)+(1-vv**2)*np.einsum('ni,ij,nj->n',f,B,f)
    x=rng.normal(size=(1000,3)); x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True)); v=x[:,0]; F=np.c_[np.ones(len(v)),np.sign(v)[:,None]*hats(v)[:,1:]]
    actual=v**2*np.einsum('ni,ij,nj->n',F,A,F)+np.sum(x[:,1:]**2,axis=1)*np.einsum('ni,ij,nj->n',F,B,F)
    maxratio=max(maxratio,np.max(actual)/np.max(vals)); assert np.max(actual)<=np.max(vals)+1e-5
# Uniform interpolation score error, scaled by |v|<=1.
maxerr=0.
for t in np.linspace(-R,R,101):
    exact=-vv*expit(-t*vv)
    approx=(-vv+np.abs(vv)*(hats(vv)[:,1:]@np.tanh(t*ks/2)))/2
    err=np.max(np.abs(exact-approx)); bound=t*t*h*h/(48*np.sqrt(3))
    assert err<=bound+1e-13
    maxerr=max(maxerr,err/max(bound,1e-15))
print('100 precision configurations, 100000 ball atoms; max sampled/grid radius squared',maxratio,'max score error/bound',maxerr)

# Fit via global evaluation on same public parameter grid for all methods.
# For direct score-grid comparator integrate its piecewise linear interpolant.
# Exact Gaussian sensitivity for symmetric t grid: v^2 sum sigmoid(-t*v)^2
# is increasing in |v|, so max occurs at |v|=1.
rad_grid=np.linalg.norm(expit(-score_nodes))
# Trapezoid integral from -R; constant shift does not affect fit.
J=np.zeros((len(search),len(score_nodes)))
for k,(a,b) in enumerate(zip(score_nodes[:-1],score_nodes[1:])):
    w=np.clip(search-a,0,b-a); J[:,k]+=w-w*w/(2*(b-a)); J[:,k+1]+=w*w/(2*(b-a))
# Integrated decoded score: -q0*t/2 + qj*logcosh(t*k/2)/k.
# d/dt logcosh(t*k/2)/k = tanh(t*k/2)/2.
L=np.c_[-search/2,np.logaddexp(search[:,None]*ks/2,-search[:,None]*ks/2)/ks-np.log(2)/ks]
pen=lam*search**2/2
print('radius hat, linear, direct-grid',np.sqrt(2),np.sqrt(2),rad_grid)
for n in [128,2048]:
    for beta in [.5,3.]:
        errs=[]; preds=[]; sat=[]
        for _ in range(80):
            x=rng.uniform(-1,1,n); y=rng.choice([-1.,1.],n) # replace signs via actual logistic draw
            y=np.where(rng.random(n)<expit(beta*x),1.,-1.); v=y*x
            # Scientific conditional probability target and exact regularized empirical grid fit.
            exact=np.logaddexp(0,-search[:,None]*v).mean(1)+pen
            opt=search[np.argmin(exact)]
            q=atom(v).sum(0)
            ideal=search[np.argmin(L@q/n+pen)]
            hat=search[np.argmin(L@(q+rng.normal(size=len(q))/np.sqrt(rho))/n+pen)]
            # Reusable first-order score approximation at zero (exact ridge-like quadratic).
            a,b=np.sum(v),np.sum(v*v)
            lin0=search[np.argmin(-a*search/(2*n)+b*search**2/(8*n)+pen)]
            a,b=np.array([a,b])+rng.normal(size=2)/np.sqrt(rho)
            lin=search[np.argmin(-a*search/(2*n)+b*search**2/(8*n)+pen)]
            # Full jointly released nine candidate scores; direct covariance is isotropic.
            g=(-v[:,None]*expit(-v[:,None]*score_nodes)).sum(0)
            grid0=search[np.argmin(J@g/n+pen)]
            grid=search[np.argmin(J@(g+rng.normal(size=len(g))*rad_grid/np.sqrt(2*rho))/n+pen)]
            fits=np.array([ideal,hat,lin0,lin,grid0,grid]); errs.append((fits-opt)**2)
            test=np.linspace(-1,1,201); preds.append(np.mean((expit(fits[:,None]*test)-expit(beta*test))**2,axis=1)); sat.append(np.abs(fits)==R)
        print(n,beta,'sample MSE hat0,hat,linear0,linear,grid0,grid',np.mean(errs,0),'prediction MSE',np.mean(preds,0),'boundary',np.mean(sat,0))
