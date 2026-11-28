"""Multivariate response Gaussian moment design, idealized add/remove sensitivity."""
import itertools,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from threadpoolctl import threadpool_limits
from correlated_regression import basis


def corners(d,q):
    # Blocks: X traceless, Y traceless, XY, X mean, Y mean;
    # scalar coordinates (E,N-E,N-Q), entries a,b,h,c,f,g.
    return np.array([[0,0,0,0,0,0,1,1,0,0,2],
        [0,1-1/q,0,0,1,0,1,0,0,0,0],
        [1-1/d,0,0,1,0,1,0,1,0,2,0],
        [1-1/d,1-1/q,1,1,1,1,0,0,0,0,0]])


def scalar(p):
    a,b,h,c,f,g=p[5:]
    return np.array([[a,c,f],[c,b,g],[f,g,h]])


def encode(weights,H):
    return np.r_[weights,np.diag(H),H[0,1],H[0,2],H[1,2]]


def designs(d,q):
    # Full augmented svec([x,y,1][x,y,1]')/3; square sensitivity 1.
    w=np.array([1,1,2,2,2])/9
    R=np.array([[1/np.sqrt(d),0,0],[1/np.sqrt(q),1/np.sqrt(q),-1/np.sqrt(q)],[1,1,0]])
    H=R.T@R/9
    # Additional independent deficit information, then fuse analytically.
    improved=H+np.diag([0,4/9,4/9])
    return {'augmented':encode(w,H),'deficits':encode(w,improved)}


def maps(d,q):
    p=d+1; kx=d*(d+1)//2-1; ky=q*(q+1)//2-1
    lengths=[kx,ky,d*q,d,q,3]; k=sum(lengths)
    dg=np.zeros((k,p,p)); dc=np.zeros((k,p,q)); dq=np.zeros((k,q,q)); i=0
    dg[:kx,:d,:d]=basis(d); i+=kx
    dq[i:i+ky]=basis(q); i+=ky
    dc[i:i+d*q,:d,:]=np.eye(d*q).reshape(d*q,d,q); i+=d*q
    dg[i:i+d,:d,-1]=dg[i:i+d,-1,:d]=np.eye(d); i+=d
    dc[i:i+q,-1,:]=np.eye(q); i+=q
    dg[i,:d,:d]=np.eye(d)/d; dg[i:i+2,-1,-1]=1
    dq[i:]=np.array([1,1,-1])[:,None,None]*np.eye(q)/q
    return dg,dc,dq,lengths


def data(r,n,d,q,signal,weak,shift):
    X=r.normal(size=(n,d))*.65/np.sqrt(d)
    if weak: X*=np.geomspace(1,.2,d)
    X[:,0]+=shift; X/=np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
    b=r.normal(size=(d,q)); b*=signal/max(np.linalg.norm(b),1e-12)
    Y=X@b+.15/np.sqrt(q)+r.normal(size=(n,q))*.35/np.sqrt(q)
    Y/=np.maximum(1,np.linalg.norm(Y,axis=1,keepdims=True))
    Z=np.column_stack((X,np.ones(n)))
    return Z.T@Z,Z.T@Y,Y.T@Y


def workload(g,c,q,pert):
    dg,dc,dq,lengths=pert; n=g[-1,-1]; b=np.linalg.solve(g,c)
    db=np.linalg.solve(g,dc-dg@b)
    ds=dq-dc.swapaxes(-1,-2)@b-b.T@dc+b.T@dg@b
    resid=q-c.T@b
    ds=(ds-dg[:,-1,-1,None,None]*resid/n)/n
    # PSD workload components: trace by block and dense scalar 3x3.
    v=[(np.linalg.cholesky(g/n).T@db).reshape(len(dg),-1),db[:,-1,:],ds.reshape(len(dg),-1),np.trace(ds,axis1=-2,axis2=-1)[:,None]]
    cuts=np.cumsum([0]+lengths)
    return np.array([[np.sum(x[cuts[i]:cuts[i+1]]**2) for i in range(5)] for x in v]),np.array([x[-3:]@x[-3:].T for x in v])


def risks(p,work):
    w,s=work; l,U=np.linalg.eigh(scalar(p)); inv=(U/np.maximum(l,1e-9))@U.T
    return w@ (1/np.maximum(p[:5],1e-9))+np.einsum('kij,ij->k',s,inv)


def optimize(d,q,base,work,tol=.05):
    M=corners(d,q); ref=risks(base,work); protect=np.arange(len(ref))%4<2
    def con(z):
        p=z[:-1]; r=risks(p,work)/ref
        return np.r_[1-M@p,np.linalg.eigvalsh(scalar(p))-1e-5,1+tol-r[protect],z[-1]-r[~protect]]
    opt=minimize(lambda z:z[-1],np.r_[base,1.],bounds=[(1e-5,None)]*8+[(None,None)]*3+[(0,None)],constraints={'type':'ineq','fun':con},method='SLSQP',options={'ftol':1e-9,'maxiter':500})
    p=opt.x[:-1]; p/=max(1,max(M@p)); r=risks(p,work)/ref
    if min(np.linalg.eigvalsh(scalar(p)))<=0 or max(r[protect])>1+tol+1e-6 or max(r[~protect])>1+1e-6: p=base; r=np.ones_like(ref)
    return p,dict(success=bool(opt.success),max_risk=r.reshape(-1,4).max(0).tolist())


def prepare(p,pert,rho):
    dg,dc,dq,lengths=pert; L=np.zeros((len(dg),len(dg)))
    L[:-3,:-3]=np.diag(1/np.sqrt(np.repeat(p[:5],lengths[:5])))
    L[-3:,-3:]=np.linalg.solve(np.linalg.cholesky(scalar(p)).T,np.eye(3)); L/=np.sqrt(2*rho)
    g=np.einsum('ki,kab->iab',L,dg); c=np.einsum('ki,kab->iab',L,dc); q=np.einsum('ki,kab->iab',L,dq)
    floor=np.sqrt(2*np.linalg.eigvalsh(np.sum(g@g,axis=0))[-1]*np.log(g.shape[-1]/.05))
    return g,c,q,floor


def evaluate(g,c,q,oracle,spec,z):
    dg,dc,dq,floor=spec; G=g+np.einsum('k,kij->ij',z,dg); C=c+np.einsum('k,kij->ij',z,dc); Q=q+np.einsum('k,kij->ij',z,dq)
    n=max(len(G)+1,G[-1,-1]);G[-1,-1]=n
    l,U=np.linalg.eigh(G); b=(U/np.maximum(l,floor))@U.T@C
    R=(Q-C.T@b-b.T@C+b.T@G@b)/n
    l,U=np.linalg.eigh(R); l=np.maximum(l,0)
    if l.sum()>1:l=np.maximum(l-np.max((np.cumsum(l[::-1])-1)/np.arange(1,len(l)+1)),0)
    R=(U*l)@U.T
    b0,R0=oracle; db=b-b0; dr=R-R0
    return np.array([np.sum(db*(g@db))/g[-1,-1],np.sum(db[-1]**2),np.sum(dr**2),np.trace(dr)**2])


def main():
    r=np.random.default_rng(19331); ev=np.random.default_rng(83903); rows=[]; fits=0
    for d,q in itertools.product((2,8,16),(2,4,8)):
        pert=maps(d,q); ds=designs(d,q); base=ds['deficits']; work=[workload(*data(r,2048,d,q,s,w,a),pert) for s,w,a in itertools.product((0.,1.),(False,True),(0.,.3))]; work=tuple(np.concatenate([x[i] for x in work]) for i in (0,1))
        ds['optimized'],info=optimize(d,q,base,work)
        for p in ds.values():assert max(corners(d,q)@p)<=1+1e-10 and min(np.linalg.eigvalsh(scalar(p)))>0
        np.testing.assert_allclose(max(corners(d,q)@base),1)
        specs={(k,rho):prepare(p,pert,rho) for k,p in ds.items() for rho in (.25,2.)}
        for n,rho,s,w,a in itertools.product((128,1024),(.25,2.),(.2,1.5),(False,True),(0.,.35)):
            losses=[]
            for _ in range(8):
                g,c,Q=data(ev,n,d,q,s,w,a);b=np.linalg.solve(g,c);oracle=(b,(Q-c.T@b)/n); z=ev.normal(size=len(pert[0])); losses.append([evaluate(g,c,Q,oracle,specs[k,rho],z) for k in ds]);fits+=len(ds)
            loss=np.mean(losses,axis=0);rows.append(dict(d=d,q=q,n=n,rho=rho,signal=s,weak=w,shift=a,ratios=(loss/np.maximum(loss[0],1e-15)).tolist(),opt_vs_deficit=(loss[2]/np.maximum(loss[1],1e-15)).tolist(),optimization=info))
        print(d,q,info,flush=True)
    out=dict(evaluations=fits,configurations=len(rows),metrics=['prediction','intercept','residual_covariance','residual_trace'],designs=['augmented','deficits','optimized'],rows=rows)
    Path(__file__).with_name('multivariate-results.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
