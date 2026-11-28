"""Research-only rotationally invariant quartic logistic precision design."""
import itertools
import json
import math
from pathlib import Path
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import minimize


def blocks(d):
    return [(np.array([2,4]),np.array([1/np.sqrt(d),np.sqrt(3/(d*(d+2)))]),np.array([1.,0,0,0,0])),
            (np.array([2,4]),np.array([1.,np.sqrt(6/(d+4))]),np.array([-1/d,0,1.,0,0])),
            (np.array([4]),np.array([1.]),np.array([3/((d+2)*(d+4)),0,-6/(d+4),0,1.]))]


def coefficients(d,R):
    grid=R*np.cos(np.pi*(np.arange(128)+.5)/128)
    a=Chebyshev.fit(grid,np.logaddexp(grid/2,-grid/2),4,domain=[-R,R]).convert(kind=Polynomial).coef
    W=[]
    for k,s,h in blocks(d):
        v=a[k]*s*R**(k-1)
        W.append(np.outer(v,v)*(np.outer(k,k)*h.sum()+(d-1)*np.dot(np.arange(5),h)))
    return W


def polynomials(d):
    # Each coefficient tensor is in power coordinates r,s,c on [0,1]^3.
    # Choose negative inner product for the signed linear block; even blocks unchanged.
    out=[]
    p=np.zeros((9,9,5));p[2,0,0]=p[0,2,0]=1;p[1,1,1]=2;out.append(p)
    for k,scale,h in blocks(d):
        for i,j in zip(*np.triu_indices(len(k))):
            a,b=k[i],k[j]; p=np.zeros((9,9,5))
            p[a+b,0,0]+=h.sum();p[0,a+b,0]+=h.sum()
            p[a,b,:]-=h;p[b,a,:]-=h
            p*=scale[i]*scale[j]*(1 if i==j else 2);out.append(p)
    return np.array(out)


def power_to_bernstein(p):
    for axis,n in enumerate(p.shape):
        B=np.array([[math.comb(i,j)/math.comb(n-1,j) if j<=i else 0 for j in range(n)] for i in range(n)])
        p=np.moveaxis(np.tensordot(B,p,axes=(1,axis)),0,axis)
    return p


def split(p,axis):
    a=np.moveaxis(p,axis,0).copy();left=[a[0].copy()];right=[a[-1].copy()]
    while len(a)>1:
        a=(a[1:]+a[:-1])/2;left.append(a[0].copy());right.append(a[-1].copy())
    return np.moveaxis(np.array(left),0,axis),np.moveaxis(np.array(right[::-1]),0,axis)


def upper_bound(p,target=1.0002,maxdepth=24):
    stack=[(power_to_bernstein(p),0)];upper=0.;leaves=0
    while stack:
        b,depth=stack.pop();u=b.max()
        if u<=target or depth>=maxdepth:
            upper=max(upper,u);leaves+=1
        else:
            # split along the direction with largest control-point variation
            axis=max(range(3),key=lambda i:np.max(np.abs(np.diff(b,axis=i))))
            stack.extend((x,depth+1) for x in split(b,axis))
    return upper,leaves


def matrices(w):
    return [np.array([[w[1],w[2]],[w[2],w[3]]]),np.array([[w[4],w[5]],[w[5],w[6]]]),np.array([[w[7]]])]


def objective(w,W,d):
    val=.25*d/w[0];grad=[-.25*d/w[0]**2]
    for P,A in zip(matrices(w),W):
        # SLSQP can temporarily leave the positive definite region.
        if np.linalg.eigvalsh(P)[0]<=0: return 1e12,np.zeros(8)
        inv=np.linalg.inv(P);val+=np.trace(inv@A);G=-inv@A@inv
        grad.extend(G[np.triu_indices(len(P))]*np.array([1,2,1] if len(P)==2 else [1]))
    return val,np.array(grad)


def solve(d,R):
    W=coefficients(d,R);p=polynomials(d)
    r,s,c=np.meshgrid(np.linspace(0,1,13),np.linspace(0,1,13),np.linspace(0,1,21),indexing='ij')
    grid=np.stack([np.polynomial.polynomial.polyval3d(r,s,c,q).ravel() for q in p],axis=1)
    # Original isotropic-by-degree precisions embedded into harmonic blocks.
    B=np.array([[1,0,0],[0,1,0],[0,0,0],[0,0,1],[0,1,0],[0,0,0],[0,0,1],[0,0,1]])
    A=np.array([.25*d,sum(M[0,0] for M in W[:2]),sum(M[-1,-1] for M in W)])
    # Degree 4 includes scalar, H2 and H4; degree 2 excludes H4.
    C=grid@B;scale=A.sum()
    opt=minimize(lambda x:np.sum(A/x)/scale,np.array([.24,.08,.015]),jac=lambda x:-A/x**2/scale,
                 bounds=[(1e-8,None)]*3,constraints=[dict(type='ineq',fun=lambda x:1-C@x,jac=lambda x:-C)],method='SLSQP',options=dict(ftol=1e-9,maxiter=300))
    if not opt.success and np.max(C@opt.x)>1.00001:raise RuntimeError(opt.message)
    w0=B@opt.x;u0,_=upper_bound(np.tensordot(w0,p,axes=1));w0/=max(1,u0)
    def pd(w):return np.array([w[1]*w[3]-w[2]**2,w[4]*w[6]-w[5]**2])-1e-12
    def pdjac(w):return np.array([[0,w[3],-2*w[2],w[1],0,0,0,0],[0,0,0,0,w[6],-2*w[5],w[4],0]])
    bounds=[(1e-8,None) if i not in [2,5] else (None,None) for i in range(8)]
    res=minimize(lambda w:objective(w,W,d)[0]/scale,w0,jac=lambda w:objective(w,W,d)[1]/scale,bounds=bounds,
                 constraints=[dict(type='ineq',fun=lambda w:1-grid@w,jac=lambda w:-grid),dict(type='ineq',fun=pd,jac=pdjac)],method='SLSQP',options=dict(ftol=1e-10,maxiter=400))
    if not res.success and (np.max(grid@res.x)>1.00001 or min(pd(res.x))<0):raise RuntimeError(res.message)
    u,leaves=upper_bound(np.tensordot(res.x,p,axes=1));w=res.x/max(1,u)
    # This is an upper bound by Bernstein convex hull in real arithmetic,
    # evaluated in floating point. Not a certified implementation.
    v0=objective(w0,W,d)[0];v=objective(w,W,d)[0]
    return dict(d=d,R=R,diagonal=v0,harmonic=v,ratio=v/v0,upper=float(u),leaves=leaves,weights=w.tolist())


if __name__=='__main__':
    result=[solve(d,R) for d,R in itertools.product([2,3,6,12,30],[.5,1.,2.,3.,4.])]
    Path(__file__).with_name('harmonic-results.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in result:print(r['d'],r['R'],round(r['ratio'],5),round(r['upper'],6),r['leaves'])
