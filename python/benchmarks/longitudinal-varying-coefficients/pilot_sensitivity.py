"""Diagnostic of samplewise mean-pilot perturbation, not a DP simulation."""
import numpy as np

T = 8
S = 4*np.sqrt(T)
B = 1.5

def radial(r):
    return r/max(S,np.linalg.norm(r))

def states(t,x,y,beta):
    b=(t-3.5)/np.sqrt(5.25); a=x.mean(); w=x-a
    X=np.column_stack((np.ones(len(t)),b,w,b*w,np.full(len(t),a),a*b))
    D=np.column_stack((np.ones(len(t)),np.tanh(x))); L=D/np.sqrt(2*T)
    A=D/(np.sqrt(2)*T); d=D.T@A
    r=y-X@beta; z=radial(r)
    v=L.T@z; u=d@np.clip(A.T@r/B,-1,1)/2
    q=np.array([np.mean(z*z),*[(np.diff(z)[c]**2).sum()/(2*(len(t)-1)) for c in (np.diff(t)<=1.5,np.diff(t)>1.5)]])
    return X,A,z,v,u,q

def pair(v):
    n=len(v); v=np.asarray(v); return (np.outer(v.sum(0),v.sum(0))-v.T@v)/n

def run():
    rng=np.random.default_rng(892771); ratios=np.zeros(6); zeros=0
    for j in range(2000):
        n=rng.integers(1,9); truth=rng.normal(size=6); delta=rng.normal(size=6)*10**rng.uniform(-5,2)
        # Dependence deliberately allowed: shared outcomes and pilot may be data-dependent.
        g=rng.normal(); rows=[]
        for _ in range(n):
            m=rng.integers(4,9); t=np.sort(rng.choice(T,m,replace=False))+rng.uniform(-.2,.2,m)
            x=rng.normal(size=m)+rng.normal(); y=rng.normal(size=m)*10**rng.uniform(-1,2)+g
            rows.append((t,x,y))
        delta[0]+=rows[0][2][0]*.01
        v0=[];v1=[];u0=[];u1=[];dq=[];qe=[];ce=[];es=[];fs=[]
        for t,x,y in rows:
            X,A,z,v,u,q=states(t,x,y,truth); _,_,zz,vv,uu,qq=states(t,x,y,truth+delta)
            h=X@delta; e=min(2,np.linalg.norm(h)/S); f=np.mean(np.minimum(2,np.abs(A.T@h)/B))
            es.append(e);fs.append(f);v0.append(v);v1.append(vv);u0.append(u);u1.append(uu);dq.append(qq-q);qe.append(2*e/len(t));ce.append(4*e/(len(t)-1))
            assert np.linalg.norm(zz-z)<=e+1e-12 and np.linalg.norm(uu-u)<=f+1e-12
        dq=np.sum(dq,axis=0); bv=2*(n-1)/n*sum(es); bu=2*(n-1)/n*sum(fs)
        actual=np.array([abs(dq[0]),np.linalg.norm(dq[1:],1),np.linalg.norm(pair(v1)-pair(v0)),np.linalg.norm(pair(u1)-pair(u0)),np.linalg.norm(np.asarray(v1)-v0,axis=1).sum(),np.linalg.norm(np.asarray(u1)-u0,axis=1).sum()]); bounds=np.array([sum(qe),sum(ce),bv,bu,sum(es),sum(fs)])
        assert np.all(actual<=bounds+1e-10), (actual,bounds)
        ratios=np.maximum(ratios,actual/np.maximum(bounds,1e-300)); zeros+=n==1
    print('cases=2000 singleton_cases=',zeros,'max actual/bound=',ratios)
if __name__=='__main__':run()
