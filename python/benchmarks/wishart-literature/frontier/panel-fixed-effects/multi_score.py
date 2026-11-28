"""Multiple directional cluster scores, ideal Gaussian arithmetic."""
import numpy as np
from scipy.stats import norm
import json


def layout(p,k):
    # Orthonormal basis of rectangular columns with symmetric leading block.
    mats=[]
    for i in range(k):
        for j in range(i,k):
            E=np.zeros((p,k)); E[i,j]=E[j,i]=1/np.sqrt(2) if i!=j else 1
            mats.append(E)
    for i in range(k,p):
        for j in range(k):
            E=np.zeros((p,k)); E[i,j]=1; mats.append(E)
    return np.array(mats)


def parameters(k,amp=False):
    c=.5 if k==1 else 1/k
    r2=.25 if k==1 else 1-1/k
    return c,r2,1+max(0,1-2/k)*amp


def poly_cov(c,l,rho):
    # Joint moments of each affine score and its square. Shared count coordinate.
    k=len(c); m=l.shape[1]
    N=1+2*k
    C=np.r_[1,c,c*c]; S=np.vstack([np.zeros((1,m)),l,2*c[:,None]*l]); M=np.zeros((N,m,m))
    M[1+k:]=np.einsum('ai,aj->aij',l,l)
    v=C-np.trace(M,axis1=1,axis2=2)
    return 3/(2*rho)*(np.outer(C,C)+S@S.T+np.einsum('aij,bij->ab',M,M)-2*np.outer(v,v)/(1+2*(1+m)))


def joint_map(p,k,amp=False):
    E=layout(p,k); c,r2,w=parameters(k,amp)
    scale=np.ones(len(E)); scale[k*(k+1)//2:]=np.sqrt(w)
    # W = c*I + sqrt(r2) sum_j h_j E_j/scale_j
    return c*np.eye(p,k),np.sqrt(r2)*E/scale[:,None,None]


def noise_ratios():
    for k in [1,2,4,8,16]:
        p=k+1; b=np.r_[np.full(k,-.3/np.sqrt(k)),1.]
        C,E=joint_map(p,k); cs=b@C; ls=np.einsum('i,mij->jm',b,E)
        C2,E2=joint_map(p,k,True); ls2=np.einsum('i,mij->jm',b,E2)
        V=poly_cov(cs,ls,1.); Va=poly_cov(cs,ls2,1.)
        split=np.array([poly_cov(np.array([b[j]/2]),b[None,:]/2,1/k).diagonal()[1:] for j in range(k)])
        print('k',k,'joint score/square',np.mean(V.diagonal()[1:1+k]/split[:,0]),np.mean(V.diagonal()[1+k:]/split[:,1]),'amp',np.mean(Va.diagonal()[1:1+k]/split[:,0]),np.mean(Va.diagonal()[1+k:]/split[:,1]))


def verify():
    rng=np.random.default_rng(4308); n=0
    for p in [2,4,9,17]:
        for k in sorted(set([1,2,p//2,p])):
            c,r2,w=parameters(k,True)
            for i in range(100):
                V=rng.normal(size=(p,1 if i%2==0 else p)); G=V@V.T; G*=rng.random() if i%3==0 else 1; G/=np.trace(V@V.T)
                X=G[:k,:k]; Y=G[k:,:k]; W=G[:,:k]
                assert np.linalg.norm(W-c*np.eye(p,k))**2+(w-1)*np.linalg.norm(Y)**2<=r2+1e-10
                assert np.linalg.norm(Y@np.linalg.pinv(X)@X-Y)<1e-7
                # minimal PSD completion (using tolerance for ill-conditioned sampled blocks)
                if np.linalg.cond(X)<1e8:
                    assert np.trace(X)+np.trace(Y@np.linalg.pinv(X)@Y.T)<=1+1e-8
                n+=1
            # attaining witness for radius: rank-one supported in selected subspace
            G=np.zeros((p,p)); G[0,0]=1
            assert np.isclose(np.linalg.norm(G[:,:k]-c*np.eye(p,k))**2,r2)
    print('geometry checks',n)


def lift_first_cov(C,E,rho):
    # noisy first Gram columns; derive exact count/first covariance of full lift
    m=len(E); F=E.reshape(m,-1).T; c=C.ravel(); N=len(c)
    raw=np.zeros((N+1,N+1)); raw[0,0]=1; raw[0,1:]=raw[1:,0]=c; raw[1:,1:]=np.outer(c,c)+F@F.T
    v=np.r_[1,c]
    return 3/(2*rho)*(raw-2*np.outer(v,v)/(1+2*(1+m)))


def joint_first_cov(p,k,rho,amp=False):
    C,E=joint_map(p,k,amp)
    return lift_first_cov(C,E,rho)


def split_first_cov(p,k,rho):
    # one shared count estimated by averaging the independent count releases.
    # full output vec W is row-major; duplicate X_ij estimates are kept
    # separately: each directional test uses its own column.
    cov=np.zeros((1+p*k,1+p*k))
    for j in range(k):
        C=np.eye(p)[:,j,None]/2; E=np.eye(p)[:,:,None]/2
        S=lift_first_cov(C,E,rho/k); idx=np.r_[0,1+np.arange(p)*k+j]
        S[0,:]/=k; S[:,0]/=k
        cov[np.ix_(idx,idx)]+=S
    return cov


def gaussian(rng,S,n):
    v,Q=np.linalg.eigh(S); assert v.min()>-1e-10
    return rng.normal(size=(n,len(S)))@(Q*np.sqrt(np.maximum(v,0))).T


def confidence(stats,S,conditional=False,cells=50):
    # Test both directions at fixed beta via Bonferroni, then outer-enclose
    # continuous accepted pairs on [-1,1]^2, project onto beta1.
    n=np.maximum(0,stats[:,0]+norm.ppf(.99)*np.sqrt(S[0,0])); W=stats[:,1:].reshape(-1,3,2)
    edges=np.linspace(-1,1,cells+1); mid=(edges[:-1]+edges[1:])/2; h=1/cells
    x,y=np.meshgrid(mid,mid,indexing='ij'); b=np.stack([-x.ravel(),-y.ravel(),np.ones(cells*cells)],axis=1)
    # exact per-direction range width ||b||, uniform cell upper bound
    maxb2=1+(np.abs(b[:,0])+h)**2+(np.abs(b[:,1])+h)**2
    accepted=np.ones((len(stats),len(b)),bool)
    for j in range(2):
        idx=1+np.arange(3)*2+j; V=S[np.ix_(idx,idx)]
        s=W[:,:,j]@b.T
        minabs=np.maximum(0,np.abs(s)-h*np.abs(W[:,:2,j]).sum(axis=1)[:,None])
        # upper bound Gaussian variance over each cell via quadratic expansion
        vv=np.einsum('bi,ij,bj->b',b,V,b)+2*h*np.abs(b@V[:,:2]).sum(axis=1)+h*h*np.abs(V[:2,:2]).sum()
        if conditional:
            diag=1+j*2+j
            upper=np.maximum(0,stats[:,diag]+norm.ppf(.995)*np.sqrt(S[diag,diag]))
            proxy=.04*upper[:,None]
        else:
            proxy=n[:,None]*maxb2/4
        threshold=2*np.log(2/(.02))*(proxy+vv)
        accepted &= minabs**2<=threshold
    ac=accepted.reshape(-1,cells,cells).any(axis=2)
    lo=np.min(np.where(ac,edges[:-1],np.inf),axis=1); hi=np.max(np.where(ac,edges[1:],-np.inf),axis=1)
    return lo,hi


def run():
    verify();noise_ratios();rng=np.random.default_rng(6428); rows=[]; reps=200; beta=np.array([.3,-.2])
    for n in [50,200,800]:
        for rho in [.25,2.]:
            for strength in [.05,.35]:
                count=rng.integers(n//2,n+n//2+1,size=reps); data=np.zeros((reps,7))
                for i,N in enumerate(count):
                    # correlated design, independent bounded errors; antipodal within rows
                    z=rng.choice([-1.,1.],size=(N,3)); x=np.sqrt(strength)*np.column_stack([z[:,0],.6*z[:,0]+.4*z[:,1]])
                    y=x@beta+.2*z[:,2]; U=np.column_stack([x,y]); assert np.max(np.sum(U*U,axis=1))<=1+1e-12
                    data[i]=np.r_[N,(U.T@x).ravel()]
                for name,S in [('nonprivate',np.zeros((7,7))),('split',split_first_cov(3,2,rho)),('joint',joint_first_cov(3,2,rho))]:
                    noisy=data+gaussian(rng,S,reps)
                    for conditional in [False,True]:
                        lo,hi=confidence(noisy,S,conditional)
                        row=dict(n=n,rho=rho,strength=strength,method=name,conditional=conditional,coverage=float(np.mean((lo<=beta[0])&(beta[0]<=hi))),width=float(np.maximum(hi-lo,0).mean()),full=float(np.mean(hi-lo>=2-1e-10)))
                        rows.append(row)
    for cond in [False,True]:
        for name in ['nonprivate','split','joint']:
            sub=[r for r in rows if r['method']==name and r['conditional']==cond];print(cond,name,'mean coverage width full',np.mean([[r['coverage'],r['width'],r['full']] for r in sub],axis=0),'min cov',min(r['coverage'] for r in sub))
        for strength in [.05,.35]:
            for n in [50,800]:
                print('cond,str,n',cond,strength,n,[(name,float(np.mean([r['width'] for r in rows if r['method']==name and r['conditional']==cond and r['strength']==strength and r['n']==n]))) for name in ['nonprivate','split','joint']])
    with open('multi_score_results.json','w') as f:json.dump(dict(reps=reps,rows=rows),f,indent=2)

if __name__=='__main__': run()
