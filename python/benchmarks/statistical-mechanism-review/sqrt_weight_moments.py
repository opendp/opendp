"""Research only: square-root-weight lattice moments and exact GEMM checks."""
import math
import time
import numpy as np


def lattice(blocks, w, b):
    B = 1 << b
    c = np.floor(B * np.sqrt(np.clip(w, 0, 1))).astype(np.int64)
    c = np.clip(c, 0, B)
    out, bad = [], 0
    for x in blocks:
        assert x.shape[1] * B * B <= 2**63 - 1
        k = np.trunc(x * c[:, None]).astype(np.int64)
        # Inputs here are already bounded; this assertion is for the fixture.
        assert np.all(np.abs(k) <= B)
        invalid = (k*k).sum(axis=1) > c*c
        bad += int(invalid.sum())
        k[invalid] = 0
        out.append(k)
    return np.column_stack([*out, c]), bad


def accumulate(z, b, mode, chunk=None):
    # Bound ALL signed partial sums by sum of absolute products.
    B = 1 << b
    limit = ((1 << 53) if mode == 'float' else (1 << 63)-1) // (B*B)
    chunk = min(limit, chunk or limit)
    assert chunk >= 1
    total = np.zeros((z.shape[1], z.shape[1]), dtype=object)
    for i in range(0, len(z), chunk):
        v = z[i:i+chunk]
        if mode == 'float':
            v = v.astype(np.float64)
        part = v.T @ v
        total += part.astype(np.int64).astype(object)
    return total


def bounded(rng, n, d):
    x = rng.normal(size=(n,d))
    return x / np.maximum(1, np.linalg.norm(x,axis=1,keepdims=True))


def timed(f):
    times = []
    for _ in range(3):
        t = time.perf_counter(); r = f(); times.append(time.perf_counter()-t)
    return r, min(times)


def diagnostics():
    rng = np.random.default_rng(761)
    for b in (8, 16, 24):
        B = 1 << b
        # Include maximal products, negative cancellation, near-zero weights.
        x = np.array([[1.,0.],[-1.,0.],[0.,1.],[0.,-1.],[.6,.8]])
        w = np.array([1.,1.,1.,1.,1.])
        z, bad = lattice([x],w,b)
        z = np.tile(z,(19,1)); z = np.vstack([z,np.zeros((1,3),dtype=np.int64)])
        ref = z.astype(object).T @ z.astype(object)
        for chunk in (1,7,None):
            assert np.array_equal(accumulate(z,b,'float',chunk),ref)
            assert np.array_equal(accumulate(z[::-1],b,'int',chunk),ref)
        assert bad == 0
        assert ref[-1,-1] == 95*B*B
    # At b=24 the maximal safe float chunk is 32 rows. Test the exact boundary.
    b = 24; B = 1 << b
    z = np.full((65,2), B, dtype=np.int64); z[1::2,0] *= -1
    assert np.array_equal(accumulate(z,b,'float'), z.astype(object).T @ z.astype(object))
    print('exact boundary and signed cancellation checks passed')
    for n,d in [(10000,16),(100000,32),(100000,64)]:
        x = bounded(rng,n,d); y = bounded(rng,n,1); w = rng.random(n)
        a = np.column_stack([x,y,np.ones(n)]) * np.sqrt(w)[:,None]
        base, tf = timed(lambda:a.T@a)
        for b in (12,16,20,24):
            (z,bad),tq = timed(lambda:lattice([x,y],w,b))
            got,te = timed(lambda:accumulate(z,b,'float'))
            ref,ti = timed(lambda:accumulate(z,b,'int'))
            assert np.array_equal(got,ref)
            approx = got.astype(float)/(1 << (2*b))
            err = np.linalg.norm(approx-base)/np.linalg.norm(base)
            print(f'n={n} d={d} b={b} fallback={bad} base_ms={tf*1e3:.3f} quant_ms={tq*1e3:.3f} exact_float_ms={te*1e3:.3f} int_ms={ti*1e3:.3f} relerr={err:.6g}')


def fits():
    rng = np.random.default_rng(126)
    d = 12
    def ridge(g,c):
        e,v = np.linalg.eigh(g)
        return (v/np.maximum(e, 5.)) @ (v.T@c)
    def pca(g,s,m):
        cov = g-np.outer(s,s)/max(m,1.)
        _,v = np.linalg.eigh(cov)
        u = v[:,-3:]; return u@u.T
    for n in (500,10000):
        errs = {b:[] for b in (8,12,16,20)}
        for seed in range(24):
            x = rng.normal(size=(n,d))*np.linspace(2,.5,d)
            x /= np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))
            y = np.clip(x @ np.linspace(.5,-.2,d)+rng.normal(0,.15,n),-1,1)[:,None]
            w = rng.random(n); a = np.column_stack([x,y,np.ones(n)])*np.sqrt(w)[:,None]
            g = a.T@a
            # Isometric symmetric Gram noise, common draws; ideal simulation,
            # not native DP. Use safe radius sqrt(3) for regression G,c in
            # full rectangular units; PCA sum,Gram,mass-deficit radius sqrt(2).
            z = rng.normal(size=(d,d)); ng = (z+z.T)/2
            regnoise = ng*math.sqrt(3/2); crossnoise = rng.normal(size=d)*math.sqrt(3/2)
            pnoise = ng; snoise = rng.normal(size=d); dnoise = rng.normal()
            def fit_reg(h,noisy):
                return ridge(h[:d,:d]+(regnoise if noisy else 0),h[:d,d]+(crossnoise if noisy else 0))
            def fit_pca(h,noisy):
                G = h[:d,:d]+(pnoise if noisy else 0)
                s = h[:d,-1]+(snoise if noisy else 0)
                m = h[-1,-1]+(np.trace(pnoise)+dnoise if noisy else 0)
                return pca(G,s,m)
            r0,p0 = fit_reg(g,False),fit_pca(g,False)
            r1,p1 = fit_reg(g,True),fit_pca(g,True)
            for b in errs:
                z,bad = lattice([x,y],w,b); assert bad==0
                h = accumulate(z,b,'float').astype(float)/(1 << (2*b))
                errs[b].append([np.linalg.norm(fit_reg(h,True)-r1)**2,np.linalg.norm(r1-r0)**2,np.linalg.norm(fit_pca(h,True)-p1)**2,np.linalg.norm(p1-p0)**2])
        for b,e in errs.items():
            a=np.mean(e,axis=0)
            print(f'fit n={n} b={b} reg_quant/noise={a[0]/a[1]:.6g} pca_quant/noise={a[2]/a[3]:.6g}')


if __name__ == '__main__':
    diagnostics(); fits()
