"""Gaussian regression: coordinate normalization and block minimax design."""
import itertools,json,math
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from dominance import sens2,sym


def floor(p,s):return s*min(math.sqrt(2*p)+math.sqrt(-2*math.log(.05)),math.sqrt((p+1)*math.log(p/.05)))
def predict(g,c,test,f):
    l,u=np.linalg.eigh(g);return test@(u@((u.T@c)/np.maximum(l,f)))


def compare(r,x,test,y,rho,R,fixed):
    n,d=x.shape;p=d+1;X=np.column_stack((x,np.ones(n)));T=np.column_stack((test,np.ones(len(test))));oracle=T@np.linalg.lstsq(X,y,rcond=None)[0]
    G=X.T@X;c=X.T@y;z=sym(r,p);v=r.normal(size=p);out={}
    for name,rad in [('base',R),('normalized',1.)]:
        Q=np.full(p,rad);Q[-1]=1; gu=(rad*rad+1)*(math.sqrt(2) if fixed else 1);cu=math.hypot(rad,1)*(2 if fixed else 1)
        A=rad**4/gu**2;B=2*rad**2/gu**2;C=rad**2/cu**2;D=1/cu**2;N=0 if fixed else 1/gu**2
        sd=math.sqrt(sens2(A,B,C,D,fixed,N)/(2*rho));g=G*np.outer(Q,Q)+sd*gu*z;cross=c*Q+sd*cu*v
        if fixed:g[-1,-1]=n
        out[name]=np.mean((predict(g,cross,T*Q,floor(p,sd*gu))-oracle)**2)
    # Minimax regret across independent fixed-size moment blocks. In the
    # variable-size case, use equal relative precision on five active unit-row
    # blocks, and exploit free deficit precision at the zero row.
    if fixed:
        A,B,C,D,E=.5/3,.25/3,.25/3,.25/3,1/3;N=0
    else:
        A,B,C,D,E=(1/(1-1/d))/5,.2,.2,.2,.2;N=0
    s=1/math.sqrt(2*rho);Z=z[:d,:d].copy();tr=np.trace(Z);Z-=np.eye(d)*tr/d
    g=G.copy();g[:d,:d]+=s*(Z/math.sqrt(A)+np.eye(d)*tr/math.sqrt(d*E)/d);g[:d,-1]+=s*math.sqrt(2/B)*z[:d,-1];g[-1,:d]=g[:d,-1]
    if not fixed:
        # Deficit precision .8. For a paired draw use independent coordinate.
        deficit=n-np.trace(G[:d,:d])+s/math.sqrt(.8)*z[-1,-1];g[-1,-1]=np.trace(g[:d,:d])+deficit
    cross=c+s*np.r_[v[:d]/math.sqrt(C),v[-1]/math.sqrt(D)]
    # Public norm bound from Gaussian process comparison with isotropic
    # svec noise of dominating covariance. Private count case has scalar
    # covariance between trace and count; account for its largest eigenvalue.
    if fixed: sig=s*math.sqrt(max(1/A,2/B,1/(d*E)))
    else:
        scalar=np.array([[1/(d*E),1/(math.sqrt(d)*E)],[1/(math.sqrt(d)*E),1/E+1/.8]])
        sig=s*math.sqrt(max(1/A,2/B,np.linalg.eigvalsh(scalar)[-1]))
    out['block_minimax']=np.mean((predict(g,cross,T,floor(p,sig))-oracle)**2)
    return out


def main():
    r=np.random.default_rng(81230);groups=defaultdict(lambda:defaultdict(list))
    for cfg in itertools.product((2,8,32),(128,2048),(.25,2.),(False,True),(.3,.85),(.1,1.,4.),(.2,2.),(False,True)):
        d,n,rho,spike,energy,R,signal,fixed=cfg;w=np.geomspace(1,.03,d) if spike else np.ones(d)
        for trial in range(4):
            rot,_=np.linalg.qr(r.normal(size=(d,d)));beta=r.normal(size=d);beta*=signal/np.linalg.norm(beta)
            def data(n):
                x=(r.normal(size=(n,d))*np.sqrt(w/w.sum())*energy+.25*np.eye(d)[0])@rot.T;return x/np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
            x=data(n);test=data(256);y=np.clip(x@beta+.2+r.normal(scale=.1,size=n),-1,1)
            for m,loss in compare(r,x,test,y,rho,R,fixed).items():groups[cfg][m].append(loss)
    out={}
    for name,pred in [('all',lambda k:True),('fixed',lambda k:k[-1]),('variable',lambda k:not k[-1])]+[(f'R={R}',lambda k,R=R:k[5]==R) for R in (.1,1.,4.)]:
        out[name]={}
        for m in ('normalized','block_minimax'):
            v=np.array([np.mean(a[m])/np.mean(a['base']) for k,a in groups.items() if pred(k)])
            out[name][m]=dict(median=float(np.median(v)),p90=float(np.quantile(v,.9)),wins=int(np.sum(v<1-1e-12)),configurations=len(v))
    result=dict(configurations=len(groups),evaluations=len(groups)*4*3,summary=out);Path(__file__).with_name('regression-coordinates-results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
