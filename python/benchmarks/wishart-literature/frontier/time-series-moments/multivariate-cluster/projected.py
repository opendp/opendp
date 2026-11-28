"""Exact score-workload projection of the full fourth-order mechanism."""
import itertools
from functools import lru_cache
import numpy as np
from study import svec, trace_noise


@lru_cache(maxsize=None)
def layout(d):
    k=d+1
    pairs=list(itertools.combinations_with_replacement(range(k),2))
    m=len(pairs)
    # Retain all diagonal entries (including the response-only diagonal),
    # and entries sharing at least one predictor index.
    selected={(i,i) for i in range(m)}
    for k in range(d):
        row=[i for i,pair in enumerate(pairs) if k in pair]
        selected.update(itertools.combinations_with_replacement(row,2))
    ij=np.array(sorted(selected))
    i,j=ij.T
    # Index in row-major upper triangle, without materializing the full tensor.
    indices=i*m-i*(i-1)//2+j-i
    return i,j,indices


def moment(M):
    w=svec(M); i,j,_=layout(M.shape[-1]-1)
    out=np.zeros(len(i))
    for start in range(0,len(i),128):
        a,b=i[start:start+128],j[start:start+128]
        out[start:start+128]=np.einsum('ni,ni->i',w[:,a],w[:,b])/len(w)*np.where(a==b,1.,np.sqrt(2))
    return out


def coefficients(beta):
    beta=np.atleast_2d(beta); d=beta.shape[-1]; k=d+1
    v=np.column_stack([-beta,np.ones(len(beta))]); e=np.eye(k)[:d]
    s=svec((e[None,:,:,None]*v[:,None,None,:]+v[:,None,:,None]*e[None,:,None,:])/2)
    i,j,_=layout(d)
    return s[...,i]*s[...,j]*np.where(i==j,1.,np.sqrt(2))


def noise(z,d,var):
    i,j,_=layout(d)
    return trace_noise(z,(i==j).astype(float),var)
