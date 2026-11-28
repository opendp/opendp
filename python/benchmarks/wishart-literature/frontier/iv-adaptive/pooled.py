"""Independent validation: public pooling and an upper-variance Bernstein test.
Public fixed one-hot instrument groups. Uses adaptive.py's moment mechanism.
"""
import itertools
import json
from pathlib import Path
import numpy as np
from scipy.special import logsumexp, ndtri
from adaptive import ALPHA, GRID, LAM, sample, summarize, variances


def tests(m,var,beta,n,oracle,directions):
    # Directional moments: S=sum_j a_j S_j, T=sum_j a_j^2 T_j.
    t=beta[None,None,:]; q=m.shape[1]; k=len(directions); m0=n//q
    first=np.einsum('dj,rji->rdi',directions,m[:,:,:2])
    second=np.einsum('dj,rji->rdi',directions**2,m[:,:,2:])
    B,C=(first[:,:,i,None] for i in range(2)); X2,XY,Y2=(second[:,:,i,None] for i in range(3))
    score=C-B*t; energy=Y2-2*XY*t+X2*t*t
    norm2=np.sum(directions**2,axis=1)[None,:,None]; norm4=np.sum(directions**4,axis=1)[None,:,None]
    vs=norm2*(var[1]+var[0]*t*t); ve=norm4*(var[4]+4*var[3]*t*t+var[2]*t**4)
    R=1+np.abs(t) # directions have max absolute weight <=1
    public=np.all(score**2<=2*np.log(2*k/ALPHA)*(m0*norm2*R*R+vs),axis=1)
    known=np.all(score**2<=2*np.log(2*k/ALPHA)*((directions**2@oracle)[None,:,None]+vs),axis=1)
    # Same e-test, but lambda is public for each tested coefficient.
    mixture=np.full((len(m),len(beta)),-np.inf)
    for l in LAM:
        lam=2*l/R; pen=(-np.log1p(-2*l)-2*l)/(R*R)
        common=-pen*energy-.5*(lam*lam*vs+pen*pen*ve)
        mixture=np.logaddexp(mixture,logsumexp(np.logaddexp(common+lam*score,common-lam*score),axis=1))
    adaptive=mixture<=np.log(2*k*len(LAM)/ALPHA)
    # Split alpha equally between the Gaussian upper bound on empirical
    # energy, a sampling variance upper bound, and the score test.
    # At the true beta the sampling second moments sum to V. For independent
    # 0<=r_i^2<=R^2, P(T<V-sqrt(2 R^2 V log(1/delta)))<=delta.
    delta=ALPHA/(3*k); L=np.log(1/delta)
    Tupper=np.maximum(0,energy+ndtri(1-delta)*np.sqrt(ve))
    Vupper=(np.sqrt(Tupper+R*R*L/2)+R*np.sqrt(L/2))**2
    # Also bound by the deterministic public proxy; both are upper bounds
    # on sampling variance. Bernstein plus independent Gaussian noise.
    Vupper=np.minimum(Vupper,m0*norm2*R*R)
    Ls=np.log(2/delta)
    radius=np.sqrt(2*(Vupper+vs)*Ls)+R*Ls/3
    bernstein=np.all(np.abs(score)<=radius,axis=1)
    return dict(public=public,oracle=known,adaptive=adaptive,bernstein=bernstein)


def run(reps=250):
    rng=np.random.default_rng(510271); rows=[]; q=4
    # Fixed directions (never selected using private or true identifying
    # moments). Pairwise pools permit aligned and opposing instruments.
    groups=np.eye(q); pairs=np.array([[1,1,0,0],[1,-1,0,0],[0,0,1,1],[0,0,1,-1]])
    direction_sets={'groups':groups,'pooled':np.concatenate((groups,pairs)),'first_pair':pairs[:1]}
    for n,strength,rho,beta,error,hetero in itertools.product((128,512,2048,8192),(.03,.15,.4),(.25,2.),(0.,.6),(.04,.2),(False,True)):
        m,oracle=sample(rng,n,q,strength,beta,error,hetero,reps)
        var=variances(rho,.5); noisy=m+rng.normal(size=m.shape)*np.sqrt(var); result={}
        for name,directions in direction_sets.items():
            g=tests(noisy,var,GRID,n,oracle,directions); c=tests(noisy,var,np.array([beta]),n,oracle,directions)
            result[name]={k:summarize(g[k],c[k][:,0]) for k in g}
        rows.append(dict(n=n,strength=strength,rho=rho,beta=beta,error=error,hetero=hetero,result=result))
        if len(rows)%48==0: print('completed',len(rows),flush=True)
    return rows

if __name__=='__main__':
    rows=run()
    Path(__file__).with_name('pooled-results.json').write_text(json.dumps(dict(reps=250,grid_step=.02,rows=rows),indent=2)+'\n')
    for name in ('groups','pooled','first_pair'):
        print(name)
        for n in (128,512,2048,8192):
            subset=[r for r in rows if r['n']==n]
            print(n,{k:[round(float(np.mean([r['result'][name][k]['whole_grid'] for r in subset])),4),round(float(np.median([r['result'][name][k]['median_hull_width'] for r in subset])),4),round(float(np.mean([r['result'][name][k]['coverage'] for r in subset])),5)] for k in ('public','oracle','adaptive','bernstein')})
