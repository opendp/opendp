"""Research exact integer 19-coordinate Stage B accumulation; not a sampler."""
import math
from fractions import Fraction
import numpy as np

T=8; N=8; LCM=840; B=1024; K=20
BASE=np.array([[[1,0],[0,0]],[[0,1],[1,0]],[[0,0],[0,1]]],dtype=object)
M=[1,2,1]; IX=[(i,j) for i in range(3) for j in range(i,3)]
# Raw integer coordinate order P,W(6),q(3),C(6),a(3).
DEN=[1]+[T*B,T*B**2]*3+[B**2]*3+[256*B**4*LCM]*6+[16*B**4*LCM]*3
F2=[Fraction(1)]+[Fraction(1,18),Fraction(1,9)]*3+[Fraction(1,3)]*3
F2 += [Fraction(4*(1 if i==j else 2),25*M[i]*M[j]) for i,j in IX]
F2 += [Fraction(4*m,25) for m in M]
FAC=[math.isqrt((f.numerator << (2*K))//f.denominator) for f in F2]
COMMON=math.lcm(*DEN)*(1<<K)


def trace(x): return sum(x[i,i] for i in range(len(x)))


def quant(ell,z):
    k=np.array([int(x*B) for x in ell],dtype=object); j=np.array([int(x*B) for x in z],dtype=object)
    assert all(abs(x)<=B for x in k) and sum(x*x for x in j)<=B*B
    return k,j


def group(rows):
    n=len(rows); out=[n]+[0]*18
    if not n: return out
    assert n<=N
    H=np.zeros((2,2),dtype=object); v=np.zeros(2,dtype=object); A=np.zeros((2,2),dtype=object); C=[0]*6
    for k,j in rows:
        D=np.column_stack((np.full(T,B,dtype=object),k)); h=D.T@D; u=D.T@j
        for i,(a,b) in enumerate(IX):
            C[i]+=trace(BASE[a]@h@BASE[b]@H)+trace(BASE[a]@H@BASE[b]@h)
        A+=np.outer(v,u)+np.outer(u,v); H+=h; v+=u
        for l in range(3):
            out[1+2*l]+=sum(k[:T-l]+k[l:]); out[2+2*l]+=sum(k[:T-l]*k[l:]); out[7+l]+=sum(j[:T-l]*j[l:])
    out[10:16]=[x*(LCM//n) for x in C]; out[16:]=[A[0,0]*(LCM//n),A[0,1]*(LCM//n),A[1,1]*(LCM//n)]
    return out


def enc(raw):
    return [x*f*(COMMON//((1<<K)*d)) for x,f,d in zip(raw,FAC,DEN)]


def floats(rows):
    n=len(rows)
    if not n: return np.zeros(19)
    ell=np.array([k for k,j in rows],float)/B; z=np.array([j for k,j in rows],float)/B
    L=np.stack([np.ones_like(ell),ell],axis=-1)/4; H=L.transpose(0,2,1)@L; v=np.einsum('nti,nt->ni',L,z)
    S=np.array(BASE,float)/np.sqrt(M)[:,None,None]; C=np.zeros((3,3)); A=np.zeros((2,2))
    for i in range(n):
        for j in range(n):
            if i==j: continue
            C+=np.einsum('aij,jk,bkl,li->ab',S,H[i],S,H[j])/n; A+=np.outer(v[i],v[j])/n
    w=[x for l in range(3) for x in [np.sum(ell[:,:T-l]+ell[:,l:])/(np.sqrt(2)*T),np.sum(ell[:,:T-l]*ell[:,l:])/T]]
    q=[np.sum(z[:,:T-l]*z[:,l:]) for l in range(3)]
    return np.r_[n,np.array(w)/3,np.array(q)/np.sqrt(3),[C[i,j]*np.sqrt(1 if i==j else 2)/2.5 for i,j in IX],np.einsum('aij,ij->a',S,A)/2.5]


def main():
    rng=np.random.default_rng(291133); err=0.; ratio=0.; contraction=min(f/(1<<K)/math.sqrt(float(s)) for f,s in zip(FAC,F2))
    for _ in range(300):
        n=int(rng.integers(0,N)); rows=[]
        for j in range(n+1):
            z=rng.normal(size=T); z/=max(np.linalg.norm(z),1); rows.append(quant(rng.uniform(-1,1,T),z))
        raw=group(rows); old=group(rows[:-1]); c=enc(raw); b=enc(old)
        # Exact integer certificate: no floating-point in this assertion.
        assert sum((x-y)**2 for x,y in zip(c,b))<=5*COMMON**2
        ratio=max(ratio,math.sqrt(sum(((x-y)/COMMON)**2 for x,y in zip(c,b))/5))
        exact=np.array([x/d*math.sqrt(float(f)) for x,d,f in zip(raw,DEN,F2)])
        err=max(err,np.max(np.abs(exact-floats(rows))))
        assert np.allclose(exact,floats(rows),atol=1e-12)
        # Exact group invariance under reordering.
        assert raw==group(rows[::-1])
    assert all(f*f*s.denominator<=(1<<(2*K))*s.numerator for f,s in zip(FAC,F2))
    print('300 integer group insertion and reversal checks; max sampled change / bound',ratio)
    print('max direct floating comparison discrepancy',err,'min encoding contraction',contraction,'variance inflation upper',1/contraction**2)
    print('common denominator bit length',COMMON.bit_length())

if __name__=='__main__': main()
