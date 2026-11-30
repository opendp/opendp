import math
import numpy as np
from numpy.polynomial import Chebyshev, Polynomial

rng = np.random.default_rng(291148)

def sym4_q(M):
    I = np.eye(len(M))
    return (np.einsum('ij,kl->ijkl', I, M) + np.einsum('ik,jl->ijkl', I, M)
            + np.einsum('il,jk->ijkl', I, M) + np.einsum('jk,il->ijkl', I, M)
            + np.einsum('jl,ik->ijkl', I, M) + np.einsum('kl,ij->ijkl', I, M))/6

def outer4(u):
    return np.einsum('i,j,k,l->ijkl', u,u,u,u)

def h2(u):
    q=u@u; d=len(u)
    return np.outer(u,u)-q*np.eye(d)/d

def h4(u):
    d=len(u); q=u@u
    return outer4(u)-6*q/(d+4)*sym4_q(np.outer(u,u))+3*q*q/((d+2)*(d+4))*sym4_q(np.eye(d))

def inner(A,B): return np.sum(A*B)

def unit(d):
    u=rng.normal(size=d); return u/np.linalg.norm(u)

err_trace=err_kernel=err_reconstruct=err_energy=0.
for d in [2,3,4,8,12]:
    k2=1-1/d; k4=(d*d-1)/((d+2)*(d+4))
    for i in range(100):
        u=unit(d)*rng.random()**(1/d); v=unit(d)*rng.random()**(1/d)
        q=u@u;s=v@v;t=u@v
        U=h4(u);V=h4(v); L=h2(u);M=h2(v)
        pred=t**4-6*q*s*t*t/(d+4)+3*q*q*s*s/((d+2)*(d+4))
        err_trace=max(err_trace,np.max(np.abs(np.einsum('iikl->kl',U))))
        err_kernel=max(err_kernel,abs(inner(U,V)-pred),abs(inner(L,M)-(t*t-q*s/d)))
        err_reconstruct=max(err_reconstruct,abs(t**4-(inner(U,V)+6*q*s/(d+4)*inner(L,M)+3*q*q*s*s/(d*(d+2)))))
        assert np.allclose(np.einsum('iikl->kl',U),0,atol=1e-12)
        assert abs(inner(U,V)-pred)<1e-12
        assert abs(inner(U,V)+6*q*s/(d+4)*inner(L,M)+3*q*q*s*s/(d*(d+2))-t**4)<1e-12
        # random normalized radial-copy precision; harmonic feature norm
        a,b=(rng.normal(size=(2,2)) for _ in range(2)); c=rng.random(); l=rng.random()
        rad=np.array([q,q*q]); E=l*q+np.linalg.norm(a@rad)**2+np.linalg.norm(b@np.array([1,q]))**2*inner(L,L)+c*inner(U,U)
        rhs=l*q+np.linalg.norm(a@rad)**2+k2*np.linalg.norm(b@rad)**2+c*k4*q**4
        err_energy=max(err_energy,abs(E-rhs)); assert abs(E-rhs)<1e-11
print('500 harmonic checks', 'trace',err_trace,'kernel',err_kernel,'reconstruction',err_reconstruct,'radial energy',err_energy)

# Degree-4 approximation from prior candidate. Compare exactly the same
# objective on unit-sphere rows, with either independent degree moments or
# the harmonic quotient. Calibrate weights by individual radial coefficient
# derivative maxima over [0,R]; these are analytic cubic extrema.
def sup_cubic(a,b,R):
    pts=[0.,R]
    if b!=0 and -a/(3*b)>0:
        x=math.sqrt(-a/(3*b))
        if x<R:pts.append(x)
    return max(abs(a*x+b*x**3) for x in pts)

print('d R dims_full dims_quot axial_opt_full axial_opt_quot uniform_triangle_full uniform_triangle_quot max_actual_sd_full max_actual_sd_quot')
for d in [2,4,8,16,32]:
    k2=1-1/d; k4=(d*d-1)/((d+2)*(d+4))
    for R in [1.,2.,4.,8.]:
        p=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),4,domain=[-R,R]).convert(kind=Polynomial)
        a1=-.5;a2=p.coef[2];a4=p.coef[4]
        v=np.array([abs(a1),abs(2*a2*R),abs(4*a4*R**3)])
        derivs=[(2*a2/d,12*a4/(d*(d+2))), (2*a2*k2,24*a4*k2/(d+4)),(0.,4*a4*k4)]
        vals=np.array([abs(a1)]+[abs(a*R+b*R**3) for a,b in derivs])
        c=np.array([abs(a1)]+[sup_cubic(a,b,R) for a,b in derivs])
        # Both weights are strictly positive for this example. Full weights
        # optimal for fixed radius; quotient weights use uniform maxima.
        assert np.min(c)>0 and np.min(v)>0
        assert vals.sum()<=v.sum()+1e-13
        rr=np.linspace(0,R,10001)
        full=np.array([np.full_like(rr,abs(a1)),2*a2*rr,4*a4*rr**3])
        quotient=np.array([np.full_like(rr,abs(a1))]+[a*rr+b*rr**3 for a,b in derivs])
        vf=np.sqrt(np.sum(full**2/(v/v.sum())[:,None],axis=0)/2)
        vq=np.sqrt(np.sum(quotient**2/(c/c.sum())[:,None],axis=0)/2)
        print(d,R,d+math.comb(d+1,2)+math.comb(d+3,4),d+math.comb(d+3,4),*(f'{x:.8f}' for x in (v.sum()/np.sqrt(2),vals.sum()/np.sqrt(2),v.sum()/np.sqrt(2),c.sum()/np.sqrt(2),vf.max(),vq.max())))

# Full ball: keep the two missing radial copies, in a deficit basis.
# Atom norm squared is a quartic in q. Weights based on separate suprema
# of fixed-direction axial coefficients, then calibrate actual joint radius.
print('full-ball d R dim independent_sd radial_deficit_sd bound_radius_sq')
for d in [2,4,8,16,32]:
    k2=1-1/d; k4=(d*d-1)/((d+2)*(d+4))
    for R in [1.,2.,4.,8.]:
        p=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),4,domain=[-R,R]).convert(kind=Polynomial)
        a1=-.5;a2=p.coef[2];a4=p.coef[4]
        c0=12*a4/(d*(d+2)); c2=24*a4*k2/(d+4)
        derivs=[(2*a2/d,c0),(0.,-c0/4),(2*a2*k2,c2),(0.,-c2/4),(0.,4*a4*k4)]
        c=np.array([abs(a1)]+[sup_cubic(a,b,R) for a,b in derivs]); w2=c/c.sum()
        # order: first moment, q, q(1-q), H2, (1-q)H2, H4.
        t=w2[2]+w2[4]
        poly=Polynomial([0.,w2[0],w2[1]+w2[3]+16*t,-32*t,w2[5]+16*t])
        pts=[0.,1.]+[float(z.real) for z in poly.deriv().roots() if abs(z.imag)<1e-10 and 0<z.real<1]
        rad=max(poly(x) for x in pts)
        grid=np.linspace(0,1,10001); assert poly(grid).max()<=rad+1e-12
        r=np.linspace(0,R,10001)
        dec=np.array([np.full_like(r,abs(a1))]+[a*r+b*r**3 for a,b in derivs])
        sd=np.sqrt(rad*np.sum(dec**2/w2[:,None],axis=0)/2).max()
        base=(abs(a1)+abs(2*a2*R)+abs(4*a4*R**3))/np.sqrt(2)
        print(d,R,d+math.comb(d+1,2)+math.comb(d+3,4),*(f'{x:.8f}' for x in (base,sd,rad)))

# Both eigenvalues, at d=4. Same full-ball basis and calibration as above.
print('d4 R independent_axial independent_transverse deficit_axial deficit_transverse')
d=4;k2=1-1/d;k4=(d*d-1)/((d+2)*(d+4)); hp2=2.;hp4=4-12/(d+4)
for R in [1.,2.,4.,8.]:
    p=Chebyshev.interpolate(lambda t:np.logaddexp(t/2,-t/2)-np.log(2),4,domain=[-R,R]).convert(kind=Polynomial)
    a1=-.5;a2=p.coef[2];a4=p.coef[4]; c0=12*a4/(d*(d+2));c2=24*a4*k2/(d+4)
    derivs=[(2*a2/d,c0),(0.,-c0/4),(2*a2*k2,c2),(0.,-c2/4),(0.,4*a4*k4)]
    c=np.array([abs(a1)]+[sup_cubic(a,b,R) for a,b in derivs]);w2=c/c.sum();t=w2[2]+w2[4]
    poly=Polynomial([0.,w2[0],w2[1]+w2[3]+16*t,-32*t,w2[5]+16*t]);pts=[0.,1.]+[float(z.real) for z in poly.deriv().roots() if abs(z.imag)<1e-10 and 0<z.real<1];rad=max(poly(x) for x in pts)
    r=np.linspace(0,R,10001)
    dec=np.array([np.full_like(r,abs(a1))]+[a*r+b*r**3 for a,b in derivs])
    ax=np.sqrt(rad*np.sum(dec**2/w2[:,None],axis=0)/2)
    # c_l(r)/r, multiplied by atom normalization and sqrt(h_l'(1)/k_l).
    tr=np.array([np.full_like(r,abs(a1)),np.zeros_like(r),np.zeros_like(r)]+[np.sqrt(hp/k)*(a*r/2+b*r**3/4) for (a,b),hp,k in zip(derivs[2:],[hp2,hp2,hp4],[k2,k2,k4])])
    trans=np.sqrt(rad*np.sum(tr**2/w2[:,None],axis=0)/2)
    v=np.array([abs(a1),abs(2*a2*R),abs(4*a4*R**3)]); w=v/v.sum(); base=v.sum()/np.sqrt(2); transbase=np.sqrt(np.sum(v*v/(w*np.array([1,2,4])))/2)
    print(R,*(f'{x:.8f}' for x in (base,transbase,ax.max(),trans.max())))
