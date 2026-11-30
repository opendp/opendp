import numpy as np

rng = np.random.default_rng(291158)

def codec(p, B, intercept):
    a = p*B*B
    if intercept:
        g,sx,b,sy,c = (a/(a+1))**2, 2*a/(a+1)**2, a/(a+1), 1/(a+1), 1/(a+1)**2
    else:
        g,sx,b,sy,c = 1.,0.,1.,0.,0.
    i,j = np.triu_indices(p); f = np.where(i==j,1.,np.sqrt(2.)); k=len(i)
    w=np.r_[np.full(k,g),np.full(p,b),np.full(p,sx),sy,c] if intercept else np.r_[np.full(k,g),np.full(p,b)]
    H=np.eye(len(w));
    if intercept:
        v=np.zeros(len(w));v[:k]=(i==j)/np.sqrt(g);v[-1]=-1/np.sqrt(c)
        H+=(g+sx+b)*np.outer(v,v)
    F=np.linalg.cholesky(H).T
    def moments(x):
        Z=np.lib.stride_tricks.sliding_window_view(x,p+1)
        X=Z[:,:p][:,::-1]/(np.sqrt(p)*B); y=Z[:,p]/B
        G=X.T@X; cross=X.T@y
        v=np.r_[G[i,j]*f,cross,X.sum(axis=0),y.sum(),len(y)] if intercept else np.r_[G[i,j]*f,cross]
        return F@(np.sqrt(w)*v)
    def decode(v):
        v=np.linalg.solve(F,v)/np.sqrt(w); G=np.zeros((p,p));G[i,j]=v[:k]/f;G[j,i]=G[i,j];G*=a;cross=v[k:k+p]*np.sqrt(a)*B
        if intercept:
            s=v[k+p:k+2*p]*np.sqrt(a);G=np.block([[G,s[:,None]],[s[None,:],v[-1:].reshape(1,1)]]);cross=np.r_[cross,v[-2]*B]
        return G,cross
    A=4*g*(p-1)/p+sx+4*b+sy; C=g/p+(g+sx+b if intercept else 0)
    assert C<=2*A
    return moments,decode,2*np.sqrt(A),np.sqrt(g+sx+b+sy+c),C,A

def solve(v,decode,sd,p,B,intercept):
    G,c=decode(v); d=len(c);floor=sd*(p*B*B+intercept)*min(np.sqrt(2*d)+np.sqrt(-2*np.log(.05)),np.sqrt((d+1)*np.log(d/.05)))
    e,U=np.linalg.eigh(G);return U@((U.T@c)/np.maximum(e,max(floor,np.finfo(float).tiny)))

max_ratio=0.; max_contact=0.;checks=0
for p in [1,2,4,8,16]:
    for B in [.2,1.,3.]:
        for intercept in [False,True]:
            mom,dec,R,base,C,A=codec(p,B,intercept)
            for _ in range(20):
                n=4*p+7;x=rng.uniform(-B,B,n);y=x.copy();i=int(rng.integers(n));y[i]=rng.uniform(-B,B)
                ratio=np.linalg.norm(mom(x)-mom(y))/R;max_ratio=max(max_ratio,ratio);assert ratio<=1+1e-11;checks+=1
            x=np.full(4*p+7,B);y=x.copy();y[2*p+1]=-B
            ratio=np.linalg.norm(mom(x)-mom(y))/R;max_contact=max(max_contact,abs(ratio-1));assert abs(ratio-1)<1e-11
            # Triangle bound for source variable-window add/remove is attained
            # on a constant sequence: one deleted interior slot destroys p+1
            # identical normalized moments (all norms saturated, trace deficit zero).
            atom=mom(np.full(p+1,B)); assert np.isclose(np.linalg.norm(atom),base)
print('geometry checks',checks,'max ratio',max_ratio,'max contact error',max_contact)

# Compare exact same source statistic and decoder with two calibrations.
# Synthetic complete public calendar, scalar raw bound 1, no window clipping
# needed at source feature radius sqrt(p), target radius 1. One replacement
# (source symmetric distance 2). No use of public count to enhance either arm.
rng=np.random.default_rng(291159)
for p in [1,4,8]:
    mom,dec,R,base,C,A=codec(p,1.,True);Rsrc=2*(p+1)*base
    print('order',p,'source radius',Rsrc,'direct radius',R,'variance ratio',(R/Rsrc)**2,flush=True)
    phi=np.zeros(p);phi[0]=.55
    if p>1:phi[-1]=.18
    theta=np.r_[phi,.08];reps=40
    for n in [256,2048]:
        for rho in [.25,2.]:
            errors=[]
            for _ in range(reps):
                x=np.zeros(n+1024+200)
                for t in range(p,len(x)):
                    x[t]=np.clip(.08+phi@x[t-p:t][::-1]+rng.normal(0,.2),-1,1)
                train=x[200:200+n];test=x[200+n:];v=mom(train);G,c=dec(v);oracle=np.linalg.solve(G,c)
                z=rng.normal(size=len(v));sd1=Rsrc/np.sqrt(2*rho);sd2=R/np.sqrt(2*rho)
                fits=[solve(v+sd*z,dec,sd,p,1.,True) for sd in [sd1,sd2]]
                V=np.lib.stride_tricks.sliding_window_view(test,p+1);X=np.c_[V[:,:p][:,::-1],np.ones(len(V))];y=V[:,-1]
                errors.append([[np.sum((b-oracle)**2),np.mean((X@(b-oracle))**2),np.mean((X@b-y)**2),np.sum((b-theta)**2)] for b in fits]+[[0,0,np.mean((X@oracle-y)**2),np.sum((oracle-theta)**2)]])
            E=np.array(errors);diff=E[:,1]-E[:,0];print('FIT',p,n,rho,'means',E.mean(axis=0).tolist(),'paired',diff.mean(axis=0).tolist(),'SE',(diff.std(axis=0,ddof=1)/np.sqrt(reps)).tolist(),flush=True)

# Vector extension: same selected source encoding, evaluate its squared norm
# directly in block form (including the trace/count contrast).
rng=np.random.default_rng(291160); max_vector_ratio=0.; nchecks=0
for p in [1,4,8,16]:
    for q in [2,5,12]:
        for B in [.2,1.,3.]:
            a=p*B*B; g=(a/(a+1))**2; sx=2*a/(a+1)**2; b=a/(a+1); sy=1/(a+1)
            A=4*g*(p-1)/p+sx+4*b+sy; C=g/p+g+sx+b
            t=min(4.,(A+4*C)/(2*C)); R2=t*(A+C*(4-t))
            def stats(z):
                X=np.lib.stride_tricks.sliding_window_view(z,p+1,axis=0).transpose(0,2,1)
                y=X[:,-1,:]/B; X=X[:,:p,:][:,::-1,:].reshape(len(y),p*q)/(np.sqrt(p)*B)
                return X.T@X,X.T@y,X.sum(axis=0),y.sum(axis=0)
            for _ in range(10):
                z=rng.normal(size=(4*p+7,q));z*=B/np.maximum(1.,np.linalg.norm(z,axis=1,keepdims=True));v=z.copy();j=int(rng.integers(len(z)));x=rng.normal(size=q);v[j]=B*x/max(1.,np.linalg.norm(x));G,K,S,T=[x-y for x,y in zip(stats(z),stats(v))]
                actual=g*np.sum(G*G)+b*np.sum(K*K)+sx*(S@S)+sy*(T@T)+(g+sx+b)*np.trace(G)**2
                max_vector_ratio=max(max_vector_ratio,np.sqrt(actual/R2));assert actual<=R2+1e-10;nchecks+=1
print('vector geometry checks',nchecks,'max radius ratio',max_vector_ratio)
