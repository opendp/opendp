"""Public-template covariance benchmark, pilot-dependent second query."""
import itertools
import json
import numpy as np
from local_study import G0,G1,I,N,R,SIZES,PROB,sym_noise

SCALE=np.array([np.linalg.norm(G0),np.linalg.norm(G1)])
W=np.r_[.001,.01,np.linspace(.05,.95,19),.99,.999]
D=np.stack([1/np.sqrt(W),1/np.sqrt(W),1/np.sqrt(1-W),1/np.sqrt(1-W)],axis=1)
ANGLES=np.arange(32)*2*np.pi/32
DIR=np.stack([np.cos(ANGLES),np.sin(ANGLES)],axis=1)


def score_geometry(A,C,dirs):
    """Return affine quadratic coefficients of each addition increment."""
    n=np.arange(N)[:,None,None]
    Mi=np.linalg.inv(A+n*C); L=C@Mi; K=A+C-n*L@C; Ki=np.linalg.inv(K)
    X=np.concatenate([np.broadcast_to(I,L.shape),-n*L],axis=2)
    cs=[]; qs=[]
    for E,F in dirs:
        Lp=F@Mi-L@(E+n*F)@Mi; Kp=E+F-n*(Lp@C+L@F)
        Xp=np.concatenate([np.zeros_like(L),-n*Lp],axis=2)
        Q=R**2*(X.transpose(0,2,1)@Ki@Xp+Xp.transpose(0,2,1)@Ki@X-X.transpose(0,2,1)@Ki@Kp@Ki@X)
        cs.append(np.trace(Ki@Kp,axis1=1,axis2=2)); qs.append((Q+Q.transpose(0,2,1))/2)
    return np.array(cs),np.array(qs)


def supports(c,q,directions):
    """Upper support via finite public Young-weight grid, no optimizer."""
    c=directions@c; q=np.einsum('ij,jnab->inab',directions,q)
    ev=np.linalg.eigvalsh(q[:,1:,None]*D[None,None,:,:,None]*D[None,None,:,None,:])
    upper=np.maximum(0,ev[..., -1]).min(axis=2)
    zero=np.maximum(0,np.linalg.eigvalsh(q[:,0,:2,:2])[:,-1])
    return np.max(c+np.concatenate([zero[:,None],upper],axis=1),axis=1)


def clip_cov(v): return np.clip(v,0,8)


def trial(rng,groups,rho,c):
    a=.6; sz=rng.choice(SIZES,groups,p=PROB); starts=np.r_[0,np.cumsum(sz)[:-1]]; n=sz.sum()
    z=rng.multivariate_normal(np.zeros(2),I+a*G0,n)+np.repeat(rng.multivariate_normal(np.zeros(2),c*G1,groups),sz,axis=0)
    norms=np.linalg.norm(z,axis=1); z*=np.minimum(1,R/np.maximum(norms,1e-30))[:,None]
    sums=np.add.reduceat(z,starts,axis=0); marginal=z.T@z; mean=sums/np.sqrt(sz)[:,None]
    cross=mean.T@mean-(z/np.sqrt(np.repeat(sz,sz))[:,None]).T@(z/np.sqrt(np.repeat(sz,sz))[:,None])
    hist=np.bincount(sz,minlength=N+1)[1:]; within=marginal-mean.T@mean
    means=np.array([mean[sz==k].T@mean[sz==k] for k in range(1,N+1)])
    raw=(marginal,cross,np.array([n,groups])); budget=rho/2
    sd=np.array([R**2/np.sqrt(.8*budget),3*R**2/np.sqrt(.8*budget),np.sqrt(2)/np.sqrt(.4*budget)])
    def draw(): return (sym_noise(rng,(),sd[0]),sym_noise(rng,(),sd[1]),rng.normal(size=2)*sd[2])
    first=tuple(x+y for x,y in zip(raw,draw())); second=tuple(x+y for x,y in zip(raw,draw()))
    def fit(vals):
        m,d,ct=vals; cc=np.clip(np.sum(d*G1)/SCALE[1]**2/max(1,ct[0]-ct[1]),0,8)
        aa=np.clip(np.sum((m/max(1,ct[0])-I-cc*G1)*G0)/SCALE[0]**2,0,8)
        return np.array([aa,cc])
    pilot=fit(first); full=fit(tuple((x+y)/2 for x,y in zip(first,second)))
    p=np.maximum(pilot,.02); A=I+p[0]*G0; C=p[1]*G1; dirs=[(p[0]*G0,0*I),(0*I,C)]
    ai=np.linalg.inv(A); score=np.zeros(2); info=np.zeros((2,2))
    for k in range(1,N+1):
        ki=np.linalg.inv(A+k*C); prob=PROB[SIZES==k].sum()
        for j,(E,F) in enumerate(dirs):
            Ek=E+k*F
            score[j]+=hist[k-1]*((k-1)*np.trace(ai@E)+np.trace(ki@Ek))-np.sum((ki@Ek@ki)*means[k-1])
            if k==1: score[j]-=np.sum((ai@E@ai)*within)
            for l,(El,Fl) in enumerate(dirs): info[j,l]+=prob*((k-1)*np.trace(ai@E@ai@El)+np.trace(ki@Ek@ki@(El+k*Fl)))
    ng=max(1,first[2][1]); info=(info+.01*I)*ng; ci,qi=score_geometry(A,C,dirs)
    axes=np.r_[I,-I]; box=supports(ci,qi,axes).reshape(2,2).max(axis=0)
    joint=supports(ci,qi,DIR/box).max()/np.cos(np.pi/len(DIR))
    joint=min(joint,np.sqrt(2))
    # Same Gaussian directions, different certified SDs for normalized scores.
    g=rng.normal(size=2)
    def refine(s): return clip_cov(p*np.exp(np.clip(-np.linalg.solve(info,s),-1.5,1.5)))
    boxfit=refine(score+g*box*np.sqrt(2)/np.sqrt(rho)); jointfit=refine(score+g*box*joint/np.sqrt(rho))
    # Precondition the score into physical covariance increment coordinates.
    # Norm equals linearized joint Frobenius error; invert map for log step.
    T=np.diag(SCALE*p)@np.linalg.inv(info)
    direct=supports(ci,qi,DIR@T).max()/np.cos(np.pi/len(DIR))
    directfit=refine(score+np.linalg.solve(T,g*direct/np.sqrt(rho)))
    # Use only the first private release for switching. Public size-law proxy
    # for cross-scatter sampling uncertainty: conservative heuristic, not a CI.
    cc=pilot[1]; a0=I+pilot[0]*G0; c0=cc*G1
    noise_se=sd[1]/(SCALE[1]*max(1,first[2][0]-first[2][1]))
    # For G1 projection of Gaussian group means, per-group covariance of
    # distinct-pair scatter (computed exactly by scalar within/mean split).
    var=0.
    for k,prob in zip(SIZES,PROB):
        h=a0+k*c0
        var+=prob*2*((1-1/k)**2*np.trace(G1@h@G1@h)+(k-1)/k**2*np.trace(G1@a0@G1@a0))
    se=np.sqrt(noise_se**2+ng*var/(SCALE[1]**4*max(1,first[2][0]-first[2][1])**2))
    choose=cc>2*se and cc>.15
    # Second release is either the score or the second compact summary. We
    # generate both only for paired simulation, never release both in a DP fit.
    adapt=directfit if choose else full
    truth=np.array([a,c]); out={k:float(np.sum(((v-truth)*SCALE)**2)) for k,v in [('compact',full),('pilot',pilot),('box',boxfit),('joint',jointfit),('direct',directfit),('adaptive',adapt),('adaptive_joint',jointfit if choose else full)]}
    return dict(**out,choose=float(choose),joint_ratio=joint/np.sqrt(2),direct_noise_ratio=direct**2/(np.sum((T*box[None,:])**2)*joint**2/2),clip=float(np.mean(norms>R)))


def main(reps=32):
    rng=np.random.default_rng(291124); results=[]
    for groups,rho,c in itertools.product([32,128,512],[.5,4],[0,.05,2.]):
        runs=[trial(rng,groups,rho,c) for _ in range(reps)]
        results.append(dict(groups=groups,rho=rho,c=c,**{k:float(np.mean([v[k] for v in runs])) for k in runs[0]}))
    for field,vals in [('groups',[32,128,512]),('c',[0,.05,2.])]:
        for val in vals:
            rr=[v for v in results if v[field]==val]
            print(field,val,'ratios',*[round(np.median([v[k]/max(v['compact'],1e-30) for v in rr]),5) for k in ['box','joint','direct','adaptive','adaptive_joint']], 'switch',round(np.mean([v['choose'] for v in rr]),5))
    for k in ['box','joint','direct','adaptive','adaptive_joint']:
        print(k,'median ratio',np.median([v[k]/max(v['compact'],1e-30) for v in results]),'wins',sum(v[k]<v['compact'] for v in results))
    print('mean joint radius ratio',np.mean([v['joint_ratio'] for v in results]),'mean preconditioned noise ratio',np.mean([v['direct_noise_ratio'] for v in results]),'clip',np.mean([v['clip'] for v in results]))
    with open('adaptive_results.json','w') as f: json.dump(results,f,indent=2)

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 32)
