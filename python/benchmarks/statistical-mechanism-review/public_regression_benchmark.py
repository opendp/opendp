"""Public-data paired regression; ideal Gaussian arithmetic."""
import itertools
import json
import numpy as np
from sklearn.datasets import load_diabetes
from statsmodels import datasets


def spectral(d, sd, p):
    return sd*min(np.sqrt(2*d)+np.sqrt(-2*np.log(p)), np.sqrt((d+1)*np.log(d/p)))


def covariance(d, radius, rho, robust):
    a=radius**2
    if robust:
        g,s,b,t=.1,.125,.125,.075
    else:
        g,s,b,t=(a/(a+1))**2,2*a/(a+1)**2,(8/9)*a/(a+1),(8/9)/(a+1)
    D=max(2*(g*(1-x*x)+s*(1-x)+b*(1-x*z)+t*(1-z))
          for z in (1,-1) for x in [np.clip(-(s+b*z)/(2*g),-1,1)])
    k=D/(2*rho)
    return k*a*a/g,k*a/s,k*a/b,k/t,k*a*a/(g/d+g+s+b)


def solve(G,C,f,alpha,intercept):
    v,U=np.linalg.eigh(G)
    A=(U*np.maximum(v,max(f,np.finfo(float).tiny)))@U.T
    penalty=np.ones(len(v)); penalty[-1]=0 if intercept else 1
    return np.linalg.solve(A+alpha*np.diag(penalty),C)


def centered(G,C,n,vg,vs,ve,radius,alpha,p=.05):
    d=len(C)-1; S=G[:-1,-1]; Y=C[-1]
    tail=d+2*np.sqrt(d*np.log(3/p))+2*np.log(3/p)
    mu=min(radius,np.linalg.norm(S)/n+np.sqrt(vs*tail)/n)
    linear=spectral(d,np.sqrt(max(vg,ve/d)+4*vs*mu**2),p/3)
    quadratic=vs*max(1,tail-1)/n
    A=G[:-1,:-1]-np.outer(S,S)/n+vs/n*np.eye(d)
    B=C[:-1]-S*Y/n
    beta=solve(A,B,linear+quadratic,alpha,False)
    return np.r_[beta,(Y-S@beta)/n]


def data():
    d=load_diabetes(); yield 'diabetes',d.data,d.target
    for name in ('fair','statecrime'):
        d=getattr(datasets,name).load_pandas()
        yield name,np.asarray(d.exog,float),np.asarray(d.endog,float)


def run(seed=28419,reps=100):
    rng=np.random.default_rng(seed); records=[]
    for name,X,y in data():
        ix=rng.permutation(len(y)); ncal=max(10,len(y)//5)
        ca,te,tr=np.split(ix,[ncal,ncal+(len(y)-ncal)//4])
        loc=X[ca].mean(0); sd=X[ca].std(0); keep=sd>1e-12
        X=(X[:,keep]-loc[keep])/sd[keep]; d=X.shape[1]; X/=np.sqrt(d)
        y=np.clip((y-y[ca].mean())/max(1e-12,np.quantile(np.abs(y[ca]-y[ca].mean()),.9)),-1,1)
        for radius,rho,alpha,shift in itertools.product((.5,1.,2.),(.25,2.,16.),(0.,1.),(0.,.5)):
            xx=X.copy(); xx[:,0]+=shift
            xx*=np.minimum(1,radius/np.maximum(1e-15,np.linalg.norm(xx,axis=1)))[:,None]
            Z=np.column_stack((xx,np.ones(len(y)))); A=Z[tr]; n=len(tr); G=A.T@A; C=A.T@y[tr]
            oracle=np.linalg.solve(G+np.diag(np.r_[np.full(d,alpha),0.]),C)
            loss=np.zeros((4,4)); cvs=[covariance(d,radius,rho,i) for i in (False,True)]
            for _ in range(reps):
                D=rng.normal(size=(d,d)); D=(D+D.T)/2; D-=np.trace(D)/d*np.eye(d)
                S=rng.normal(size=d); B=rng.normal(size=d); Y=rng.normal(); e=rng.normal()
                for i,(vg,vs,vb,vt,ve) in enumerate(cvs):
                    Gn=G.copy(); Cn=C.copy()
                    Gn[:-1,:-1]+=np.sqrt(vg)*D+np.sqrt(ve)*e/d*np.eye(d)
                    Gn[:-1,-1]+=np.sqrt(vs)*S; Gn[-1,:-1]=Gn[:-1,-1]
                    Cn[:-1]+=np.sqrt(vb)*B; Cn[-1]+=np.sqrt(vt)*Y
                    f=spectral(d+1,np.sqrt(max(vg,2*vs,ve/d)),.05)
                    for j,est in enumerate((solve(Gn,Cn,f,alpha,True),centered(Gn,Cn,n,vg,vs,ve,radius,alpha))):
                        err=est-oracle
                        loss[2*i+j]+=[np.mean((Z[te]@err)**2),np.sum(err[:-1]**2),err[-1]**2,np.mean((Z[te]@est-y[te])**2)]
            records.append(dict(dataset=name,d=d,n=n,radius=radius,rho=rho,alpha=alpha,shift=shift,loss=(loss/reps).tolist()))
    return records


if __name__=='__main__':
    r=run(); print('configs',len(r))
    for name in ('all','diabetes','fair','statecrime'):
        A=np.array([v['loss'] for v in r if name=='all' or v['dataset']==name]); R=A[:,1:]/A[:,:1]
        print(name,'nconfig',len(A),'median',np.round(np.median(R,axis=0),4),'p90',np.round(np.quantile(R,.9,axis=0),4),'wins',(R<1).sum(axis=0))
    with open('public_regression_results.json','w') as f: json.dump(r,f)
