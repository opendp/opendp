"""Public fixed instrument groups; private first/second moments and score tests.
Ideal Gaussian simulation, not a certified mechanism or interval solver.
"""
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp

ALPHA = .05
GRID = np.linspace(-1., 1., 101)
LAM = np.array([.005,.01,.02,.04,.08,.16,.28,.4])
PEN = (-np.log1p(-2*LAM)-2*LAM)/4


def sample(rng,n,q,strength,beta,error,hetero,reps):
    signs=np.array([[-1,-1],[-1,1],[1,-1],[1,1]])
    scale=np.geomspace(.3,1,q) if hetero else np.ones(q)
    z=np.r_[np.ones(q//2),np.zeros(q-q//2)]
    x=strength*z[:,None]+.3*signs[:,0]
    r=error*scale[:,None]*(signs[:,0]+.5*signs[:,1]); y=beta*x+r
    assert np.max(np.abs(x))<=1 and np.max(np.abs(y))<=1
    moments=np.stack((x,y,x*x,x*y,y*y),axis=-1)
    counts=rng.multinomial(n//q,[.25]*4,size=(reps,q))
    return np.einsum('rqi,qij->rqj',counts,moments),(n//q)*1.25*(error*scale)**2


def variances(rho,a):
    # Fixed public group membership. F+R=1; squared sensitivity 4.
    return 2/rho/np.array([a,1-a,a,min(a,1-a),1-a])


def masks(m,var,beta,n,oracle):
    t=beta[None,None,:]
    B,C,X2,XY,Y2=(m[:,:,i,None] for i in range(5))
    score=C-B*t; energy=Y2-2*XY*t+X2*t*t
    vs=var[1]+var[0]*t*t; ve=var[4]+4*var[3]*t*t+var[2]*t**4
    q=m.shape[1]; crit=2*np.log(2*q/ALPHA)
    public=np.all(score**2<=crit*((n//q)*(1+np.abs(t))**2+vs),axis=1)
    known=np.all(score**2<=crit*(oracle[None,:,None]+vs),axis=1)
    mixture=np.full((len(m),len(beta)),-np.inf)
    for lam,pen in zip(LAM,PEN):
        common=-pen*energy-.5*(lam*lam*vs+pen*pen*ve)
        term=np.logaddexp(common+lam*score,common-lam*score)
        mixture=np.logaddexp(mixture,logsumexp(term,axis=1))
    adaptive=mixture<=np.log(2*q*len(LAM)/ALPHA)
    public_half=np.all(score**2<=2*np.log(4*q/ALPHA)*((n//q)*(1+np.abs(t))**2+vs),axis=1)
    both=public_half&(mixture<=np.log(4*q*len(LAM)/ALPHA))
    return dict(public=public,oracle=known,adaptive=adaptive,combined=both)


def summarize(grid,cover):
    nonempty=grid.any(axis=1)
    lo=GRID[np.argmax(grid,axis=1)]; hi=GRID[-1-np.argmax(grid[:,::-1],axis=1)]
    width=np.where(nonempty,hi-lo,0)
    return dict(coverage=float(cover.mean()),empty_grid=float((~nonempty).mean()),whole_grid=float(grid.all(axis=1).mean()),median_hull_width=float(np.median(width)),median_grid_length=float(np.median(grid.sum(axis=1)*.02)))


def run(reps=250):
    rng=np.random.default_rng(981654); rows=[]; q=4
    for n,strength,rho,beta,error,hetero in itertools.product((128,512,2048,8192),(.03,.15,.4),(.25,2.),(0.,.6),(.04,.2),(False,True)):
        m,oracle=sample(rng,n,q,strength,beta,error,hetero,reps)
        standard=rng.normal(size=m.shape); results={}
        for a in (.5,.25,.75):
            var=variances(rho,a); noisy=m+standard*np.sqrt(var)
            g=masks(noisy,var,GRID,n,oracle); c=masks(noisy,var,np.array([beta]),n,oracle)
            results[str(a)]={k:summarize(g[k],c[k][:,0]) for k in g}
        rows.append(dict(n=n,strength=strength,rho=rho,beta=beta,error=error,hetero=hetero,result=results))
        if len(rows)%24==0: print('completed',len(rows),flush=True)
    return rows

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--reps',type=int,default=250);args=parser.parse_args()
    rows=run(args.reps)
    Path(__file__).with_name('adaptive-results.json').write_text(json.dumps(dict(reps=args.reps,grid_step=.02,rows=rows),indent=2)+'\n')
    for n in (128,512,2048,8192):
        subset=[r for r in rows if r['n']==n]
        print(n,{k:[round(float(np.median([r['result']['0.5'][k][m] for r in subset])),4) for m in ('coverage','whole_grid','median_hull_width')] for k in ('public','oracle','adaptive','combined')})
