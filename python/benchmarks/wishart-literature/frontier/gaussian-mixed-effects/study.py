"""Balanced random-intercept group-level Gaussian moment experiment.
Idealized arithmetic; synthetic clipped groups, not a production mechanism.
"""
import itertools
import json
import math
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits


def information(d, within, deficits, contrast):
    # Orthonormal scalar coordinates: E_Wx/sqrt(d), E_Wy,
    # E_Bx/sqrt(d), E_By, group count.
    H = np.eye(5)
    H[0, 0] += within*d
    H[1, 1] += within
    for v in ([-math.sqrt(d), 0, -math.sqrt(d), 0, 1],
              [0, -1, 0, -1, 1]):
        H += deficits*np.outer(v, v)
    for v in ([math.sqrt(d), -1, 0, 0, 0],
              [0, 0, math.sqrt(d), -1, 0]):
        H += contrast*np.outer(v, v)
    return H


def corner_values(within, deficits, contrast):
    out = []
    for x, y in itertools.product(range(3), repeat=2):  # absent, within, between
        w, b = int(x == 1)+int(y == 1), int(x == 2)+int(y == 2)
        out.append(w*w+(1+b)**2+within*w+deficits*(2-w-b)
                   +contrast*(int(w == 1)+int(b == 1)))
    return out


def moments(x, y):
    g, m, d = x.shape
    z = np.concatenate((x, y[..., None]), axis=-1)
    mean = z.mean(axis=1)
    b = np.column_stack((mean, np.ones(g)))
    centered = (z-mean[:, None, :]).reshape(-1, d+1)
    return centered.T@centered/m, b.T@b


def noise(rng, d):
    def symmetric(p):
        a = rng.normal(size=(p, p))
        return (a+a.T)/2
    return symmetric(d+1), symmetric(d+2)


def perturb(W, B, noise_pair, H, scale):
    w, b = (a.copy() for a in noise_pair)
    d = len(W)-1
    s = np.array([np.trace(w[:d,:d])/math.sqrt(d),w[d,d],
                  np.trace(b[:d,:d])/math.sqrt(d),b[d,d],b[d+1,d+1]])
    s2 = np.linalg.solve(np.linalg.cholesky(H).T, s)
    delta = s2-s
    idx = np.arange(d)
    w[idx,idx] += delta[0]/math.sqrt(d); w[d,d] += delta[1]
    b[idx,idx] += delta[2]/math.sqrt(d); b[d,d] += delta[3]; b[d+1,d+1] += delta[4]
    return W+scale*w, B+scale*b


def psd(M):
    l, u = np.linalg.eigh(M)
    return (u*np.maximum(l,0))@u.T


def fit(W, B, m, floor_scale):
    # Both strategies use the same PSD reconstruction and public ratio grid.
    # Coefficients ordered as slopes and intercept; response is last in M.
    d = len(W)-1; p = d+1
    perm = [*range(d), d+1, d]
    B = psd(B[np.ix_(perm,perm)])
    W0 = np.zeros_like(B); indices = [*range(d), d+1]
    W0[np.ix_(indices,indices)] = psd(W)
    N = max(1., B[d,d])
    r = np.geomspace(1,256,65)
    G = W0[None,:p,:p]+B[None,:p,:p]/r[:,None,None]
    C = W0[None,:p,p]+B[None,:p,p]/r[:,None]
    l,u = np.linalg.eigh(G)
    floor = np.maximum(1e-10, floor_scale*np.sqrt(1+1/r**2)*(math.sqrt(2*p)+math.sqrt(2*math.log(20))))
    beta = np.einsum('rij,rj->ri',u,np.einsum('rji,rj->ri',u,C)/np.maximum(l,floor[:,None]))
    vec = np.column_stack((beta,-np.ones(len(r))))
    rw = np.einsum('ri,ij,rj->r',vec,W0,vec)
    rb = np.einsum('ri,ij,rj->r',vec,B,vec)
    sigma = np.maximum((rw+rb/r)/N,1e-12)
    j = np.argmin(m*np.log(sigma)+np.log(r))
    return beta[j], sigma[j], (r[j]-1)*sigma[j]/m


def data(rng, g,m,d,share,tau):
    x = .6*(math.sqrt(share)*rng.normal(size=(g,m,d))+math.sqrt(1-share)*rng.normal(size=(g,1,d)))/math.sqrt(d)
    x /= np.maximum(1,np.linalg.norm(x,axis=(1,2),keepdims=True)/math.sqrt(m))
    beta=rng.normal(size=d); beta *= .55/np.linalg.norm(beta)
    y=x@beta+.15+tau*rng.normal(size=(g,1))+.12*rng.normal(size=(g,m))
    y /= np.maximum(1,np.linalg.norm(y,axis=1,keepdims=True)/math.sqrt(m))
    return x,y


def run(reps=8):
    rng=np.random.default_rng(728418); rows=[]
    strategies={'generic':(0,0,0),'deficits':(0,4,0),'both':(2,4,0),
                'saturated':(2,4,1)}
    for weights in strategies.values():
        assert max(corner_values(*weights))==9
    assert corner_values(*strategies['saturated']) == [9]*9
    for g,m,d,rho,share,tau in itertools.product((64,256,1024),(4,16),(2,8,16),(.25,2.),(.2,.8),(.05,.2)):
        H={k:information(d,*v) for k,v in strategies.items()};scale=3/math.sqrt(2*rho)
        losses={k:[] for k in H}
        for _ in range(reps):
            x,y=data(rng,g,m,d,share,tau); W,B=moments(x,y); truth=fit(W,B,m,0)
            z=noise(rng,d)
            G=(W+B[:-1,:-1])[:d,:d]/g
            mean=B[:d,-1]/g
            for k,h in H.items():
                est=fit(*perturb(W,B,z,h,scale),m,scale)
                db=est[0]-truth[0]; ds=est[1]-truth[1]; dt=est[2]-truth[2]
                pred=db[:-1]@G@db[:-1]+2*db[-1]*(mean@db[:-1])+db[-1]**2
                losses[k].append([pred,np.sum(db[:-1]**2),db[-1]**2,ds**2,dt**2,(ds+dt)**2])
        means={k:np.mean(v,axis=0).tolist() for k,v in losses.items()}
        rows.append(dict(groups=g,size=m,dimension=d,rho=rho,within_share=share,tau=tau,mse=means))
    return rows


def summarize(rows):
    def summary(rs):
        out={}
        for k in ('deficits','both','saturated'):
            a=np.array([r['mse'][k] for r in rs]); b=np.array([r['mse']['generic'] for r in rs]); ratio=a/np.maximum(b,1e-20)
            out[k]={'median':np.median(ratio,axis=0).tolist(),'p90':np.quantile(ratio,.9,axis=0).tolist(),'wins':np.sum(ratio<1,axis=0).tolist()}
        return out
    return {'metrics':['prediction','slopes','intercept','within_variance','random_intercept_variance','total_variance'],'configurations':len(rows),'overall':summary(rows),'by_groups':{str(g):summary([r for r in rows if r['groups']==g]) for g in (64,256,1024)},'by_size':{str(m):summary([r for r in rows if r['size']==m]) for m in (4,16)}}


if __name__=='__main__':
    with threadpool_limits(limits=1):
        rows=run(); out=summarize(rows)
    out['replicates']=8; out['evaluations']=len(rows)*8*4
    Path(__file__).with_name('results.json').write_text(json.dumps(dict(summary=out,rows=rows),indent=2)+'\n')
    print(json.dumps(out,indent=2))
