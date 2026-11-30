"""Exact path/bulk transition reduction; ideal arithmetic references."""
import math
from itertools import product
import numpy as np


def modes(paths):
    n, depth = paths.shape
    P = [np.eye(n)]
    for j in range(depth, -1, -1):
        A = np.all(paths[:, None, :j] == paths[None, :, :j], axis=2).astype(float)
        P.append(A / A.sum(axis=1)[:, None])
    P.append(np.zeros((n,n)))
    return -np.diff(P, axis=0)


def skeleton(old, path, b, floor):
    """Only path masses and ranks; no observation-space arrays."""
    n, depth = old.shape
    lcp = np.sum(np.cumprod(old == path, axis=1), axis=1)
    assert np.all(lcp < depth)
    labels = [l for l in range(depth) if np.any(lcp == l)]
    groups = [np.flatnonzero(lcp == l) for l in labels]
    groups.append(np.arange(n,n+b))
    labels.append(depth)
    masses = np.array([len(g) for g in groups], dtype=float)
    k = len(labels)
    active = np.ones(k,dtype=bool); active[-1] = False
    def small(new):
        present = np.ones(k,dtype=bool) if new else active
        out = [np.diag(present.astype(float))]
        for level in range(depth,-1,-1):
            joined = present & (np.array(labels) >= level)
            alone = present & ~joined
            A = np.diag(alone.astype(float))
            if joined.any():
                u = np.sqrt(masses)*joined
                A += np.outer(u,u)/(u@u)
            out.append(A)
        out.append(np.zeros((k,k)))
        return -np.diff(out,axis=0)
    den = max(n+b,floor); den0 = max(n,floor)
    K = small(True)/den-small(False)/den0
    ranks = []
    for i,g in enumerate(groups):
        if i==k-1:
            r = [b-1]+[0]*(depth+1)
        else:
            # All projection ranks on the zero-sum sector: number of
            # distinct prefix cells minus the sector constant direction.
            rp = [len(g)-1]
            for level in range(depth,-1,-1):
                rp.append(len(np.unique(old[g,:level],axis=0))-1)
            rp.append(0)
            r = (-np.diff(rp)).tolist()
        ranks.append(r)
    weights = np.full(k,1/den-1/den0); weights[-1]=1/den
    return groups,masses,K,np.array(ranks),weights


def dense_bulk(old, path, b, groups):
    """Reference only. Build observation-space bulk bases."""
    n=len(old); N=n+b
    new = np.vstack([old,np.tile(path,(b,1))]); P = modes(new)
    U=np.zeros((N,len(groups)))
    for j,g in enumerate(groups): U[g,j]=1/np.sqrt(len(g))
    bases=[]
    for j,g in enumerate(groups):
        E=np.zeros((N,N)); E[g,g]=1
        E-=np.outer(U[:,j],U[:,j]); bb=[]
        for A in P:
            eig,V=np.linalg.eigh(E@A@E); bb.append(V[:,eig>.5])
        bases.append(bb)
    return U,bases


def evaluate(K,weights,means,bulk):
    d=means.shape[-1]
    out=np.einsum('ia,kij,jb->kab',means,K,means)
    for weight,row in zip(weights,bulk):
        for j,B in enumerate(row): out[j]+=weight*B
    return out


def random_test():
    rng=np.random.default_rng(291184)
    worst=0.; count=0; max_path=0
    for depth in range(1,6):
        for trial in range(36):
            n=int(rng.integers(0,35)); b=int(rng.integers(1,7))
            old=rng.integers(0,4,(n,depth)); path=rng.integers(0,4,depth); path[-1]=5
            floor=int(rng.choice([1,8,16,32,64]))
            new=np.vstack([old,np.tile(path,(b,1))]); groups,masses,K,ranks,w=skeleton(old,path,b,floor)
            U,bases=dense_bulk(old,path,b,groups)
            reference=modes(new)/max(n+b,floor)
            if n:reference[:,:n,:n]-=modes(old)/max(n,floor)
            represented=np.einsum('ia,kab,jb->kij',U,K,U)
            for j,bb in enumerate(bases):
                for k,B in enumerate(bb):
                    assert B.shape[1]==ranks[j,k]
                    represented[k]+=w[j]*B@B.T
            err=np.max(abs(represented-reference));worst=max(worst,err)
            assert err<1e-12
            for d in [1,3,8]:
                Z=rng.normal(size=(n+b,d));means=U.T@Z
                bulk=[[(B.T@Z).T@(B.T@Z) for B in bb] for bb in bases]
                v=evaluate(K,w,means,bulk)
                expected=np.einsum('ia,kij,jb->kab',Z,reference,Z)
                np.testing.assert_allclose(v,expected,atol=1e-11)
                # Field-energy allocation is exact and includes literal intercept.
                for j,g in enumerate(groups):
                    np.testing.assert_allclose(np.linalg.norm(Z[g],axis=0)**2,
                        means[j]**2+sum(np.diag(B) for B in bulk[j]),atol=1e-10)
                count+=1
            max_path=max(max_path,len(groups))
    print('dense kernel checks',180,'moment checks',count,'max kernel error',worst,'max skeleton',max_path)


def rank_reduction_test():
    """Constructively reduce bulk PSD mode ranks preserving trace budgets.

    At fixed skeleton means and per-field energies, convex moment loss
    cannot decrease at both ends of a trace-preserving PSD perturbation.
    This is a diagnostic of the exact extreme-point theorem, not a solver.
    """
    rng=np.random.default_rng(291185); worst=0.; steps=0
    for trial in range(240):
        d=5; fields=[slice(0,3),slice(3,5)]; modes_n=4
        G=[]
        for _ in range(modes_n):
            X=rng.normal(size=(int(rng.integers(1,5)),d)); G.append(X.T@X)
        G=np.array(G); G/=np.linalg.norm(G)
        offset=rng.normal(size=G.shape);offset=(offset+offset.transpose(0,2,1))/2
        # Arbitrary cross-mode and cross-feature precision via linear image.
        L=rng.normal(size=(20,G.size)); coeff=rng.normal(size=(modes_n,1,1))
        score=lambda H:np.linalg.norm(L@((offset+coeff*H).ravel()))**2
        energy=lambda H:np.array([np.trace(H[:,s,s],axis1=1,axis2=2).sum() for s in fields])
        initial=energy(G); value=score(G)
        while True:
            eig=[np.linalg.eigh(A) for A in G]; ranks=[np.count_nonzero(e>1e-10) for e,U in eig]
            if sum(r*(r+1)//2 for r in ranks)<=2:break
            columns=[]; blocks=[]
            for j,((e,U),r) in enumerate(zip(eig,ranks)):
                B=U[:,-r:]*np.sqrt(e[-r:]) if r else np.zeros((d,0))
                for i,k in zip(*np.triu_indices(r)):
                    H=np.zeros((r,r));H[i,k]=H[k,i]=1
                    Q=np.zeros_like(G);Q[j]=B@H@B.T
                    columns.append(energy(Q));blocks.append((j,H,Q))
            A=np.array(columns).T; _,_,vt=np.linalg.svd(A,full_matrices=True); a=vt[-1]
            delta=sum(v*Q for v,(_,_,Q) in zip(a,blocks)); mats=[np.zeros((r,r)) for r in ranks]
            for v,(j,H,_) in zip(a,blocks):mats[j]+=v*H
            eigs=np.concatenate([np.linalg.eigvalsh(H) for H in mats]);lo=-1/eigs.max();hi=-1/eigs.min()
            candidates=[G+lo*delta,G+hi*delta];G=max(candidates,key=score)
            assert score(G)>=value-1e-8;value=score(G);steps+=1
            worst=max(worst,np.max(abs(energy(G)-initial)))
            assert np.max(abs(energy(G)-initial))<1e-9
        assert max(ranks)<=1 and sum(ranks)<=2
    print('bulk rank reduction',240,'steps',steps,'max energy error',worst)


def raw_contact_test():
    """One-level raw source score: explicit antipodal contact vs box bound."""
    for a in [0.,.2,.5,.8,.99]:
        best=0.
        for sx,sy,wx,wy,cx,cy in product((a,1.),(0.,1.),(a,1.),(0.,1.),(2*a-1,1.),(-1.,1.)):
            S,W,C=sx+sy,wx+wy,cx+cy
            root=2*S*W+2*C*C+W*W-4*W*C+(2*cx-wx-2*cy+wy)**2
            merge=2*((sx+wx-2*cx)**2+(sy+wy-2*cy)**2)
            within=2*((1-sx)**2+(1-sy)**2)
            best=max(best,within+2*(sx*sx+sy*sy),within+merge+root)
        u=np.array([np.sqrt(1-a),np.sqrt(a),1.]);v=np.array([-np.sqrt(1-a),np.sqrt(a),-1.]);R=np.outer(u-v,u-v);S=np.outer(u,u)
        def q(A):return np.linalg.norm(A)**2+(np.trace(A[:2,:2])-A[-1,-1])**2
        contact=q(R)+q(S-R)
        print('raw modal',a,'antipodal lower',contact,'prior box upper',best)
        assert contact<=best+1e-10

def raw_path(leaf, ancestors, t):
    """Raw per-inserted-row modes: new within, merge differences, root."""
    u=leaf.mean(axis=0); C=leaf-u
    W=C.T@C/len(leaf); S=np.outer(u,u)
    R=np.array([v*np.outer(u-a,u-a) for a,v in zip(ancestors,t)])
    return np.concatenate([W[None],np.diff(np.concatenate([np.zeros_like(W)[None],R]),axis=0),
                           (S-R[-1])[None]])


def monotone_contact_test():
    rng=np.random.default_rng(291186); worst=0.; limit=0.
    for depth in range(1,7):
        for _ in range(40):
            # Keep literal column and independent unit raw fields.
            leaf=rng.uniform(-1,1,(4,3)); leaf[:,1]=1.; leaf[:,:2]/=np.sqrt(2)
            a=rng.uniform(-1,1,(depth,3)); a[:,1]=1.; a[:,:2]/=np.sqrt(2)
            t=np.sort(rng.uniform(0,1,depth)); score=rng.normal(size=(10,(depth+2)*9))
            vertices=np.array([np.r_[np.zeros(j),np.ones(depth-j)] for j in range(depth+1)])
            contacts=np.array([raw_path(leaf,a,v) for v in vertices]); actual=raw_path(leaf,a,t)
            weights=np.diff(np.r_[0.,t,1.])
            np.testing.assert_allclose(np.einsum('i,ijkm->jkm',weights,contacts),actual,atol=1e-12)
            assert np.linalg.norm(score@actual.ravel()) <= max(np.linalg.norm(score@x.ravel()) for x in contacts)+1e-12
            # A step can be approached by integer occupancy on disjoint
            # sibling sectors with successively dominant masses. Each sector
            # has constant rows, so its mean can be any bounded vector.
            j=int(rng.integers(0,depth+1)); b=len(leaf); N=0; S=np.zeros(3); m=[]; coeff=[]
            for l in range(depth):
                size=0 if l<j else max(b,N)*10**6
                N+=size; S+=size*a[l]
                m.append(S/N if N else np.zeros(3));coeff.append(N/(N+b))
            realized=raw_path(leaf,np.array(m),np.array(coeff))
            err=np.max(abs(realized-contacts[j]));limit=max(limit,err)
            assert err<1e-5
    print('monotone path checks',240,'max integer occupancy contact approximation error',limit)


if __name__=='__main__':
    random_test();rank_reduction_test();raw_contact_test();monotone_contact_test()
