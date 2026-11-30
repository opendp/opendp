"""TASK-002 Stage B subset: bounded cross-characteristic moments vs clipped cross moments."""
import itertools,json
import numpy as np
T=8; N=8; R=4*np.sqrt(T); B=3.; RAD=3-4/N
BETA=np.array([.2,.1,.6,.2,-.4,-.15]); TIME=(np.arange(T)-3.5)/np.sqrt(5.25)

def sb(d):
    out=[]
    for i in range(d):
        for j in range(i,d):
            z=np.zeros((d,d)); z[i,j]=z[j,i]=1 if i==j else 1/np.sqrt(2); out.append(z)
    return np.array(out)
S2=sb(2); S3=sb(3)
def sv(m): return np.einsum('...ab,kab->...k',m,S2)
def mat(v): return np.einsum('...k,kab->...ab',v,S2)
def noise(rng,d,sd): return np.einsum('k,kab->ab',rng.normal(size=d*(d+1)//2)*sd,sb(d))
def psd(m,lo=0,hi=np.inf):
    e,u=np.linalg.eigh((m+m.T)/2); return (u*np.clip(e,lo,hi))@u.T

def generate(rng,G,regime):
    sizes=rng.integers(4,9,G); n=sizes.sum(); ids=np.repeat(np.arange(G),sizes)
    x=rng.normal(size=(n,1))+rng.normal(size=(n,T)); xb=x.mean(1,keepdims=True); xw=x-xb
    X=np.stack([np.ones_like(x),np.broadcast_to(TIME,x.shape),xw,xw*TIME,np.broadcast_to(xb,x.shape),xb*TIME],-1)
    ell=np.tanh(x); D=np.stack([np.ones_like(ell),ell],-1)
    C=np.array([[.5,.1],[.1,.25]]) if regime=='interior' else np.diag([.5,.01]); vi=.5 if regime=='interior' else .03
    effects=rng.multivariate_normal(np.zeros(2),C,G)[ids]; e=rng.multivariate_normal(np.zeros(T),.65**np.abs(np.arange(T)[:,None]-np.arange(T))+vi*np.ones((T,T)),n)
    y=X@BETA+np.einsum('nti,ni->nt',D,effects)+e
    return sizes,X,y,D,C

def pilot(rng,X,y,rho):
    z=np.concatenate([X,y[...,None]],axis=2); norm=np.linalg.norm(z[:,:,1:],axis=(1,2)); f=np.minimum(1,np.sqrt(R**2-T)/np.maximum(norm,1e-30)); z[:,:,1:]*=f[:,None,None]
    sd=R**2/np.sqrt(2*rho); m=np.einsum('nti,ntj->ij',z,z)+noise(rng,7,sd)
    b=np.linalg.solve(psd(m[:6,:6],2*sd),m[:6,6]); b*=min(1,3/max(1e-30,np.linalg.norm(b)))
    return b,float(np.mean(f<1))

def pairs(sizes,D,res):
    # Each of two design-defined projections has norm of loading <=1.
    a=np.stack([np.ones_like(res),D[:,:,1]],1)/(np.sqrt(2)*T)
    d=np.einsum('nkt,ntj->nkj',a,D); r=np.einsum('nkt,nt->nk',a,res)
    ws=[]; xs=[]; ys=[]; wt=[]; start=0
    for n in sizes:
        i,j=np.triu_indices(n,1); i=i+start; j=j+start; start+=n
        di=d[i,:,None,:]; dj=d[j,None,:,:]; w=sv((di[..., :,None]*dj[...,None,:]+dj[..., :,None]*di[...,None,:])/2)
        ws.append(w.reshape(-1,3)); xs.append(np.broadcast_to(r[i,:,None],w.shape[:-1]).ravel()); ys.append(np.broadcast_to(r[j,None,:],w.shape[:-1]).ravel()); wt.append(np.full(w.size//3,2/n/4))
    return np.concatenate(ws),np.concatenate(xs),np.concatenate(ys),np.concatenate(wt)

def trial(rng,G,rho,regime):
    sizes,X,y,D,C=generate(rng,G,regime); b,clip=pilot(rng,X,y,rho/2); truth=sv(C); result={'mean':float(np.sum((b-BETA)**2)),'clip':clip}
    # Covariance budget rho/2 in both mean variants; oracle mean is a diagnostic.
    for label,beta in [('private',b),('oracle',BETA)]:
        w,x,y0,wt=pairs(sizes,D,y-X@beta)
        xx=np.clip(x,-B,B)/B; yy=np.clip(y0,-B,B)/B
        M=np.einsum('n,ni,nj->ij',wt,w,w); q=np.einsum('n,ni,n,n->i',wt,w,xx,yy)
        sd=RAD*np.sqrt(2)/np.sqrt(2*(rho/4)); g1=rng.normal(size=3); g2=rng.normal(size=3); h1=noise(rng,3,1); h2=noise(rng,3,1)
        def fit(q,m,sd): return sv(psd(mat(B**2*np.linalg.solve(psd(m,2*sd),q)),0,4))
        q1=q+sd*g1; m1=M+sd*h1; p=fit(q1,m1,sd); full=fit((q1+q+sd*g2)/2,(m1+M+sd*h2)/2,sd/np.sqrt(2))
        c=w@p; k=np.sin(x)*np.sin(y0)-np.tanh(c)*np.cos(x)*np.cos(y0)
        score=np.einsum('n,ni,n->i',wt,w,k); curv=np.einsum('n,ni,nj,n->ij',wt,w,w,(1-np.tanh(c)**2)*np.cos(x)*np.cos(y0))
        # Score and Hessian joint norm <= sqrt(2); same radius as compact.
        sn=score+sd*g2; cn=curv+sd*h2
        def update(s,h,sd):
            step=np.linalg.solve(psd(h,max(1e-7,2*sd)),s); step*=min(1,2/max(np.linalg.norm(step),1e-30)); return sv(psd(mat(p+step),0,4))
        hy=update(sn,cn,sd); clean=update(score,curv,0)
        for k,v in [('compact',full),('pilot',p),('hybrid',hy),('clean',clean)]:
            result[label+'_'+k]=float(np.sum((v-truth)**2)); result[label+'_'+k+'_slope']=float((v[-1]-truth[-1])**2)
        result[label+'_project_clip']=float(np.mean(np.r_[np.abs(x)>B,np.abs(y0)>B])); result[label+'_condition']=float(np.linalg.eigvalsh(M)[0]/np.linalg.eigvalsh(M)[-1])
    return result

def main(reps=24):
    out=[]
    for G,rho,reg in itertools.product([32,256],[.1,1,10],['interior','boundary']):
        # independent trials, matched across methods; not common fixture seeds
        rng=np.random.default_rng(291127+G+int(rho*100)+(reg=='boundary')*10000)
        vals=[trial(rng,G,rho,reg) for _ in range(reps)]
        row=dict(G=G,rho=rho,reg=reg,**{k:float(np.mean([v[k] for v in vals])) for k in vals[0]});
        for label in ['private','oracle']:
            dif=np.array([v[label+'_hybrid']-v[label+'_compact'] for v in vals]); row[label+'_paired_se']=float(dif.std(ddof=1)/np.sqrt(reps))
        out.append(row); print(G,rho,reg,*[(l,round(row[l+'_hybrid']/max(row[l+'_compact'],1e-30),4),round(row[l+'_clean']/max(row[l+'_compact'],1e-30),4)) for l in ['private','oracle']],flush=True)
    for label in ['private','oracle']:
        print(label,'median',np.median([v[label+'_hybrid']/v[label+'_compact'] for v in out]),'wins',sum(v[label+'_hybrid']<v[label+'_compact'] for v in out),'slope median',np.median([v[label+'_hybrid_slope']/max(v[label+'_compact_slope'],1e-30) for v in out]))
    print('mean clipping',np.mean([v['clip'] for v in out]),'proj',np.mean([v['private_project_clip'] for v in out]),'conditioning',np.mean([v['private_condition'] for v in out]))
    with open('stage_b_pair_results.json','w') as f: json.dump(out,f,indent=2)

if __name__=='__main__':
    import sys
    main(int(sys.argv[1]) if len(sys.argv)>1 else 24)
