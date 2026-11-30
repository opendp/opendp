"""Ideal-arithmetic diagnostic for irregular primary-domain mean encoding."""
import numpy as np

T = 8
# Private columns: time, within, time*within, between, time*between, response.
GROUPS = []
for i in range(6):
    for j in range(i, 6):
        if (i,j) in ((1,3),(2,3)):
            continue
        GROUPS.append(((i,j),(2,3)) if (i,j)==(1,4) else ((i,j),))
E = []
for group in GROUPS:
    M = np.zeros((6,6))
    for i,j in group:
        M[i,j] = M[j,i] = 1
    E.append(M/np.linalg.norm(M))
E = np.array(E)
KEEP = [0,2,3,4,5]
assert len(E)==19

def make(times,x,y,R):
    k=len(times); b=(times-3.5)/np.sqrt(5.25); w=x-x.mean(); a=x.mean()
    Z=np.column_stack((b,w,w*b,np.full(k,a),a*b,y))
    Z*=min(1,np.sqrt(R*R-k)/max(np.linalg.norm(Z),1e-300))
    return Z

def encode(Z,R,kmin):
    r2=R*R-kmin; k=len(Z); G=Z.T@Z/r2; d=np.trace(G)
    q=np.einsum('mij,ij->m',E,G); l=Z.sum(axis=0)[KEEP]/np.sqrt(T*r2)
    return np.r_[q,l,k/T-d]

def decode(m,R,kmin):
    r2=R*R-kmin; G=np.einsum('m,mij->ij',m[:19],E); mass=T*(m[-1]+np.trace(G)); l=np.zeros(6); l[KEEP]=m[19:24]
    A=np.zeros((7,7)); A[0,0]=mass; A[0,1:]=A[1:,0]=np.sqrt(T*r2)*l; A[1:,1:]=r2*G
    return A,mass

def radius2(R,kmin):
    k=np.arange(kmin,T+1); t=k/T; d=(R*R-k)/(R*R-kmin)
    return max(np.max(t*t),np.max(2*d*d-t*d+t*t))

def run():
    rng=np.random.default_rng(77118)
    assert np.allclose(E.reshape(19,-1)@E.reshape(19,-1).T,np.eye(19))
    for kmin in (1,4,8):
        for R in (2.5*np.sqrt(T),4*np.sqrt(T)):
            err=0.; maxnorm=0.; mass=0; agg=np.zeros(25); truth=np.zeros((7,7)); witness=0.
            for k in range(kmin,T+1):
                # All k admissible. Nonuniform sampled basis: do not apply regular zeros.
                for _ in range(200):
                    times=np.sort(rng.choice(T,k,replace=False))+rng.uniform(-.2,.2,k)
                    x=rng.normal(size=k)*np.exp(rng.uniform(-2,2))+rng.normal(); y=rng.normal(size=k)*np.exp(rng.uniform(-2,2))
                    Z=make(times,x,y,R); m=encode(Z,R,kmin); A=np.column_stack((np.ones(k),Z)); D,n=decode(m,R,kmin)
                    err=max(err,np.max(np.abs(D-A.T@A)),abs(n-k)); maxnorm=max(maxnorm,m@m); assert m@m<=radius2(R,kmin)+1e-12
                    assert np.linalg.norm(A)**2<=R*R+1e-10
                    agg+=m; truth+=A.T@A; mass+=k
                # Actual clipping-image limiting contact for this k.
                times=np.arange(k,dtype=float); Z=make(times,np.zeros(k),1e10*np.ones(k),R); m=encode(Z,R,kmin); witness=max(witness,m@m)
            D,n=decode(agg,R,kmin); aggregate=max(np.max(np.abs(D-truth)),abs(n-mass)); assert err<1e-10 and aggregate<1e-8 and abs(witness-radius2(R,kmin))<1e-10
            print(kmin,round(R,5),'radius2',radius2(R,kmin),'contact',witness,'sample_max',maxnorm,'single',err,'aggregate',aggregate,'mass',mass)
    # Deterministic irregular witness: nonzero time/intercept cross, unequal between energies.
    times=np.array([0.,1.1,3.2,6.]); x=np.array([0.,1.,2.,3.]); y=np.zeros(4); Z=make(times,x,y,4*np.sqrt(T)); A=np.column_stack((np.ones(4),Z)); G=A.T@A
    print('irregular witness',G[0,1],G[4,4],G[5,5],G[1,4]); assert abs(G[0,1])>0.1 and abs(G[4,4]-G[5,5])>0.1 and abs(G[1,4])>0.1

if __name__=='__main__':run()
