"""One-sided score envelopes for continuous cell inversion, ideal Gaussian."""
import json
import numpy as np
from scipy.special import logsumexp
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import t as student_t
from score_inference import C, GAMMA, bernstein, haar_rows, hist, summarize_set


def design():
    b,k=np.meshgrid(np.arange(-24,25)/20,np.arange(10,81,2)/20,indexing='ij');theta=np.column_stack([b.ravel(),k.ravel()])
    edges=np.arange(-211,212)/40  # contains all envelope knots +/-5.275
    slots=2+5*(len(edges)-1);L=2**int(np.ceil(np.log2(slots)));J=int(np.log2(L))
    t=np.linspace(.1,.9,5);inv=np.linalg.inv(bernstein(t));y=edges[:-1,None]+np.diff(edges)[:,None]*t
    R=np.zeros((len(theta),8,L));f=np.zeros((32,8,L))
    for start in range(0,len(theta),32):
        b,k=theta[start:start+32].T;B=len(b);b=b[:,None,None];k=k[:,None,None]
        lo=y-b-.025;hi=y-b+.025
        # signed residual envelopes: score min and negative score max.
        alo=np.clip(lo/np.where(lo>=0,k+.05,k-.05),-1,1)
        ahi=np.clip(hi/np.where(hi>=0,k-.05,k+.05),-1,1)
        vlo=(np.minimum(np.maximum(np.abs(y-b)-.025,0)/(k+.05),1)**2-GAMMA)/(1-GAMMA)
        vhi=(np.minimum((np.abs(y-b)+.025)/(k-.05),1)**2-GAMMA)/(1-GAMMA)
        scores=np.stack([alo,-ahi,vlo,-vhi],axis=1)
        vals=np.concatenate([scores,scores*scores],axis=1)
        ff=f[:B];ff.fill(0);ff[:,:,1:slots-1]=np.einsum('ij,ckbj->ckbi',inv,vals).reshape(B,8,-1)
        ff[:,:,0]=[-1,1,1,-1,1,1,1,1];ff[:,:,slots-1]=[1,-1,1,-1,1,1,1,1]
        # interior evaluation and bounds: independent check at arbitrary points
        u=np.array([.02,.31,.72,.98]);yy=edges[:-1,None]+np.diff(edges)[:,None]*u
        l=yy-b-.025;h=yy-b+.025
        a0=np.clip(l/np.where(l>=0,k+.05,k-.05),-1,1)
        assert np.allclose(ff[:,0,1:slots-1].reshape(B,-1,5)@bernstein(u).T,a0,atol=1e-10)
        assert np.allclose(ff[:,4,1:slots-1].reshape(B,-1,5)@bernstein(u).T,a0*a0,atol=1e-10)
        R[start:start+B]=haar_rows(ff)
    return theta,edges,R,L,J


def loge(mom,R,nv,n):
    lambdas=np.minimum(np.array([1.,2.,4.,8.])/np.sqrt(n),.8);logs=[]
    for i in range(4):
        for lam in lambdas:
            c=-np.log1p(-lam)-lam;ell=lam*R[:,i]-c*R[:,i+4]
            correction=nv*np.einsum('ij,ij->i',ell,ell)/2
            logs.append(lam*mom[:,i,:]-c*mom[:,i+4,:]-correction[:,None])
    return logsumexp(logs,axis=0)-np.log(len(logs))


def run(reps=150):
    rng=np.random.default_rng(20261129);theta,edges,R,L,J=design();rows=[]
    k_t=brentq(lambda k: 2*quad(lambda z:(z/k)**2*student_t.pdf(z,2),0,k)[0]+2*student_t.sf(k,2)-GAMMA,.2,6)
    for kind,truek in [('normal',C),('heavy',k_t),('flat',2.)]:
        for n in (200,1000):
            samples=[]
            for _ in range(reps):
                if kind=='normal':y=rng.normal(size=n)
                elif kind=='heavy':y=rng.standard_t(2,size=n)
                else:y=rng.choice([-5.,0.,5.],size=n,p=[GAMMA/2,1-GAMMA,GAMMA/2])
                samples.append(hist(y,edges,L))
            raw=np.stack(samples,axis=1)
            # H times histogram: root and contrasts, not normalized averages.
            h=[raw.sum(0,keepdims=True)]
            for w in (2**j for j in range(1,J+1)):
                g=raw.reshape(-1,w,reps);h.append(g[:,:w//2,:].sum(1)-g[:,w//2:,:].sum(1))
            rawH=np.concatenate(h,axis=0);mom=(R.reshape(-1,L)@rawH).reshape(len(theta),8,reps)
            true=np.array([0.,truek]);oracle=summarize_set(loge(mom,R,0,n)<np.log(20),theta,true)
            for rho in (.1,1.):
                nv=(J+1)/(2*rho);z=rng.normal(size=(L,reps))*np.sqrt(nv);obs=mom+(R.reshape(-1,L)@z).reshape(mom.shape)
                rows.append(dict(design=kind,n=n,rho=rho,envelope=summarize_set(loge(obs,R,nv,n)<np.log(20),theta,true),nonprivate=oracle))
    return dict(reps=reps,grid=len(theta),slots=L,rows=rows)


if __name__=='__main__':print(json.dumps(run(),indent=2))
