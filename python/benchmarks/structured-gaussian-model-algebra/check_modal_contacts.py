"""Finite modal-contact design; ideal arithmetic numerical diagnostics."""
import itertools
import numpy as np


def contacts(h, widths, count=True, self_fields=None, edges=None):
    """Trace/count outer products + mode-local irrep energy coefficients."""
    b = len(widths)
    self_fields = tuple(range(b)) if self_fields is None else self_fields
    edges = tuple(itertools.combinations(range(b), 2)) if edges is None else edges
    trace = [(j,a) for j in range(h) for a in self_fields]
    blocks = [(j,a,a) for j in range(h) for a in self_fields if widths[a]>1]
    blocks += [(j,a,c) for j in range(h) for a,c in edges]
    C, v = [], []
    for modes in itertools.product(range(-1,h), repeat=b):
        e = np.array([[int(m==j) for m in modes] for j in range(h)])
        u = ([1.] if count else [])+[e[j,a]/np.sqrt(widths[a]) for j,a in trace]
        C.append(np.outer(u,u))
        v.append([e[j,a]**2*(1-1/widths[a]) if a==c else e[j,a]*e[j,c]
                  for j,a,c in blocks])
    w = np.array([widths[a]*(widths[a]+1)/2-1 if a==c else 2*widths[a]*widths[c]
                  for j,a,c in blocks])
    return np.array(C),np.array(v),w,trace,blocks


def solve(C,V,w,trace_weight=None):
    """Dual mixture, explicit feasible primal and certified gap (ideal equations)."""
    m,n,_ = C.shape
    W = np.ones(n) if trace_weight is None else np.array(trace_weight)
    Wroot = np.sqrt(W)
    def eval_mix(p):
        M = np.einsum('i,ijk->jk',p,C)
        v = p@V
        if n:
            eig,U = np.linalg.eigh(M*Wroot[:,None]*Wroot[None,:])
            eig = np.maximum(eig,1e-15)
            K = ((U/np.sqrt(eig))@U.T)*Wroot[:,None]*Wroot[None,:]
            s = np.sqrt(eig).sum()
        else: K = M; s = 0.
        v_safe = np.maximum(v,1e-15)
        k = np.sqrt(w/v_safe)
        s += np.sqrt(w*v_safe).sum()
        scores = np.einsum('ij,kij->k',K,C)+V@k
        return s,K,k,scores
    p = np.full(m,1/m)
    for iteration in range(30000):
        s,K,k,scores = eval_mix(p)
        if scores.max()/s-1 < 1e-8:
            break
        p *= scores/s
        p /= p.sum()
    ok = scores.max()/s-1 < 1e-5
    denom = scores.max()
    O,t = K/denom,k/denom
    primal = (np.dot(W,np.diag(np.linalg.inv(O))) if n else 0.)+np.dot(w,1/t)
    lower = s*s
    return O,t,primal,lower,ok


def source_modal(h,widths,blocks):
    p,q=widths
    A=np.zeros((h+2,1+2*h)); A[0,0]=2
    for j in range(h):
        A[0,1+2*j:3+2*j]=[-np.sqrt(p),-np.sqrt(q)]
        A[j+1,1+2*j:3+2*j]=A[-1,1+2*j:3+2*j]=[np.sqrt(p),-np.sqrt(q)]
    O=(np.eye(1+2*h)+A.T@A)/5
    t=np.array([1 if a==c else 2 for j,a,c in blocks])/5
    return O,t


def run():
    rng=np.random.default_rng(291182)
    # Source normalized full augmented scatter MSE, not coefficient risk.
    for h in [1,2,3,5,8]:
        C,V,w,trace,blocks=contacts(h,[3,1])
        O0,t0=source_modal(h,[3,1],blocks)
        assert np.max(np.einsum('ij,kij->k',O0,C)+V@t0)<=1+1e-12
        old=np.trace(np.linalg.inv(O0))+w@(1/t0)
        O,t,upper,lower,ok=solve(C,V,w)
        score=np.max(np.einsum('ij,kij->k',O,C)+V@t)
        print('modal',h,'contacts',len(C),'source',old,'optimized',upper,'dual',lower,'ratio',upper/old,'gap',(upper-lower)/upper,'max',score,'success',ok)
        assert score<=1+1e-12 and upper<=old+1e-7 and (upper-lower)/upper<1e-5
        # Attainable atoms plus random independent Frobenius-bound fields.
        for _ in range(100):
            X=rng.normal(size=(h,4,3));Y=rng.normal(size=(h,4,1))
            X*=rng.random()**.5/np.linalg.norm(X);Y*=rng.random()**.5/np.linalg.norm(Y)
            xs=X.swapaxes(1,2)@X;ys=Y.swapaxes(1,2)@Y;xy=X.swapaxes(1,2)@Y
            energies=np.column_stack([np.trace(xs,axis1=1,axis2=2),ys[:,0,0]])
            u=np.r_[1.,(energies/np.sqrt([3,1])).ravel()]
            v=np.array([np.linalg.norm(xs[j])**2-energies[j,0]**2/3 if a==c else np.linalg.norm(xy[j])**2 for j,a,c in blocks])
            assert u@O@u+v@t<=1+1e-12
    # Selected OLS/IV: use precisely the self/cross fields needed.
    for widths,self_fields,edges,label in [([3,1],[0],[(0,1)],'OLS'),([4,3,1],[0],[(0,1),(0,2)],'IV')]:
        C,V,w,trace,blocks=contacts(1,widths,count=False,self_fields=self_fields,edges=edges)
        O,t,upper,lower,ok=solve(C,V,w)
        # Unit precision source IV/OLS (normalized vec cross).
        radius2=1+len(edges)
        old=radius2*(len(trace)+sum(w[k] if a==c else w[k] for k,(j,a,c) in enumerate(blocks)))
        print(label,'source unit weights risk',old,'optimized',upper,'dual',lower,'gap',(upper-lower)/upper,'success',ok)
        assert (upper-lower)/upper<1e-5 and upper<=old+1e-7
    # Three scalar fields: rank relaxation is genuinely larger for a
    # noncommuting/general contrast (already with one observation).
    L=3*np.eye(3)-np.ones((3,3))
    signs=np.array(list(itertools.product([-1,1],repeat=3)))
    exact=np.max(np.einsum('ni,ij,nj->n',signs,L,signs))
    relaxed=np.trace(L@(1.5*np.eye(3)-.5*np.ones((3,3))))
    print('three-ball rank relaxation gap',exact,relaxed)
    assert exact==8 and relaxed==9

if __name__=='__main__':run()
