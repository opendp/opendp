"""Independent validation of simple dimensionless regression calibration."""
import itertools as it, math,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from study import calibrate,draw,lr_trial,summarize


def main():
    r=np.random.default_rng(223210); groups=defaultdict(lambda:defaultdict(list))
    for d in (2,4,8,16,32,64):
        baseline=calibrate(d,[1/8,1/4,1/8,1/8,1/(8*d)])
        # A=C=2, B=D=1 and T=5+2/d, with exact squared sensitivity 57/4.
        # Same weights without trace amplification for an ablation.
        simple=calibrate(d,[2,1,2,1,5+2/d]); unamp=calibrate(d,[2,1,2,1,2/d]); block=calibrate(d,[1/6,1/12,1/12,1/12,1/3])
        # Name simple multi_minimax to activate the paired congruence test in lr_trial.
        strategies={'base':baseline,'multi_minimax':simple,'simple_unamplified':unamp,'block_minimax':block}
        for n,rho,shape,mean,energy,trial in it.product((256,4096),(.1,1.,8.),(False,True),(0.,.4),(.25,.9),range(4)):
            x,testdraw=draw(r,d,n,shape,mean,energy);test=testdraw(384)
            for signal,intercept in it.product((.15,.8,2.,5.),(0.,.5)):
                beta=r.normal(size=d);beta*=signal/np.linalg.norm(beta);y=np.clip(x@beta+intercept+r.normal(scale=.15,size=n),-1,1)
                for m,v in lr_trial(r,x,test,y,rho,strategies).items():groups[d,n,rho,shape,mean,energy,signal,intercept][m].append(v)
        print('completed',d,flush=True)
    def subgroup(predicate):
        ratios=defaultdict(list)
        for k,v in groups.items():
            if predicate(k):
                b=np.mean(v['base'],axis=0)
                for m,w in v.items():ratios[m].append(np.mean(w,axis=0)/b)
        return {m:{metric:[float(np.median(a)),float(np.quantile(a,.9)),int(np.sum(a<1-1e-10)),len(a)] for metric,a in zip(('prediction','slopes','intercept'),np.array(v).T)} for m,v in ratios.items()}
    result=dict(configurations=len(groups),evaluations=sum(sum(map(len,v.values())) for v in groups.values()),all=subgroup(lambda k:True),by_dimension={d:subgroup(lambda k,d=d:k[0]==d) for d in (2,4,8,16,32,64)},by_size={n:subgroup(lambda k,n=n:k[1]==n) for n in (256,4096)},by_signal={s:subgroup(lambda k,s=s:k[6]==s) for s in (.15,.8,2.,5.)},by_rho={rho:subgroup(lambda k,rho=rho:k[2]==rho) for rho in (.1,1.,8.)})
    Path(__file__).with_name('validation-results.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
