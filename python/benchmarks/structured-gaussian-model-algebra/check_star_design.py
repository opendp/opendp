"""Common selected-star Gaussian precision. Ideal arithmetic research only."""
import numpy as np
from scipy.optimize import minimize
from numpy.polynomial import Polynomial


def contacts(d, edges, replacement, h):
    """Return exact maximizing contact for rotation-invariant precision.
    h = [trace, traceless, one vec precision per incident cross edge].
    d>=2. Row addition and actual fixed-size row replacement.
    """
    if not replacement:
        return np.r_[1/d,1-1/d,np.ones(edges)]
    g=h[1]; b=sum(h[2:]); a=(h[0]-g)/d
    # Equal saturated center norms, angle t; or one saturated and
    # one collinear smaller norm t. Satellite signs can attain both.
    p=Polynomial([2*g+2*b,2*b,-2*g]); q=Polynomial([g+a+b,2*b,b-2*(g+a),0,g+a])
    candidates=[]
    for kind,poly in enumerate([p,q]):
        ts=[0.,1.]+[r.real for r in poly.deriv().roots() if abs(r.imag)<1e-10 and 0<r.real<1]
        for t in ts:
            if kind==0:c=np.r_[0.,2*(1-t*t),np.full(edges,2+2*t)]
            else:c=np.r_[(1-t*t)**2/d,(1-1/d)*(1-t*t)**2,np.full(edges,(1+t)**2)]
            candidates.append(c)
    return max(candidates,key=lambda c:c@h)


def source(d,edges,replacement,kind):
    g=1.; b=.5 if kind=='ols' and replacement else (2. if kind=='panel' else 1.)
    h=np.r_[1.,1.,np.full(edges,b)]
    if replacement:
        B=edges*b; t=min(1.,B/(2*g));D=2*(g+B-g*t*t+B*t)
        inc=g+B
        if B>=2*g:inc+=(3+5*np.sqrt(5))/8*B-2*g
        h[0]+=d*inc
    else:D=1+edges*b
    # Within is an exact scaled whole-row atom in the supremum.
    if kind=='panel':D*=16
    return h/D


def design(d,edges,replacement,kind,w,guard=.25):
    old=source(d,edges,replacement,kind); scale=16 if kind=='panel' else 1
    sep=lambda h:scale*contacts(d,edges,replacement,h)
    assert sep(old)@old<=1+1e-10
    # Same public guard for all models: no block may have >4x source
    # variance. Allows a zero derivative direction without singularity.
    lo=guard*old; cs=[sep(old),sep(lo)]
    risk=lambda h:np.sum(w/h)
    grad=lambda h:-w/h**2
    h=old.copy()
    for it in range(100):
        A=np.array(cs)
        res=minimize(risk,h,jac=grad,bounds=[(x,None) for x in lo],constraints=[{'type':'ineq','fun':lambda h:1-A@h,'jac':lambda h:-A}],method='SLSQP',options={'ftol':1e-12,'maxiter':300})
        h=res.x; c=sep(h); violation=c@h
        if violation<=1+1e-9:break
        cs.append(c)
    # Convex interpolation with the strictly feasible guard, not a
    # global rescaling which could violate the lower precision bounds.
    if violation>1:
        alpha=(1-sep(lo)@lo)/(violation-sep(lo)@lo); h=lo+alpha*(h-lo)
    assert sep(h)@h<=1+1e-9 and np.all(h>=lo-1e-10)
    # Any nonnegative finite-cut multiplier gives a lower bound.
    A=np.array(cs); active=np.flatnonzero(A@h>=1-1e-6)
    from scipy.optimize import nnls
    free=h>lo+1e-7
    lam=np.zeros(len(A))
    if len(active) and np.any(free):lam[active]=nnls(A[active][:,free].T,-grad(h)[free])[0]
    c=A.T@lam; opt=np.maximum(lo,np.sqrt(np.divide(w,c,out=np.zeros_like(w),where=c>0)))
    # For c=0,w>0 infimum is 0, attained only at infinity.
    vals=np.where(c>0,w/opt+c*opt,np.where(w>0,0.,0.))
    lower=vals.sum()-lam.sum()
    assert lower<=risk(h)+1e-8
    return old,h,risk(old),risk(h),lower,it+1


def spectral(d,sd):
    return sd*min(np.sqrt(2*d)+np.sqrt(-2*np.log(.05)),np.sqrt((d+1)*np.log(d/.05)))


def noise(z,h,d,rho):
    # Orthonormal self Gram coordinates; z is shared across designs.
    G=z[0]; trace=np.trace(G)/d*np.eye(d)
    return (trace/np.sqrt(h[0])+(G-trace)/np.sqrt(h[1]))/np.sqrt(2*rho),[a/np.sqrt(2*rho*t) for a,t in zip(z[1:],h[2:])]


def fit(G,C,kind,floor,second=None):
    e,U=np.linalg.eigh(G);e=np.maximum(e,floor)
    if kind!='iv':return U@((U.T@C[0])/e)
    W=U.T/np.sqrt(e)[:,None];a=W@C[0];b=W@C[1];u,s,vt=np.linalg.svd(a,full_matrices=False)
    return vt.T@((u.T@b)/np.maximum(s,second))


def run():
    rng=np.random.default_rng(291192)
    # Public isotropic reference with ||beta||=.4 for all estimators.
    # IV at exact exogeneity: derivative w.r.t. Z'Z is zero, relative
    # cross loss weights are beta norm squared / regressor width and 1.
    for kind,d,p in [('ols',4,4),('panel',4,4),('iv',6,3)]:
        edges=2 if kind=='iv' else 1
        w=np.r_[.16/d,(d*(d+1)/2-1)*.16/d,d] if kind!='iv' else np.r_[0.,0.,.16*d,d]
        for repl in ([False] if kind=='panel' else [False,True]):
            old,h,r0,r1,lb,it=design(d,edges,repl,kind,w)
            print('DESIGN',kind,repl,'old',old,'new',h,'ratio',r1/r0,'gap',(r1-lb)/r1,'cuts',it,flush=True)
            # verify actual row changes incl interior radii, multiple fields
            for _ in range(300):
                z=rng.normal(size=(2,d));z*=rng.random((2,1))**.5/np.linalg.norm(z,axis=1,keepdims=True)
                fields=[]
                for j in range(edges):
                    a=rng.normal(size=(2,p if kind=='iv' and j==0 else 1));a*=rng.random((2,1))**.5/np.linalg.norm(a,axis=1,keepdims=True);fields.append(a)
                G=np.outer(z[0],z[0])-int(repl)*np.outer(z[1],z[1]);tr=np.trace(G)**2/d
                s=h[0]*tr+h[1]*(np.linalg.norm(G)**2-tr)
                for j,a in enumerate(fields):s+=h[2+j]*np.linalg.norm(np.outer(z[0],a[0])-int(repl)*np.outer(z[1],a[1]))**2
                assert s*(16 if kind=='panel' else 1)<=1+1e-10
            wins=0
            for n in [128,1024]:
                for rho in [.25,2.]:
                    for strength in ([.15,.65] if kind=='iv' else [1.]):
                        E=[]; beta=np.full(p,.4/np.sqrt(p))
                        # fixed source floors for both arms, a deliberate
                        # isolation of mechanism (not a new tail guarantee).
                        sd=1/np.sqrt(2*rho*old[1]); floor=spectral(d,sd); second=1/np.sqrt(2*rho*old[2])/np.sqrt(floor)
                        for _ in range(80):
                            if kind=='iv':
                                Z=rng.choice([-1.,1.],(n,d))/np.sqrt(d); e=rng.choice([-1.,1.],(n,p))/np.sqrt(p)
                                X=strength*Z[:,:p]+.4*e;X/=np.maximum(1.,np.linalg.norm(X,axis=1,keepdims=True));y=np.clip(X@beta+.2*e[:,0]+rng.normal(0,.1,n),-1,1)
                                G=Z.T@Z;C=[Z.T@X,Z.T@y]
                            else:
                                X=rng.choice([-1.,1.],(n,p))/np.sqrt(p); y=X@beta+rng.normal(0,.2,n)
                                if kind=='panel':
                                    g=np.arange(n)//4;y+=rng.normal(0,.2,n//4)[g];y=np.clip(y,-1,1); X=X-X.reshape(-1,4,p).mean(1)[g];y=y-y.reshape(-1,4).mean(1)[g]
                                else:y=np.clip(y,-1,1)
                                G=X.T@X;C=[X.T@y]
                            a=rng.normal(size=(d,d));z=[(a+a.T)/2]+[rng.normal(size=c.shape) for c in C]
                            pair=[]
                            for h0 in [old,h]:
                                Ng,Nc=noise(z,h0,d,rho);theta=fit(G+Ng,[c+v for c,v in zip(C,Nc)],kind,floor,second)
                                pair.append(np.sum((theta-beta)**2))
                            E.append(pair)
                        E=np.array(E);diff=E[:,1]-E[:,0];wins+=diff.mean()<0
                        print('FIT',kind,repl,n,rho,strength,'means',E.mean(0),'diff',diff.mean(),'SE',diff.std(ddof=1)/np.sqrt(len(E)),flush=True)
            print('WINS',kind,repl,wins,flush=True)

if __name__=='__main__':run()
