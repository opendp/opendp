import itertools
import numpy as np


def test_categorical_weighted_replacement():
    # Exhaustive endpoint evaluation for two three-level blocks.
    levels=list(itertools.product(range(3),repeat=2))
    v=np.array([2.,3.])
    for w in ([.5,1.,1.5],[1.,1.,2.],[0.,0.,0.]):
        rows=[]
        for j,k in levels:
            e,f=np.eye(3)[[j,k]]
            for y in (-1.,0.,1.):
                rows.append(np.r_[np.sqrt(w[0])*e,np.sqrt(w[1])*f,
                    np.sqrt(w[2])*np.outer(e,f).ravel(),
                    np.sqrt(v[0])*y*e,np.sqrt(v[1])*y*f])
        brute=max(np.sum((a-b)**2) for a,b in itertools.product(rows,repeat=2))
        expected=max(2*sum(w[i] for i,A in enumerate(({0},{1},{0,1})) if A&S)
                     +2*sum(v[i] for i in S)+4*sum(v[i] for i in {0,1}-S)
                     for S in (set(),{0},{1},{0,1}))
        assert np.isclose(brute,expected)
        assert (brute <= 4*sum(v)+1e-10) == (w[0]+w[2]<=v[0] and w[1]+w[2]<=v[1])


def test_generic_sharpness():
    x=np.array([1.,0.]); z=np.array([.5,np.sqrt(.75)])
    assert np.isclose(np.sum((np.outer(x,x)-np.outer(z,z))**2)+np.sum((x+z)**2),4.5)


def test_linear_hat_rank():
    # 4 intervals, 5 knot evaluations and 4 interior evaluations.
    x=np.eye(5)
    x=np.vstack((x,(x[:-1]+x[1:])/2))
    moments=np.column_stack([x[:,i]*x[:,j] for i in range(5) for j in range(i,min(i+2,5))])
    assert np.linalg.matrix_rank(moments)==9
    assert np.linalg.matrix_rank(moments[1:]-moments[0])==8
