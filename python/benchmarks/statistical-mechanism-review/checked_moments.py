"""Research reference: exact binary64 row conversion and checked C dot products."""
import ctypes as ct
import math
import pathlib
import subprocess
import tempfile
import time
from fractions import Fraction
import numpy as np

C = r'''
#include <stdint.h>
#include <stddef.h>
#include <limits.h>
/* Inputs are contiguous feature-major int64; out is distinct from x/y. */
int cross(const int64_t *x, const int64_t *y, size_t n, size_t p,
          size_t q, int64_t B, int64_t *out) {
    if (B <= 0 || B > INT64_MAX / B) return 1;
    if (n > (uint64_t)(INT64_MAX / (B * B))) return 1;
    if ((p && n > SIZE_MAX/p) || (q && n > SIZE_MAX/q) ||
        (q && p > SIZE_MAX/q)) return 1;
    for (size_t i=0;i<n*p;i++) if (x[i] < -B || x[i] > B) return 2;
    for (size_t i=0;i<n*q;i++) if (y[i] < -B || y[i] > B) return 2;
    for (size_t j=0;j<p;j++) for (size_t k=0;k<q;k++) {
        int64_t a=0;
        for (size_t i=0;i<n;i++) a += x[j*n+i]*y[k*n+i];
        out[j*q+k]=a;
    }
    return 0;
}
'''


def weight(w, B):
    w = float(w)
    if math.isnan(w): w = 0.
    w = min(1., max(0., w))
    a, d = w.as_integer_ratio()
    return math.isqrt(B*B*a//d)


def block(x, radius, c, origin=None):
    # Interpret input binary64 values as exact dyadics. Nonfinite raw values
    # are replaced by the public origin (zero centered coordinate).
    radius = float(radius)
    if not math.isfinite(radius) or radius <= 0: raise ValueError('public radius')
    o = [0.] * len(x) if origin is None else [float(v) for v in origin]
    if len(o) != len(x) or not all(map(math.isfinite,o)): raise ValueError('public origin')
    f = [Fraction(float(v))-Fraction(a) if math.isfinite(float(v)) else Fraction(0)
         for v,a in zip(x,o)]
    R = Fraction(radius)
    D = max([R.denominator] + [v.denominator for v in f])
    a = [v.numerator*(D//v.denominator) for v in f]
    r = R.numerator*(D//R.denominator)
    M = max(r*r, sum(v*v for v in a))
    k = [(1 if v>=0 else -1)*math.isqrt(c*c*v*v//M) for v in a]
    assert sum(v*v for v in k) <= c*c
    return k


def fast_normalized(x,w,b):
    # Privacy-valid on finite normalized input (and local fallback on invalid
    # norm). Utility equivalence to exact conversion is not asserted.
    B = 1 << b
    assert x.shape[1]*B*B <= (1<<63)-1
    c = np.floor(B*np.sqrt(np.clip(np.nan_to_num(w,nan=0.),0,1))).astype(np.int64)
    k = np.trunc(np.clip(np.nan_to_num(x,nan=0.),-1,1)*c[:,None]).astype(np.int64)
    bad = (k*k).sum(axis=1)>c*c
    # Zero whole block on invalid norm. Odd under centered sign reversal.
    k[bad] = 0
    return np.column_stack((k,c)), int(bad.sum())


def compile_kernel(tmp, native=False):
    src=pathlib.Path(tmp)/'cross.c'; lib=pathlib.Path(tmp)/'cross.so'
    src.write_text(C)
    subprocess.check_call(['gcc','-O3',*(['-march=native'] if native else []),'-shared','-fPIC','-Wall','-Wextra','-Werror',str(src),'-o',str(lib)])
    fun=ct.CDLL(str(lib)).cross
    ptr=np.ctypeslib.ndpointer(dtype=np.int64, flags='C_CONTIGUOUS')
    fun.argtypes=[ptr,ptr,ct.c_size_t,ct.c_size_t,ct.c_size_t,ct.c_int64,ptr]
    fun.restype=ct.c_int
    return fun


def cross(fun,x,y,B,chunk=None):
    assert x.ndim==y.ndim==2 and len(x)==len(y) and 0<B<=math.isqrt((1<<63)-1)
    cap=((1<<63)-1)//(B*B)
    h=min(cap,chunk or cap); assert h>0
    total=np.zeros((x.shape[1],y.shape[1]),dtype=object)
    for i in range(0,len(x),h):
        a,b=np.ascontiguousarray(x[i:i+h].T,dtype=np.int64),np.ascontiguousarray(y[i:i+h].T,dtype=np.int64)
        out=np.empty(total.shape,dtype=np.int64)
        status=fun(a,b,a.shape[1],a.shape[0],b.shape[0],B,out)
        if status: raise ValueError('kernel rejected input')
        total+=out.astype(object)
    return total


def timed(f):
    times=[]
    for _ in range(3):
        t=time.perf_counter(); z=f(); times.append(time.perf_counter()-t)
    return z,min(times)


def main():
    rng=np.random.default_rng(129); B=1<<16
    # Exact conversion test: check component floors by rational squared inequalities.
    extrema=[0.,-0.,1.,-1.,np.nextafter(0.,1.),np.finfo(float).max, -np.finfo(float).max, float('inf'),float('nan')]
    ntest=0
    for _ in range(1000):
        x=rng.choice(extrema,5) if _<500 else rng.normal(size=5)
        o=rng.choice(extrema[:7],5) if _<500 else rng.normal(size=5)
        R=float(rng.choice([np.nextafter(0.,1.),1.,np.finfo(float).max]))
        w=float(rng.choice([0.,1.,np.nextafter(0.,1.),rng.random()]))
        c=weight(w,B); assert c*c<=B*B*Fraction(w)<(c+1)**2
        k=block(x,R,c,o)
        f=[Fraction(float(v))-Fraction(float(a)) if math.isfinite(v) else Fraction(0) for v,a in zip(x,o)]
        M=max(Fraction(R)**2,sum(v*v for v in f))
        for a,v in zip(k,f):
            assert a*v>=0 and a*a*M<=c*c*v*v<(abs(a)+1)**2*M
        assert block([-v for v in x],R,c,[-v for v in o])==[-v for v in k]
        ntest+=1
    print('exact conversion floor and sign checks',ntest)
    with tempfile.TemporaryDirectory() as tmp:
        fun=compile_kernel(tmp)
        with tempfile.TemporaryDirectory() as native_tmp:
            native_fun=compile_kernel(native_tmp, native=True)
        for b in [8,16,24,30]:
            B=1<<b; x=rng.integers(-B,B+1,size=(97,5)); y=rng.integers(-B,B+1,size=(97,3))
            x[:2]=B; y[0]=B; y[1]=-B
            ref=x.astype(object).T@y.astype(object)
            for h in (1,7,None):
                assert np.array_equal(cross(fun,x,y,B,h),ref)
                assert np.array_equal(cross(fun,x[::-1],y[::-1],B,h),ref)
            # Public chunk boundary directly exercised with b=30: cap=7.
            if b==30:
                z=np.full((8,1),B,dtype=np.int64); out=np.empty((1,1),dtype=np.int64)
                assert fun(z,z,8,1,1,B,out)==1
                assert cross(fun,z,z,B)[0,0]==8*B*B
                z[0,0]=B+1
                assert fun(z,z,1,1,1,B,out)==2
        print('checked C kernel tests passed')
        for n,d in [(10000,16),(100000,32),(100000,64)]:
            x=rng.normal(size=(n,d)); x/=np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True)); w=rng.random(n)
            B=1<<16; (z,bad),tq=timed(lambda:fast_normalized(x,w,16))
            got,tc=timed(lambda:cross(fun,z,z,B)); gotn,tn=timed(lambda:cross(native_fun,z,z,B)); assert np.array_equal(gotn,got); ref,ti=timed(lambda:z.T@z)
            v=z.astype(float); f,tf=timed(lambda:v.T@v)
            assert np.array_equal(got,ref) and np.array_equal(got,f.astype(np.int64))
            print(f'n={n} d={d} convert_ms={tq*1000:.3f} checked_c_ms={tc*1000:.3f} native_c_ms={tn*1000:.3f} int_numpy_ms={ti*1000:.3f} float_product_ms={tf*1000:.3f} fallback={bad}')
            if n==10000:
                t=time.perf_counter(); exact=np.array([block(row,1.,weight(a,B))+[weight(a,B)] for row,a in zip(x,w)],dtype=np.int64); te=time.perf_counter()-t
                print('exact_reference_conversion_ms',round(te*1000,3),'different_coordinates',np.count_nonzero(exact!=z),'max_difference',np.max(np.abs(exact-z)))

if __name__=='__main__': main()
