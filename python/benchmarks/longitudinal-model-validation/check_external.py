"""Optional statsmodels reference at phi=0; dense scalar checks at all grid shapes."""
import numpy as np
from scipy.optimize import minimize
from scipy.linalg import cho_factor, cho_solve
import stage_a as a
import stage_a_likelihood as b

def scalar_check():
    z,s=a.generate(42,7,a.REGIMES['A1']);z,_=a.clip(z)
    e,_=b.residual(z,a.BETA,a.R);e=e/a.R
    m=b.moments(e,s);Q=b.quad(*m[:2],m[2]);A=b.quad(*m[:2]);err=0.
    for i,(phi,vi,vg) in enumerate(b.GRID):
        p=0.;j=0
        for n in s:
            R=phi**np.abs(np.arange(a.T)[:,None]-np.arange(a.T))+vi
            V=np.kron(np.eye(n),R)+vg*np.ones((n*a.T,n*a.T))
            y=e[j:j+n].ravel();j+=n;p+=y@cho_solve(cho_factor(V),y)
        err=max(err,abs(p-Q[i,0,0]))
        np.testing.assert_allclose(p,Q[i,0,0],rtol=1e-10,atol=1e-10)
        assert .97*p-1e-10<=A[i,0,0]<=1.03*p+1e-10
    print('scalar dense check max abs difference',err)

def external():
    import pandas as pd
    import statsmodels
    import statsmodels.formula.api as smf
    print('statsmodels',statsmodels.__version__)
    Z,s=a.generate(234510,32,(0,.5,.5));m=len(Z);g=np.repeat(np.arange(len(s)),s)
    df=pd.DataFrame(Z.reshape(-1,4),columns=['one','within','between','y'])
    df['group']=np.repeat(g,a.T);df['person']=np.repeat(np.arange(m),a.T).astype(str)
    st=a.stats(Z,s)
    for rem in (False,True):
        def fun(t):return a.profile(*a.quad(st,(0,*t)),m,rem)[0]
        f=minimize(fun,[.5,.5],bounds=[(0,20)]*2,method='L-BFGS-B',options={'ftol':1e-14,'gtol':1e-7})
        obj,beta,sc=a.profile(*a.quad(st,(0,*f.x)),m,rem);ours=np.r_[beta,sc,sc*f.x]
        mod=smf.mixedlm('y ~ within + between',df,groups='group',re_formula='1',vc_formula={'person':'0+C(person)'})
        fit=mod.fit(reml=rem,method='lbfgs',maxiter=500)
        ext=np.r_[fit.fe_params,fit.scale,fit.vcomp[0],np.asarray(fit.cov_re)[0,0]]
        print('REML',rem,'convergence',f.success,fit.converged,'ours',ours,'external',ext,'max diff',np.max(abs(ours-ext)))
        assert f.success and fit.converged
        np.testing.assert_allclose(ours,ext,rtol=2e-3,atol=2e-4)

if __name__=='__main__':
    scalar_check()
    external()
