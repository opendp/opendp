import numpy as np
from scipy.optimize import nnls

rng = np.random.default_rng(291156)
p, d = 3, 4
units = np.array([np.sqrt(2.)]*p + [1.])
truth = np.array([.35,-.2,.1])
sigma = .2
axis = np.r_[0.,np.geomspace(.015625,16.,16)]
rat = np.array([(a,b) for a in axis for b in axis]); a,b = rat.T

def svec(A):
    i,j=np.triu_indices(A.shape[-1]); return A[...,i,j]*np.where(i==j,1.,np.sqrt(2.))

def unsvec(x,d):
    i,j=np.triu_indices(d); A=np.zeros(x.shape[:-1]+(d,d)); A[...,i,j]=x/np.where(i==j,1.,np.sqrt(2.)); A[...,j,i]=A[...,i,j]; return A

def symbasis(d): return unsvec(np.eye(d*(d+1)//2),d)

def psd(A):
    e,U=np.linalg.eigh(A); return (U*np.maximum(e,0.)[...,None,:])@np.swapaxes(U,-1,-2)

def ball(shape):
    x=rng.normal(size=shape); return x/np.maximum(1.,np.linalg.norm(x,axis=-1,keepdims=True))

def floor(sd): return sd*2*min(np.sqrt(2*p)+np.sqrt(-2*np.log(.05)),np.sqrt((p+1)*np.log(p/.05)))

def solve(G,fl):
    e,U=np.linalg.eigh(G[...,:p,:p]); return np.einsum('...ij,...j->...i',U,np.einsum('...ji,...j->...i',U,G[...,:p,p])/np.maximum(e,fl))

def root_basis(m,n):
    r=len(m); i,j=np.triu_indices(r,1); C=np.zeros((len(i),r)); z=np.sqrt(2*n[i]*n[j])/(m[i]-m[j]); C[np.arange(len(i)),i]=z; C[np.arange(len(i)),j]=-z
    U=np.linalg.qr(C[:,:-1],mode='reduced')[0] if r>1 else np.zeros((0,0)); H=np.zeros((2*r-1,r,r)); H[np.arange(r),np.arange(r),np.arange(r)]=1.;H[r:,i,j]=U.T/np.sqrt(2.);H[r:,j,i]=U.T/np.sqrt(2.);return H

class Encoder:
    # orthonormal coordinate blocks; trace functionals need not be unit.
    def __init__(self, blocks):
        self.blocks=blocks; self.size=1+sum(len(x[0]) for x in blocks)
        V=np.zeros((len(blocks)+2,self.size)); V[0,0]=2.; pos=1
        for j,(tx,ty) in enumerate(blocks):
            sl=slice(pos,pos+len(tx)); V[0,sl]=-tx-ty; V[j+1,sl]=tx-ty; V[-1,sl]=tx-ty;pos+=len(tx)
        self.F=np.linalg.cholesky(np.eye(self.size)+V.T@V).T
    def noise(self,sd): return sd*np.linalg.solve(self.F,rng.normal(size=self.size))
    def check(self,atoms):
        v=np.c_[np.ones(len(atoms)),atoms]; r=np.max(np.sum((v@self.F.T)**2,axis=1));assert r<=5+1e-10;return r

def block_trace(B): return np.trace(B[...,:p,:p],axis1=-2,axis2=-1),np.trace(B[...,p:,p:],axis1=-2,axis2=-1)
B=symbasis(d); tr=block_trace(B); D=len(B)

class Shape:
    def __init__(self,sizes):
        self.sizes=np.asarray(sizes); self.n=sum(sizes); self.k=len(sizes);self.grp=np.repeat(np.arange(self.k),sizes); self.mem=np.eye(self.k)[self.grp]; self.DD=self.mem@self.mem.T
        P=(self.mem/self.sizes)@self.mem.T; H=np.ones((self.n,self.n))/self.n
        self.P=np.array([np.eye(self.n)-P,P-H,H]); self.mult=np.array([self.n-self.k,self.k-1,1.]);
        self.L=np.array([[np.trace(Pj@K) for K in [np.eye(self.n),self.DD,np.ones((self.n,self.n))]] for Pj in self.P])/self.n
        self.M=Encoder([tr]*3)
        self.m,ki=np.unique(sizes,return_counts=True);self.r=len(self.m);self.ns=self.m*ki;self.ki=ki
        self.Y=np.array([np.isin(self.grp,np.flatnonzero(self.sizes==m))/np.sqrt(n) for m,n in zip(self.m,self.ns)])
        self.H=root_basis(self.m,self.ns); self.O=[self.P[0]]; self.om=[0]
        for m,k in zip(self.m,ki):
            if k>1:
                ids=np.flatnonzero(self.sizes==m); C=self.mem[:,ids]; E=C@C.T/m; w=C.sum(axis=1); self.O.append(E-np.outer(w,w)/(m*k)); self.om.append(m)
        self.O=np.array(self.O);self.om=np.array(self.om);self.o=len(self.O)
        self.K=np.linalg.inv(np.eye(self.r)[None,:,:]*(1+a[:,None,None]*self.m[None,:,None])+b[:,None,None]*np.outer(np.sqrt(self.ns),np.sqrt(self.ns)))
        self.coeff=1/(1+a[:,None]*self.om);self.logdet=np.log1p(a[:,None]*self.m)@ki+np.log1p(b*(1/(1+a[:,None]*self.m)@self.ns))
        # root scalar trace vectors in isometric quotient: diagonal H blocks only
        tx=np.tile(tr[0],(len(self.H),1));ty=np.tile(tr[1],(len(self.H),1));tx[self.r:]=0;ty[self.r:]=0
        self.E=Encoder([tr]*self.o+[(tx.ravel(),ty.ravel())]); self.rootbasis=np.array([np.kron(h,e) for h in self.H for e in B]);self.runit=np.tile(units,self.r)
        assert np.allclose(self.L[:,0],self.mult/self.n)
        assert np.linalg.matrix_rank(self.L)==3
        # Verify retained likelihood identity on fixed shape.
        Kfull=np.linalg.inv(np.eye(self.n)[None]+a[:,None,None]*self.DD+b[:,None,None]*np.ones((self.n,self.n)))
        recon=np.einsum('go,oij->gij',self.coeff,self.O)+np.einsum('ri,grs,sj->gij',self.Y,self.K,self.Y)
        assert np.max(np.abs(Kfull-recon))<1e-10
    def moments(self,Z):
        M=np.einsum('gni,knm,gmj->gkij',Z,self.P,Z,optimize=True)/self.n
        O=np.einsum('gni,knm,gmj->gkij',Z,self.O,Z,optimize=True)/self.n
        Y=np.einsum('rn,gnd->grd',self.Y,Z); T=np.einsum('gri,hrs,gsj->ghij',Y,self.H,Y,optimize=True)/self.n
        m=svec(M).reshape(len(Z),-1); e=np.c_[svec(O).reshape(len(Z),-1),svec(T).reshape(len(Z),-1)]
        return m,e
    def fit_mom(self,v,fl,repair=True):
        count=max(1.,v[0]); A=unsvec(v[1:].reshape(3,D),d)*units[:,None]*units[None,:]
        if repair:A=psd(A)
        theta=solve(A.sum(axis=0),fl)
        # Three fixed public alternating moment updates on already-private data.
        # Match exact expectations of residual quadratic forms, not a surrogate likelihood.
        for _ in range(3):
            r=np.r_[-theta,1.]; q=np.einsum('i,kij,j->k',r,A,r)/count
            var=nnls(self.L,q)[0]; avg=self.L@var/(self.mult/self.n)
            ref=max(np.min(avg),1e-8); weights=np.maximum(1/256,ref/np.maximum(avg,ref))
            theta=solve(np.einsum('k,kij->ij',weights,A),fl)
        r=np.r_[-theta,1.]; var=nnls(self.L,np.einsum('i,kij,j->k',r,A,r)/count)[0]
        return np.r_[theta,var]
    def fit_exact(self,v,fl,repair=True):
        count=max(1.,v[0]);O=unsvec(v[1:1+self.o*D].reshape(self.o,D),d)*units[:,None]*units[None,:];T=v[1+self.o*D:]
        root=np.einsum('h,hij->ij',T,self.rootbasis)*self.runit[:,None]*self.runit[None,:]
        if repair: O=psd(O);root=psd(root)
        # PSD lift of signed quotient. Projection back is implicit: contraction
        # only uses K in retained span. No claim that lift is a raw Gram.
        G=np.einsum('go,oij->gij',self.coeff,O)+np.einsum('grs,risj->gij',self.K,root.reshape(self.r,d,self.r,d))
        theta=solve(G,fl);r=np.c_[-theta,np.ones(len(rat))];s=np.maximum(np.finfo(float).eps,np.einsum('gi,gij,gj->g',r,G,r)/count)
        obj=self.n*np.log(s)+self.logdet;i=np.argmin(obj);return np.r_[theta[i],s[i],s[i]*rat[i]]

# Exact source balanced single-intercept decoder check, physical PSD repair.
def source_check():
    sh=Shape([4]*6); sd=np.sqrt(5/2); fl=floor(sd)
    # if subgroup variance publicly absent, merge two contrast modes BEFORE encoding
    # and use the original source 2-mode grid and precision factor.
    enc=Encoder([tr,tr]); grid=np.geomspace(1.,256.,65); maxerr=0.
    for _ in range(100):
        Z=np.concatenate([ball((12,24,2)),np.ones((12,24,1)),rng.uniform(-1,1,(12,24,1))],axis=-1)/units
        v=np.einsum('gni,knm,gmj->gkij',Z,np.array([np.eye(24)-sh.P[2],sh.P[2]]),Z,optimize=True)/24
        q=np.r_[12.,svec(v.sum(axis=0)).ravel()]+enc.noise(sd)
        c=max(1.,q[0]); W,H=psd(unsvec(q[1:].reshape(2,D),d)*units[:,None]*units[None,:]); G=W+H/grid[:,None,None]; beta=solve(G,fl);r=np.c_[-beta,np.ones(len(grid))];s=np.maximum(np.finfo(float).eps,np.einsum('gi,gij,gj->g',r,G,r)/c);i=np.argmin(c*(24*np.log(s)+np.log(grid)));out=np.r_[beta[i],s[i],s[i]*(grid[i]-1)/24]
        vals=[]
        for ratio in grid:
            A=W+H/ratio;e,U=np.linalg.eigh(A[:-1,:-1]);t=U@((U.T@A[:-1,-1])/np.maximum(e,fl));v0=np.r_[-t,1.];s0=max(np.finfo(float).eps,float(v0@A@v0)/c);vals.append((c*(24*np.log(s0)+np.log(ratio)),np.r_[t,s0,s0*(ratio-1)/24]))
        expected=min(vals,key=lambda x:x[0])[1];maxerr=max(maxerr,np.max(abs(expected-out)));assert np.allclose(out,expected,atol=1e-10)
    print('100 balanced one-level source decoder checks, max error',maxerr,flush=True)
source_check()

# Balanced nested same modes, same release law; unbalanced distinct releases.
for sizes in [[4]*6,[2,2,4,4,6,6]]:
    sh=Shape(sizes); print('shape',sizes,'exact',sh.E.size,'mom',sh.M.size,'moment design',sh.L.tolist(),flush=True)
    maxatom=0.
    for ng in [64,512]:
        for rho in [.25,2.]:
            for tau,gamma in [(0.,0.),(.15,.2)]:
                rows=[];sd=np.sqrt(5/(2*rho));fl=floor(sd); reps=30
                for rep in range(reps):
                    X=np.concatenate([ball((ng,sh.n,2)),np.ones((ng,sh.n,1))],axis=-1)
                    y=np.clip(X@truth+rng.normal(0,sigma,(ng,sh.n))+rng.normal(0,tau,(ng,sh.k))[:,sh.grp]+rng.normal(0,gamma,(ng,1)),-1,1)
                    Z=np.concatenate([X,y[...,None]],axis=-1)/units; M,E=sh.moments(Z)
                    maxatom=max(maxatom,sh.M.check(M),sh.E.check(E)); m=np.r_[ng,M.sum(axis=0)];e=np.r_[ng,E.sum(axis=0)]
                    if sh.r==1:
                        assert np.allclose(m,e,atol=1e-10);assert np.allclose(sh.M.F,sh.E.F);noise=sh.M.noise(sd);mn=m+noise;en=e+noise
                    else:mn=m+sh.M.noise(sd);en=e+sh.E.noise(sd)
                    oracle=sh.fit_exact(e,1e-12,False);mo=sh.fit_mom(m,1e-12,False); pe=sh.fit_exact(en,fl);pm=sh.fit_mom(mn,fl)
                    xt=np.c_[ball((256,2)),np.ones(256)];tar=np.array([sigma**2,tau**2,gamma**2])
                    rows.append([[np.sum((v[:p]-oracle[:p])**2),np.mean((xt@(v[:p]-truth))**2),*((v[p:]-tar)**2)] for v in [pe,pm,mo,oracle]])
                A=np.array(rows); dif=A[:,1]-A[:,0]; print('FIT',sh.r,ng,rho,tau,gamma,'means',A.mean(axis=0).tolist(),'diff',dif.mean(axis=0).tolist(),'SE',(dif.std(axis=0,ddof=1)/np.sqrt(reps)).tolist(),flush=True)
    print('maximum sampled encoded atom squared',maxatom,flush=True)

# General shape-only moment design: no private size histogram is needed.
# Independent RNG preserves all reported comparison draws above.
rg=np.random.default_rng(291157); max_design=max_shape_norm=0.
for _ in range(300):
    sizes=rg.integers(1,10,size=int(rg.integers(1,10))); n=sizes.sum(); k=len(sizes)
    E=np.eye(k)[np.repeat(np.arange(k),sizes)]; P=(E/sizes)@E.T; H=np.ones((n,n))/n
    projectors=[np.eye(n)-P,P-H,H]; kernels=[np.eye(n),E@E.T,np.ones((n,n))]
    actual=np.array([[np.trace(A@B)/n for B in kernels] for A in projectors]); c=np.sum(sizes**2)/n**2
    ranks=np.array([(n-k)/n,(k-1)/n,1/n]); energies=np.array([1-c,c]); expected=np.c_[ranks,[0.,*energies],[0.,0.,1.]]
    max_design=max(max_design,np.max(abs(actual-expected))); assert np.allclose(actual,expected,atol=1e-12)
    norm=np.sum((ranks-1/3)**2)+np.sum((energies-.5)**2); max_shape_norm=max(max_shape_norm,norm);assert norm<=7/6+1e-12
print('300 arbitrary shape design checks',max_design,'max extra shape squared norm',max_shape_norm)
# PSD clipping is not equivariant under unequal feature/target units.
A=np.array([[1.,2.],[2.,1.]]); u=np.array([np.sqrt(2.),1.]); x=psd(A*u[:,None]*u[None,:]); y=psd(A)*u[:,None]*u[None,:]
print('repair order counterexample Frobenius discrepancy',np.linalg.norm(x-y)); assert not np.allclose(x,y)
