"""Round trips, independent matrix-series check, and synthetic comparisons."""
import itertools
import json
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from encoding import Encoding
from multivariate import data, scalar
from validate_multivariate import simple


def rounded(d,q):
    p = simple(d,q)
    # Convert (E,N-E,N-Q) to orthonormal trace/count coordinates.
    R = np.array([[np.sqrt(d),0,0],[-np.sqrt(d),0,1],[0,-np.sqrt(q),1]])
    return Encoding(d,q,information=(p[:5], R.T@scalar(p)@R))


def check():
    rng = np.random.default_rng(2821)
    # Check the exact convex corner certificates, independently of random rows.
    for u,v in itertools.product((0,1),repeat=2):
        assert (1+u+v)**2+4*(1-u)**2+4*(1-v)**2+(u-v)**2==9
        for a,b in itertools.product((0,1),repeat=2):
            assert (1+u+v)**2+(1+a+b)**2+4*((u-a)**2+(v-b)**2)+.5*((u-a)-(v-b))**2<=18
    for d,q,fixed,strategy in itertools.product((1,2,5),(1,3,7),(False,True),("augmented","deficits","contrast")):
        n=5
        E=Encoding(d,q,n if fixed else None,strategy)
        moments=data(rng,n,d,q,.5,False,.2)
        for a,b in zip(E.decode(E.encode(*moments)),moments):
            np.testing.assert_allclose(a,b,atol=1e-12)
        # Compute E[N_G²] directly from the decoded unit coordinate vectors.
        # Subtract the public count, which is deterministic rather than noise.
        zero=E.decode(np.zeros(E.size))[0]
        mats=np.array([E.decode(v)[0]-zero for v in np.eye(E.size)])*E.noise_scale(.7)
        np.testing.assert_allclose(np.sum(mats@mats,axis=0),np.diag(E.gram_variance(.7)),atol=1e-12)
        assert np.linalg.eigvalsh(E.H-np.eye(len(E.H))).min()>-1e-12
        # Neighbor sanity checks, not the privacy proof.
        for _ in range(100):
            xx=rng.normal(size=(2,d)); yy=rng.normal(size=(2,q))
            xx/=np.maximum(1,np.linalg.norm(xx,axis=1,keepdims=True)); yy/=np.maximum(1,np.linalg.norm(yy,axis=1,keepdims=True))
            z=np.column_stack((xx,np.ones(2)))
            v=[E.encode(np.outer(zi,zi),np.outer(zi,yi),np.outer(yi,yi)) for zi,yi in zip(z,yy)]
            assert np.linalg.norm(v[0]-v[1] if fixed else v[0])**2 <= E.sensitivity2+1e-10
    # Check external design spectral covariance and round-trip as well.
    for d,q in ((1,1),(2,3),(5,7)):
        e=rounded(d,q); moments=data(rng,5,d,q,.5,False,.2)
        for a,b in zip(e.decode(e.encode(*moments)),moments):
            np.testing.assert_allclose(a,b,atol=1e-12)
        mats=np.array([e.decode(v)[0] for v in np.eye(e.size)])*e.noise_scale(.7)
        np.testing.assert_allclose(np.sum(mats@mats,axis=0),np.diag(e.gram_variance(.7)),atol=1e-12)
        np.testing.assert_allclose(e.sensitivity2,1)
    return 57


def solve(G,C,Q,floor):
    G=G.copy(); n=max(len(G)+1,G[-1,-1]);G[-1,-1]=n
    l,U=np.linalg.eigh(G); b=(U/np.maximum(l,floor))@U.T@C
    R=(Q-C.T@b-b.T@C+b.T@G@b)/n
    l,U=np.linalg.eigh(R); l=np.maximum(l,0)
    if l.sum()>1:
        l=np.maximum(l-np.max((np.cumsum(l[::-1])-1)/np.arange(1,len(l)+1)),0)
    return b,(U*l)@U.T


def run():
    rng=np.random.default_rng(47021);rows=[]; strategies=("augmented","deficits","contrast")
    for d,q,n,rho,weak,shift,fixed in itertools.product((2,8,16),(2,5),(128,1024),(.25,2.),(False,True),(0.,.3),(False,True)):
        enc=[Encoding(d,q,n if fixed else None,s) for s in strategies]
        if not fixed: enc.append(rounded(d,q))
        losses=[]
        for trial in range(6):
            G,C,Q=data(rng,n,d,q,.8,weak,shift)
            b0=np.linalg.solve(G,C);R0=(Q-C.T@b0)/n
            z=rng.normal(size=enc[0].size); l=[]
            for e in enc:
                g,c,r=e.decode(e.encode(G,C,Q)+e.noise_scale(rho)*z)
                b,R=solve(g,c,r,e.floor(rho));db=b-b0;dr=R-R0
                l.append([np.sum(db*(G@db))/n,np.sum(db[-1]**2),np.sum(dr**2),np.trace(dr)**2])
            losses.append(l)
        l=np.mean(losses,axis=0); rows.append(dict(d=d,q=q,n=n,rho=rho,weak=weak,shift=shift,fixed=fixed,losses=l.tolist()))
    summary={}
    for fixed in (False,True):
        l=np.array([r['losses'] for r in rows if r['fixed']==fixed]);ratios=l/np.maximum(l[:,:1],1e-20);increment=l[:,2]/np.maximum(l[:,1],1e-20)
        summary[str(fixed)]=dict(median_vs_augmented=np.median(ratios,axis=0).tolist(),p90_vs_augmented=np.quantile(ratios,.9,axis=0).tolist(),median_contrast_vs_deficits=np.median(increment,axis=0).tolist(),wins_vs_deficits=np.mean(increment<1,axis=0).tolist())
    return dict(configurations=len(rows),evaluations=sum(len(r["losses"])*6 for r in rows),metrics=['prediction','intercept','residual_covariance','residual_trace'],strategies=list(strategies)+["rounded (private count only)"],summary=summary,rows=rows)

if __name__=='__main__':
    with threadpool_limits(limits=1):
        print('checked',check(),'encoding configurations')
        out=run();Path(__file__).with_name('results.json').write_text(json.dumps(out,indent=2)+'\n');print(out['configurations'],out['evaluations'],json.dumps(out['summary'],indent=2))
