"""Check the continuous radius profile and XREV-001 contact-mixture bound."""
import json
from pathlib import Path
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial
from scipy.optimize import nnls
import radius as m


def main():
    j=json.loads(Path(__file__).with_name('radius-results.json').read_text())
    for row in j['designs']:
        d,R=row['d'],row['R'];g=R*np.cos(np.pi*(np.arange(128)+.5)/128)
        a=Chebyshev.fit(g,np.logaddexp(g/2,-g/2),4,domain=[-R,R]).convert(kind=Polynomial).coef
        maxima={}
        for k,w0 in row['weights'].items():
            w=np.array(w0);coef=np.zeros(4);coef[0]=d/(4*w[0])
            for (ks,s,h),P in zip(m.harmonic_blocks(d),m.matrices(w)):
                inv=np.linalg.inv(P);M=np.outer(a[ks]*s,a[ks]*s)*(np.outer(ks,ks)*h.sum()+(d-1)*np.dot(np.arange(5),h))*inv
                for i in range(len(ks)):
                    for l in range(len(ks)):coef[(ks[i]+ks[l]-2)//2]+=M[i,l]
            p=Polynomial(coef);cand=[0,R*R]+[float(z.real) for z in p.deriv().roots() if abs(z.imag)<1e-8 and 0<z.real<R*R]
            maxima[k]=max(p(t) for t in cand)
            np.testing.assert_allclose(p(np.linspace(0,R,101)**2),row['profile'][k],rtol=1e-10,atol=1e-10)
        W=m.workload(d,a,R,True);w=np.array(row['weights']['harm_mixture']);p=m.polynomials(d)
        r,s,c=np.meshgrid(np.linspace(0,1,21),np.linspace(0,1,21),np.linspace(0,1,41),indexing='ij')
        grid=np.stack([np.polynomial.polynomial.polyval3d(r,s,c,q).ravel() for q in p],axis=1)
        v=grid@w;G=grid[v>=v.max()-.005];val,grad=m.risk(w,W,d)
        l,_=nnls(G.T,-grad);l/=l.sum();u=l@G;u[[2,5]]/=2
        lower=np.sqrt(d/4*u[0])
        for M,A in zip(m.matrices(u),W):
            eig,U=np.linalg.eigh(A);S=(U*np.sqrt(np.maximum(eig,0)))@U.T
            lower+=np.sqrt(np.maximum(np.linalg.eigvalsh(S@M@S),0)).sum()
        lower=lower**2
        print(d,R,'ball ratios',maxima['harm_mixture']/maxima['diag_mixture'],maxima['harm_boundary']/maxima['diag_boundary'],
              'gap',val/lower,'witness count',sum(l>0))

if __name__=='__main__':main()
