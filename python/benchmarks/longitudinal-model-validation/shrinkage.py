"""Matched person-add/remove Gaussian pilot; no native DP execution."""
import argparse
import numpy as np
from scipy.linalg import null_space
from validation import simulate, clip, sufficient, shape, quadratic, slope, symmetric_noise


def bounds(T, theta, cap):
    P,v,a,_=shape(T,theta)
    vg=theta[2]
    n=np.arange(cap)
    k=1/(vg*a) if vg else np.inf
    D=np.max((2*n+abs(1-n*n/(n+k)))/(n+k+1)) if vg else 0
    old=np.linalg.norm(P,2)+v@v/a*D
    # Conditional residual r = z - L sum(z_old). H = precision of r.
    # For any unit direction u, Young's inequality bounds the squared
    # support function by the largest eigenvalue of this public matrix.
    best=[]
    for j in n:
        c=vg/(1+j*vg*a)
        H=P-c*np.outer(v,v)/(1+c*a)
        L=c*np.outer(np.ones(T),v)
        if j==0 or vg==0:
            best.append(np.linalg.eigvalsh(H)[-1]); continue
        w,U=np.linalg.eigh(H)
        B=(U*np.sqrt(w))@U.T
        K=j*j*(B@L)@(B@L).T
        best.append(min(np.linalg.eigvalsh((1+t)*H+(1+1/t)*K)[-1]
                        for t in np.geomspace(.001,10,64)))
    # Both are valid; choose the minimum without inspecting data.
    return old,min(old,max(best))


def verify():
    rng=np.random.default_rng(1193); mx=0.
    for theta in [(0,0,0),(.65,.5,.5),(-.5,.1,2),(.9,1,4)]:
        T=8; P,v,a,_=shape(T,theta); _,bound=bounds(T,theta,8)
        for n in range(8):
            c=theta[2]/(1+n*theta[2]*a)
            H=P-c*np.outer(v,v)/(1+c*a)
            L=c*np.outer(np.ones(T),v)
            Z=rng.normal(size=(300,n+1,T,3)); Z/=np.linalg.norm(Z,axis=(-2,-1),keepdims=True)
            S=Z[:,:n].sum(1); x=Z[:,n]; r=x-L@S
            delta=np.swapaxes(r,-1,-2)@H@r
            def correction(s,m):
                return theta[2]/(1+m*theta[2]*a)*(np.swapaxes(s,-1,-2)@np.outer(v,v)@s)
            direct=np.swapaxes(x,-1,-2)@P@x-correction(S+x,n+1)+correction(S,n)
            np.testing.assert_allclose(delta,direct,atol=1e-12)
            mx=max(mx,np.max(np.linalg.norm(delta,axis=(-2,-1))/bound))
    assert mx<=1+1e-12
    print('Conditional identity and sampled bound checks:',mx,flush=True)


def full(Q, noise, sens, rho):
    sd=sens/np.sqrt(2*rho)
    return slope(Q+sd*noise,2*sd)[1:]


def split(Z, phi, shrink, noise1, noise2, radius, rho):
    T=Z.shape[1]; E=null_space(np.ones((1,T)))
    R=phi**np.abs(np.arange(T)[:,None]-np.arange(T))
    W=np.linalg.inv(E.T@((1-shrink)*np.eye(T)+shrink*R)@E)
    W/=np.linalg.eigvalsh(W)[-1]
    # Orthogonal temporal subspaces; only relevant feature blocks.
    z=E.T@Z[:,:,[1,3]]; u=Z[:,:,[0,2,3]].sum(1)/np.sqrt(T)
    Q1=np.einsum('ita,tu,iub->ab',z,W,z); Q2=u.T@u
    sd=radius**2/np.sqrt(2*rho)
    return np.array([slope(Q1+sd*noise1,2*sd)[0],slope(Q2+sd*noise2,2*sd)[1]])


def run(trials):
    T=8; radius=4*np.sqrt(T); cap=8
    names=['OLS','GLS-old','GLS-cond','shrink25','shrink50','split-OLS','split-GLS','split50']
    print('methods',names)
    for theta in [(0,0,0),(.35,.25,.25),(.65,.5,.5),(.9,.5,.5)]:
        # Correlation-matrix shrinkage is equivalently scaling phi covariance
        # off-diagonals, not replacing phi with s*phi. Here full GLS uses
        # parameter shrinkage instead; split uses actual covariance shrinkage.
        candidates=[(0,0,0),theta,theta,tuple(.25*np.array(theta)),tuple(.5*np.array(theta))]
        bounds_=[bounds(T,t,cap) for t in candidates]
        print('theta',theta,'old/new',np.round(bounds_[1],4),flush=True)
        for groups in [32,256]:
            losses=np.zeros((3,trials,len(names))); clips=[]
            for k in range(trials):
                Z,ids,b=simulate(19000+k,groups,T,*theta,cap); Z,f=clip(Z,radius); clips.append(f)
                st=sufficient(Z,ids); Qs=[quadratic(st,t)[0] for t in candidates]
                rng=np.random.default_rng(29000+k)
                e=symmetric_noise(rng,4,1); e1=symmetric_noise(rng,2,1); e2=symmetric_noise(rng,3,1)
                for i,rho in enumerate([.1,1.,10.]):
                    est=[full(Q,e,radius**2*bd[0 if j==1 else 1],rho) for j,(Q,bd) in enumerate(zip(Qs,bounds_))]
                    est += [split(Z,theta[0],s,e1,e2,radius,rho) for s in [0,1,.5]]
                    losses[i,k]=np.sum((np.array(est)-b[1:])**2,axis=1)
            for i,rho in enumerate([.1,1.,10.]):
                a=losses[i]; delta=a-a[:,[0]]
                print(groups,rho,'clip',round(np.mean(clips),4),'rmse',np.round(np.sqrt(a.mean(0)),4).tolist(), 'paired-delta-MSE',np.round(delta.mean(0),5).tolist(),'SE',np.round(delta.std(0,ddof=1)/np.sqrt(trials),5).tolist(),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--trials',type=int,default=48); a=p.parse_args(); verify();run(a.trials)
