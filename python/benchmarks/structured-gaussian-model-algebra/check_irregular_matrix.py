import numpy as np
from scipy.optimize import brentq
rng=np.random.default_rng(291137)
T=8; N=8; cutoff=1.0; lower=.2; upper=3.; rate_lo=.1; rate_hi=2.

def hat(g,grid):
    x=np.clip(np.searchsorted(grid,g,side='right')-1,0,len(grid)-2)
    a=(g-grid[x])/(grid[x+1]-grid[x]); h=np.zeros(len(grid)); h[x]=1-a; h[x+1]=a; return h

def svec(a): return np.array([a[0,0],a[1,1],np.sqrt(2)*a[0,1]])
E=np.array([[[1.,0],[0,0]],[[0.,0],[0,1]],[[0,1/np.sqrt(2)],[1/np.sqrt(2),0]]])
def person():
    m=int(rng.integers(1,T+1)); gaps=rng.choice([0,1],size=m-1); gaps=np.where(gaps==0,rng.uniform(.2,.8,m-1),rng.uniform(1.2,3,m-1)); t=np.r_[0,np.cumsum(gaps)]
    ell=np.tanh(rng.normal(size=m)); D=np.c_[np.ones(m),ell]; L=D/np.sqrt(2*T)
    z=rng.normal(size=m);z/=max(1.,np.linalg.norm(z));return t,ell,L,z

def group_stats(ps):
    if len(ps)==0:return np.zeros(3),np.zeros((3,3))
    H=[p[2].T@p[2] for p in ps]; v=[p[2].T@p[3] for p in ps]; a=np.zeros((2,2));C=np.zeros((3,3))
    for i in range(len(ps)):
        for j in range(len(ps)):
            if i==j:continue
            a+=np.outer(v[i],v[j]);C+=np.einsum('iab,bc,jcd,da->ij',E,H[i],E,H[j])
    return svec((a+a.T)/(2*len(ps))),C/len(ps)

def local(p,grids):
    t,ell,L,z=p;m=len(t); h=np.zeros(sum(map(len,grids)));q=np.zeros(2);w=np.zeros(2)
    for j,g in enumerate(np.diff(t)):
        c=int(g>cutoff);k=0 if c==0 else len(grids[0]); h[k:k+len(grids[c])]+=hat(g,grids[c])/(m-1);q[c]+=(z[j+1]-z[j])**2/(2*(m-1));w[c]+=(ell[j+1]-ell[j])**2/(2*(m-1))
    return np.r_[1.,np.mean(z*z),np.mean(ell),np.mean(ell*ell),q,w,h]

def query(groups,grids):
    q=sum((local(p,grids) for group in groups for p in group),np.zeros(8+sum(map(len,grids))))
    a=sum((group_stats(g)[0] for g in groups),np.zeros(3));C=sum((group_stats(g)[1] for g in groups),np.zeros((3,3)))
    # Full matrix flattening is Frobenius-isometric, though redundant.
    d=3-4/N; dps=np.sqrt(4*(N-1)**2+(N-2)**2)/N
    return np.r_[q[:2],q[2:4]/np.sqrt(2),q[4:6],q[6:8]/2,q[8:],a/d,C.ravel()/dps]

grids=[np.linspace(.2,1,9),np.linspace(1,3,21)]
maxratio=0.
for _ in range(300):
    groups=[[person() for _ in range(int(rng.integers(0,N)))] for j in range(3)];g=int(rng.integers(3)); old=query(groups,grids); groups[g].append(person());new=query(groups,grids)
    ratio=np.linalg.norm(new-old)/np.sqrt(8);maxratio=max(maxratio,ratio);assert ratio<=1+1e-12
print('adjacent checks',300,'max radius ratio',maxratio)
# Conditional expectations, not noisy estimator simulations.
max_ident=0.;max_moment_error=0.;max_ratio_err=0.; min_eig=np.inf; ncases=80
for trial in range(ncases):
    groups=[[person() for _ in range(int(rng.integers(2,N+1)))] for j in range(8)]
    rate=rng.uniform(.2,1.8);s=rng.uniform(.5,1.5);vi=rng.uniform(.05,1.);B=rng.normal(size=(2,2));G=B@B.T/4
    P=0; q0=0.;w0=np.zeros(2);q=np.zeros(2);w=np.zeros(2);hh=np.zeros(sum(map(len,grids))); gaps=[[],[]];weights=[[],[]];C=np.zeros((3,3));a=np.zeros(3)
    for group in groups:
        H=[p[2].T@p[2] for p in group]
        for i in range(len(group)):
            for j in range(len(group)):
                if i!=j:
                    C+=np.einsum('iab,bc,jcd,da->ij',E,H[i],E,H[j])/len(group)
                    v=H[i]@G@H[j];a+=2*T*svec((v+v.T)/2)/len(group)
        for t,l,L,z in group:
            m=len(t);D=np.c_[np.ones(m),l];V=s*np.exp(-rate*np.abs(t[:,None]-t[None,:]))+vi+D@G@D.T
            P+=1;q0+=np.trace(V)/m;w0+=np.array([np.mean(l),np.mean(l*l)])
            for j,g in enumerate(np.diff(t)):
                c=int(g>cutoff);k=0 if c==0 else len(grids[0]);wt=1/(m-1);gaps[c].append(g);weights[c].append(wt);hh[k:k+len(grids[c])]+=wt*hat(g,grids[c]);q[c]+=wt*(V[j,j]+V[j+1,j+1]-2*V[j,j+1])/2;w[c]+=wt*(l[j+1]-l[j])**2/2
    lam=np.linalg.solve(2*T*C,a);Ghat=sum(x*e for x,e in zip(lam,E));min_eig=min(min_eig,np.linalg.eigvalsh(C)[0]);assert np.allclose(Ghat,G)
    def F(x):return np.array([np.dot(wt,-np.expm1(-x*np.array(g))) for wt,g in zip(weights,gaps)])
    corrected=q-w*Ghat[1,1];target=corrected[0]/corrected[1]
    recovered=brentq(lambda x:F(x)[0]/F(x)[1]-target,rate_lo,rate_hi);shat=corrected[0]/F(recovered)[0];vhat=q0/P-shat-Ghat[0,0]-2*w0[0]/P*Ghat[0,1]-w0[1]/P*Ghat[1,1]
    max_ident=max(max_ident,np.max(np.abs([recovered-rate,shat-s,vhat-vi])));assert np.allclose([recovered,shat,vhat],[rate,s,vi])
    def Fhat(x):return np.array([hh[:len(grids[0])]@(-np.expm1(-x*grids[0])),hh[len(grids[0]):]@(-np.expm1(-x*grids[1]))])
    for x in np.linspace(rate_lo,rate_hi,19):
        exact=F(x);approx=Fhat(x);mass=np.array([sum(wt) for wt in weights]);bound=mass*x*x*.1**2/8
        max_moment_error=max(max_moment_error,np.max((exact-approx)/np.maximum(bound,1e-15)));assert np.all(exact-approx>=-1e-10) and np.all(exact-approx<=bound+1e-10)
    approxrate=brentq(lambda x:Fhat(x)[0]/Fhat(x)[1]-target,rate_lo,rate_hi);max_ratio_err=max(max_ratio_err,abs(approxrate-rate))
print('population cases',ncases,'max exact parameter error',max_ident,'min C eigenvalue',min_eig,'max interpolation/bound',max_moment_error,'max interpolated rate error',max_ratio_err)
