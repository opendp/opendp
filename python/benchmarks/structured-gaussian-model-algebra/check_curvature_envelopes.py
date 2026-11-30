import numpy as np
from scipy.special import expit

rng = np.random.default_rng(291151)

# Per-row scalar loss, score, and curvature. Huber is differentiable at
# the two kinks; its curvature is interpreted a.e. along a nonconstant path.
def value_score_h(t, family):
    if family == 'logistic':
        p = expit(-t)
        return np.logaddexp(0., -t), -p, p * (1-p)
    c = .5
    a = np.abs(t)
    return np.where(a <= c, .5*t*t, c*(a-.5*c)), np.clip(t, -c, c), (a < c).astype(float)


def envelopes(t, a, family):
    upper_abs = np.abs(t) + a
    lower_abs = np.maximum(0., np.abs(t)-a)
    if family == 'logistic':
        p, q = expit(-upper_abs), expit(-lower_abs)
        return p*(1-p), q*(1-q)
    return (upper_abs < .5).astype(float), (lower_abs <= .5).astype(float)


def symnoise(d, sd):
    Z = rng.normal(size=(d,d))*sd
    return (Z+Z.T)/2


def op(A):
    return np.max(np.abs(np.linalg.eigvalsh(A)))


def pos(A):
    w,V = np.linalg.eigh(A)
    return (V*np.maximum(0.,w))@V.T


print('family R median_gap_trace_fraction median_midpoint_error_bound_ratio max_ratio max_atom_sq guard_events max_noisy_error_bound_ratio')
count = good_events = 0
max_violation = 0.
max_atom_sq = {'logistic':0., 'huber':0.}
for family in ['logistic', 'huber']:
    B,M = (1.,.25) if family=='logistic' else (.5,1.)
    for R in [.1,.5,1.]:
        widths=[]; ratios=[]; noise_ratios=[]; guards=0
        for rep in range(100):
            d = [4,12][rep%2]; n = 128
            X = rng.normal(size=(n,d)); X /= np.maximum(1,np.linalg.norm(X,axis=1,keepdims=True))
            # Public fixed reference; offsets differ by family. In logistic X
            # represents folded rows. Huber offsets represent arbitrary y.
            ref=np.zeros(d);ref[0]=1.
            t=X@ref
            if family=='huber':t-=rng.normal(0,.7,n)
            a=R*np.linalg.norm(X,axis=1)
            v,g,h=value_score_h(t,family)
            lo,hi=envelopes(t,a,family); gap=hi-lo
            assert np.all(lo>=0) and np.all(gap>=-1e-14) and np.all(hi<=M+1e-14)
            # Actual normalized contribution norm: lower + gap share weight.
            q=np.sum(X*X,axis=1)
            atom=(g/B)**2*q+((lo/M)**2+(gap/M)**2)*q*q
            max_atom_sq[family]=max(max_atom_sq[family],atom.max())
            assert atom.max()<=2+1e-12
            S=X.T@g; L=X.T@(lo[:,None]*X); G=X.T@(gap[:,None]*X)
            widths.append(np.trace(G)/max(np.trace(L+G),1e-30))
            u=rng.normal(size=d); u*=R*rng.uniform(.2,1.)/np.linalg.norm(u)
            # Direct values and scores of the exact empirical loss.
            v1,g1,_=value_score_h(t+X@u,family)
            diff=np.sum(v1-v); lin=S@u
            lower=lin+.5*u@L@u; upper=lin+.5*u@(L+G)@u
            max_violation=max(max_violation,lower-diff,diff-upper)
            assert lower-1e-10<=diff<=upper+1e-10
            exact=X.T@g1; mid=S+(L+.5*G)@u
            b=.5*np.sqrt(max(0.,op(G)*(u@G@u)))
            err=np.linalg.norm(exact-mid)
            assert err<=b+1e-10
            if b>1e-12:ratios.append(err/b)
            # Ideal independent noise at rho=1; normalized radius sqrt(2).
            # Public Gaussian norm bound via 1-Lipschitz concentration,
            # using Frobenius norm for symmetric matrices (conservative).
            s_noise=rng.normal(size=d)*B; l_noise=symnoise(d,M); g_noise=symnoise(d,M)
            tail=np.sqrt(2*np.log(300.)) # alpha=.01, union over 3 blocks
            es=B*(np.sqrt(d)+tail); em=M*(np.sqrt(d*(d+1)/2)+tail)
            if np.linalg.norm(s_noise)<=es and op(l_noise)<=em and op(g_noise)<=em:
                guards+=1;good_events+=1
                St=S+s_noise; Lt=L+l_noise; Gt=G+g_noise
                Gbar=pos(Gt+em*np.eye(d))
                assert np.linalg.eigvalsh(Gbar-G).min()>=-1e-9
                noisy_mid=St+(Lt+.5*Gt)@u
                bn=es+1.5*em*np.linalg.norm(u)+.5*np.sqrt(max(0.,op(Gbar)*(u@Gbar@u)))
                en=np.linalg.norm(exact-noisy_mid)
                assert en<=bn+1e-9
                noise_ratios.append(en/bn)
            count+=1
        print(family,R,*(f'{v:.8g}' for v in [np.median(widths),np.median(ratios),max(ratios),max_atom_sq[family]]),guards,f'{max(noise_ratios):.8g}')
# Explicit Huber contact, x unit and residual exactly at the positive kink.
g=value_score_h(np.array([.5]),'huber')[1];lo,hi=envelopes(np.array([.5]),np.array([.1]),'huber')
assert (g[0]/.5)**2+lo[0]**2+(hi[0]-lo[0])**2==2
print('total',count,'guard_events',good_events,'max objective envelope violation',max_violation,'Huber radius squared contact',2)
