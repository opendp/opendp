"""Paired idealized synthetic comparisons of trace and count refinements."""
import itertools, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from wishart_floor import gordon_floor, fourth_floor, rotation


def wishart(r,p):
    a,b=r.normal(size=(2,p,p+1)); c=a@b.T
    return (c+c.T)/2  # b=2q units


def gf(p,s,delta=.05):
    return s*min(math.sqrt(2*p)+math.sqrt(-2*math.log(delta)),math.sqrt((p+1)*math.log(p/delta)))


def wf(p,q,restore,delta=.05):
    return q*min(gordon_floor(p,delta),fourth_floor(p,delta))*(2/math.sqrt(3) if restore else 1)


def solve(g,c,f):
    l,u=np.linalg.eigh(g)
    return u@((u.T@c)/np.maximum(l,f))


def sensitivity(a,b,c,e):
    A,B,C=a*a,b*b,c*c
    def mx(w): return 2*(w-A) if w>=2*A else w*w/(2*A)
    return math.sqrt(2*(A+B+C)+max(mx(B+C),4*e*e+mx(abs(B-C))))


def pca_metrics(x,g,s,n):
    N,d=x.shape; n=max(3,round(n)); e=np.clip(np.trace(g),0,n)
    mu=s/n; norm=np.linalg.norm(mu)
    if norm>math.sqrt(e/n): mu*=math.sqrt(e/n)/norm
    vals,vec=np.linalg.eigh(g-n*np.outer(mu,mu)); vals=np.maximum(vals,0)
    cap=max(0,e-n*mu@mu)
    if vals.sum()>cap: vals=np.maximum(vals-np.max((np.cumsum(vals[::-1])-cap)/np.arange(1,d+1)),0)
    p=vec[:,-3:]@vec[:,-3:].T
    tm=x.mean(0); xc=x-tm; cov=xc.T@xc/(N-1); tl,tu=np.linalg.eigh(cov); tp=tu[:,-3:]@tu[:,-3:].T
    return np.array([np.mean(np.sum(((x-mu)@p+mu-((x-tm)@tp+tm))**2,axis=1)), np.linalg.norm((vec*vals/(n-1))@vec.T-cov,'fro'), abs(vals.sum()/(n-1)-tl.sum()), np.linalg.norm(mu-tm)**2, (n-N)**2])


def summarize(groups):
    out={}
    for task,metrics in [('gaussian_lr',['mse','trace_mse']),('wishart_lr',['mse','trace_mse']),('pca',['affine','covariance','trace','mean_squared','count_squared'])]:
        out[task]={}; sub={k:v for k,v in groups.items() if k[0]==task}
        for method in sorted({m for v in sub.values() for m in v if m!='baseline'}):
            ratios=[]; bydim=defaultdict(list)
            for key,v in sub.items():
                base=np.mean(v['baseline'],axis=0); a=np.mean(v[method],axis=0)
                ratio=np.divide(a,base,out=np.full_like(a,np.nan),where=base>1e-20); ratios.append(ratio); bydim[key[1]].append(ratio)
            ratios=np.array(ratios)
            out[task][method]={m:{'median':float(np.nanmedian(z)),'p90':float(np.nanquantile(z,.9)),'wins':int(np.sum(z<1-1e-10)),'configs':int(np.isfinite(z).sum()),'by_dimension':{str(d):float(np.nanmedian(np.array(v)[:,j])) for d,v in bydim.items()}} for j,(m,z) in enumerate(zip(metrics,ratios.T))}
    return out


def main():
    r=np.random.default_rng(20261128); groups=defaultdict(lambda:defaultdict(list)); evaluations=0
    for d,n,B,spike,energy,trial in itertools.product((4,8,16,32,64),(128,1024),(.25,1.,4.),(False,True),(.35,.8),range(12)):
        w=np.geomspace(1,.03,d) if spike else np.ones(d)
        x=(r.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rotation(r,d).T
        x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True)); beta=r.normal(size=d); beta/=np.linalg.norm(beta); y=np.clip(x@beta+.2+r.normal(scale=.1,size=n),-1,1)
        G=x.T@x; E=np.trace(G); s=x.sum(0); config=(d,n,B,spike,energy)
        # Private-size, private-mean Wishart PCA; reuse released count coordinate.
        z=wishart(r,d+1); ell=r.laplace(); b=1.25/(.95*B); cscale=20/B; prob=-np.expm1(-1/cscale); count_noise=int(r.geometric(prob)-r.geometric(prob)); var_sep=2*np.exp(-1/cscale)/prob**2
        for method,scale in [('baseline',b),('blend',b),('matrix_only',1.25/B)]:
            cm=n+4*scale*z[-1,-1]; var_mat=16*scale**2*(d+2)
            count=n+count_noise if method=='baseline' else (var_mat*(n+count_noise)+var_sep*cm)/(var_mat+var_sep) if method=='blend' else cm
            count=round(count); e=count-(n-E+scale*ell); g=G+scale*z[:d,:d]; g+=np.eye(d)*(max(0,e)-np.trace(g))/d
            groups[('pca',*config)][method].append(pca_metrics(x,g,s+2*scale*z[:d,d],count)); evaluations+=1
        for intercept in (False,True):
            X=np.column_stack((x,np.ones(n))) if intercept else x; p=X.shape[1]; oracle=np.linalg.lstsq(X,y,rcond=None)[0]
            def record(task,method,gram,cross,floor,scale=1.):
                theta=solve(gram,cross,floor)*scale
                groups[(task,*config,intercept)][method].append([np.mean((X@(theta-oracle))**2),(np.trace(gram[:d,:d])-E)**2])
            # Public-size Gaussian: amplify feature trace only; unchanged sensitivity.
            gu=(1+intercept)*math.sqrt(2); cu=2*math.sqrt(1+intercept)
            sigma=sensitivity(1/gu,math.sqrt(2)/gu if intercept else 0,1/cu,1/cu if intercept else 0)/math.sqrt(2*B)
            A=r.normal(size=(p,p)); N=(A+A.T)/2*sigma*gu; c=X.T@y+r.normal(size=p)*sigma*cu; gram=X.T@X+N
            if intercept: gram[-1,-1]=n
            floor=gf(p,sigma*gu)
            record('gaussian_lr','baseline',gram,c,floor)
            corrected=gram.copy(); corrected[:d,:d]+=np.eye(d)*(1/math.sqrt(d+1)-1)*np.trace(N[:d,:d])/d
            record('gaussian_lr','trace',corrected,c,floor)
            # Public-size Wishart: independent energy release, unchanged joint epsilon.
            Z=np.column_stack((x,np.full(n,.5),.75*y)) if intercept else np.column_stack((x,.75*y)); b=2*(1+.75**2+.25*intercept)/B; q=b/2; a=Z.T@Z+b*wishart(r,p+1); gram=a[:p,:p].copy(); c=a[:p,p]/.75
            if intercept: gram[-1,-1]=n*.25
            coeff=np.ones(p); coeff[-1]=.5 if intercept else 1.
            floor=wf(p,q,intercept)
            record('wishart_lr','baseline',gram,c,floor,coeff)
            corrected=gram.copy(); corrected[:d,:d]+=np.eye(d)*(E+r.laplace(scale=b)-np.trace(gram[:d,:d]))/d
            # Union bound: trace noise difference plus Laplace is a difference
            # of two chi-square(d*(p+2)+2) variables, in units q.
            t=math.log(4/.05); k=d*(p+2)+2
            corrected_floor=wf(p,q,intercept,.025)+q*(math.sqrt(8*k*t)+2*t)/d
            record('wishart_lr','trace_same_floor',corrected,c,floor,coeff)
            record('wishart_lr','trace_bound_floor',corrected,c,corrected_floor,coeff)
            evaluations+=5
    out=dict(seed=20261128,evaluations=evaluations,summary=summarize(groups)); Path(__file__).with_name('shared-refinements-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    with threadpool_limits(limits=1): main()
