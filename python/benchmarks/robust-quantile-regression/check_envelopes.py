"""Independent check of all envelope scores and squares, including knots and tails."""
import numpy as np
from score_inference import GAMMA, hist
from score_envelopes import design


def check():
    theta, edges, R, L, J = design()
    rng = np.random.default_rng(48)
    y = np.r_[rng.uniform(-6, 6, 128), rng.choice(edges, 64), -100., 100., 0.]
    ids = rng.integers(len(theta), size=len(y))
    raw = np.stack([hist(np.array([yi]), edges, L) for yi in y], axis=1)
    h = [raw.sum(0, keepdims=True)]
    for w in (2**j for j in range(1, J+1)):
        g = raw.reshape(-1, w, len(y))
        h.append(g[:, :w//2, :].sum(1)-g[:, w//2:, :].sum(1))
    H = np.concatenate(h, axis=0)
    assert np.all(np.sum(H*H, axis=0) <= J+1+1e-10)
    got = np.einsum('ikl,li->ik', R[ids], H)
    b,k = theta[ids].T
    lo,hi = y-b-.025, y-b+.025
    al = np.clip(lo/np.where(lo>=0,k+.05,k-.05),-1,1)
    au = np.clip(hi/np.where(hi>=0,k-.05,k+.05),-1,1)
    vl = (np.minimum(np.maximum(np.abs(y-b)-.025,0)/(k+.05),1)**2-GAMMA)/(1-GAMMA)
    vu = (np.minimum((np.abs(y-b)+.025)/(k-.05),1)**2-GAMMA)/(1-GAMMA)
    want = np.column_stack([al,-au,vl,-vu])
    assert np.allclose(got, np.column_stack([want,want*want]), atol=1e-10)
    for _ in range(20):
        bc = b+rng.uniform(-.025,.025,len(y)); kc = k+rng.uniform(-.05,.05,len(y))
        a = np.clip((y-bc)/kc,-1,1); v = (a*a-GAMMA)/(1-GAMMA)
        assert np.all(want <= np.column_stack([a,-a,v,-v])+1e-10)
    print(f'Passed {len(y)} exact reconstruction checks and {20*len(y)} within-cell envelope checks.')


if __name__ == '__main__':
    check()
