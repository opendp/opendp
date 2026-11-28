"""Ideal Gaussian inference for scalar concomitant Huber location/scale.

Public grid cells, exact polynomial moments at centers; outer cell inversion.
No raw-data-dependent mechanism choices. See INFERENCE.md for assumptions.
"""
import json
import math
import numpy as np
from scipy.special import ndtr, logsumexp
from scipy.optimize import brentq
from scipy.integrate import quad
from scipy.stats import chi2, t as student_t

C = 1.345
GAMMA = (1 - 2*(C*np.exp(-C*C/2)/np.sqrt(2*np.pi)+1-ndtr(C)) + 2*C*C*(1-ndtr(C)))/C**2
DEG = 4


def bernstein(t):
    return np.stack([math.comb(DEG,j)*t**j*(1-t)**(DEG-j) for j in range(DEG+1)],axis=-1)


def haar_rows(f):
    """Reconstruction coefficients for root + unnormalized Haar contrasts."""
    L=f.shape[-1];out=[np.mean(f,axis=-1,keepdims=True)]
    for w in (2**j for j in range(1,int(np.log2(L))+1)):
        g=f.reshape(*f.shape[:-1],-1,w)
        out.append((g[...,:w//2].mean(-1)-g[...,w//2:].mean(-1))/2)
    return np.concatenate(out,axis=-1)


def make_design():
    # Public centers, cells cover [-1.225,1.225] x [.45,4.05].
    bs=np.arange(-24,25)/20;ks=np.arange(10,81,2)/20
    beta,k=np.meshgrid(bs,ks,indexing='ij');theta=np.column_stack([beta.ravel(),k.ravel()])
    # Public knots, integer arithmetic before conversion to avoid duplicate float breakpoints.
    bi=np.arange(-24,25);ki=np.arange(10,81,2)
    edges=np.unique(np.r_[(bi[:,None]-ki).ravel(),(bi[:,None]+ki).ravel()])/20
    nslot=2+5*(len(edges)-1);L=2**int(np.ceil(np.log2(nslot)));J=int(np.log2(L))
    t=np.linspace(.1,.9,5);inv=np.linalg.inv(bernstein(t));y=edges[:-1,None]+np.diff(edges)[:,None]*t
    a=np.clip((y[None,:,:]-theta[:,0,None,None])/theta[:,1,None,None],-1,1)
    v=(a*a-GAMMA)/(1-GAMMA)
    b=(np.abs((edges[:-1]+edges[1:])[None,:]/2-theta[:,0,None])<theta[:,1,None])[:,:,None]
    # Score, squares, cross, bread: all degree <=4 in each bin.
    vals=np.stack([a,v,a*a,v*v,a*v,np.broadcast_to(b,a.shape),a*b,a*a*b],axis=1)
    f=np.zeros((len(theta),8,L));f[:,:,1:nslot-1]=np.einsum('ij,ckbj->ckbi',inv,vals).reshape(len(theta),8,-1)
    for idx,sign in [(0,-1),(nslot-1,1)]:
        f[:,:,idx]=np.array([sign,1,1,1,sign,0,0,0])
    root=np.zeros(L);root[:nslot]=1
    R=haar_rows(f);rn=haar_rows(root)
    # Test exact reconstruction of basis on independent interior points.
    t2=np.array([.01,.23,.67,.99]);y2=edges[:-1,None]+np.diff(edges)[:,None]*t2
    for i in (0,len(theta)//2,len(theta)-1):
        aa=np.clip((y2-theta[i,0])/theta[i,1],-1,1);vv=(aa*aa-GAMMA)/(1-GAMMA)
        assert np.allclose(f[i,0,1:nslot-1].reshape(-1,5)@bernstein(t2).T,aa,atol=1e-10)
        assert np.allclose(f[i,3,1:nslot-1].reshape(-1,5)@bernstein(t2).T,vv*vv,atol=1e-10)
    return theta,edges,f,R,root,rn,J


def hist(y,edges,L):
    b=np.searchsorted(edges,y,side='right');q=np.zeros(L)
    np.add.at(q,0,np.sum(b==0));np.add.at(q,1+5*(len(edges)-1),np.sum(b==len(edges)))
    ok=(b>0)&(b<len(edges));i=b[ok]-1;t=(y[ok]-edges[i])/(edges[i+1]-edges[i])
    for j,w in enumerate(bernstein(t).T):np.add.at(q,1+5*i+j,w)
    assert np.isclose(q.sum(),len(y));return q


def evalues(mom,N,coef,countcoef,noise_var,theta,n,outer):
    # Mixture of fixed bets on both coordinates. Public nominal n only.
    lambdas=np.minimum(np.array([1.,2.,4.,8.])/np.sqrt(n),.8)
    bias=(.025+.05)/theta[:,1] if outer else np.zeros(len(theta))
    biases=np.stack([np.minimum(bias,1),np.minimum(2*bias/(1-GAMMA),1)],axis=1)
    loges=[]
    for i in range(2):
        S,Q=mom[:,i,:],mom[:,i+2,:]
        for lam in lambdas:
            c=-np.log1p(-lam)-lam;pen=np.log1p(lam*biases[:,i]);
            for sign in (-1,1):
                ell=sign*lam*coef[:,i]-c*coef[:,i+2]-pen[:,None]*countcoef
                correction=noise_var*np.einsum('ij,ij->i',ell,ell)/2
                loges.append(sign*lam*S-c*Q-pen[:,None]*N-correction[:,None])
    return logsumexp(loges,axis=0)-np.log(len(loges))


def summarize_set(accepted,theta,true):
    # Union of closed cells, projected hull widths; empty set width=0.
    b,k=theta.T;inside=(np.abs(b-true[0])<=.025+1e-12)&(np.abs(k-true[1])<=.05+1e-12)
    cover=accepted[inside].any(axis=0)
    bc=(np.abs(b-true[0])<=.025+1e-12);kc=(np.abs(k-true[1])<=.05+1e-12)
    bp=accepted[bc].any(axis=0);kp=accepted[kc].any(axis=0)
    widths=[]
    for z,h in [(b,.025),(k,.05)]:
        hi=np.max(np.where(accepted,z[:,None],-np.inf),axis=0);lo=np.min(np.where(accepted,z[:,None],np.inf),axis=0)
        widths.append(np.where(accepted.any(axis=0),hi-lo+2*h,0))
    return dict(joint=float(cover.mean()),beta=float(bp.mean()),scale=float(kp.mean()),beta_width=float(widths[0].mean()),scale_width=float(widths[1].mean()),empty=float((~accepted.any(axis=0)).mean()))


def wald(mom,coef,noise_var,theta,true,n):
    # Exploratory private plug-in Wald from same release: select grid point,
    # estimate bread/meat, then one-step and plug-in privacy covariance.
    gscale=(1-GAMMA)/2
    res=[]
    for j in range(mom.shape[-1]):
        i=np.argmin(mom[:,0,j]**2+(gscale*mom[:,1,j])**2)
        b,k=theta[i];m=mom[i,:,j]
        S=np.array([m[0],gscale*m[1]])
        A=np.array([[m[5],m[6]],[m[6],m[7]]])/k
        eig,V=np.linalg.eigh(A);Ainv=(V/np.maximum(eig,.01*n))@V.T
        M=np.array([[m[2],gscale*m[4]],[gscale*m[4],gscale*gscale*m[3]]]);eig,V=np.linalg.eigh(M);M=(V*np.maximum(eig,0))@V.T
        F=coef[i,:2]*np.array([1,gscale])[:,None];cov=Ainv@(M+noise_var*(F@F.T))@Ainv
        fit=theta[i]+Ainv@S;rad=np.sqrt(chi2.ppf(.95,2)*np.maximum(np.diag(cov),0));delta=fit-true
        joint=float(delta@np.linalg.pinv(cov)@delta<=chi2.ppf(.95,2)) if np.linalg.matrix_rank(cov)==2 else 0.
        res.append([joint,float(abs(delta[0])<=rad[0]),float(abs(delta[1])<=rad[1]),2*rad[0],2*rad[1]])
    return dict(zip(('joint','beta','scale','beta_width','scale_width'),np.mean(res,axis=0)))


def run(reps=150):
    rng=np.random.default_rng(20261128);theta,edges,f,R,root,rn,J=make_design();L=len(root);rows=[]
    k_t=brentq(lambda k: 2*quad(lambda z:(z/k)**2*student_t.pdf(z,2),0,k)[0]+2*student_t.sf(k,2)-GAMMA,.2,6)
    for kind,truek in [('normal',C),('heavy',k_t),('flat',2.)]:
        for n in (200,1000):
            samples=[]
            for _ in range(reps):
                if kind=='normal':y=rng.normal(size=n)
                elif kind=='heavy':y=rng.standard_t(2,size=n)
                else:y=rng.choice([-5.,0.,5.],size=n,p=[GAMMA/2,1-GAMMA,GAMMA/2])
                samples.append(hist(y,edges,L))
            raw=np.stack(samples,axis=1);mom=(f.reshape(-1,L)@raw).reshape(len(theta),8,reps);N=root@raw
            true=np.array([0.,truek]);oracle= summarize_set(evalues(mom,N,R,rn,0,theta,n,True)<np.log(20),theta,true)
            for rho in (.1,1.):
                for name,coef,cn,nv in [('cell',f,root,1/(2*rho)),('haar',R,rn,(J+1)/(2*rho))]:
                    z=rng.normal(size=(L,reps))*np.sqrt(nv);obs=mom+(coef.reshape(-1,L)@z).reshape(mom.shape);Nt=N+cn@z
                    val=evalues(obs,Nt,coef,cn,nv,theta,n,True)
                    out=summarize_set(val<np.log(20),theta,true)
                    naive=summarize_set(evalues(obs,Nt,coef,cn,nv,theta,n,False)<np.log(20),theta,true)
                    rows.append(dict(design=kind,n=n,rho=rho,strategy=name,outer=out,uncorrected_grid=naive,nonprivate_outer=oracle,wald=wald(obs,coef,nv,theta,true,n)))
    return dict(gamma=GAMMA,heavy_scale=k_t,grid=len(theta),slots=L,reps=reps,rows=rows)


if __name__=='__main__':print(json.dumps(run(),indent=2))
