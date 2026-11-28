"""Idealized VAR lag-Gram experiments under event and trajectory replacement."""
import itertools
import json
from pathlib import Path

import numpy as np


def gram(x, p):
    """Average complete-window Gram for one or more fixed-length trajectories.

    The leading axis is the trajectory index; the response block comes first.
    """
    n, t, d = x.shape
    z = np.concatenate([x[:, p-k:t-k] for k in range(p+1)], axis=-1)
    return np.einsum('nti,ntj->ij', z, z)/(t-p)


def basis(d, p, adjacency, enhanced):
    """Orthogonal symmetric basis with a separate trace per diagonal block."""
    m = p+1
    D = m*d
    E, w = [], []
    # Event: half-Frobenius baseline, so cross block precision is one.
    # User: Frobenius baseline.
    base = .5 if adjacency == 'event' else 1.
    for j in range(m):
        block = slice(j*d,(j+1)*d)
        a = base
        extra = 0.
        if enhanced:
            if adjacency == 'event':
                a, extra = float(p), 1.5*p
            else:
                extra = float(m)
        e = np.zeros((D,D)); e[block,block] = np.eye(d)/np.sqrt(d)
        E.append(e); w.append(a+extra*d)
        for k in range(1,d):
            v = np.zeros(d); v[:k] = 1/np.sqrt(k*(k+1)); v[k] = -k/np.sqrt(k*(k+1))
            e = np.zeros((D,D)); e[block,block] = np.diag(v)
            E.append(e); w.append(a)
        for k,l in itertools.combinations(range(d),2):
            e = np.zeros((D,D)); e[j*d+k,j*d+l] = e[j*d+l,j*d+k] = 1/np.sqrt(2)
            E.append(e); w.append(a)
    for j,k in itertools.combinations(range(m),2):
        for i,l in itertools.product(range(d),repeat=2):
            e = np.zeros((D,D)); e[j*d+i,k*d+l] = e[k*d+l,j*d+i] = 1/np.sqrt(2)
            E.append(e); w.append(base)
    return np.array(E),np.array(w)


def sensitivity2(p,t,adjacency):
    return 8*p*(p+1)/(t-p)**2 if adjacency == 'event' else 2*(p+1)**2


def mechanism(d,p,t,adjacency,rho,enhanced):
    E,w = basis(d,p,adjacency,enhanced)
    return E, sensitivity2(p,t,adjacency)/(2*rho*w)


def noisy_gram(G,E,var,standard):
    return G+np.einsum('k,kij->ij',standard*np.sqrt(var),E)


def simulate(rng,n,t,d,phis,hetero):
    p = len(phis)
    x = np.zeros((n,t,d))
    # All dynamics preserve the unit ball, including heterogeneous innovations.
    rotations = [np.roll(np.eye(d),k,axis=0) for k in range(p)]
    B = np.concatenate([v*r for v,r in zip(phis,rotations)],axis=0)
    for k in range(t):
        direction = rng.normal(size=(n,d)); direction /= np.linalg.norm(direction,axis=1,keepdims=True)
        amplitude = .9*(1-sum(abs(v) for v in phis))
        if k >= p:
            a = np.concatenate([x[:,k-j-1] for j in range(p)],axis=1)
            if hetero:
                amplitude = amplitude*(.25+.75*np.linalg.norm(x[:,k-1],axis=-1,keepdims=True))
            x[:,k] = a@B+amplitude*direction
        else:
            x[:,k] = amplitude*direction
    return x,B


def fit(G,d,floor):
    A = G[d:,d:]; C = G[d:,:d]
    eig,V = np.linalg.eigh(A)
    B = (V/np.maximum(eig,floor))@V.T@C
    Q = G[:d,:d] - C.T@B - B.T@C+B.T@A@B
    val,U = np.linalg.eigh(Q)
    Q = (U*np.maximum(val,0))@U.T
    return B,Q


def errors(G, G0, d, floor, ref, test):
    b,q = fit(G,d,floor); b0,q0 = ref
    return np.array([np.mean((G-G0)**2),np.mean((np.trace(G.reshape(G.shape[0]//d,d,-1,d),axis1=1,axis2=3).diagonal()-np.trace(G0.reshape(G.shape[0]//d,d,-1,d),axis1=1,axis2=3).diagonal())**2),
                     np.mean((b-b0)**2),np.mean((test@(b-b0))**2),np.mean((q-q0)**2)])


def run(reps=32):
    rng = np.random.default_rng(723411)
    rows=[]
    for adjacency in ('event','trajectory'):
        for d,phis,size,rho,hetero in itertools.product((2,4,8),((.4,),(.85,),(.5,.25)),
                (256,1024,4096) if adjacency=='event' else (32,128,512),(.25,2.),(False,True)):
            p=len(phis); n,t = (1,size) if adjacency=='event' else (size,32)
            E,v0=mechanism(d,p,t,adjacency,rho,False)
            E1,v1=mechanism(d,p,t,adjacency,rho,True)
            # Public one-sided Gaussian spectral floor via Frobenius-isotropic
            # covariance domination and a Gaussian matrix-series tail bound.
            # A shared floor isolates the effect of moment precision.
            dim=p*d
            floor=np.sqrt(v0.max()*(dim+1)*np.log(dim/.05))
            floor=max(floor,.001*n)
            totals=np.zeros((2,5))
            paths,_=simulate(rng,reps*n,t,d,phis,hetero)
            holds,_=simulate(rng,reps,256,d,phis,hetero)
            for i in range(reps):
                G=gram(paths[i*n:(i+1)*n],p)
                ref=fit(G,d,max(1e-10,.001*n))
                test=np.concatenate([holds[i,p-k:256-k] for k in range(1,p+1)],axis=-1)
                standard=rng.normal(size=len(E))
                for j,(b,v) in enumerate(((E,v0),(E1,v1))):
                    totals[j]+=errors(noisy_gram(G,b,v,standard),G,d,floor,ref,test)
            rows.append(dict(adjacency=adjacency,d=d,p=p,phis=phis,size=size,rho=rho,hetero=hetero,
                             baseline=(totals[0]/reps).tolist(),enhanced=(totals[1]/reps).tolist()))
    return dict(reps=reps,metrics=['gram_mse','block_energy_mse','coefficient_mse','forecast_disagreement','residual_covariance_mse'],rows=rows)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(); parser.add_argument('--reps',type=int,default=16)
    result=run(parser.parse_args().reps)
    Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
    for adjacency in ('event','trajectory'):
        rows=[r for r in result['rows'] if r['adjacency']==adjacency]
        ratios=np.array([np.array(r['enhanced'])/r['baseline'] for r in rows])
        print(adjacency,len(rows),np.median(ratios,axis=0),np.quantile(ratios,.9,axis=0),(ratios<1).sum(axis=0))
