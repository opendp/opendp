"""Research-only comparison; import pinned stage_bc from validation branch.
Run with PYTHONPATH pointing to python/benchmarks/longitudinal-model-validation.
No certified arithmetic or private data. Uses only generate_c and clip.
"""
import json
import numpy as np
import stage_bc as bc
from pathlib import Path

R=128.; L=8; omega=.8
lam=np.geomspace(.02,3,81); sv=np.linspace(0,4,81)
cut=2.1
knots=[np.geomspace(lo,hi,int(np.ceil(np.log(hi/lo)/.3))+1) for lo,hi in [(.6,cut),(cut,7.4)]]
k=np.concatenate(knots); m=len(k); slices=[slice(0,len(knots[0])),slice(len(knots[0]),m)]
r=-np.expm1(-lam[:,None]*k)/(-np.expm1(-k))

def split(d):
    g=len(d.sizes)//4; n=d.sizes[:g].sum()
    def take(a,b,sizes): return bc.Fixture(d.Z[a:b],d.times[a:b],d.loadings[a:b],sizes,d.beta,d.stage,d.theta)
    return take(0,n,d.sizes[:g]),take(n,len(d.Z),d.sizes[g:])

def pilot(d,rho,rng):
    dc,frac=bc.clip(d,np.sqrt(R)); z=np.concatenate(dc.Z); Q=z.T@z
    s=R/np.sqrt(2*rho); A=rng.normal(size=(3,3)); A=Q[:3,:3]+s*(A+A.T)/2
    b=Q[:3,3]+s*rng.normal(size=3)/np.sqrt(2); e,V=np.linalg.eigh(A)
    return np.clip(V@((V.T@b)/np.maximum(e,2*s)),-3,3),frac

def moments(d,b):
    hist=np.zeros(m); incr=np.zeros(2); total=0.; pair=signpair=0.; ph=0j; shifts=[]; gaps=[]; a=0
    for n in d.sizes:
        z=[]; sign=[]
        for i in range(a,a+n):
            X=d.Z[i][:,:-1]; e=d.Z[i][:,-1]-X@b; g=np.diff(d.times[i]); gaps.extend(g); shifts.extend(X@(b-d.beta))
            total+=np.mean(-np.expm1(-e*e/2)); z.append(np.exp(1j*omega*e[0])); sign.append(np.sign(e[0]))
            vals=-np.expm1(-np.diff(e)**2/(-4*np.expm1(-g)))/(L-1)
            for c,ks in enumerate(knots):
                mask=(g<cut) if c==0 else (g>=cut); incr[c]+=vals[mask].sum(); pos=np.clip((np.log(g[mask])-np.log(ks[0]))/np.log(ks[1]/ks[0]),0,len(ks)-1); ix=np.minimum(pos.astype(int),len(ks)-2); w=pos-ix; offset=0 if c==0 else len(knots[0]);np.add.at(hist,offset+ix,(1-w)/(L-1));np.add.at(hist,offset+ix+1,w/(L-1))
        a+=n; z=np.array(z);sign=np.array(sign);ph+=z.sum();pair+=(abs(z.sum())**2-n)/n;signpair+=(sign.sum()**2-sign@sign)/n
    return dict(hist=hist,incr=incr,total=total,ph=ph,pair=pair,sign=signpair,N=len(d.Z),J=len(d.Z)-len(d.sizes),shift=float(np.mean(np.square(shifts))),gaps=np.array(gaps))

def fit(o,rho,cn,sn,phase):
    cs=np.sqrt(3/(2*.25*rho)); H=np.maximum(0,o['hist']+cs*cn[:m]); N=max(1,o['N']+cs*cn[m]); J=max(1,o['J']+cs*cn[m+1]); sd=1/np.sqrt(.55*rho); pc=3/np.sqrt(2*.2*rho)
    y=o['incr']+sd*sn[1:3]
    if phase:
        v=np.clip(-2*np.log(np.clip(abs(o['ph']+sd*(sn[0]+1j*sn[4]))/N,np.exp(-omega**2*8/2),1))/omega**2,.025,8)
        w=np.clip(-np.log(np.clip((o['pair']+pc*sn[3])/J,np.exp(-omega**2*8),1))/omega**2,0,v)
    else:
        v=np.clip(1/(1-np.clip((o['total']+sd*sn[0])/N,0,1-1/3))**2-1,.025,8);w=v
    sgrid=np.minimum(sv,w); rr=1-1/np.sqrt(1+sgrid[None,:,None]*r[:,None,:]); pred=np.stack([rr[:,:,sl]@H[sl] for sl in slices],axis=-1)
    i,j=np.unravel_index(np.argmin(np.sum((pred-y)**2,axis=-1)),pred.shape[:2]); s=sgrid[j]
    vg=v-w if phase else np.clip(v*np.sin(np.pi/2*np.clip((o['sign']+pc*sn[3])/J,-1,1)),0,v-s)
    return np.array([np.log(lam[i]),s,v-s-vg,vg])

def conditioning(o,truth):
    g=o['gaps']; z=-np.expm1(-truth*g)/(-np.expm1(-g)); d=z/(2*(1+z)**1.5); q=truth*g/np.expm1(truth*g); A=[]
    for mask in [g<cut,g>=cut]: A.append([d[mask].sum(),(d*q)[mask].sum()])
    return np.linalg.svd(np.array(A)/(7*o['N']),compute_uv=False).tolist()

def main():
    rows=[]
    for G in [32,256]:
      for reg in ['interior','slow','offgrid']:
        for rho in [.1,1]:
          reps=[]
          for j in range(12):
            d=bc.generate_c(200000+j,G,reg); train,ev=split(d); p,frac=pilot(train,rho,np.random.default_rng(400000+j)); q=np.random.default_rng(500000+j);cn=q.normal(size=m+2);sn=q.normal(size=5)
            o=moments(ev,d.beta); v=moments(ev,p); truth=[np.log(d.theta[0]),1,d.theta[1],d.theta[2][0,0]]
            estimates={label+'_'+method:fit(obj,rho,cn,sn,method=='phase').tolist() for label,obj in [('oracle',o),('pilot',v)] for method in ['bounded','phase']}
            reps.append(dict(est=estimates,target=truth,shift=v['shift'],singular=conditioning(o,d.theta[0]),clip=frac))
          rows.append(dict(G=G,reg=reg,rho=rho,reps=reps))
    Path(__file__).with_name('shared_c_phase_results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for row in rows:
        a={k:np.sqrt(np.mean([(np.array(p['est'][k])-p['target'])**2 for p in row['reps']],axis=0)).round(4).tolist() for k in row['reps'][0]['est']}; dd=np.array([(np.array(p['est']['pilot_phase'])-p['target'])**2-(np.array(p['est']['pilot_bounded'])-p['target'])**2 for p in row['reps']]);print(row['G'],row['reg'],row['rho'],a,'paired',dd.mean(0).round(5),'se',(dd.std(0,ddof=1)/np.sqrt(len(dd))).round(5),'minsv',np.median([p['singular'][1] for p in row['reps']]),flush=True)
if __name__=='__main__':main()
