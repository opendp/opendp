import numpy as np

# Random public index-dependent coefficients and block precision factors.
# Actual atoms carry scalar, vector and traceless symmetric components.
rng = np.random.default_rng(291145)

def coeff(z, q):
    x = z[0]
    y = z[1] if len(z)>1 else 0.
    # Includes constant, weighted axial moments, axial squares and transverse trace.
    return (np.array([1.,x,y,x*x+y*y, np.tanh(x)*q,q]),
            np.array([1.,np.tanh(x),x, y*np.cos(x)]),
            np.array([1.,np.cos(x),x*x]))

def enc(z,w,F,G,H):
    m=len(w); q=w@w
    a,b,c=coeff(z,q)
    tr=np.outer(w,w)-q*np.eye(m)/m
    return np.concatenate([F@a, np.outer(G@b,w).ravel(),
                           np.einsum('i,jk->ijk',H@c,tr).ravel()])

def atom_norm(z,q,F,G,H,m):
    a,b,c=coeff(z,q)
    return np.linalg.norm(F@a)**2+q*np.linalg.norm(G@b)**2+(1-1/m)*q*q*np.linalg.norm(H@c)**2

def pairmax(z,z2,q,s,F,G,H,m):
    a,b,c=coeff(z,q); A,B,C=coeff(z2,s)
    b0=(G@b)@(G@B); c0=(H@c)@(H@C)
    D=atom_norm(z,q,F,G,H,m)+atom_norm(z2,s,F,G,H,m)-2*((F@a)@(F@A)-q*s*c0/m)
    R=np.sqrt(q*s)
    ts=[-R,R]
    if m>=2 and c0>0:
        ts.append(np.clip(-b0/(2*c0),-R,R))
    t=min(ts,key=lambda t:b0*t+c0*t*t)
    return D-2*(b0*t+c0*t*t),t

def ball(r):
    x=rng.normal(size=r);return x/np.linalg.norm(x)*rng.random()**(1/r)

max_norm_err=max_pair_err=max_add_excess=max_rep_excess=0.
interior_contacts=0
for m in (1,2,3,8,32):
    for _ in range(120):
        F=rng.normal(size=(6,6));G=rng.normal(size=(4,4));H=rng.normal(size=(3,3))
        z,z2=ball(2),ball(2)
        Q=max(0,1-z@z); S=max(0,1-z2@z2)
        q=Q*rng.random();s=S*rng.random()
        w=rng.normal(size=m);w*=np.sqrt(q)/np.linalg.norm(w)
        w2=rng.normal(size=m);w2*=np.sqrt(s)/np.linalg.norm(w2)
        E=enc(z,w,F,G,H); E2=enc(z2,w2,F,G,H)
        pred=atom_norm(z,q,F,G,H,m)
        max_norm_err=max(max_norm_err,abs(E@E-pred))
        assert np.isclose(E@E,pred,atol=1e-10)
        upper=max(atom_norm(z,0,F,G,H,m),atom_norm(z,Q,F,G,H,m))
        max_add_excess=max(max_add_excess,pred-upper)
        assert pred<=upper+1e-10
        upper,t=pairmax(z,z2,q,s,F,G,H,m)
        actual=np.linalg.norm(E-E2)**2
        max_rep_excess=max(max_rep_excess,actual-upper)
        assert actual<=upper+1e-9
        # Construct a contact with the optimal transverse dot product.
        w=np.zeros(m);w[0]=np.sqrt(q)
        w2=np.zeros(m)
        if q>0:
            w2[0]=t/np.sqrt(q)
            if m>=2:
                w2[1]=np.sqrt(max(0,s-w2[0]**2))
                if abs(t)<np.sqrt(q*s)-1e-12: interior_contacts+=1
        else: w2[0]=np.sqrt(s)
        contact=np.linalg.norm(enc(z,w,F,G,H)-enc(z2,w2,F,G,H))**2
        max_pair_err=max(max_pair_err,abs(upper-contact))
        assert np.isclose(upper,contact,atol=1e-9)
print('cases',600,'max atom identity error',max_norm_err,'max addition excess',max_add_excess)
print('max pair contact discrepancy',max_pair_err,'max replacement excess',max_rep_excess,'interior angular contacts',interior_contacts)

# Explicit negative result: quadratic vector-only transverse blocks with positive
# cross precision favor orthogonal vectors, not necessarily antipodal ones.
w=np.array([1.,0.]); v=np.array([0.,1.]); neg=-w
T=lambda u:np.outer(u,u)-np.eye(2)/2
print('traceless orthogonal replacement squared',np.linalg.norm(T(w)-T(v))**2,
      'antipodal replacement squared',np.linalg.norm(T(w)-T(neg))**2)
