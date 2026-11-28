"""Aggregate trial means before comparing configurations (lower is better)."""
from collections import defaultdict
from pathlib import Path
import json
import numpy as np

DATA = json.loads(Path('results.json').read_text())
metrics = {'pca': ['affine', 'subspace', 'mean', 'covariance', 'trace', 'eigenvalues', 'count'], 'regression': ['mse']}
means = defaultdict(list)
for task,d,n,budget,spike,trial,fixed,flag,method,loss,seconds in DATA['raw']:
    means[task,d,n,budget,spike,fixed,flag,method].append(loss)
means = {k: np.mean(v, axis=0) for k,v in means.items()}
summary = []
for task, pairs in [('pca', [('wishart','nuclear_swap'),('wishart','laplace'),('gaussian','analyze_gauss')]), ('regression', [('wishart','nuclear_swap'),('wishart','laplace'),('gaussian','adassp'),('wishart_empirical','wishart'),('nuclear_empirical','nuclear_swap'),('wishart_empirical','nuclear_empirical')])]:
    for candidate, baseline in pairs:
        ratios = defaultdict(list)
        for key, v in means.items():
            if key[0] != task or key[-1] != candidate:
                continue
            base = means[(*key[:-1], baseline)]
            for metric, a,b in zip(metrics[task],v,base):
                if b > 0:
                    ratios[metric].append(float(a/b))
        for metric, values in ratios.items():
            v=np.array(values)
            summary.append(dict(task=task,candidate=candidate,baseline=baseline,metric=metric,median=float(np.median(v)),p10=float(np.quantile(v,.1)),p90=float(np.quantile(v,.9)),wins=int((v<1).sum()),configurations=len(v)))
noise = defaultdict(list)
for d, trial, method, spectral, frobenius in DATA['noise']:
    noise[d,method].append([spectral,frobenius])
noise = [dict(d=d,method=m,spectral=float(np.mean(v,axis=0)[0]),frobenius=float(np.mean(v,axis=0)[1])) for (d,m),v in sorted(noise.items())]
paper = defaultdict(list)
for d,n,budget,spike,trial,error in DATA['covariance_paper']:
    paper[d,n,budget,spike].append(error)
paper_ratios = defaultdict(list)
for (task,d,n,budget,spike,fixed,flag,method),v in means.items():
    if task=='pca' and fixed and not flag and method in ('wishart','nuclear_swap','laplace'):
        paper_ratios[method].append(float(v[3]*(n-1)/n/np.mean(paper[d,n,budget,spike])))
result = dict(estimator_evaluations=len(DATA['raw']),noise_evaluations=len(DATA['noise']),paper_covariance_evaluations=len(DATA['covariance_paper']),comparisons=summary,noise=noise,paper_covariance_ratios={k:dict(median=float(np.median(v)),wins=int(np.sum(np.array(v)<1)),configurations=len(v)) for k,v in paper_ratios.items()},diagnostics=DATA['diagnostics'])
Path('summary.json').write_text(json.dumps(result, indent=2)+'\n')
print(json.dumps(result,indent=2))
