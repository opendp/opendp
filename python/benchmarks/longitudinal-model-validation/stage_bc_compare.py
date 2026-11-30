"""TASK-011 combined selected OU covariance; ideal Gaussian simulation only."""
import argparse,itertools,json,time
import numpy as np
import stage_bc as bc
from stage_b_compare import sv,mat,psd,noise,mean,E,R,RAD,B
PSD=np.sqrt(3.625);T=8;KNOTS=(np.arange(1,6)[:,None]+np.linspace(-.4,.4,5)).ravel();RATES=np.geomspace(.02,3,81)
F0=-np.expm1(-RATES[:,None]*KNOTS);HATF=np.stack([np.pad(F0[:,:5],((0,0),(0,20))),np.pad(F0[:,5:],((0,0),(5,0)))],1)
SCALES=[1,1,np.sqrt(2),1,2,1,RAD,PSD]
def pair(H,v,sizes):
    # Vectorized forward distinct-pair updates for groups, no total-minus-self.
    C=np.zeros((3,3));a=np.zeros(3);starts=np.r_[0,np.cumsum(sizes)[:-1]];hs=np.zeros((len(sizes),2,2));vs=np.zeros((len(sizes),2))
    for k in range(8):
        mask=sizes>k;idx=starts[mask]+k;h=np.asarray(H)[idx];u=np.asarray(v)[idx];wt=2/sizes[mask]
        C+=np.einsum('g,kab,gbc,lcd,gda->kl',wt,E,hs[mask],E,h,optimize=True);a+=sv(np.einsum('g,ga,gb->ab',wt,vs[mask],u));hs[mask]+=h;vs[mask]+=u
    return a,(C+C.T)/2

def stats(d,b,clipped=True):
    P=len(d.Z)
    if not P:
        zero=(0.,0.,np.zeros(2),np.zeros(2),np.zeros(2),np.zeros(25),np.zeros(3),np.zeros((3,3)))
        return zero,zero,np.zeros((len(RATES),2)),0.,0.
    # Padding is only an internal vectorization device: missing visits and edges
    # have zero weights, no artificial observations enter any query.
    m=np.array(list(map(len,d.Z)));mask=np.arange(T)<m[:,None];Z=np.zeros((P,T,7));D=np.zeros((P,T,2));times=np.zeros((P,T))
    Z[mask]=np.concatenate(d.Z);D[mask]=np.concatenate(d.loadings);times[mask]=np.concatenate(d.times)
    r=Z[:,:,-1]-Z[:,:,:-1]@b;f=np.minimum(1,R/np.maximum(np.linalg.norm(r,axis=1),1e-100));z=r*(f[:,None] if clipped else 1)/R;ell=D[:,:,1];L=D/np.sqrt(2*T);H=L.transpose(0,2,1)@L;v=np.einsum('ita,it->ia',L,z)
    x=np.einsum('ita,it->ia',D,r)/(np.sqrt(2)*T*B);pc=np.mean(abs(x)>1);x=np.clip(x,-1,1) if clipped else x;Hp=H@H;vp=np.einsum('iab,ib->ia',H,x)/np.sqrt(2)
    q0=np.sum(z*z/m[:,None]);w0=np.array([np.sum(ell/m[:,None]),np.sum(ell*ell/m[:,None])]);em=mask[:,1:];gap=np.diff(times)[em];c=(gap>1.5).astype(int);mass=np.broadcast_to(1/(m[:,None]-1),em.shape)[em]
    q=np.bincount(c,weights=np.diff(z,axis=1)[em]**2*mass/2,minlength=2);w=np.bincount(c,weights=np.diff(ell,axis=1)[em]**2*mass/2,minlength=2)
    block=np.rint(gap).astype(int)-1;pos=np.clip((gap-(block+1-.4))/.2,0,4);lo=np.minimum(pos.astype(int),3);a=pos-lo;idx=5*block+lo;hat=np.bincount(idx,weights=mass*(1-a),minlength=25)+np.bincount(idx+1,weights=mass*a,minlength=25)
    fexact=-np.expm1(-RATES[:,None]*gap);exact=np.stack([fexact[:,c==k]@mass[c==k] for k in range(2)],1)
    a,C=pair(H,v,d.sizes);ap,Cp=pair(Hp,vp,d.sizes)
    return (float(P),q0,w0,q,w,hat,a,C),(float(P),q0,w0,q,w,hat,ap,Cp),exact,float(np.mean(f<1)),float(pc)

def fit(st,rho,rng,projected=False,exact=None):
    sd=np.sqrt(8/(2*rho)) if rho else 0.;p,q0,w0,q,w,h,a,C=st
    p+=sd*rng.normal();q0+=sd*rng.normal();w0=w0+np.sqrt(2)*sd*rng.normal(size=2);q=q+sd*rng.normal(size=2);w=w+2*sd*rng.normal(size=2);h=h+sd*rng.normal(size=25);a=a+RAD*sd*rng.normal(size=3);cs=RAD if projected else PSD;C=C+cs*sd*noise(rng,3)
    A=C if projected else 2*T*C;eta=max(1e-10,((1 if projected else 2*T)*cs*sd)**2);G=psd(mat(np.linalg.solve(A.T@A+eta*np.eye(3),A.T@a))*(B**2 if projected else R**2),0,4)
    h=np.maximum(0,h);F=HATF@h if exact is None else exact;y=R**2*q-G[1,1]*w;den=np.sum(F*F,axis=1);s=np.clip(np.sum(F*y,axis=1)/np.maximum(den,1e-12),0,4);obj=np.sum((s[:,None]*F-y)**2,axis=1);i=np.argmin(obj);rate=RATES[i];ss=s[i];fallback=bool(np.any(F.max(0)<=0))
    if fallback:
        rate=.5;f=np.array([np.sum(h[:5]*(-np.expm1(-rate*KNOTS[:5]))),np.sum(h[5:]*(-np.expm1(-rate*KNOTS[5:])))]) if exact is None else np.array([np.interp(rate,RATES,F[:,k]) for k in range(2)]);ss=np.clip(f@y/max(f@f,1e-12),0,4)
    nu=np.clip((R**2*q0-2*w0[0]*G[0,1]-w0[1]*G[1,1])/max(p,1)-ss-G[0,0],0,4)
    return np.r_[ss,rate,nu,sv(G)],[fallback,ss==0,rate==RATES[0] or rate==RATES[-1]]
NAMES=['primary noisy','projected noisy','primary oracle noisy','projected oracle noisy','primary oracle raw exact','primary oracle clipped exact','primary oracle clipped hats','primary pilot clipped hats','projected oracle raw exact','projected oracle clipped exact','projected oracle clipped hats','projected pilot clipped hats']
def verify():
    rng=np.random.default_rng(291137);mq=md=mr=0.
    for reg,load in itertools.product(['interior','slow'],['tanh','zero','collinear']):
        d=bc.generate_bc(42,5,reg,load);dc,_=bc.clip(d,R);assert max(np.linalg.norm(z) for z in dc.Z)<=R+1e-12
        for th in [d.theta,(.2,0,np.zeros((2,2))),(.8,.1,np.ones((2,2))*.2)]:
            q,l=bc.quadratic(dc,th);qd,ld=bc.quadratic(dc,th,'dense');np.testing.assert_allclose(q,qd,rtol=1e-10,atol=1e-10);np.testing.assert_allclose(l,ld,rtol=1e-10,atol=1e-10);mq=max(mq,np.max(abs(q-qd)))
        a,p,F,*_=stats(d,d.beta);FH=HATF@a[5];assert np.all(FH<=F+1e-10);mr=max(mr,np.max((F-FH)/np.maximum(F,1e-10)));assert np.all(F-FH<=F/36+1e-10);assert np.linalg.eigvalsh(a[-1]-p[-1]).min()>-1e-10
        for n in range(1,9):
            dd=bc.Fixture(d.Z[:n],d.times[:n],d.loadings[:n],np.array([n]),d.beta,d.stage,d.theta);ee=bc.Fixture(dd.Z[:-1],dd.times[:-1],dd.loadings[:-1],np.array([n-1]) if n>1 else np.array([],int),d.beta,d.stage,d.theta);b=rng.normal(size=6);A,P,*_=stats(dd,b);a,p,*_=stats(ee,b)
            for x,y,proj in [(A,a,False),(P,p,True)]:
                scales=SCALES[:-1]+[RAD if proj else PSD];rel=np.sqrt(sum(np.sum(((u-v)/s)**2) for u,v,s in zip(x,y,scales)))/np.sqrt(8);md=max(md,rel);assert rel<=1+1e-12
    d=bc.generate_bc(42,5,all_visits=True);a,p,F,*_=stats(d,d.beta);assert np.all(F[:,1]==0);assert fit(a,0,rng)[1][0];print('18 dense checks; max Q diff',mq,'max radius fraction',md,'max relative hat error',mr,flush=True)
def run(reps):
    rows=[]
    for reg,g,rho in itertools.product(['interior','slow'],[32,256],[.1,1.]):
        es=[];pred=[];clips=[];cond=[];flags=[];shift=[];gap=[];approx=[];start=time.perf_counter()
        for j in range(reps):
            d=bc.generate_bc(200000+j,g,reg);dc,f=bc.clip(d,R);test=bc.generate_bc(300000+j,64,reg);rng=lambda k:np.random.default_rng(np.random.SeedSequence([400000+j,k]));beta=mean(np.concatenate(dc.Z),rho/2,rng(1));ball=mean(np.concatenate(dc.Z),rho,rng(1));bn=mean(np.concatenate(dc.Z),0,rng(1));bo=mean(np.concatenate(d.Z),0,rng(1));gls=bc.profile(d,d.theta)[1];pred.append([bc.predict_rms(test,x)**2 for x in [beta,ball,bn,bo,gls]])
            a,p,F,rc,pc=stats(d,beta);ao,po,Fo,roc,poc=stats(d,d.beta);ar,pr,*_=stats(d,d.beta,False);clips.append([f,rc,pc,roc,poc]);cond.append([np.linalg.eigvalsh(x[-1])[0]/np.linalg.eigvalsh(x[-1])[-1] for x in [a,p]]);gap.append([a[5][:5].sum(),a[5][5:].sum()]);approx.append(np.max((F-HATF@a[5])/np.maximum(F,1e-10)))
            args=[(a,rho/2,False,None),(p,rho/2,True,None),(ao,rho/2,False,None),(po,rho/2,True,None),(ar,0,False,F),(ao,0,False,F),(ao,0,False,None),(a,0,False,None),(pr,0,True,F),(po,0,True,F),(po,0,True,None),(p,0,True,None)]
            out=[fit(x,r,rng(2),pr,ex) for x,r,pr,ex in args];v=np.array([x[0] for x in out]);truth=np.r_[1,d.theta[0],d.theta[1],sv(d.theta[2])];es.append((v-truth)**2);flags.append([x[1] for x in out]);shift.append([(v[k]-v[l])**2 for k,l in [(5,4),(6,5),(7,6),(0,7),(9,8),(10,9),(11,10),(1,11)]])
        e=np.array(es);loss=np.concatenate([e[:,:,:3],e[:,:,3:].sum(2,keepdims=True)],2);delta=loss[:,1]-loss[:,0];row=dict(regime=reg,groups=g,rho=rho,rmse=np.sqrt(loss.mean(0)).tolist(),paired_delta=delta.mean(0).tolist(),paired_se=(delta.std(0,ddof=1)/np.sqrt(reps)).tolist(),prediction_rmse=np.sqrt(np.mean(pred,0)).tolist(),clip=np.mean(clips,0).tolist(),condition=np.mean(cond,0).tolist(),gap_mass=np.mean(gap,0).tolist(),max_hat_relative_error=max(approx),flag_fraction=np.mean(flags,0).tolist(),shift_rms=np.sqrt(np.mean(shift,0)).tolist(),seconds=time.perf_counter()-start);rows.append(row);print(reg,g,rho,'RMSE',np.round(row['rmse'][:4],3),'pred',np.round(row['prediction_rmse'],3),flush=True)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reps',type=int,default=12);p.add_argument('--output',default='stage_bc_compare_results.json');args=p.parse_args();verify();rows=run(args.reps);json.dump(dict(reps=args.reps,names=NAMES,rows=rows),open(args.output,'w'),indent=2)
