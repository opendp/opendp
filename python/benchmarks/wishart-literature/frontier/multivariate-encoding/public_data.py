"""Held-out observational-data validation on the packaged Palmer Penguins."""
import itertools
import json
from pathlib import Path

import numpy as np
from plotnine.data import penguins
from threadpoolctl import threadpool_limits
from encoding import Encoding
from study import rounded, solve


def clip(x):
    return x/np.maximum(1,np.linalg.norm(x,axis=1,keepdims=True))


def main():
    # All preprocessing is public for this benchmark. The numeric offsets and
    # scales are fixed, not learned on the pseudo-private training splits.
    frame=penguins.dropna(subset=['bill_length_mm','bill_depth_mm','flipper_length_mm','body_mass_g','sex'])
    X=(frame[['bill_length_mm','bill_depth_mm']].to_numpy()-[45,18])/[25,10]
    Y=clip((frame[['flipper_length_mm','body_mass_g']].to_numpy()-[200,4000])/[60,3000])
    extra=np.column_stack((frame.species=='Gentoo',frame.species=='Chinstrap',frame.sex=='male'))-.5
    rng=np.random.default_rng(86104);rows=[]
    for mixed,n,rho,fixed in itertools.product((False,True),(128,256),(.25,2.,8.),(False,True)):
        x=clip(np.column_stack((X,extra)) if mixed else X)
        Z=np.column_stack((x,np.ones(len(x))));d=x.shape[1];q=Y.shape[1]
        enc=[Encoding(d,q,n if fixed else None,s) for s in ('augmented','deficits','contrast')]
        if not fixed:enc.append(rounded(d,q))
        losses=[];oracle_prediction=[]
        for _ in range(120):
            idx=rng.permutation(len(x));train,test=idx[:n],idx[n:]
            z,y=Z[train],Y[train];g,c,Q=z.T@z,z.T@y,y.T@y
            b0=np.linalg.lstsq(z,y,rcond=None)[0];res0=y-z@b0;R0=res0.T@res0/n
            yhat=Z[test]@b0;oracle_prediction.append(np.mean(np.sum((Y[test]-yhat)**2,axis=1)))
            standard=rng.normal(size=enc[0].size);trial=[]
            for e in enc:
                G,C,R=e.decode(e.encode(g,c,Q)+e.noise_scale(rho)*standard)
                b,S=solve(G,C,R,e.floor(rho));pred=Z[test]@b;dr=S-R0
                trial.append([np.mean(np.sum((pred-yhat)**2,axis=1)),np.mean(np.sum((pred-Y[test])**2,axis=1)),np.sum((b[-1]-b0[-1])**2),np.sum(dr**2),np.trace(dr)**2])
            losses.append(trial)
        rows.append(dict(mixed=mixed,n=n,rho=rho,fixed=fixed,oracle_prediction_mse=float(np.mean(oracle_prediction)),losses=np.mean(losses,axis=0).tolist()))
    summary={}
    for fixed in (False,True):
        l=np.array([r['losses'] for r in rows if r['fixed']==fixed]);ratio=l/l[:,:1]
        summary[str(fixed)]=dict(median_vs_augmented=np.median(ratio,axis=0).tolist(),median_vs_contrast=np.median(l/l[:,2:3],axis=0).tolist(),wins_vs_contrast=np.mean(l<l[:,2:3],axis=0).tolist())
    out=dict(dataset='Palmer Penguins (plotnine.data.penguins)',complete_rows=len(X),configurations=len(rows),evaluations=sum(len(r['losses'])*120 for r in rows),metrics=['heldout_prediction_perturbation','heldout_prediction_mse','intercept','residual_covariance','residual_trace'],strategies=['augmented','deficits','contrast','rounded (private count only)'],summary=summary,rows=rows)
    Path(__file__).with_name('public-results.json').write_text(json.dumps(out,indent=2)+'\n');print(out['complete_rows'],out['configurations'],out['evaluations'],json.dumps(summary,indent=2))

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
