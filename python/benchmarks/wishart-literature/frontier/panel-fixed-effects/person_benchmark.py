"""Equal-rho synthetic comparison; ideal Gaussian noise, public domains."""
import json
import numpy as np
from person_check import moments, profile, scalar_bound


def noise(d, sd, rng):
    M=rng.normal(size=(d,d))
    return sd*(M+M.T)/2

# (M+M.T)/2 gives diagonal sd and off-diagonal sd/sqrt(2).
def psd(M):
    e,V=np.linalg.eigh(M)
    return (V*np.maximum(e,0))@V.T


def fit(Q):
    Q=psd(Q)
    b=np.linalg.solve(Q[:-1,:-1]+np.eye(len(Q)-1),Q[:-1,-1])
    return b/max(1,np.linalg.norm(b)/3)


def run():
    rng=np.random.default_rng(97421); rows=[]; d=3; reps=20
    for t in [4,8,16]:
        _,V=np.linalg.eigh(np.eye(t)-np.ones((t,t))/t); V=V[:,1:]
        for m in [100,500]:
            for rho in [.5,2.]:
                for mode in ['balanced','random','pairs','chain']:
                    # In chain domain every person occupies exactly two consecutive periods.
                    rmax=2 if mode in ('chain','pairs') else t
                    Sdirect=4*t if mode=='balanced' else min(2*(rmax-1)*t*t, np.sqrt(min(d,rmax-1))*scalar_bound(t,rmax))
                    # Stronger chain-only bound: new endpoints adjacent in time graph;
                    # electrical prediction equals weighted mean of adjacent contrasts.
                    # The graph is a forest of time edges; if no edge exists, increment zero.
                    if mode=='chain': Sdirect=8
                    Sadd=2*rmax-1
                    scores=[]
                    for _ in range(reps):
                        groups=[]
                        for i in range(m):
                            if mode=='balanced': idx=np.arange(t)
                            elif mode=='chain':
                                j=int(rng.integers(t-1)); idx=np.array([j,j+1])
                            elif mode=='pairs': idx=rng.choice(t,2,replace=False)
                            else: idx=rng.choice(t,int(rng.integers(2,t+1)),replace=False)
                            x=rng.normal(0,.25,size=(len(idx),2))
                            x[:,0]+=.2*np.sin(idx)+rng.normal(0,.1)
                            y=x@np.array([.7,-.4])+.2*np.cos(idx)+rng.normal(0,.2)+rng.normal(0,.15,size=len(idx))
                            z=np.column_stack([x,y]); z/=np.maximum(1,np.linalg.norm(z,axis=1,keepdims=True))
                            groups.append((idx,z))
                        G=moments(groups,t); Q=profile(G,d); b=fit(Q)
                        J=np.zeros((d+t,d+t-1)); J[:d,:d]=np.eye(d); J[d:,d:]=V
                        Gc=J.T@G@J
                        Znoise=noise(d,1.,rng)
                        direct=Q+Sdirect/np.sqrt(2*rho)*Znoise
                        noisy=Gc+Sadd/np.sqrt(2*rho)*noise(d+t-1,1.,rng)
                        # PSD projection followed by nuisance ridge of 1; public choice.
                        noisy=psd(noisy)
                        compressed=noisy[:d,:d]-noisy[:d,d:]@np.linalg.solve(noisy[d:,d:]+np.eye(t-1),noisy[d:,:d])
                        scores.append([np.sum((fit(direct)-b)**2),np.sum((fit(compressed)-b)**2),np.linalg.norm(direct-Q)**2,np.linalg.norm(compressed-Q)**2])
                    a=np.mean(scores,axis=0)
                    rows.append(dict(t=t,m=m,rho=rho,mode=mode,direct_sensitivity=Sdirect,compressed_sensitivity=Sadd,direct_beta_mse=a[0],compressed_beta_mse=a[1],direct_gram_mse=a[2],compressed_gram_mse=a[3]))
    for mode in ['balanced','random','pairs','chain']:
        s=[x for x in rows if x['mode']==mode]
        ratios=[x['compressed_beta_mse']/x['direct_beta_mse'] for x in s]
        print(mode,'median beta ratio',np.median(ratios),'wins',sum(x<1 for x in ratios),'of',len(s))
    with open('person_results.json','w') as f: json.dump(dict(reps=reps,rows=rows),f,indent=2)

if __name__=='__main__':run()
