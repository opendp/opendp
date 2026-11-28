"""Quartic logistic replacement: public radius mixture and paired fits (ideal arithmetic)."""
import itertools as it
import json
import math
from pathlib import Path
import sys
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.linalg import null_space
from scipy.optimize import minimize
from scipy.special import expit


def harmonic_blocks(d):
    return [(np.array([2,4]),np.array([1/np.sqrt(d),np.sqrt(3/(d*(d+2)))]),np.array([1.,0,0,0,0])),
            (np.array([2,4]),np.array([1.,np.sqrt(6/(d+4))]),np.array([-1/d,0,1.,0,0])),
            (np.array([4]),np.array([1.]),np.array([3/((d+2)*(d+4)),0,-6/(d+4),0,1.]))]


def workload(d,a,R,mixture):
    W=[]
    for k,s,h in harmonic_blocks(d):
        power=k[:,None]+k[None,:]-2
        v=a[k]*s
        W.append(np.outer(v,v)*R**power/(power+1 if mixture else 1)*
                 (np.outer(k,k)*h.sum()+(d-1)*np.dot(np.arange(5),h)))
    return W


def polynomials(d):
    p=np.zeros((9,9,5));p[2,0,0]=p[0,2,0]=1;p[1,1,1]=2;out=[p]
    for k,scale,h in harmonic_blocks(d):
        for i,j in zip(*np.triu_indices(len(k))):
            a,b=k[i],k[j];p=np.zeros((9,9,5));p[a+b,0,0]=p[0,a+b,0]=h.sum()
            p[a,b,:]-=h;p[b,a,:]-=h
            out.append(p*scale[i]*scale[j]*(1 if i==j else 2))
    return np.array(out)


def bernstein(p):
    for axis,n in enumerate(p.shape):
        B=np.array([[math.comb(i,j)/math.comb(n-1,j) if j<=i else 0 for j in range(n)] for i in range(n)])
        p=np.moveaxis(np.tensordot(B,p,axes=(1,axis)),0,axis)
    return p


def split(p,axis):
    a=np.moveaxis(p,axis,0);l=[a[0]];r=[a[-1]]
    while len(a)>1:
        a=(a[1:]+a[:-1])/2;l.append(a[0]);r.append(a[-1])
    return np.moveaxis(np.array(l),0,axis),np.moveaxis(np.array(r[::-1]),0,axis)


def upper(p):
    stack=[(bernstein(p),0)];u=0.
    while stack:
        b,depth=stack.pop();v=float(b.max())
        if v<=1.001 or depth>=15:u=max(u,v)
        else:
            axis=max(range(3),key=lambda i:np.max(np.abs(np.diff(b,axis=i))))
            stack.extend((x,depth+1) for x in split(b,axis))
    return u


def matrices(w):
    return [np.array([[w[1],w[2]],[w[2],w[3]]]),np.array([[w[4],w[5]],[w[5],w[6]]]),np.array([[w[7]]])]


def risk(w,W,d):
    val=d/(4*w[0]);grad=[-d/(4*w[0]**2)]
    for P,A in zip(matrices(w),W):
        if np.linalg.eigvalsh(P)[0]<=0:return 1e15,np.zeros(8)
        Q=np.linalg.inv(P);val+=np.trace(Q@A);G=-Q@A@Q
        grad.extend(G[np.triu_indices(len(P))]*([1,2,1] if len(P)==2 else [1]))
    return val,np.array(grad)


B=np.array([[1,0,0],[0,1,0],[0,0,0],[0,0,1],[0,1,0],[0,0,0],[0,0,1],[0,0,1]])


def design(d,a,R,mixture):
    W=workload(d,a,R,mixture);p=polynomials(d)
    r,s,c=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,9),np.linspace(0,1,17),indexing='ij')
    grid=np.stack([np.polynomial.polynomial.polyval3d(r,s,c,q).ravel() for q in p],axis=1)
    A=np.array([d/4,sum(M[0,0] for M in W[:2]),sum(M[-1,-1] for M in W)])
    scale=A.sum();C=grid@B
    opt=minimize(lambda w:np.sum(A/w)/scale,[.24,.08,.015],jac=lambda w:-A/w**2/scale,
                 bounds=[(1e-8,None)]*3,constraints=[dict(type='ineq',fun=lambda w:1-C@w,jac=lambda w:-C)],method='SLSQP',options=dict(ftol=1e-10,maxiter=250))
    w0=B@opt.x;w0/=max(1,upper(np.tensordot(w0,p,axes=1)))
    def pd(w):return np.array([w[1]*w[3]-w[2]**2,w[4]*w[6]-w[5]**2])-1e-12
    def pdjac(w):return np.array([[0,w[3],-2*w[2],w[1],0,0,0,0],[0,0,0,0,w[6],-2*w[5],w[4],0]])
    res=minimize(lambda w:risk(w,W,d)[0]/scale,w0,jac=lambda w:risk(w,W,d)[1]/scale,
                 bounds=[(1e-8,None) if i not in (2,5) else (None,None) for i in range(8)],
                 constraints=[dict(type='ineq',fun=lambda w:1-grid@w,jac=lambda w:-grid),dict(type='ineq',fun=pd,jac=pdjac)],
                 method='SLSQP',options=dict(ftol=1e-10,maxiter=300))
    w=res.x
    if min(pd(w))<0 or np.max(grid@w)>1.00001:raise RuntimeError(res.message)
    w=w/max(1,upper(np.tensordot(w,p,axes=1)))
    if risk(w,W,d)[0]>risk(w0,W,d)[0]:w=w0.copy()
    return w0,w


def basis(d,k):
    ix=np.array(list(it.combinations_with_replacement(range(d),k)))
    alpha=np.array([np.bincount(row,minlength=d) for row in ix]);s=np.sqrt([math.factorial(k)/math.prod(math.factorial(int(c)) for c in row) for row in alpha])
    return ix,alpha,s


def tensor(x,b):return np.prod(x[...,b[0]],axis=-1)*b[2]


def decomposition(d,b2,b4):
    _,a2,s2=b2;_,a4,s4=b4;lookup={tuple(a):i for i,a in enumerate(a4)}
    C=np.zeros((len(a2),len(a4)))
    for j,b in enumerate(a2):
        for i in range(d):
            a=b.copy();a[i]+=2;k=lookup[tuple(a)];C[j,k]=s2[j]/s4[k]
    q0=(a2.max(axis=1)==2).astype(float)[:,None]/np.sqrt(d);q2=null_space(q0.T)
    l0=C.T@q0;l0/=np.linalg.norm(l0);l2=C.T@q2;l2/=np.linalg.norm(l2,axis=0);l4=null_space(C)
    Q=np.column_stack([l0,l2,l4]);np.testing.assert_allclose(Q.T@Q,np.eye(len(a4)),atol=1e-12)
    # Verify matching harmonic coordinates, not just orthogonality.
    x=np.random.default_rng(99).normal(size=(10,d));r2=np.sum(x*x,axis=1)
    np.testing.assert_allclose(tensor(x,b4)@l2,(tensor(x,b2)@q2)*r2[:,None]*np.sqrt(6/(d+4)),atol=1e-10)
    np.testing.assert_allclose(tensor(x,b4)@l0,r2[:,None]**2*np.sqrt(3/(d*(d+2))),atol=1e-10)
    return q0,q2,l0,l2,l4


def noise(w,rho,D,e):
    q0,q2,l0,l2,l4=D;P0,P2,P4=matrices(w)
    z0=np.linalg.cholesky(np.linalg.inv(P0))@e[1]
    z2=np.linalg.cholesky(np.linalg.inv(P2))@e[2]
    z4=e[3]/np.sqrt(P4[0,0]);s=np.sqrt(2*rho)
    return e[0]/np.sqrt(w[0])/s,(q0@z0[0:1]+q2@z2[0])/s,(l0@z0[1:2]+l2@z2[1]+l4@z4)/s


def fit(fun,d,R,starts):
    cons=dict(type='ineq',fun=lambda t:R*R-t@t,jac=lambda t:-2*t)
    out=[minimize(fun,t,jac=True,method='SLSQP',constraints=[cons],options=dict(maxiter=150,ftol=1e-10)) for t in starts]
    ok=[o for o in out if np.isfinite(o.fun) and np.linalg.norm(o.x)<=R+1e-6]
    if not ok:raise RuntimeError('no feasible fit')
    return min(ok,key=lambda o:o.fun).x


def clip(x):return x/np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))


def run(reps=12):
    rng=np.random.default_rng(9103);designs=[];results=[]
    for d,R in it.product([2,3,6],[1.,3.,4.]):
        g=R*np.cos(np.pi*(np.arange(128)+.5)/128);a=Chebyshev.fit(g,np.logaddexp(g/2,-g/2),4,domain=[-R,R]).convert(kind=Polynomial).coef
        db,hb=design(d,a,R,False);dm,hm=design(d,a,R,True);ws=dict(diag_boundary=db,harm_boundary=hb,diag_mixture=dm,harm_mixture=hm)
        Wb=workload(d,a,R,False);Wm=workload(d,a,R,True)
        profile={k:[risk(w,workload(d,a,r,False),d)[0] for r in np.linspace(0,R,101)] for k,w in ws.items()}
        designs.append(dict(d=d,R=R,weights={k:v.tolist() for k,v in ws.items()},boundary={k:risk(v,Wb,d)[0] for k,v in ws.items()},mixture={k:risk(v,Wm,d)[0] for k,v in ws.items()},profile=profile))
        b2,b4=basis(d,2),basis(d,4);D=decomposition(d,b2,b4);q0,q2,l0,l2,l4=D
        for n,rho in it.product([256,2048],[.2,1.]):
            metrics={};ridge=.02
            for _ in range(reps):
                beta=rng.normal(size=d);beta*=.8*R/np.linalg.norm(beta)
                x=clip(rng.normal(size=(n+512,d))/np.sqrt(d));y=rng.binomial(1,expit(x@beta));X,V=x[:n],x[n:];y,z=y[:n],y[n:]
                S=(2*y-1)@X;M2=tensor(X,b2).sum(axis=0);M4=tensor(X,b4).sum(axis=0)
                def exact(t):
                    u=X@t;return np.mean(np.logaddexp(0,u)-y*u)+ridge*t@t/2,X.T@(expit(u)-y)/n+ridge*t
                ref=fit(exact,d,R,[np.zeros(d)])
                def record(k,t):
                    u=V@t;metrics.setdefault(k,[]).append([float(np.sum((t-ref)**2)),float(np.mean(np.logaddexp(0,u)-z*u))])
                record('exact',ref)
                def polynomial(s,m2,m4,degree=4):
                    def f(t):
                        v=-s@t/(2*n)+ridge*t@t/2;grad=-s/(2*n)+ridge*t
                        for k,m,b in [(2,m2,b2),(4,m4,b4)][:degree//2]:
                            ix,_,sc=b;u=t[ix];p=a[k]*m*sc/n;v+=p@np.prod(u,axis=1)
                            for j in range(k):np.add.at(grad,ix[:,j],p*np.prod(np.delete(u,j,axis=1),axis=1))
                        return v,grad
                    return fit(f,d,R,[np.zeros(d),R*clip(4*s/(n*R))])
                e=[rng.normal(size=d),rng.normal(size=2),rng.normal(size=(2,q2.shape[1])),rng.normal(size=l4.shape[1])]
                for k,w in ws.items():
                    ns,n2,n4=noise(w,rho,D,e);record(k,polynomial(S+ns,M2+n2,M4+n4))
                # Independent trace-amplified quadratic: normalize squared sensitivity 4 to 1.
                q=.5;t=(11+5*np.sqrt(5))/8-q*(1-1/d)
                n2=(q0[:,0]*e[1][0]/np.sqrt(d*t)+q2@e[2][0]/np.sqrt(q))*np.sqrt(2/rho)
                # Use a separately fitted quadratic rather than dropping quartic terms.
                aq=Chebyshev.fit(g,np.logaddexp(g/2,-g/2),2,domain=[-R,R]).convert(kind=Polynomial).coef[2]
                old=a[2];a[2]=aq;record('quad_trace',polynomial(S+e[0]*np.sqrt(2/rho),M2+n2,M4,2));a[2]=old
                # Public accelerated, full-batch Gaussian gradient comparator.
                for steps in [10,50]:
                    t=np.zeros(d);v=t.copy();L=.25+ridge;momentum=(np.sqrt(L)-np.sqrt(ridge))/(np.sqrt(L)+np.sqrt(ridge))
                    for j in range(steps):
                        u=R*clip(v/R);grad=exact(u)[1]+rng.normal(size=d)*2/n*np.sqrt(steps/(2*rho));new=R*clip((u-grad/L)/R);v=new+momentum*(new-t);t=new
                    record(f'accel{steps}',t)
            results.append(dict(d=d,R=R,n=n,rho=rho,reps=reps,metrics={k:np.mean(v,axis=0).tolist() for k,v in metrics.items()}))
        print('design',d,R,'mixture ratio',risk(hm,Wm,d)[0]/risk(dm,Wm,d)[0],flush=True)
    return dict(designs=designs,results=results)


if __name__=='__main__':
    result=run(int(sys.argv[1]) if len(sys.argv)>1 else 12)
    Path(__file__).with_name('radius-results.json').write_text(json.dumps(result,indent=2)+'\n')
    for k in result['results'][0]['metrics']:
        print(k,*[round(float(np.median([r['metrics'][k][0] for r in result['results'] if r['R']==R])),6) for R in [1.,3.,4.]])
