"""Full symmetric covariance score increments in relative coordinates."""
import numpy as np


def sym(x): return (x+x.T)/2


def root(x):
    e,v=np.linalg.eigh(sym(x)); return (v*np.sqrt(np.maximum(e,0)))@v.T


def score(D,n,x,y):
    t=len(D); I=np.eye(t); H=root(D); P=np.linalg.inv(I+n*D); B=I-P; K=I+D@P; Ki=np.linalg.inv(K)
    e=x-B@y; v=Ki@e
    da=Ki; qa=-np.outer(v,v); dc=H@P@Ki@P@H; qc=-np.outer(H@P@v,H@P@v)
    if n:
        da=da+B@Ki@B/n; qa=qa-np.outer(B@v,B@v)/n+2*sym(np.outer(B@v,P@y))
        qc=qc-2*n*sym(np.outer(H@P@v,H@P@y))
    return da,dc,qa,qc


def loss(A,C,n,x,y):
    L=C@np.linalg.inv(A+n*C); K=sym(A+L@A); e=x-n*L@y
    return np.linalg.slogdet(K)[1]+e@np.linalg.solve(K,e)


def main():
    rng=np.random.default_rng(291125); maxerr=0.; maxratio=0.; maxtrace=0.
    for _ in range(1500):
        t=int(rng.integers(1,9)); n=int(rng.integers(0,1000)); Z=rng.normal(size=(t,int(rng.integers(1,t+1)))); D=Z@Z.T*np.exp(rng.uniform(-5,4))/t; H=root(D)
        x,y=rng.normal(size=(2,t)); x/=np.linalg.norm(x); y/=np.linalg.norm(y)
        da,dc,qa,qc=score(D,n,x,y)
        trace=np.sqrt(np.sum(da**2)+np.sum(dc**2)); maxtrace=max(maxtrace,trace/np.sqrt(t)); assert trace<=np.sqrt(t)+1e-9
        actual=np.sqrt(np.sum((da+qa)**2)+np.sum((dc+qc)**2)); maxratio=max(maxratio,actual/(np.sqrt(t)+np.sqrt(65))); assert actual<=np.sqrt(t)+np.sqrt(65)+1e-9
        U,W=[sym(rng.normal(size=(t,t))) for _ in range(2)]; F=H@W@H; E=U; denom=np.sqrt(np.sum(U**2)+np.sum(W**2)); E/=denom; F/=denom; U/=denom; W/=denom
        val=np.sum((da+qa)*U)+np.sum((dc+qc)*W); eps=1e-4
        fd=(loss(np.eye(t)+eps*E,D+eps*F,n,x,y)-loss(np.eye(t)-eps*E,D-eps*F,n,x,y))/(2*eps)
        maxerr=max(maxerr,abs(val-fd)/max(1,abs(val))); 
        assert abs(val-fd)/max(1,abs(val))<1e-5
    print('1500 configurations; max derivative discrepancy',maxerr,'max score/bound',maxratio,'max determinant/bound',maxtrace)

if __name__=='__main__': main()
