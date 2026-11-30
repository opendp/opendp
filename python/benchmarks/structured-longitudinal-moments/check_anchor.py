"""Ideal arithmetic checks for joint anchor encoding."""
import numpy as np


def factor(k, kind):
    if kind == 'direct':
        return np.eye(k)
    D = np.eye(k)-np.eye(k, k=1)
    if kind == 'difference':
        return D
    rows = [np.ones(k)]

    def rec(a, b):
        if b-a <= 1:
            return
        c = (a+b)//2
        v = np.zeros(k)
        v[a:c] = 1
        v[c:b] = -(c-a)/(b-c)
        rows.append(v)
        rec(a,c)
        rec(c,b)

    rec(0,k)
    return np.array(rows)@D


def sensitivity(ks, F, N):
    n = np.arange(1,N,dtype=float)[:,None]
    a = (1/(n+ks+1))@F.T
    b = (1/((n+ks)*(n+ks+1)))@F.T
    A = np.sum(a*a,axis=1)
    B = np.sum(b*b,axis=1)
    C = np.sum(a*b,axis=1)
    n = n[:,0]
    c = A*(1+2*n*n)+B*n**4
    l = 4*(A-n*n*C)
    q = 2*(A-C)
    t = np.clip(np.divide(-l,2*q,out=np.zeros_like(l),where=q<0),-n,n)
    vals = np.maximum(c+q*n*n+np.abs(l)*n,np.where(q<0,c+l*t+q*t*t,-np.inf))
    v0 = np.linalg.norm(F@(1/(1+ks)))**2
    return max(v0,np.max(vals)) if N>1 else v0


def main():
    for N in (32,1000,10000):
        eps=.03
        a=eps/(1-eps)
        b=N/(2*np.sqrt(eps))
        ks=np.r_[0,np.geomspace(a,b,int(np.ceil(np.log2(b/a)))+1)]
        print('N',N,'k',len(ks))
        for kind in ('direct','difference','haar'):
            F=factor(len(ks),kind)
            rad=sensitivity(ks,F,N)
            inv=np.linalg.inv(F)
            vari=rad*np.sum(inv*inv,axis=1)
            print(kind,'radius²',rad,'max var',max(vari),'median',np.median(vari),
                  'first',vari[0],'last',vari[-1])
    rng=np.random.default_rng(717)
    ks=np.r_[0,np.geomspace(.03,3000,18)]
    N=1000
    for kind in ('direct','difference','haar'):
        F=factor(len(ks),kind)
        bound=sensitivity(ks,F,N)
        for _ in range(1000):
            n=int(rng.integers(0,N))
            z=rng.normal(size=(2,4))
            z/=np.maximum(1,np.linalg.norm(z,axis=1,keepdims=True))
            s=n*z[0]
            x=z[1]
            a=F@(1/(n+ks+1))
            b=F@(1/((n+ks)*(n+ks+1))) if n else np.zeros(len(ks))
            delta=a[:,None,None]*(np.outer(x,x)+np.outer(s,x)+np.outer(x,s))-b[:,None,None]*np.outer(s,s)
            assert np.sum(delta*delta)<=bound+1e-9
        for n in (1,2,17,999):
            t=np.linspace(-n,n,10001)
            a=F@(1/(n+ks+1))
            b=F@(1/((n+ks)*(n+ks+1)))
            A=a@a
            B=b@b
            C=a@b
            q=A*(1+2*n*n+4*t+2*t*t)+B*n**4-2*C*(t*t+2*n*n*t)
            assert max(q)<=bound+1e-8
    print('3000 random increments passed')


if __name__=='__main__':
    main()
