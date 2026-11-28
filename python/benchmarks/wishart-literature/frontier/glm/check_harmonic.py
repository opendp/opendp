import json
from pathlib import Path
import numpy as np
from harmonic import blocks, coefficients, polynomials, matrices, objective


def main():
    rng=np.random.default_rng(731)
    path=Path(__file__).with_name('harmonic-results.json')
    worst=0.;gap=0.
    for row in json.loads(path.read_text()):
        d,R=row['d'],row['R'];w=np.array(row['weights']);p=polynomials(d)
        r,s,c=rng.random((3,10000));pvals=np.polynomial.polynomial.polyval3d(r,s,c,np.tensordot(w,p,axes=1))
        worst=max(worst,pvals.max())
        assert pvals.max()<=1+1e-10
        assert all(np.linalg.eigvalsh(P).min()>0 for P in matrices(w))
        # Degree-isotropic expression must equal the original tensor diameter polynomial at all ball points.
        a,b,e=rng.uniform(.01,1,3);v=np.array([a,b,0,e,b,0,e,e]);actual=np.polynomial.polynomial.polyval3d(r,s,c,np.tensordot(v,p,axes=1))
        expected=a*(r*r+s*s+2*r*s*c)+b*(r**4+s**4-2*(r*s*c)**2)+e*(r**8+s**8-2*(r*s*c)**4)
        np.testing.assert_allclose(actual,expected,atol=1e-12)
        W=coefficients(d,R);A=np.array([.25*d,sum(M[0,0] for M in W[:2]),sum(M[-1,-1] for M in W)])
        x=np.linspace(0,1,20001);C=np.array([2*(1+x),2*(1-x*x),2*(1-x**4)]).T
        dual=np.max(np.sum(np.sqrt(C*A),axis=1)**2)
        gap=max(gap,row['diagonal']/dual)
        assert row['diagonal']/dual<1.003
        val,g=objective(w,W,d);assert abs(val-row['harmonic'])<1e-10
        for i in range(8):
            step=1e-7*max(abs(w[i]),.0001);e=np.eye(8)[i]*step
            num=(objective(w+e,W,d)[0]-objective(w-e,W,d)[0])/(2*step)
            np.testing.assert_allclose(num,g[i],atol=1e-3,rtol=2e-4)
    print('25 designs, 250000 ball triples; max sampled sensitivity',worst,'max diagonal upper/lower',gap)

if __name__=='__main__': main()
