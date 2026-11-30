import numpy as np
from itertools import product

# Scalar random slope, beta known zero, unknown residual and shared variance.
# Normalized responses |z|<=1; physical residual SD=1, clip radius R=5.
R=5.; N=32; ks=np.r_[np.inf, 2.**np.arange(5,-6,-1)]

def fits(x,z,n,k,cap):
    H=np.add.reduceat(x*x,np.r_[0,np.cumsum(n)[:-1]])
    B=np.add.reduceat(x*z,np.r_[0,np.cumsum(n)[:-1]])
    G=z@z
    b=np.divide(B[:,None], H[:,None]+k, out=np.zeros((len(n),len(k))),where=np.isfinite(k))
    b=np.clip(b,-cap,cap)
    q=G-2*(B@b)+np.sum(H[:,None]*b*b,axis=0)
    q[1:]+=np.sum(b[:,1:]**2*k[1:],axis=0)
    det=np.log1p(H[:,None]/k).sum(axis=0)
    return q,det,H,B

def profile(q,det,count):
    p=max(1,count); v=np.maximum(q/p,1e-6); j=np.argmin(p*np.log(v)+det)
    return np.array([R*R*v[j],min(8.,R*R*v[j]/ks[j])])

def simulate(reps=40):
    rng=np.random.default_rng(29031); nrng=np.random.default_rng(29032)
    names=['oracle','exact_private','cap_0.5','cap_1','cross','marginal','cap_0.5_no_noise','cap_1_no_noise','cross_no_noise']
    out=[]
    # Exact Q addition <= (n+1)R_normalized^2 via Cauchy-Schwarz on conditional innovation.
    # A separate upper bound min(N, (1+sqrt(N-1)/(2 sqrt(k)))^2) also holds.
    exact_bound=np.minimum(N,(1+np.sqrt(N-1)/(2*np.sqrt(ks)))**2)
    det_bound=np.linalg.norm(np.log1p(1/ks))
    for g,rho,tau,design in product((32,256),(.5,4.),(.25,1.,4.),('dense','sparse')):
        risk=np.zeros((len(names),2)); clip=0.; hit=np.zeros(2)
        for _ in range(reps):
            n=rng.choice([4,8,16,32],size=g); p=n.sum(); starts=np.r_[0,np.cumsum(n)[:-1]]
            if design=='dense': x=rng.uniform(.4,1,p)*rng.choice([-1,1],p)
            else: x=rng.choice([0.,.1,1.],p,p=[.5,.4,.1])*rng.choice([-1,1],p)
            y=x*np.repeat(rng.normal(size=g)*np.sqrt(tau),n)+rng.normal(size=p)
            clip+=np.mean(abs(y)>R); z=np.clip(y/R,-1,1)
            q,det,H,B=fits(x,z,n,ks,np.inf); est=[profile(q,det,p)]
            qn=nrng.normal(size=len(ks)); dn=nrng.normal(size=len(ks)); pn=p+nrng.normal()/np.sqrt(2*.1*rho)
            dn=det+dn*det_bound/np.sqrt(2*.2*rho)
            est.append(profile(q+qn*np.linalg.norm(exact_bound)/np.sqrt(2*.7*rho),dn,pn))
            clean=[]
            for j,cap in enumerate((.5,1.)):
                qc,_,_,_=fits(x,z,n,ks,cap); clean.append(profile(qc,det,p))
                hit[j]+=np.mean(abs(B/(H+1e-30))>cap)
                rad=np.linalg.norm(np.r_[1.,np.full(len(ks)-1,(1+cap)**2)])
                est.append(profile(qc+qn*rad/np.sqrt(2*.7*rho),dn,pn))
            # Cross-person estimating equations. Each of a=x*z and h=x*x is bounded by 1.
            A=np.sum((B*B-np.add.reduceat((x*z)**2,starts))/n)
            C=np.sum((H*H-np.add.reduceat(x**4,starts))/n)
            # Joint radius <=sqrt(13) for [A,C,G,H,p].
            raw=np.array([A,C,z@z,H.sum(),p]); noisy=raw+nrng.normal(size=5)*np.sqrt(13/(2*rho))
            def cross(m):
                a,c,gg,hh,pp=m; pp=max(1,pp); t=np.clip(a/max(1,c),0,8/R**2)
                return R**2*np.array([max(1e-6,(gg-t*hh)/pp),t])
            est.append(cross(noisy))
            # Marginal moment regression of z^2 on h; all five coordinates bounded by one per person.
            m=np.array([z@z,(x*z)@(x*z),H.sum(),np.sum(x**4),p])+nrng.normal(size=5)*np.sqrt(5/(2*rho))
            gg,hg,hh,h2,pp=m; pp=max(1,pp); t=np.clip((hg-hh*gg/pp)/max(1,h2-hh*hh/pp),0,8/R**2)
            est.append(R**2*np.array([max(1e-6,(gg-t*hh)/pp),t]))
            est.extend(clean);est.append(cross(raw));risk+=(np.array(est)-[1,tau])**2
        out.append((g,rho,tau,design,risk/reps,clip/reps,hit/reps))
    print('names',names)
    for design in ('dense','sparse'):
        for g in (32,256):
            a=[r for r in out if r[0]==g and r[3]==design]; m=np.mean([r[4] for r in a],axis=0)
            print(design,g,'risk sigma2/tau2',m.tolist(),'clip',np.mean([r[5] for r in a]),'cap hit',np.mean([r[6] for r in a],axis=0))
    return out

if __name__=='__main__':simulate()
