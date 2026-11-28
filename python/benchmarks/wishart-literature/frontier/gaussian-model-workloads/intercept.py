"""Fixed public n: paired comparison of solver coordinates and Schur complement."""
import itertools as it, math,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from study import calibrate,draw,sym,floor


def solve(g,c,f):
    l,u=np.linalg.eigh(g);return u@((u.T@c)/np.maximum(l,f))


def compare(r,x,test,y,rho):
    n,d=x.shape;p=d+1;X=np.column_stack((x,np.ones(n)));Q=np.column_stack((test,np.ones(len(test))));G=X.T@X;c=X.T@y;oracle=np.linalg.lstsq(X,y,rcond=None)[0];Z=sym(r,d);E=r.normal();S=r.normal(size=d);V=r.normal(size=d);Y=r.normal();sd=1/math.sqrt(2*rho);out={}
    for name,h in [('base',calibrate(d,[1/8,1/4,1/8,1/8,1/(8*d)])),('simple',calibrate(d,[2,1,2,1,2/d]))]:
        A,B,C,D,T=h;g=G.copy();g[:d,:d]+=sd*(Z/math.sqrt(A)+np.eye(d)*E/(d*math.sqrt(T)));g[:d,-1]+=sd*S/math.sqrt(B);g[-1,:d]=g[:d,-1];cross=c+sd*np.r_[V/math.sqrt(C),Y/math.sqrt(D)]
        def record(m,theta):
            err=theta-oracle;out[m]=[np.mean((Q@err)**2),np.sum(err[:-1]**2),err[-1]**2]
        record(name,solve(g,cross,floor(d,h,rho)))
        if name=='base':continue
        for gamma in (.5,math.sqrt(.5),.85):
            a=np.r_[np.ones(d),gamma];sig=sd*math.sqrt(max(1/A,2*gamma*gamma/B,1/(d*T)));f=sig*min(math.sqrt(2*p)+math.sqrt(-2*math.log(.05)),math.sqrt((p+1)*math.log(p/.05)))
            # Block tail bound in solver coordinates.
            u=sd*math.sqrt(max(1/A,1/(d*T)))*(math.sqrt(2*d)+math.sqrt(2*math.log(40)));v=gamma*sd*(math.sqrt(d)+math.sqrt(2*math.log(40)))/math.sqrt(B);f=min(f,(u+math.hypot(u,2*v))/2)
            record(f'gamma{gamma:.3g}',a*solve(g*np.outer(a,a),a*cross,f))
        # Exact count n permits nuisance-intercept elimination. This is a
        # conservative data-dependent floor using released sum only.
        sh=g[:d,-1].copy(); yh=cross[-1]; norm=np.linalg.norm(sh)
        if norm>n:sh*=n/norm
        yh=np.clip(yh,-n,n)
        gram=g[:d,:d]-np.outer(sh,sh)/n;rhs=cross[:d]-sh*yh/n
        a=sd*math.sqrt(max(1/A,1/(d*T)))*(math.sqrt(2*d)+math.sqrt(2*math.log(40)));b=sd*(math.sqrt(d)+math.sqrt(2*math.log(40)))/math.sqrt(B)
        f=a+2*np.linalg.norm(sh)*b/n
        for corrected in (False,True):
            gram2=gram+np.eye(d)*(sd*sd/B/n if corrected else 0.)
            beta=solve(gram2,rhs,f);theta=np.r_[beta,(yh-sh@beta)/n];record('schur_corrected' if corrected else 'schur',theta)
    return out

def main():
    r=np.random.default_rng(240122);groups=defaultdict(lambda:defaultdict(list))
    for cfg in it.product((2,8,32,64),(256,4096),(.1,1.,8.),(False,True),(0.,.4),(.25,.9),(.15,.8,2.,5.),(0.,.5)):
        d,n,rho,shape,mean,energy,signal,intercept=cfg
        for _ in range(4):
            x,dr=draw(r,d,n,shape,mean,energy);test=dr(384);beta=r.normal(size=d);beta*=signal/np.linalg.norm(beta);y=np.clip(x@beta+intercept+r.normal(scale=.15,size=n),-1,1)
            for m,v in compare(r,x,test,y,rho).items():groups[cfg][m].append(v)
    def summ(pred):
        ratios=defaultdict(list)
        for k,v in groups.items():
            if pred(k):
                b=np.mean(v['base'],axis=0)
                for m,w in v.items():ratios[m].append(np.mean(w,axis=0)/b)
        return {m:{metric:[float(np.median(a)),float(np.quantile(a,.9)),int(np.sum(a<1-1e-10)),len(a)] for metric,a in zip(('prediction','slopes','intercept'),np.array(v).T)} for m,v in ratios.items()}
    result=dict(configurations=len(groups),evaluations=sum(sum(map(len,v.values())) for v in groups.values()),all=summ(lambda k:True),by_dimension={d:summ(lambda k,d=d:k[0]==d) for d in (2,8,32,64)},by_signal={s:summ(lambda k,s=s:k[6]==s) for s in (.15,.8,2.,5.)})
    Path(__file__).with_name('intercept-results.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
