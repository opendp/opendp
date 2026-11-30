"""TASK-009: joint bounded marginal and pair covariance scores, ideal arithmetic."""
import itertools,json,sys
import numpy as np
from stage_b_pair import generate,pilot,pairs,psd,noise,sv,mat,BETA,T,R,RAD

# q=(s+vi, s(1-phi), s(1-phi^2), svec(G)).
# Each marginal projection has w norm <=1 after scaling by 5^(-1/4).
SCALE=5**.25

def marginal(D,r):
    n=len(D); ell=D[:,:,1]; w=np.zeros((n,T,6)); w[:,:,0]=1; w[:,:,3]=1; w[:,:,4]=np.sqrt(2)*ell; w[:,:,5]=ell**2
    rows=[w.reshape(-1,6)/np.sqrt(5)]; values=[r.ravel()/SCALE]; mass=[np.full(n*T,1/(3*T))]
    for h in [1,2]:
        w=np.zeros((n,T-h,6)); w[:,:,h]=1; w[:,:,5]=(ell[:,h:]-ell[:,:-h])**2/2
        rows.append(w.reshape(-1,6)/np.sqrt(5)); values.append(((r[:,h:]-r[:,:-h])/np.sqrt(2)/SCALE).ravel()); mass.append(np.full(n*(T-h),1/(3*(T-h))))
    return np.concatenate(rows),np.concatenate(values),np.concatenate(mass)

def decode(q):
    q=q.copy(); a=max(.05,q[1]); phi=np.clip(q[2]/a-1,-.5,.95); s=np.clip(a/(1-phi),.05,4); vi=np.clip(q[0]-s,0,4); G=psd(mat(q[3:]),0,4)
    return np.r_[s+vi,s*(1-phi),s*(1-phi**2),sv(G)],np.r_[s,phi,vi,sv(G)]

def outer(w,wt): return np.einsum('n,ni,nj->ij',wt,w,w)

def trial(rng,groups,rho,reg,B):
    sz,X,y,D,G=generate(rng,groups,reg); beta,clip=pilot(rng,X,y,rho/2)
    truth=np.r_[1.,.65,.5 if reg=='interior' else .03,sv(G)]; out={'mean_clip':clip,'mean_error':np.sum((beta-BETA)**2)}
    for label,b in [('private',beta),('oracle',BETA)]:
        r=y-X@b; w,z,m=marginal(D,r); wp,x1,x2,mp=pairs(sz,D,r); wp=np.pad(wp,((0,0),(3,0))); mp=mp/RAD
        assert np.max(np.linalg.norm(w,axis=1))<=1+1e-10 and np.max(np.linalg.norm(wp,axis=1))<=1+1e-10
        M=outer(w,m)+outer(wp,mp)
        q=np.einsum('n,ni,n->i',m,w,np.clip(z,-B,B)**2/B**2)+np.einsum('n,ni,n,n->i',mp,wp,np.clip(x1,-B,B)/B,np.clip(x2,-B,B)/B)
        # triangle: each stream <=sqrt(2), pair divided by RAD. sum radius 2sqrt(2).
        # half covariance budget = rho/4; fresh independent noises, paired across alternatives.
        sd=2*np.sqrt(2)/np.sqrt(2*(rho/4)); g1=rng.normal(size=6); g2=rng.normal(size=6); h1=noise(rng,6,1); h2=noise(rng,6,1)
        def fit(v,A,sd): return decode(B**2*np.linalg.solve(psd(A,max(1e-7,2*sd)),v))
        p,pfit=fit(q+sd*g1,M+sd*h1,sd); _,full=fit(q+sd*(g1+g2)/2,M+sd*(h1+h2)/2,sd/np.sqrt(2)); _,raw=fit(q,M,0)
        # Raw characteristic marginal root and observed pair Jacobian.
        vp=np.maximum(0,w@p); a=np.exp(-vp/2); cp=wp@p; t=np.tanh(cp)
        km=(a-np.cos(z))/2; hm=a/4
        kp=np.sin(x1)*np.sin(x2)-t*np.cos(x1)*np.cos(x2); hp=(1-t*t)*np.cos(x1)*np.cos(x2)
        sc=np.einsum('n,ni,n->i',m,w,km)+np.einsum('n,ni,n->i',mp,wp,kp)
        H=outer(w,m*hm)+outer(wp,mp*hp)
        def step(s,h,sd):
            d=np.linalg.solve(psd(h,max(1e-7,2*sd)),s); d*=min(1,2/max(1e-30,np.linalg.norm(d))); return decode(p+d)[1]
        hy=step(sc+sd*g2,H+sd*h2,sd); clean=step(sc,H,0)
        for k,v in [('compact',full),('pilot',pfit),('hybrid',hy),('clean',clean),('nonprivate_compact',raw)]:
            out[label+'_'+k]=np.square(v-truth).tolist()
        out[label+'_clip']=float(np.mean(np.abs(np.r_[z,x1,x2])>B)); ev=np.linalg.eigvalsh(M); out[label+'_condition']=float(ev[0]/ev[-1])
    return out

def main(reps=16,B=1.5):
    rows=[]
    for G,rho,reg in itertools.product([32,256],[.1,10],['interior','boundary']):
        rng=np.random.default_rng(291129+G+int(rho*100)+10000*(reg=='boundary'))
        rr=[trial(rng,G,rho,reg,B) for _ in range(reps)]; row=dict(G=G,rho=rho,reg=reg,**{k:np.mean([x[k] for x in rr],axis=0).tolist() for k in rr[0]})
        for lab in ['private','oracle']:
            dif=np.array([np.sum(x[lab+'_hybrid'])-np.sum(x[lab+'_compact']) for x in rr]); row[lab+'_diff_se']=float(dif.std(ddof=1)/np.sqrt(reps))
        rows.append(row); print(G,rho,reg,*[(lab,round(np.sum(row[lab+'_hybrid'])/max(1e-30,np.sum(row[lab+'_compact'])),3)) for lab in ['private','oracle']],flush=True)
    for lab in ['private','oracle']:
        for k in ['pilot','hybrid','clean','nonprivate_compact']:
            a=np.array([r[lab+'_'+k] for r in rows]); b=np.array([r[lab+'_compact'] for r in rows]); print(lab,k,'joint ratio',np.median(a.sum(1)/np.maximum(b.sum(1),1e-30)),'component mean ratio',a.mean(0)/np.maximum(b.mean(0),1e-30),'wins',np.sum(a.sum(1)<b.sum(1)))
    print('condition',np.mean([r['private_condition'] for r in rows]),'project clip',np.mean([r['private_clip'] for r in rows]),'mean clip',np.mean([r['mean_clip'] for r in rows]))
    with open('joint_projection_results_'+str(B)+'.json','w') as f: json.dump(rows,f,indent=2)
if __name__=='__main__': main(int(sys.argv[1]) if len(sys.argv)>1 else 16,float(sys.argv[2]) if len(sys.argv)>2 else 1.5)
