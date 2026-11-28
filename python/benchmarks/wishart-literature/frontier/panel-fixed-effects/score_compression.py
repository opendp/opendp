"""Public-direction cluster score geometry and honest scalar-model inference.
Ideal Gaussian arithmetic; no production privacy certification.
"""
import json
import numpy as np
from scipy.stats import norm


def lift_cov(k, rows, rho):
    # rows are coefficients on [count, sum h, sum hh^T], with matrix
    # coordinates represented by full symmetric arrays and Frobenius inner product.
    c, s, M = rows
    raw = np.outer(c,c) + s@s.T + np.einsum('aij,bij->ab', M,M)
    v = c - np.trace(M,axis1=1,axis2=2)
    return 3/(2*rho)*(raw-2*np.outer(v,v)/(1+2*(1+k)))


def covariance(kind, d, rho):
    # Output [N, sum A, sum B, sum A^2, sum AB, sum B^2],
    # A=G_11/L, B=G_1y/L. A and B are normalized Gram entries.
    if kind == 'full':
        k = (d+1)*(d+2)//2
        a = np.zeros(k); a[0]=1
        b = np.zeros(k); b[1]=1/np.sqrt(2)
        ca=cb=0.
    else:
        k = d+1 if kind == 'column' else 2
        a = np.zeros(k); a[0]=.5
        b = np.zeros(k); b[1]=.5
        ca=.5; cb=0.
    c=np.array([1,ca,cb,ca*ca,ca*cb,cb*cb])
    s=np.array([np.zeros(k),a,b,2*ca*a,ca*b+cb*a,2*cb*b])
    M=np.array([np.zeros((k,k)) for _ in range(3)]+[np.outer(a,a),(np.outer(a,b)+np.outer(b,a))/2,np.outer(b,b)])
    return lift_cov(k,(c,s,M),rho)


def concentration(stats, Sigma, alpha=.05, cells=200):
    # theta in [-1,1]. Score B-theta*A has per-cluster range width
    # sqrt(1+theta^2), from the exact shifted-ball characterization.
    # Public n upper bound via noisy count, and exact Gaussian score variance.
    n=np.maximum(0,stats[:,0]+norm.ppf(1-.01)*np.sqrt(Sigma[0,0]))
    A=stats[:,1]; B=stats[:,2]
    k=2*np.log(2/(alpha-.01))
    p0=B*B-k*(n/4+Sigma[2,2]); p1=-2*A*B+2*k*Sigma[1,2]; p2=A*A-k*(n/4+Sigma[1,1])
    edges=np.linspace(-1,1,cells+1); mid=(edges[1:]+edges[:-1])/2; h=1/cells
    # Lower bound on polynomial on each cell; enclose continuous acceptance set.
    low=p0[:,None]+p1[:,None]*mid+p2[:,None]*mid**2-h*np.abs(p1[:,None]+2*p2[:,None]*mid)-h*h*np.abs(p2[:,None])
    return hull(low<=0,edges)


def hull(accept,edges):
    return np.min(np.where(accept,edges[:-1],np.inf),axis=1),np.max(np.where(accept,edges[1:],-np.inf),axis=1)


def e_interval(stats,Sigma,cells=200):
    # Uniform score bound (sqrt(2)+1)/2 for theta in [-1,1].
    R=(np.sqrt(2)+1)/2
    lam=np.repeat(np.array([.05,.1,.2,.35,.5,.65])/R,2)
    qlam=lam*np.tile([-1.,1.],len(lam)//2)
    c=(-np.log1p(-lam*R)-lam*R)/R**2
    l=np.zeros((len(lam),3,6))
    l[:,0,2]=qlam; l[:,0,5]=-c
    l[:,1,1]=-qlam; l[:,1,4]=2*c
    l[:,2,3]=-c
    coef=np.zeros((len(stats),len(lam),5)); coef[:,:,:3]=np.einsum('bi,aji->baj',stats,l)
    for i in range(3):
        for j in range(3): coef[:,:,i+j]-=.5*np.einsum('ai,ij,aj->a',l[:,i],Sigma,l[:,j])
    edges=np.linspace(-1,1,cells+1); mid=(edges[1:]+edges[:-1])/2; h=1/cells
    p=np.stack([mid**i for i in range(5)])
    low=coef@p-h*np.abs(coef[:,:,1:]@(np.arange(1,5)[:,None]*p[:4]))-h*h*np.abs(coef[:,:,2:]@(np.array([1,3,6])[:,None]*p[:3]))-h**3*np.abs(coef[:,:,3:]@(np.array([1,4])[:,None]*p[:2]))-h**4*np.abs(coef[:,:,4,None])
    m=low.max(axis=1); logmean=m+np.log(np.exp(low-m[:,None,:]).mean(axis=1))
    return hull(logmean<=np.log(20),edges)


def sample(rng,n,reps,strength,theta):
    # Two observations per person, antipodal rows +z,-z with z=(x,y).
    # x=sqrt(strength), y=theta*x+eps, eps symmetric +/- .30.
    # Norm <=1 for all tested parameters. E[B-theta*A]=0.
    count=rng.integers(n//2,n+n//2+1,size=reps); plus=rng.binomial(count,.5)
    x=np.sqrt(strength); a=x*x; bp=x*(theta*x+.3); bm=x*(theta*x-.3)
    assert x*x+(abs(theta*x)+.3)**2<=1
    return np.column_stack([count,a*count,plus*bp+(count-plus)*bm,a*a*count,a*(plus*bp+(count-plus)*bm),plus*bp*bp+(count-plus)*bm*bm])


def geometry():
    rng=np.random.default_rng(9204)
    for d in [2,5,10]:
        a=np.eye(d)[0]
        for _ in range(200):
            h=rng.normal(size=d); h/=max(1,np.linalg.norm(h)); u=(a+h)/2
            den=a@u
            if den>1e-12:
                G=np.outer(u,u)/den
                assert np.trace(G)<=1+1e-10 and np.allclose(G@a,u)
        for _ in range(200):
            z=rng.normal(size=(4,d)); z/=np.maximum(1,np.linalg.norm(z,axis=1,keepdims=True)); z-=z.mean(axis=0)
            G=z.T@z/4; assert np.linalg.norm(2*G@a-a)<=1+1e-10
    print('1200 shifted-ball checks passed')


def run():
    geometry(); rng=np.random.default_rng(58281); reps=200; theta=.3; rows=[]
    for d in [2,8,24]:
        for n in [50,200,800]:
            for rho in [.5,2.]:
                for strength in [.05,.45]:
                    data=sample(rng,n,reps,strength,theta); N=rng.normal(size=data.shape)
                    for kind in ['nonprivate','full','column','plane']:
                        S=np.zeros((6,6)) if kind=='nonprivate' else covariance(kind,d,rho)
                        noisy=data if kind=='nonprivate' else data+N@np.linalg.cholesky(S).T
                        score=np.array([0,-theta,1,0,0,0]); sq=np.array([0,0,0,theta**2,-2*theta,1])
                        for method,fn in [('concentration',concentration),('variance_e',e_interval)]:
                            lo,hi=fn(noisy,S); width=np.maximum(hi-lo,0)
                            rows.append(dict(d=d,n=n,rho=rho,strength=strength,kind=kind,method=method,coverage=float(np.mean((lo<=theta)&(theta<=hi))),width=float(width.mean()),full=float(np.mean(width>=2-1e-10)),score_var=float(score@S@score),square_var=float(sq@S@sq)))
    for kind in ['nonprivate','full','column','plane']:
        for method in ['concentration','variance_e']:
            sub=[r for r in rows if r['kind']==kind and r['method']==method]; print(kind,method,'mean coverage/width/full',np.mean([[r['coverage'],r['width'],r['full']] for r in sub],axis=0),'min coverage',min(r['coverage'] for r in sub))
        sub=[r for r in rows if r['kind']==kind and r['method']=='variance_e']; ref=[r for r in rows if r['kind']=='full' and r['method']=='variance_e']; print(kind,'median score and squared-score variance ratios',np.median([a['score_var']/b['score_var'] for a,b in zip(sub,ref)]),np.median([a['square_var']/b['square_var'] for a,b in zip(sub,ref)]))
    for strength in [.05,.45]:
        for n in [50,800]:
            print('strength,n',strength,n,[(kind,round(np.mean([r['width'] for r in rows if r['kind']==kind and r['strength']==strength and r['n']==n and r['method']=='variance_e']),4)) for kind in ['nonprivate','full','column','plane']])
    with open('score_results.json','w') as f:json.dump(dict(reps=reps,rows=rows),f,indent=2)

if __name__=='__main__': run()
