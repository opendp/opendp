import numpy as np

rng = np.random.default_rng(291141)
T = N = 8
B = 1.5
E = np.array([[[1., 0.], [0., 0.]],
              [[0., 1/np.sqrt(2)], [1/np.sqrt(2), 0.]],
              [[0., 0.], [0., 1.]]])

def svec(x):
    return np.einsum('kab,ab->k', E, x)

def op(h, j):
    return np.einsum('kab,bc,lcd,da->kl', E, h, E, j)

def person(loading):
    m = rng.integers(4, T+1)
    ell = np.tanh(rng.normal(size=m))
    if loading == 'near': ell = .8 + .01*ell
    if loading == 'zero': ell *= 0
    D = np.c_[np.ones(m), ell]
    H = D.T @ D / (2*T)
    d = D.T @ D / (np.sqrt(2)*T)
    r = 3*rng.normal(size=m)
    x = np.clip(D.T @ r/(np.sqrt(2)*T*B), -1, 1)
    u = d @ x / 2
    assert np.linalg.norm(u) <= 1+1e-12
    return H, d, x, u

def stats(ps):
    a = np.zeros(3); C = np.zeros((3,3)); a2 = a.copy(); C2 = C.copy(); C0 = C.copy()
    for i,(H,d,x,u) in enumerate(ps):
        for j,(J,e,y,v) in enumerate(ps):
            if i==j: continue
            for k in range(2):
                for l in range(2):
                    w = svec(np.outer(d[:,k],e[:,l]))
                    a += w*x[k]*y[l]/4
                    C += np.outer(w,w)/4
            a2 += svec(np.outer(u,v))
            C2 += op(H@H,J@J)
            C0 += op(H,J)
    n=max(1,len(ps))
    return a/n,C/n,a2/n,C2/n,C0/n

maxa=maxc=maxdelta=0.
minorder=0.; minlower=0.
for kind in ('ordinary','near','zero'):
    evs=[]
    for _ in range(100):
        ps=[person(kind) for _ in range(rng.integers(1,N))]
        _,_,_,old,_=stats(ps)
        ps.append(person(kind))
        a,c,aa,cc,c0=stats(ps)
        maxa=max(maxa,np.linalg.norm(a-aa)); maxc=max(maxc,np.linalg.norm(c-cc))
        assert np.allclose(a,aa,atol=1e-12) and np.allclose(c,cc,atol=1e-12)
        dps=np.sqrt(4*(N-1)**2+(N-2)**2)/N
        maxdelta=max(maxdelta,np.linalg.norm(cc-old)/dps)
        assert np.linalg.norm(cc-old)<=dps+1e-12
        mu=min(np.linalg.eigvalsh(p[0])[0] for p in ps)
        minorder=min(minorder,np.linalg.eigvalsh(c0-cc)[0])
        minlower=min(minlower,np.linalg.eigvalsh(cc-mu**2*c0)[0])
        assert np.linalg.eigvalsh(c0-cc)[0]>=-1e-12
        assert np.linalg.eigvalsh(cc-mu**2*c0)[0]>=-1e-12
        e0=np.linalg.eigvalsh(c0); e1=np.linalg.eigvalsh(cc)
        evs.append((e0[0],e1[0]))
    print(kind,'median min eigenvalues C,C_projected',np.median(evs,axis=0))
print('300 cases, max response discrepancy',maxa,'max design discrepancy',maxc,'max radius ratio',maxdelta,'min order residual',minorder,'min lower residual',minlower)
