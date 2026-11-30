"""TASK-009: compare 19-coordinate lag/cross and 27-coordinate projected moments.
Ideal arithmetic; same Stage B-style data and private mean pilot for all methods.
"""
import itertools,json,sys
import numpy as np
from scipy.optimize import least_squares
from stage_b_pair import generate,pilot,pairs,psd,noise,sv,mat,BETA,T,R,RAD
from joint_projection import marginal,outer,decode
from stage_b_pair import sb
S2=sb(2)
K=(T-np.arange(3))/T

def stats(sz,D,r,cap):
    n=len(r); norm=np.linalg.norm(r,axis=1); z=r/np.maximum(cap,norm)[:,None]
    ell=D[:,:,1]; L=D/np.sqrt(2*T); H=np.einsum('nti,ntj->nij',L,L); v=np.einsum('nti,nt->ni',L,z)
    w=[]; q=[]
    for h in range(3):
        a=ell[:,:T-h]; b=ell[:,h:]; w.append([np.sum(a+b)/(np.sqrt(2)*T),np.sum(a*b)/T]); q.append(np.sum(z[:,:T-h]*z[:,h:]))
    C=np.zeros((3,3)); a=np.zeros(3); st=0
    for k in sz:
        HH=H[st:st+k]; vv=v[st:st+k]; hs=HH.sum(0); vs=vv.sum(0); st+=k
        C+=(np.einsum('aij,jk,bkl,li->ab',S2,hs,S2,hs)-np.einsum('aij,njk,bkl,nli->ab',S2,HH,S2,HH))/k
        a+=sv((np.outer(vs,vs)-vv.T@vv)/k)
    return n,np.array(w),np.array(q),C,a,float(np.mean(norm>cap))

def residual(theta,raw,cap):
    s,phi,vi=theta[:3]; G=theta[3:]*T/cap**2; s*=T/cap**2; vi*=T/cap**2
    P,w,q,C,a=raw
    b=K*(s*phi**np.arange(3)+vi+G[0]); return np.r_[q-P*b-w@G[1:],a-2*C@G]

def cov(theta,cap):
    s,phi,vi=theta[:3]; G=theta[3:]*T/cap**2; s*=T/cap**2; vi*=T/cap**2
    b=K*(s*phi**np.arange(3)+vi+G[0]); M=3*np.eye(3)+9*(G[1:]@G[1:])*np.eye(3)+np.outer(b,b); V=RAD**2*(np.eye(3)+2*((G@G)*np.eye(3)+np.outer(G,G)))
    return np.linalg.cholesky(M),np.linalg.cholesky(V)

def seq(raw,cap,sd):
    P,w,q,C,a=raw; C=(C+C.T)/2; g=np.linalg.solve(4*C@C+(4*(RAD*sd)**2+1e-8)*np.eye(3),2*C@a)
    G=sv(psd(mat(g*cap**2/T),0,4)); gn=G*T/cap**2
    obs=(q-w@gn[1:])/max(1,P)/K-gn[0]; obs*=cap**2/T
    # Exact box-constrained least squares in s and vi on a public phi grid.
    best=None
    for p in np.linspace(-.5,.95,59):
        x=p**np.arange(3); A=np.stack([x,np.ones(3)],axis=1); cand=[np.linalg.lstsq(A,obs,rcond=None)[0]]
        for s in [.05,4.]: cand.append([s,np.clip(np.mean(obs-s*x),0,4)])
        for v in [0.,4.]: cand.append([np.clip(x@(obs-v)/(x@x),.05,4),v])
        for s,v in cand:
            if .05<=s<=4 and 0<=v<=4:
                err=np.sum((obs-s*x-v)**2)
                if best is None or err<best[0]: best=(err,s,p,v)
    return np.r_[best[1:],G]

def pack(theta):
    s,p,v=theta[:3]; G=mat(theta[3:]); a,b=np.sqrt(np.maximum(0,np.diag(G))); corr=G[0,1]/max(a*b,1e-10)
    return np.array([s,p,v,a,b,np.clip(corr,-1,1)])

def unpack(x):
    s,p,v,a,b,c=x; return np.r_[s,p,v,a*a,np.sqrt(2)*a*b*c,b*b]

LO=np.array([.05,-.5,0,0,0,-1]); HI=np.array([4,.95,4,2,2,1]); REF=np.array([1,.4,.25,.3,0,.15])

def joint(raw,cap,start,mode):
    fixed=cov(start,cap)
    def fun(x):
        th=unpack(x); e=residual(th,raw,cap); L,M=fixed if mode=='fixed' else cov(th,cap)
        return np.r_[np.linalg.solve(L,e[:3]),np.linalg.solve(M,e[3:])]
    opts=[least_squares(fun,np.clip(pack(p),LO+1e-8,HI-1e-8),bounds=(LO,HI),max_nfev=100) for p in [start,REF]]
    fit=min(opts,key=lambda z:z.cost); th=unpack(fit.x); th[3:]=sv(psd(mat(th[3:]),0,4))
    return th,fit.success

def proj27(sz,D,r,rng,rho,B=1.5):
    w,z,m=marginal(D,r); wp,x,y,mp=pairs(sz,D,r); wp=np.pad(wp,((0,0),(3,0))); mp/=RAD
    A=outer(w,m)+outer(wp,mp); v=np.einsum('n,ni,n->i',m,w,np.clip(z,-B,B)**2/B**2)+np.einsum('n,ni,n,n->i',mp,wp,np.clip(x,-B,B)/B,np.clip(y,-B,B)/B)
    sd=2*np.sqrt(2)/np.sqrt(2*rho); return decode(B**2*np.linalg.solve(psd(A+noise(rng,6,sd),2*sd),v+rng.normal(size=6)*sd))[1]

def trial(rng,G,rho,reg,cap):
    sz,X,y,D,C=generate(rng,G,reg); beta,_=pilot(rng,X,y,rho/2); truth=np.r_[1.,.65,.5 if reg=='interior' else .03,sv(C)]; out={}
    # Share noise draws across private/oracle mean versions, no extra private outputs.
    sd=np.sqrt(5)/np.sqrt(rho); draw=(rng.normal()*sd,rng.normal(size=(3,2))*3*sd,rng.normal(size=3)*np.sqrt(3)*sd,noise(rng,3,RAD*sd),rng.normal(size=3)*RAD*sd)
    seed=int(rng.integers(2**32))
    for label,beta0 in [('private',beta),('oracle',BETA)]:
        r=y-X@beta0; raw=stats(sz,D,r,cap); dat=tuple(x+z for x,z in zip(raw[:5],draw)); base=seq(dat,cap,sd); fixed,ok=joint(dat,cap,base,'fixed'); prof,ok2=joint(dat,cap,base,'profile'); p27=proj27(sz,D,r,np.random.default_rng(seed),rho/2)
        clean=seq(raw[:5],cap,0); cleanjoint,_=joint(raw[:5],cap,clean,'fixed')
        for k,v in [('seq',base),('fixed',fixed),('profile',prof),('proj27',p27),('clean',clean),('cleanjoint',cleanjoint)]: out[label+'_'+k]=np.square(v-truth).tolist()
        out[label+'_clip']=raw[-1]; out[label+'_success']=float(ok and ok2)
    return out

def main(reps=24,cap=2.5*np.sqrt(T)):
    rows=[]
    for G,rho,reg in itertools.product([32,256],[.1,10],['interior','boundary']):
        rng=np.random.default_rng(291131+G+int(rho*100)+10000*(reg=='boundary'))
        rr=[trial(rng,G,rho,reg,cap) for _ in range(reps)]
        row=dict(G=G,rho=rho,reg=reg,**{k:np.mean([r[k] for r in rr],axis=0).tolist() for k in rr[0]})
        for lab in ['private','oracle']:
            for k in ['fixed','profile','proj27']:
                d=np.array([sum(r[lab+'_'+k])-sum(r[lab+'_seq']) for r in rr]); row[lab+'_'+k+'_diff_se']=float(d.std(ddof=1)/np.sqrt(reps))
        rows.append(row); print(G,rho,reg,*[(lab,[round(sum(row[lab+'_'+k]),3) for k in ['seq','fixed','profile','proj27']]) for lab in ['private','oracle']],flush=True)
    for lab in ['private','oracle']:
        base=np.array([r[lab+'_seq'] for r in rows]); print(lab,'clip',np.mean([r[lab+'_clip'] for r in rows]),'success',np.mean([r[lab+'_success'] for r in rows]))
        for k in ['seq','fixed','profile','proj27','clean','cleanjoint']:
            a=np.array([r[lab+'_'+k] for r in rows]); print(lab,k,'loss',a.mean(0),'sum',a.sum(1).mean(),'median/seq',np.median(a.sum(1)/np.maximum(base.sum(1),1e-30)),'wins',sum(a.sum(1)<base.sum(1)))
    with open('compact_reconstruction_results.json','w') as f: json.dump(rows,f,indent=2)

def check():
    rng=np.random.default_rng(291132); err=0; radius=0
    for _ in range(100):
        sz,X,y,D,G=generate(rng,2,'interior'); cap=2.5*np.sqrt(T); r=y-X@BETA; raw=stats(sz,D,r,cap); theta=np.r_[1,.65,.5,sv(G)]
        L=D/np.sqrt(2*T); V=.65**np.abs(np.arange(T)[:,None]-np.arange(T))+.5+D@G@D.transpose(0,2,1)
        q=np.array([np.trace(V,offset=h,axis1=1,axis2=2).sum()/cap**2 for h in range(3)])
        a=np.zeros(3); st=0
        for k in sz:
            for i in range(st,st+k):
                for j in range(st,st+k):
                    if i!=j:
                        M=L[i].T@D[i]@G@D[j].T@L[j]/cap**2; a+=sv((M+M.T)/2)/k
            st+=k
        e=residual(theta,(raw[0],raw[1],q,raw[3],a),cap); err=max(err,np.max(np.abs(e)))
        old=stats(np.r_[sz[0]-1,sz[1]],D[1:],r[1:],cap)
        dif=[(x-z)/b for x,z,b in zip(raw[:5],old[:5],[1,3,np.sqrt(3),RAD,RAD])]
        radius=max(radius,np.sqrt(sum(np.sum(d*d) for d in dif))/np.sqrt(5))
    print('100 trials, max moment identity absolute error',err,'max sampled change/radius',radius)
    assert err<1e-10 and radius<=1+1e-10

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='check': check()
    else: main(int(sys.argv[1]) if len(sys.argv)>1 else 24,float(sys.argv[2]) if len(sys.argv)>2 else 2.5*np.sqrt(T))
