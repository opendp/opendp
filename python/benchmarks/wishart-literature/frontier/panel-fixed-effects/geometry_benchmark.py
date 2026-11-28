"""Equal-rho comparisons of Gaussian partially profiled Gram encodings."""
import json
import numpy as np
from geometry_check import bound, amplification


def gaussian(n, rng):
    x=rng.normal(size=(n,n)); return (x+x.T)/2


def psd(A):
    s,V=np.linalg.eigh(A); return (V*np.maximum(s,0))@V.T


def fit(Q):
    Q=psd(Q)
    b=np.linalg.solve(Q[:-1,:-1]+np.eye(len(Q)-1), Q[:-1,-1])
    return b/max(1,np.linalg.norm(b)/3)


def profile(G,d,ridge=0.):
    L=G[d:,d:]+ridge*np.eye(len(G)-d)
    return G[:d,:d]-G[:d,d:]@np.linalg.pinv(L)@G[d:,:d]


def strategies(t,d,rho,mode,N):
    scale=np.sqrt(bound(t)/(2*rho)); k=t-1
    L=N[d:,d:]; Lmean=np.trace(L)/k*np.eye(k)
    yield 'trace_bound', (2*t-1)/np.sqrt(2*rho)*N
    yield 'tight', scale*N
    if mode!='balanced':
        M=N.copy(); M[d:,d:]=Lmean+(L-Lmean)/np.sqrt(1+amplification(t))
        yield 'time_amp',scale*M
    else:
        M=N.copy(); M[d:,d:]=Lmean
        yield 'count_only',scale*M
        v=np.zeros_like(N); v[:d,:d]=-np.eye(d)/t; v[d:,d:]=np.eye(k)/k
        norm2=np.sum(v*v); gamma=t*t+2*t
        M=M+(1/np.sqrt(1+gamma*norm2)-1)*np.sum(M*v)/norm2*v
        yield 'count_deficit',scale*M


def make_gram(t,m,mode,rng):
    d=3; _,V=np.linalg.eigh(np.eye(t)-np.ones((t,t))/t); V=V[:,1:]
    G=np.zeros((d+t-1,d+t-1))
    for _ in range(m):
        idx=np.arange(t) if mode=='balanced' else rng.choice(t,int(rng.integers(2,t+1)),replace=False)
        x=rng.normal(0,.25,size=(len(idx),2)); x[:,0]+=.2*np.sin(idx)+rng.normal(0,.1)
        y=x@np.array([.7,-.4])+.2*np.cos(idx)+rng.normal(0,.2)+rng.normal(0,.15,size=len(idx))
        Z=np.column_stack([x,y]); Z/=np.maximum(1,np.linalg.norm(Z,axis=1,keepdims=True))
        U=np.column_stack([Z,V[idx]]); U-=U.mean(axis=0); G+=U.T@U
    return G


def run():
    rng=np.random.default_rng(89307); rows=[]; d=3; reps=20
    for t in [4,8,16,32]:
        for m in [100,500]:
            for rho in [.5,2.]:
                for mode in ['balanced','random']:
                    scores={}
                    for _ in range(reps):
                        G=make_gram(t,m,mode,rng); Q=profile(G,d); b=fit(Q)
                        N=gaussian(len(G),rng)
                        for name,D in strategies(t,d,rho,mode,N):
                            noisy=G+D
                            repaired=psd(noisy)
                            Qhat=profile(repaired,d,1.)
                            vals=[np.sum(D*D),np.sum(D[d:,d:]**2),np.sum((repaired-G)**2),np.sum((Qhat-Q)**2),np.sum((fit(Qhat)-b)**2)]
                            scores.setdefault(name,[]).append(vals)
                    results={name:dict(zip(['raw_gram_mse','raw_time_mse','repaired_gram_mse','profile_mse','beta_mse'],np.mean(vals,axis=0))) for name,vals in scores.items()}
                    rows.append(dict(t=t,m=m,rho=rho,mode=mode,results=results))
    for mode in ['balanced','random']:
        subset=[r for r in rows if r['mode']==mode]; print(mode)
        for name in subset[0]['results']:
            if name=='tight': continue
            ratios={k:[r['results'][name][k]/r['results']['tight'][k] for r in subset] for k in subset[0]['results']['tight']}
            print(name, {k:round(float(np.median(v)),4) for k,v in ratios.items()}, 'beta wins',sum(x<1 for x in ratios['beta_mse']),len(subset))
    with open('geometry_results.json','w') as f: json.dump(dict(seed=89307,reps=reps,rows=rows),f,indent=2)


if __name__=='__main__':run()
