"""Compact cluster score covariance versus full fourth moments (ideal Gaussian)."""
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp


def svec(A):
    i,j=np.triu_indices(A.shape[-1]); return A[...,i,j]*np.where(i==j,1.,np.sqrt(2))


def trace_noise(z,t,var):
    return np.sqrt(var)*(z-(1-1/np.sqrt(1+t@t))*(z@t)[...,None]*t/(t@t))


def moments(M):
    w=svec(M); R=M[:,:-1,:]; n=len(M)
    return w.mean(0),svec(w.T@w/n),svec(np.einsum('nki,nkj->kij',R,R)/n).ravel()


def coefficients(beta):
    beta=np.atleast_2d(beta); d=beta.shape[-1]; k=d+1
    v=np.column_stack([-beta,np.ones(len(beta))]); e=np.eye(k)[:d]
    s=svec((e[None,:,:,None]*v[:,None,None,:]+v[:,None,:,None]*e[None,:,None,:])/2)
    f=svec(s[...,None]*s[...,None,:]); q=svec(v[...,None]*v[...,None,:])
    c=(np.eye(d)[None,:,:,None]*q[:,None,None,:]).reshape(len(beta),d,-1)
    return s,f,c


def log_tests(mean,Q,vm,vq,t,beta,n,mode):
    beta=np.atleast_2d(beta); d=beta.shape[1]
    s,f,c=coefficients(beta); a=f if mode=='full' else c
    S=np.einsum('ri,bdi->rbd',mean,s); vs=vm*np.sum(s*s,axis=-1)
    signs=np.array([-1.,1.]); norm=np.sqrt(1+np.sum(beta*beta,axis=1))
    radius=(norm[:,None,None]+beta[:,:,None]*signs)/2
    scales=10.**np.arange(-5,1)
    lam=np.sqrt(2*np.log(20)/(n*scales+n*n*vs[:,:,None]))
    if mode=='proxy':
        # r_i^2 <= ||v||^2 M_ii, by PSD Cauchy-Schwarz and tr(M)<=1.
        B=svec(np.eye(d+1)[:d,:,None]*np.eye(d+1)[:d,None,:])[None,:,:]*norm[:,None,None]**2
        q=np.einsum('ri,bdi->rbd',mean,B)
        l=np.minimum(.8/radius[...,None],lam[:,:,None,:]); z=l*radius[...,None]
        k=(-np.log1p(-z)-z)/radius[...,None]**2; l=l*signs[None,None,:,None]
        a=l[...,None]*s[:,:,None,None,:]-k[...,None]*B[:,:,None,None,:]
        logs=n*(l[None,...]*S[...,None,None]-k[None,...]*q[...,None,None])-.5*n*n*vm*np.sum(a*a,axis=-1)[None,...]
    elif mode=='gram':
        l=lam[:,:,None,:]*signs[None,None,:,None]
        logs=n*l[None,...]*S[...,None,None]-(n*l*l*norm[:,None,None,None]**2/8+n*n*l*l*vs[:,:,None,None]/2)[None,...]
    else:
        q=np.einsum('ri,bdi->rbd',Q,a)
        vQ=vq*(np.sum(a*a,axis=-1)-(a@t)**2/(1+t@t))
        l=np.minimum(.8/radius[...,None],lam[:,:,None,:]); z=l*radius[...,None]
        k=(-np.log1p(-z)-z)/radius[...,None]**2; l=l*signs[None,None,:,None]
        logs=n*(l[None,...]*S[...,None,None]-k[None,...]*q[...,None,None])-.5*n*n*(l*l*vs[:,:,None,None]+k*k*vQ[:,:,None,None])[None,...]
    return logsumexp(logs,axis=(-1,-2,-3))-np.log(d*2*len(scales))


def simulate(rng,n,d,strength,phi,L=32):
    beta=np.zeros(d); beta[:2]=[.4,-.3]
    x=rng.normal(size=(n,d)); x/=np.linalg.norm(x,axis=1,keepdims=True)
    x*=strength*rng.uniform(.5,1.,(n,1)); mu=x@beta
    sign=rng.choice([-1.,1.],n); total=sign.copy()
    for _ in range(1,L):
        sign*=np.where(rng.random(n)<(1-phi)/2,-1.,1.); total+=sign
    y=mu+.4*total/L
    M=np.empty((n,d+1,d+1)); M[:,:d,:d]=x[:,:,None]*x[:,None,:]
    M[:,:d,d]=M[:,d,:d]=x*y[:,None]; M[:,d,d]=mu**2+.8*mu*total/L+.16
    return M,beta


def run(reps=48):
    rng=np.random.default_rng(91231); rows=[]
    for d,n,strength,phi in itertools.product((2,4,8),(128,512,2048),(.3,.6),(0.,.9)):
        k=d+1; m=k*(k+1)//2; raw=[]
        for _ in range(reps):
            M,beta=simulate(rng,n,d,strength,phi); raw.append(moments(M))
        mean,full,compact=map(np.array,zip(*raw))
        z=rng.normal(size=mean.shape); zf=rng.normal(size=full.shape); zc=rng.normal(size=compact.shape)
        tf=svec(np.eye(m)); tc=np.tile(svec(np.eye(k)),d)
        grid=np.array([(a,b) for a,b in itertools.product(np.linspace(-.9,.9,19),repeat=2) if a*a+b*b<=1+1e-12]) if d==2 else None
        alt=np.tile(beta,(3,1)); alt[:,0]+=[0.,.2,.4]
        for rho in (.25,2.):
            a=.75; vq=1/(rho*(1-a)*n*n); vm=1/(rho*a*n*n)
            row=dict(d=d,n=n,strength=strength,phi=phi,rho=rho,methods={})
            for mode,Q,t,v in [('gram',None,None,1/(rho*n*n)),('proxy',None,None,1/(rho*n*n)),('full',full+trace_noise(zf,tf,vq),tf,vm),('compact',compact+trace_noise(zc,tc,vq),tc,vm)]:
                noisy=mean+np.sqrt(v)*z; logs=log_tests(noisy,Q,v,vq,t,alt,n,mode)
                result=dict(coverage=float(np.mean(logs[:,0]<=np.log(20))),power_02=float(np.mean(logs[:,1]>np.log(20))),power_04=float(np.mean(logs[:,2]>np.log(20))))
                if grid is not None:
                    accept=log_tests(noisy,Q,v,vq,t,grid,n,mode)<=np.log(20)
                    result.update(width=float(np.median([np.ptp(grid[x,0]) if x.any() else 0. for x in accept])),whole=float(accept.all(axis=1).mean()),empty=float((~accept.any(axis=1)).mean()))
                if mode in ('full','compact'):
                    _,f,c=coefficients(beta); B=f if mode=='full' else c
                    result['q_noise_variance']=float(vq*np.mean(np.sum(B*B,axis=-1)-(B@t)**2/(1+t@t)))
                row['methods'][mode]=result
            rows.append(row)
    return dict(reps=reps,rows=rows)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=48)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for d in (2,4,8):
        for n in (128,512,2048):
            rows=[r for r in result['rows'] if r['d']==d and r['n']==n]
            print(d,n,[(k,round(np.mean([r['methods'][k]['coverage'] for r in rows]),4),round(np.mean([r['methods'][k]['power_04'] for r in rows]),4),round(np.median([r['methods'][k].get('width',0) for r in rows]),4)) for k in ('gram','proxy','full','compact')])
    print('Q variance ratios',[(d,np.median([r['methods']['compact']['q_noise_variance']/r['methods']['full']['q_noise_variance'] for r in result['rows'] if r['d']==d])) for d in (2,4,8)])
