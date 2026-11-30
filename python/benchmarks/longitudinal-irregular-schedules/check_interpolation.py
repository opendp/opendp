import numpy as np


def coeff(lam, g):
    a = np.tanh(lam * g / 2)
    return a, 1 / a, np.log(-np.expm1(-2 * lam * g))


def moments(z, g, knots, linear=True):
    E = (np.outer(z[0], z[0]) + np.outer(z[-1], z[-1])) / 2
    P = np.zeros((len(knots), z.shape[1], z.shape[1]))
    M = P.copy()
    H = np.zeros(len(knots))
    for j, gap in enumerate(g):
        u = np.log(gap)
        k = np.clip(np.searchsorted(knots, u) - 1, 0, len(knots)-2)
        r = (u-knots[k]) / (knots[k+1]-knots[k])
        if not linear:
            r = float(r > .5)
        p, m = (z[j]+z[j+1])/2, (z[j]-z[j+1])/2
        for i, w in ((k, 1-r), (k+1, r)):
            P[i] += w*np.outer(p,p)
            M[i] += w*np.outer(m,m)
            H[i] += w
    return E, P, M, H


def decode(E, P, M, H, knots, lam):
    a, b, ld = coeff(lam, np.exp(knots))
    return E + np.einsum('i,ijk->jk', a,P) + np.einsum('i,ijk->jk',b,M), H@ld


def direct(z, g, lam):
    t = np.r_[0., np.cumsum(g)]
    R = np.exp(-lam*np.abs(t[:,None]-t[None,:]))
    return z.T@np.linalg.solve(R,z), np.linalg.slogdet(R)[1]


def anchors(z, g, lams):
    E = (np.outer(z[0],z[0])+np.outer(z[-1],z[-1]))/2
    p, m = (z[1:]+z[:-1])/2, (z[1:]-z[:-1])/2
    a,b,_ = coeff(lams[:,None],g[None,:])
    def gram(c,z):
        return np.einsum('i,ij,ik->jk',c,z,z)
    base = E+gram(a[0],p)+gram(b[-1],m)
    plus = np.array([gram(c,p) for c in np.diff(a,axis=0)])
    minus = np.array([gram(c,m) for c in -np.diff(b,axis=0)])
    return base, plus, minus


def anchor_radius(lams, gmin):
    _, b, _ = coeff(lams,gmin)
    return max(1., np.linalg.norm(np.r_[b[-1],np.diff(b)]))


def main():
    rng = np.random.default_rng(73241)
    lo, hi = .01, 10.
    knots = np.linspace(np.log(lo),np.log(hi),16)
    h = np.diff(knots).max()
    err = h*h*np.exp(h)/8
    lams = np.geomspace(.1,10,11)
    exacterr, deter, psd, ldmax, rmax, aerr, armax = [0.]*7
    for trial in range(300):
        n = int(rng.integers(1,26)); d = int(rng.integers(1,7))
        g = np.exp(rng.uniform(np.log(lo),np.log(hi),n-1))
        z = rng.normal(size=(n,d)); z /= np.linalg.norm(z)
        E,P,M,H = moments(z,g,knots)
        np.testing.assert_allclose(E+P.sum(0)+M.sum(0),z.T@z,atol=2e-14)
        rad = np.sqrt(np.sum(E*E)+np.sum(P*P)+np.sum(M*M)); rmax=max(rmax,rad)
        assert rad <= 1+1e-12
        base,plus,minus = anchors(z,g,lams)
        arad = np.sqrt(np.sum(base*base)+np.sum(plus*plus)+np.sum(minus*minus)) / anchor_radius(lams,lo)
        armax=max(armax,arad); assert arad <= 1+1e-12
        for i, lam in enumerate(lams):
            q, ld = direct(z,g,lam)
            a,b,dl = coeff(lam,g)
            p,m=(z[1:]+z[:-1])/2,(z[1:]-z[:-1])/2
            exact=E+np.einsum('i,ij,ik->jk',a,p,p)+np.einsum('i,ij,ik->jk',b,m,m)
            exacterr=max(exacterr,np.linalg.norm(exact-q)/np.linalg.norm(q))
            deter=max(deter,abs(dl.sum()-ld))
            qa, lda=decode(E,P,M,H,knots,lam)
            # Use the observed precision itself with identity design to check
            # the full PSD order, including rank-deficient feature matrices.
            eye=np.eye(n); ee,pp,mm,hh=moments(eye,g,knots)
            qe,_=direct(eye,g,lam); qae,_=decode(ee,pp,mm,hh,knots,lam)
            L=np.linalg.cholesky(qe)
            tmp=np.linalg.solve(L,qae-qe)
            eig=np.linalg.eigvalsh(np.linalg.solve(L,tmp.T).T)
            psd=max(psd,np.max(np.abs(eig)))
            assert np.max(np.abs(eig)) <= err+1e-9
            ldmax=max(ldmax,abs(lda-ld)/max(1,n-1))
            assert abs(lda-ld) <= (n-1)*h*h/8+1e-8
            aq=base+plus[:i].sum(0)+minus[i:].sum(0)
            aerr=max(aerr,np.linalg.norm(aq-q)/np.linalg.norm(q))
    assert exacterr < 1e-9 and aerr < 1e-9 and deter < 1e-8
    print('trials=300, lambda evaluations=3300')
    print(f'knots={len(knots)}, spacing={h:.6g}, bound={err:.6g}')
    print(f'exact relative error={exacterr:.3g}, determinant error={deter:.3g}, observed PSD relative error={psd:.6g}, determinant error/edge={ldmax:.6g}')
    print(f'gap radius ratio={rmax:.6g}, anchor radius ratio={armax:.6g}, anchor exact relative error={aerr:.3g}')
    for gmin,gmax in [(.01,10),(.1,10),(1,10)]:
        gknots=np.exp(np.linspace(np.log(gmin),np.log(gmax),int(np.ceil(np.log(gmax/gmin)/.49))+1))
        k=len(lams); c=anchor_radius(lams,gmin)
        print(f'gap range {gmin:g}..{gmax:g}, gap knots={len(gknots)}, lambda knots={k}')
        for i in [0,5,10]:
            lam=lams[i]; a,b,_=coeff(lam,gknots)
            gapvar=1+np.sum(a*a+b*b)
            directvar=k*coeff(lam,gmin)[1]**2
            incvar=k*c*c
            print(f' lambda={lam:g}: gap={gapvar:.6g}, direct normalized anchors={directvar:.6g}, positive increments={incvar:.6g}')


if __name__=='__main__':
    main()
