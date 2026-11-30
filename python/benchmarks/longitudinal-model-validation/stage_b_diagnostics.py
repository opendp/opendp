"""TASK-010 paired oracle-mean and loading-conditioning diagnostics."""
import argparse,itertools,json
import numpy as np
import stage_bc as bc
import stage_b_compare as b

def conditioning():
    for loading in ['tanh','collinear','zero']:
        d=bc.generate_b(200000,32,'interior',loading);D=np.array(d.loadings);r=b.residual(np.array(d.Z),d.beta)
        g,_=b.global_stats(r,D,d.sizes);w,z,m,pw,x,y,pm=b.projection(D,r,d.sizes)
        print(loading,'cross eigenvalues',np.linalg.eigvalsh(g[3]),'projection eigenvalues',np.linalg.eigvalsh(b.outer(w,m)+b.outer(pw,pm)),flush=True)

def run(reps):
    rows=[]
    for reg,g,rho in itertools.product(['interior','near'],[32,256],[.1,1.]):
        errors=[];shifts=[]
        for j in range(reps):
            d=bc.generate_b(200000+j,g,reg);dc,_=bc.clip(d,b.R);Z=np.array(d.Z);D=np.array(d.loadings);phi,vi,G=d.theta;truth=np.r_[1,phi,vi,b.sv(G)]
            rng=lambda k:np.random.default_rng(np.random.SeedSequence([400000+j,k]));beta=b.mean(np.array(dc.Z),rho/2,rng(1))
            a=np.array(b.projected(b.residual(Z,beta),D,d.sizes,rho/2,rng(3)))
            o=np.array(b.projected(b.residual(Z,d.beta),D,d.sizes,rho/2,rng(3)))
            e=np.stack([(a-truth)**2,(o-truth)**2]);errors.append(np.concatenate([e[:,:,:3],e[:,:,3:].sum(2,keepdims=True)],2));shifts.append((a-o)**2)
        e=np.array(errors);delta=e[:,0]-e[:,1];row=dict(regime=reg,groups=g,rho=rho,rmse=np.sqrt(e.mean(0)).tolist(),pilot_minus_oracle_mse=delta.mean(0).tolist(),se=(delta.std(0,ddof=1)/np.sqrt(reps)).tolist(),paired_shift_rms=np.sqrt(np.mean(shifts,0)).tolist());rows.append(row);print(reg,g,rho,np.round(row['rmse'],3).tolist(),flush=True)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reps',type=int,default=24);p.add_argument('--output',default='stage_b_diagnostics_results.json');args=p.parse_args();conditioning();json.dump(dict(reps=args.reps,rows=run(args.reps)),open(args.output,'w'),indent=2)
