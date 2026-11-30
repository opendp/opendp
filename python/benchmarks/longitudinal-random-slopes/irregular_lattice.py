"""Exact integer accumulation for algebra's combined irregular matrix workload.
Research diagnostic only; no noise sampler or real-feature conversion certificate.
"""
import math
from fractions import Fraction as F
import numpy as np

T=N=8; B=1024; A=1024; K=20; L=840
GRIDS=([600,1000,1400],[1400,2000,4000,7400]) # millitime units
G=sum(map(len,GRIDS)); PAIRS=[(i,j) for i in range(3) for j in range(i,3)]
M=[1,2,1]; DPSD2=F(29,8); DN2=F(25,4)
DEN=[1,B**2*L,B*L,B**2*L]+[2*B**2*L]*4+[A*L]*G+[16*B**4*L]*3+[256*B**4*L]*6
F2=[F(1),F(1),F(1,2),F(1,2),F(1),F(1),F(1,4),F(1,4)]+[F(1)]*G
F2 += [F(m)/DN2 for m in M]+[F(M[i]*M[j]*(1 if i==j else 2))/DPSD2 for i,j in PAIRS]
FAC=[math.isqrt((f.numerator << (2*K))//f.denominator) for f in F2]
Q=math.lcm(*DEN)*(1<<K)

def hats(d):
    c=int(d>GRIDS[0][-1]); grid=GRIDS[c]; off=0 if not c else len(GRIDS[0])
    assert grid[0]<=d<=grid[-1]
    k=next(i for i in range(len(grid)-1) if d<=grid[i+1])
    num=A*(d-grid[k]); den=grid[k+1]-grid[k]
    r=(2*num+den)//(2*den) # nearest, ties upward
    h=[0]*G; h[off+k]=A-r; h[off+k+1]=r
    assert min(h)>=0 and sum(h)==A
    return c,h

def atom(row):
    k,j,gaps=row; m=len(j); assert 1<=m<=T and len(k)==m and len(gaps)==m-1
    assert max(map(abs,k))<=B and sum(x*x for x in j)<=B*B
    u=[B*sum(j),sum(x*y for x,y in zip(k,j))]
    h=[m*B*B,B*sum(k),sum(x*x for x in k)]
    local=[1,sum(x*x for x in j)*(L//m),sum(k)*(L//m),sum(x*x for x in k)*(L//m)]+[0]*(4+G)
    for i,d in enumerate(gaps):
        c,w=hats(d); l=L//(m-1)
        local[4+c]+=(j[i+1]-j[i])**2*l
        local[6+c]+=(k[i+1]-k[i])**2*l
        for q,x in enumerate(w): local[8+q]+=x*l
    return local,u,h

def group(rows):
    n=len(rows); assert n<=N
    out=[0]*(8+G); U=[0,0]; H=[0,0,0]; a=[0]*3; p=[0]*6
    for row in rows:
        local,u,h=atom(row)
        out=[x+y for x,y in zip(out,local)]
        for t,(i,j) in enumerate([(0,0),(0,1),(1,1)]): a[t]+=U[i]*u[j]+u[i]*U[j]
        for t,(i,j) in enumerate(PAIRS): p[t]+=H[i]*h[j]+h[i]*H[j]
        U=[x+y for x,y in zip(U,u)]; H=[x+y for x,y in zip(H,h)]
    return out+[x*(L//n) if n else 0 for x in a+p]

def direct(rows):
    n=len(rows); out=[F(0)]*len(DEN)
    if not n: return out
    vv=[]; hh=[]
    for k,j,gaps in rows:
        m=len(j); ell=[F(x,B) for x in k]; z=[F(x,B) for x in j]
        out[0]+=1; out[1]+=sum(x*x for x in z)/m; out[2]+=sum(ell)/m; out[3]+=sum(x*x for x in ell)/m
        vv.append([sum(z)/4,sum(x*y for x,y in zip(ell,z))/4])
        hh.append([F(m,16),sum(ell)/16,sum(x*x for x in ell)/16])
        for i,d in enumerate(gaps):
            c,w=hats(d)
            out[4+c]+=(z[i+1]-z[i])**2/(2*(m-1))
            out[6+c]+=(ell[i+1]-ell[i])**2/(2*(m-1))
            for t,x in enumerate(w): out[8+t]+=F(x,A*(m-1))
    for i in range(n):
        for j in range(n):
            if i==j: continue
            for t,(a,b) in enumerate([(0,0),(0,1),(1,1)]): out[8+G+t]+=vv[i][a]*vv[j][b]/n
            for t,(a,b) in enumerate(PAIRS): out[11+G+t]+=hh[i][a]*hh[j][b]/n
    return out

def encode(raw):
    return [x*f*(Q//((1<<K)*d)) for x,f,d in zip(raw,FAC,DEN)]

def main():
    rng=np.random.default_rng(291140); maxratio=0.; maxhat=F(0); counts=set(); shapes=set()
    for _ in range(300):
        n=int(rng.integers(1,N+1)); rows=[]; counts.add(n)
        for i in range(n):
            m=int(rng.integers(1,T+1)); shapes.add(m); z=rng.normal(size=m); z/=max(1,np.linalg.norm(z))
            k=[int(x) for x in rng.integers(-B,B+1,m)]; j=[int(x*B) for x in z]
            gaps=[int(x) for x in rng.integers(600,7401,m-1)]; rows.append((k,j,gaps))
            for d in gaps:
                c,h=hats(d); grid=GRIDS[c]; off=0 if not c else len(GRIDS[0]); t=next(i for i in range(len(grid)-1) if d<=grid[i+1]); exact=F(d-grid[t],grid[t+1]-grid[t]); err=abs(F(h[off+t+1],A)-exact)
                assert err<=F(1,2*A); maxhat=max(maxhat,err)
        new=group(rows); old=group(rows[:-1]); assert new==group(rows[::-1]); assert [F(x,d) for x,d in zip(new,DEN)]==direct(rows)
        diff=[a-b for a,b in zip(encode(new),encode(old))]; ss=sum(x*x for x in diff); assert ss<=8*Q*Q
        maxratio=max(maxratio,math.sqrt(ss/(8*Q*Q)))
    assert all(f>0 and f*f*s.denominator<=(1<<(2*K))*s.numerator for f,s in zip(FAC,F2))
    inflation=max(s*2**(2*K)/f**2 for f,s in zip(FAC,F2))
    for d in [600,1000,1400,1401,2000,4000,7400]: hats(d)
    print('300 exact insertion, reversal and explicit pair checks; max sampled radius ratio',maxratio)
    print('visit counts',sorted(shapes),'occupancies',sorted(counts),'max hat error',float(maxhat))
    print('coordinates',len(DEN),'denominator bit length',Q.bit_length(),'max variance inflation',float(inflation))

if __name__=='__main__': main()
