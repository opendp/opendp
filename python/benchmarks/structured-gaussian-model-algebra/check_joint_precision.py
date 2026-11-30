"""Restricted joint Gaussian precision design; public local loss, ideal arithmetic."""
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import minimize, LinearConstraint
from check_quartic_final import make_map, lifted, P0, P1, P2, P16

T=8; F=16.; p=2; r0=.616; cap=2.
# Compact independent normalized coordinates, and source Euclidean embedding.
entries=[(0,0),(0,2),(2,2)]
root_extra=[(0,1),(1,2)]
layout=[(-1,0,0)] + [(j,a,b) for j in range(3) for a,b in entries+(root_extra if j==2 else [])]+[(3,0,0)]+[(j,a,b) for j in range(4,6) for a,b in entries+root_extra]
parity=np.array([0 if j in (-1,3) else [1,0,2][a]^[1,0,2][b] for j,a,b in layout]); d=len(layout)

def unpack(v):
    c=v[0]; M=np.zeros((5,3,3)); design=0.
    for value,(j,a,b) in zip(v[1:],layout[1:]):
        if j==3: design=value; continue
        k=j if j<3 else j-1
        M[k,a,b]=M[k,b,a]=value
    M[2,1,1]=c/2
    for j in range(2):M[3+j,1,1]=c/2*(1-(j+1)/T)
    return c,M[:3],design,M[3:]

def source(v):
    c,M,design,lag=unpack(v); x=np.trace(M[:,:2,:2],axis1=1,axis2=2);y=M[:,2,2]
    return np.r_[c,M.ravel(),design,lag.ravel(),2*c-np.sum(x+y),x-y,np.sum(x-y)]
J=np.array([source(v) for v in np.eye(d)]).T
E=np.linalg.cholesky(J.T@J).T
# J has full column rank; direct coordinate extraction.
Jplus=np.linalg.solve(J.T@J,J.T)

# Reference population per institution. Coordinates reflect actual normalized
# literal and response; public values only for design, not a fitted pilot.
beta=.35; intercept=.1; varx=.25; sigma=.04; tau=.01; gamma=.0225; phi=.55

def reference():
    # covariance of x across slots iid; covariance of y includes beta*x.
    R=phi**np.abs(np.arange(T)[:,None]-np.arange(T)[None,:]); P=np.ones((T,T))/T; Q=np.eye(T)-P
    mats=[]
    for K,random_intercept in [(Q,0.),(P*(1-1/F),tau*(1-1/F)),(P/F,tau/F+gamma)]:
        # root mean has public nonzero intercept; person mean projection
        # weights for residual and x covariance differ from constant mean.
        j=len(mats); rank=np.trace(K)/T; A=np.zeros((3,3)); A[0,0]=varx*rank/2; A[0,2]=A[2,0]=beta*varx*rank/np.sqrt(2)
        A[2,2]=beta**2*varx*rank+sigma*np.trace(K@R)/T+random_intercept
        if j==2:A[1,1]=.5;A[1,2]=A[2,1]=intercept/np.sqrt(2);A[2,2]+=intercept**2
        mats.append(A)
    lags=[]
    for j in [1,2]:
        f=1-j/T; A=np.zeros((3,3));A[1,1]=f/2;A[1,2]=A[2,1]=f*intercept/np.sqrt(2);A[2,2]=f*(intercept**2+sigma*phi**j+tau+gamma);lags.append(A)
    M=np.array(mats); x=np.trace(M[:,:2,:2],axis1=1,axis2=2); y=M[:,2,2]
    return Jplus@np.r_[1.,M.ravel(),(F-2)/(np.sqrt(2)*F),np.array(lags).ravel(),2-np.sum(x+y),x-y,np.sum(x-y)]

def design(c,shape,cor):
    L=.5+shape/(np.sqrt(2)*c); a=(1+2*sum((1-j/T)*cor**j for j in range(1,T)))/T
    return np.array([[1-a,0,0],[a*L,L,0],[a*(1-L),1-L,1],*[[(1-j/T)*cor**j,1-j/T,1-j/T] for j in [1,2]]])

def local_est(v):
    # Public fixed mean weights, continuous linearized covariance fit.
    c,M,shape,B=unpack(v); units=np.array([np.sqrt(2),np.sqrt(2),1.]); M=M*units[:,None]*units[None,:];B=B*units[:,None]*units[None,:]
    # Profile mean; fixed weights at public covariance reference.
    D=design(1.,(F-2)/(np.sqrt(2)*F),phi); ranks=np.array([1-1/T,(1-1/F)/T,1/(F*T)])
    weights=ranks/(D[:3]@np.array([sigma,tau,gamma])); weights/=weights.max()
    G=np.einsum('i,ijk->jk',weights,M); b=np.linalg.solve(G[:2,:2],G[:2,2]); vres=np.r_[-b,1.]
    y=np.einsum('i,kij,j->k',vres,np.concatenate([M,B]),vres)/c
    C=design(c,shape,phi); var=np.array([sigma,tau,gamma]); eps=1e-5
    Jphi=(design(c,shape,phi+eps)-design(c,shape,phi-eps))@var/(2*eps)
    A=np.column_stack([C,Jphi]); dv=np.linalg.lstsq(A,y-C@var,rcond=None)[0]
    return np.r_[b,var+dv[:3],phi+dv[3]]

q=reference(); truth=np.array([beta,intercept,sigma,tau,gamma,phi]);np.testing.assert_allclose(local_est(q),truth,atol=1e-10)
D=np.column_stack([(local_est(q+1e-6*v)-local_est(q-1e-6*v))/(2e-6) for v in np.eye(d)])@np.linalg.inv(E)
# Dimensionless local parameter risk, equal weights on six declared targets.
scale=np.array([.35,.1,.04,.01,.0225,.55]); G=D/scale[:,None]
# Average loss over field signs so design preserves input symmetries. Diagonal
# target loss before averaging has same value for invariant precision.
W=G.T@G; W[parity[:,None]!=parity[None,:]]=0
rotation=np.zeros((d,d))
for s in range(4):
    ids=np.flatnonzero(parity==s); _,V=np.linalg.eigh(W[np.ix_(ids,ids)]); rotation[np.ix_(ids,ids)]=V.T
L=rotation@E; weights=np.sum((G@rotation.T)**2,axis=0)
# Small positive ridge on total source-normalized moment MSE, public.
weights+=.001*weights.sum()/d
individual=(G@rotation.T)**2


def variable_basis(m,blocks):
    # Diagonalize commuting global signs, old contrast sign and reversal.
    n=sum(map(len,blocks)); U=np.zeros((n,n)); chars=[]; col=0
    for a,ix in enumerate(blocks):
        if len(ix)==1:U[ix[0],col]=1.;chars.append(0);col+=1;continue
        field=(a%2)+1 if m else a+1
        field=1 if field==1 else 2
        for k in range(len(ix)//T):
            ids=ix[k*T:(k+1)*T]; base=field+(4 if k==1 else 0)
            for i in range(T//2):
                U[ids[i],col]=U[ids[-1-i],col]=1/np.sqrt(2);chars.append(base);col+=1
                U[ids[i],col]=1/np.sqrt(2);U[ids[-1-i],col]=-1/np.sqrt(2);chars.append(base+8);col+=1
    assert col==n
    return U,np.array(chars)


def build(m,pairs):
    A,blocks,_=make_map(T,m,F,p); Q=np.einsum('ij,jab->iab',L@Jplus,A)/r0
    np.testing.assert_allclose(np.einsum('ij,jab->iab',J@Jplus,A),A,atol=1e-12)
    U,ch=variable_basis(m,blocks); Q=np.einsum('ai,qab,bj->qij',U,Q,U,optimize=True)
    i,j=np.triu_indices(len(ch)); fac=np.where(i==j,1.,np.sqrt(2.)); g=np.concatenate([np.full(len(ix),k) for k,ix in enumerate(blocks)]);gp=g[j]*(g[j]+1)//2+g[i]
    budget=np.array([1. if a==b else 2. for b in range(len(blocks)) for a in range(b+1)]); prob=np.array(pairs,dtype=float);prob/=prob.sum(); fac*=np.sqrt(budget[gp]/prob[gp]); char=ch[i]^ch[j]
    # Each precision direction respects all input characters (its square
    # is invariant), including the old contrast sign and time reversal.
    for a in Q:
        mask=abs(a)>1e-10
        assert len(np.unique((ch[:,None]^ch[None,:])[mask]))<=1
    out=[]
    for s in np.unique(char):
        ids=np.flatnonzero(char==s); a,b=i[ids],j[ids]; v=fac[ids]
        R=(Q[:,a[:,None],a]*Q[:,b[:,None],b]+Q[:,a[:,None],b]*Q[:,b[:,None],a])/2
        R*=v[:,None]*v[None,:]
        out.append(R)
    return out


def run():
    cases=[(0,P0),(1,P1),(2,P2),(15,P2)]+[(m,P16) for m in range(16,27)]
    operators=[]
    for m,w in cases:
        blocks=build(m,w);operators.append(blocks)
        print('blocks',m,'max',max(a.shape[-1] for a in blocks),'sum',sum(a.shape[-1] for a in blocks),flush=True)
    def separate(h):
        cuts=[]; maxima=[]
        for blocks in operators:
            largest=-np.inf
            for A in blocks:
                mat=np.einsum('i,ijk->jk',h,A);val,vec=eigh(mat,subset_by_index=[len(mat)-1,len(mat)-1],driver='evr');v=vec[:,0]; largest=max(largest,val[0])
                if val[0]>.99999:cuts.append(np.einsum('j,ijk,k->i',v,A,v))
            maxima.append(largest)
        return max(maxima),cuts,maxima
    # Public cap covers infinite occupancy tail using old raw certificate.
    B2=4*((7/8)**2+(6/8)**2); C=np.sqrt(66+3.5+.5+B2); R=np.sqrt(5.5+B2)
    assert np.sqrt(cap)*(C+R)/(28*r0)<1
    norm=weights.sum(); w=weights/norm
    fun=lambda h:w@(1/h);jac=lambda h:-w/h**2
    h=np.ones(d); cuts=[]; baseline=fun(h)
    start,_,_=separate(h);print('source spectral maximum',start,flush=True);assert start<=1
    # Add cuts at candidate precision, solve convex diagonal subproblem.
    for it in range(45):
        peak,more,per=separate(h);cuts.extend(more)
        if it and peak<=1.00001:break
        # Initially h=1 has slack; solve unconstrained first.
        constraints=[LinearConstraint(np.array(cuts),-np.inf,1.)] if cuts else []
        opt=minimize(fun,h,jac=jac,bounds=[(.05,cap)]*d,constraints=constraints,method='SLSQP',options={'ftol':1e-10,'maxiter':150})
        h=opt.x
        print('iteration',it,'outer loss',fun(h),'peak before',peak,'cuts',len(cuts),'success',opt.success,flush=True)
    peak,_,per=separate(h); relaxed=fun(h)
    # Any nonnegative cut multipliers give a valid box-constrained dual
    # lower bound independently of the SLSQP stopping criterion.
    used=constraints[0].A
    lam=np.maximum(opt.multipliers[:len(used)],0.)
    a=used.T@lam
    hh=np.clip(np.sqrt(w/np.maximum(a,1e-300)),.05,cap)
    lower=np.sum(w/hh+a*hh)-lam.sum()
    # Scale by a verified maximum with explicit margin; cap/tail preserved.
    h/=max(1.,peak)*1.0001
    final,_,per=separate(h)
    for blocks in operators:
        for A in blocks:np.linalg.cholesky(np.eye(A.shape[-1])-np.einsum('i,ijk->jk',h,A))
    print('final',final,'loss ratio',fun(h)/baseline,'dual lower',lower,'relative gap',1-lower/fun(h),'outer objective',relaxed,'weights',h.tolist(),flush=True)
    # Independently verify the full operator at the two active occupancies;
    # the symmetry blocks must not miss any sectors.
    for m in [15,16]:
        A,blocks,_=make_map(T,m,F,p)
        Q=np.einsum('ij,jab->iab',np.sqrt(h)[:,None]*L@Jplus,A)/r0
        R,g,b,i,j,fac=lifted(Q,blocks);prob=np.array(P2 if m==15 else P16,dtype=float);prob/=prob.sum()
        v=np.sqrt(b[g]/prob[g]);K=R*v[:,None]*v[None,:]
        peakfull=np.linalg.eigvalsh(K)[-1]
        np.linalg.cholesky(np.eye(len(K))-K)
        assert abs(peakfull-per[[x for x,_ in cases].index(m)])<1e-10
        print('full verification',m,peakfull,flush=True)
    print('per target ratios',((individual@(1/h))/individual.sum(axis=1)).tolist(),'dimension',d,'per shape',per,flush=True)
    # Test local parameter noise loss at perturbed public reference points.
    # Recompute Jacobian without reoptimizing the chosen precision.
    global beta, intercept, varx, sigma, tau, gamma, phi
    for beta,intercept,varx,sigma,tau,gamma,phi in [(.35,.1,.25,.04,.01,.0225,-.4),(.35,.1,.25,.04,.0625,.0625,.55),(.7,.1,.12,.04,.01,.0225,.55),(.35,-.2,.25,.09,.04,.01,.2),(.1,0.,.4,.01,.005,.01,.8),(.35,.1,.25,.04,.0001,.0001,.55)]:
        v=reference();truth=np.array([beta,intercept,sigma,tau,gamma,phi]);np.testing.assert_allclose(local_est(v),truth,atol=1e-10)
        G1=np.column_stack([(local_est(v+1e-6*e)-local_est(v-1e-6*e))/(2e-6) for e in np.eye(d)])@np.linalg.inv(L)
        ratio=((G1**2)@(1/h))/np.sum(G1**2,axis=1)
        print('perturbed',truth.tolist(),'risk ratios',ratio.tolist(),flush=True)
    # Only the restricted problem has a numerical primal-dual certificate.


if __name__=='__main__':run()
