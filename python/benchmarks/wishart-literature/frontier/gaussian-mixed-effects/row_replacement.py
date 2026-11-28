"""Fixed-membership row replacement: exact joint Gram sensitivity and free total Gram information."""
import itertools
import json
from pathlib import Path

import numpy as np
from threadpoolctl import threadpool_limits
from study import data, moments, noise
from replacement import fixed_fit


def sensitivity(m, radius=np.sqrt(2.)):
    return (32*radius**4*(1-1/m)**2 + 8*radius**2)/m**2


def extra_precision(m, radius=np.sqrt(2.)):
    return (1-1/m)**2/2 + 1/radius**2


def triangle_bound(m, radius=np.sqrt(2.)):
    # Raw second moment difference <= sqrt(2)*R^2/m, between quadratic
    # difference <= 4*R^2/m, and between linear difference <= 2*R/m.
    return ((np.sqrt(2)+4)**2*radius**4 + 16*radius**4 + 8*radius**2)/m**2


def bound_by_classes(total, cap):
    # Squared l2 norm of nonnegative class row counts under an l1 cap.
    q, r = divmod(total, cap)
    return q*cap**2+r**2


def validate():
    rng = np.random.default_rng(83539)
    samples = 0
    max_ratio = 0.
    for m,d in itertools.product((2,3,4,8,16,32,64),(1,2,8)):
        # Exact extremizer obeys the separate row bounds for x and y.
        x=np.zeros((1,m,d)); x[:,:,0]=1; y=np.ones((1,m))
        w,b=moments(x,y); x[:,0,0]=-1; y[:,0]=-1
        ww,bb=moments(x,y); dw,db=w-ww,b-bb
        assert np.isclose(np.sum(dw**2)+np.sum(db**2),sensitivity(m),rtol=1e-12)
        assert np.allclose(dw+db[:-1,:-1],0,atol=1e-13)
        for _ in range(400):
            x=rng.normal(size=(1,m,d)); x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True))
            y=rng.uniform(-1,1,size=(1,m)); w,b=moments(x,y)
            a=rng.normal(size=d); x[0,0]=a/max(1,np.linalg.norm(a)); y[0,0]=rng.uniform(-1,1)
            ww,bb=moments(x,y); dw,db=w-ww,b-bb
            ratio=(np.sum(dw**2)+np.sum(db**2)+extra_precision(m)*np.sum((dw+db[:-1,:-1])**2))/sensitivity(m)
            assert ratio <= 1+1e-12
            max_ratio=max(max_ratio,ratio); samples+=1
    # Exhaustive small integer class count envelopes, independently of the
    # group geometry. At most four public classes; caps shared across classes.
    for cap in range(1,5):
        for total in range(1,4*cap+1):
            exact=max(sum(v*v for v in vs) for vs in itertools.product(range(cap+1),repeat=4) if sum(vs)<=total)
            assert bound_by_classes(total,cap)==exact
    return dict(random_pairs=samples,max_sampled_ratio=max_ratio,extremizers=21)


def perturb_row(W,B,z,scale,gamma):
    w,b=(v.copy() for v in z)
    # Contract only the sum coordinate of the two symmetric matrix blocks.
    # Its precision is 1+2*gamma, and the difference remains isotropic.
    correction=(1/np.sqrt(1+2*gamma)-1)*(w+b[:-1,:-1])/2
    w+=correction; b[:-1,:-1]+=correction
    b[-1,-1]=0
    return W+scale*w,B+scale*b


def run(reps=8):
    rng=np.random.default_rng(53043); rows=[]
    for g,m,d,rho,share,tau in itertools.product((32,128,512),(4,16,64),(2,8),(.25,2.),(.2,.8),(.05,.2)):
        exact=sensitivity(m)
        specs={'group':(18.,0.),'triangle':(min(18.,triangle_bound(m)),0.),'exact':(exact,0.),'total':(exact,extra_precision(m))}
        losses={k:[] for k in specs}
        for _ in range(reps):
            x,y=data(rng,g,m,d,share,tau)
            # Group clipping in data() is insufficient for row adjacency.
            x/=np.maximum(1,np.linalg.norm(x,axis=-1,keepdims=True)); y=np.clip(y,-1,1)
            W,B=moments(x,y); truth=fixed_fit(W,B,m,g,0); z=noise(rng,d)
            G=(W+B[:-1,:-1])[:d,:d]/g; mean=B[:d,-1]/g
            for k,(s2,gamma) in specs.items():
                scale=np.sqrt(s2/(2*rho)); est=fixed_fit(*perturb_row(W,B,z,scale,gamma),m,g,scale)
                db=est[0]-truth[0]; ds=est[1]-truth[1]; dt=est[2]-truth[2]
                pred=db[:-1]@G@db[:-1]+2*db[-1]*(mean@db[:-1])+db[-1]**2
                losses[k].append([pred,np.sum(db[:-1]**2),db[-1]**2,ds**2,dt**2,(ds+dt)**2])
        rows.append(dict(groups=g,size=m,dimension=d,rho=rho,within_share=share,tau=tau,mse={k:np.mean(v,axis=0).tolist() for k,v in losses.items()}))
    return rows


def summarize(rows):
    out={}
    for method,base in [('exact','triangle'),('exact','group'),('total','exact')]:
        a=np.array([r['mse'][method] for r in rows]); b=np.array([r['mse'][base] for r in rows]); ratio=a/np.maximum(b,1e-20)
        out[method+'_vs_'+base]=dict(median=np.median(ratio,axis=0).tolist(),p90=np.quantile(ratio,.9,axis=0).tolist(),wins=np.sum(ratio<1,axis=0).tolist())
    return out


if __name__=='__main__':
    with threadpool_limits(limits=1):
        validation=validate(); rows=run()
    out=dict(validation=validation,metrics=['prediction','slopes','intercept','within_variance','random_intercept_variance','total_variance'],configurations=len(rows),replicates=8,evaluations=len(rows)*8*4,overall=summarize(rows),by_size={str(m):summarize([r for r in rows if r['size']==m]) for m in (4,16,64)},rows=rows)
    Path(__file__).with_name('row-replacement-results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('rows','by_size')},indent=2))
