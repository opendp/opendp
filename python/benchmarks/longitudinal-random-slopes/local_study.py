"""Matched-budget covariance-only study; public mean and residual covariance.
Run OPENBLAS_NUM_THREADS=1 python local_study.py [replicates]. Ideal arithmetic.
"""
import itertools
import json
import numpy as np
from study import symbasis, weights, rad

G0=np.array([[2.,.65],[.65,1.]])
G1=np.array([[1.,-.45],[-.45,2.]])
I=np.eye(2); N=16; R=6.; SIZES=np.array([2,4,8,16]); PROB=np.array([.2,.35,.3,.15])
GRID=np.r_[0,.02,.05,.1,.2,.4,.6,1.,2.,4.,8.]
KS=np.r_[0,np.geomspace(.03/.97,N/(2*np.sqrt(.03)),int(np.ceil(np.log2(N/(2*np.sqrt(.03))/(.03/.97))))+1)]
F=np.eye(len(KS))-np.eye(len(KS),k=1); FI=np.linalg.inv(F); RAD=rad(KS,F,N)
BAS=symbasis(2)


def sym_noise(rng,shape,sd):
    return sd*np.einsum('...k,kij->...ij',rng.normal(size=(*shape,3)),BAS)


def score_bound(A,C,E,F):
    # Scalar score increment = trace(K^-1 K') + quadratic on two unit balls.
    best=0.
    for n in range(N):
        Mi=np.linalg.inv(A+n*C); L=C@Mi; K=A+C-n*L@C; Ki=np.linalg.inv(K)
        Lp=F@Mi-L@(E+n*F)@Mi; Kp=E+F-n*(Lp@C+L@F)
        D=np.concatenate([I,-n*L],axis=1); Dp=np.concatenate([0*I,-n*Lp],axis=1)
        Q=R**2*(D.T@Ki@Dp+Dp.T@Ki@D-D.T@Ki@Kp@Ki@D); Q=(Q+Q.T)/2
        c=np.trace(Ki@Kp)
        if n==0:
            ev=np.linalg.eigvalsh(Q[:2,:2]); lo=min(0,ev[0]); hi=max(0,ev[-1])
        else:
            w=np.r_[.001,.01,np.linspace(.05,.95,19),.99,.999]
            s=np.stack([1/np.sqrt(w),1/np.sqrt(w),1/np.sqrt(1-w),1/np.sqrt(1-w)],axis=1)
            ev=np.linalg.eigvalsh(Q[None]*s[:,:,None]*s[:,None,:]); lo=max(0.,0.)-min(np.maximum(0,-ev[:,0])); hi=min(np.maximum(0,ev[:,-1]))
        best=max(best,abs(c+lo),abs(c+hi))
    return best


def setup_anchor():
    out=[]
    for a,c in itertools.product(GRID,repeat=2):
        A=I+a*G0; C=c*G1; ai=np.linalg.inv(A); e,v=np.linalg.eigh(A); ah=(v*np.sqrt(e))@v.T; ahi=(v/np.sqrt(e))@v.T
        lam,o=np.linalg.eigh(ahi@C@ahi); rows=o.T@ahi; coef=np.zeros((len(KS),2,2))
        for l,row in zip(lam,rows):
            if l>0: coef+=weights(1/l,KS)[:,None,None]*np.outer(row,row)
        ld=np.array([(n-1)*np.linalg.slogdet(A)[1]+np.linalg.slogdet(A+n*C)[1] for n in range(1,N+1)])
        out.append((np.array([a,c]),ai,np.einsum('ji,jab->iab',FI,coef),ld))
    return tuple(np.array(x) for x in zip(*out))


ANCHOR=setup_anchor()


def trial(rng,groups,rho,a,c):
    sz=rng.choice(SIZES,groups,p=PROB); starts=np.r_[0,np.cumsum(sz)[:-1]]; n=sz.sum()
    z=rng.multivariate_normal(np.zeros(2),I+a*G0,n)+np.repeat(rng.multivariate_normal(np.zeros(2),c*G1,groups),sz,axis=0)
    norms=np.linalg.norm(z,axis=1); z*=np.minimum(1,R/np.maximum(norms,1e-30))[:,None]
    sums=np.add.reduceat(z,starts,axis=0); marginal=z.T@z; mean_scatter=sums/np.sqrt(sz)[:,None]
    cross=mean_scatter.T@mean_scatter-(z/np.sqrt(np.repeat(sz,sz))[:,None]).T@(z/np.sqrt(np.repeat(sz,sz))[:,None])
    hist=np.bincount(sz,minlength=N+1)[1:]; within=marginal-mean_scatter.T@mean_scatter
    means=np.array([mean_scatter[sz==k].T@mean_scatter[sz==k] for k in range(1,N+1)])
    def compact(budget,noise):
        m=marginal+noise[0]*R**2/np.sqrt(2*.4*budget); d=cross+noise[1]*3*R**2/np.sqrt(2*.4*budget)
        ct=np.array([n,groups])+noise[2]*np.sqrt(2)/np.sqrt(2*.2*budget)
        chat=np.clip(np.sum(d*G1)/np.sum(G1*G1)/max(1,ct[0]-ct[1]),0,8)
        ahat=np.clip(np.sum((m/max(1,ct[0])-I-chat*G1)*G0)/np.sum(G0*G0),0,8)
        return np.array([ahat,chat]),max(1,ct[1])
    draws=(sym_noise(rng,(),1),sym_noise(rng,(),1),rng.normal(size=2))
    full,_=compact(rho,draws); pilot,ng=compact(rho/2,draws)
    p=np.maximum(pilot,.02); A=I+p[0]*G0; C=p[1]*G1; dirs=[(p[0]*G0,0*I),(0*I,C)]
    ai=np.linalg.inv(A); score=np.zeros(2); info=np.zeros((2,2))
    for k in range(1,N+1):
        K=A+k*C; ki=np.linalg.inv(K)
        for j,(E,Fj) in enumerate(dirs):
            Ek=E+k*Fj
            score[j]+=hist[k-1]*((k-1)*np.trace(ai@E)+np.trace(ki@Ek))-np.sum((ki@Ek@ki)*means[k-1])
            if k==1: score[j]-=np.sum((ai@E@ai)*within)
            # Public expected information per group under the public size law.
            prob=PROB[SIZES==k].sum()
            for l,(El,Fl) in enumerate(dirs):
                info[j,l]+=prob*((k-1)*np.trace(ai@E@ai@El)+np.trace(ki@Ek@ki@(El+k*Fl)))
    bounds=np.array([score_bound(A,C,E,Fj) for E,Fj in dirs]); noisy=score+rng.normal(size=2)*bounds*np.sqrt(2)/np.sqrt(rho)
    info*=ng
    def refine(s):
        step=np.linalg.solve(info+.01*np.eye(2)*ng,s)
        return np.clip(p*np.exp(np.clip(-step,-1.5,1.5)),0,8)
    hybrid=refine(noisy); noiseless=refine(score)
    # Anchors: marginal Gram, exact joint difference factor, count histogram.
    ac=np.array([(sums/np.sqrt(sz+k)[:,None]).T@(sums/np.sqrt(sz+k)[:,None]) for k in KS]); enc=np.einsum('ij,jab->iab',F,ac)
    m=marginal+sym_noise(rng,(),R**2/np.sqrt(2*.4*rho)); enc+=sym_noise(rng,(len(KS),),RAD*R**2/np.sqrt(2*.4*rho)); h=hist+rng.normal(size=N)*np.sqrt(2)/np.sqrt(2*.2*rho)
    params,ais,coefs,lds=ANCHOR
    objs=np.einsum('kab,ab->k',ais,m)-np.einsum('kjab,jab->k',coefs,enc)+lds@h
    anchor=params[np.argmin(objs)]
    # Nonprivate exact grid objective, same clipped residual data.
    ex=[]
    for aa,cc in params:
        A0=I+aa*G0; C0=cc*G1; K0=A0+np.arange(1,N+1)[:,None,None]*C0
        ex.append(np.sum(np.linalg.inv(A0)*within)+np.sum(np.linalg.inv(K0)*means)+hist@((np.arange(1,N+1)-1)*np.linalg.slogdet(A0)[1]+np.linalg.slogdet(K0)[1]))
    exact=params[np.argmin(ex)]
    truth=np.array([a,c]); scales=np.array([np.sum(G0**2),np.sum(G1**2)])
    return dict(**{key:((v-truth)**2*scales).tolist() for key,v in [('compact',full),('pilot',pilot),('hybrid',hybrid),('noiseless_step',noiseless),('anchor',anchor),('exact_grid',exact)]},clip=float(np.mean(norms>R)),bounds=bounds.tolist())


def main(reps=16):
    rng=np.random.default_rng(291123); result=[]
    for groups,rho,a,c in itertools.product([32,128,512],[.5,4],[.6],[0,.05,2.]):
        runs=[trial(rng,groups,rho,a,c) for _ in range(reps)]
        result.append(dict(groups=groups,rho=rho,a=a,c=c,**{k:np.mean([v[k] for v in runs],axis=0).tolist() for k in runs[0]}))
    for groups in [32,128,512]:
        rr=[v for v in result if v['groups']==groups]
        for label in ['hybrid','pilot','noiseless_step','anchor']:
            print(groups,label,'/compact',np.median([np.sum(v[label])/max(np.sum(v['compact']),1e-30) for v in rr]))
    for c in [0,.05,2.]:
        rr=[v for v in result if v['c']==c]
        print('shared truth',c,'hybrid/compact',np.median([np.sum(v['hybrid'])/max(np.sum(v['compact']),1e-30) for v in rr]),'hybrid/pilot',np.median([np.sum(v['hybrid'])/max(np.sum(v['pilot']),1e-30) for v in rr]))
    print('mean clip',np.mean([v['clip'] for v in result]),'median bounds',np.median([v['bounds'] for v in result],axis=0))
    with open('local_results.json','w') as f: json.dump(result,f,indent=2)

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 16)
