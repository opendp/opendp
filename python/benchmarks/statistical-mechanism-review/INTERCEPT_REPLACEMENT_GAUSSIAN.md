# Fixed-size intercept-aware Gaussian workload allocation

2026-11-29. Ideal arithmetic, one row replacement, fixed public row count, independently unit-L2-bounded x in R^d (d>=2) and y in R^q (q>=1). Selected moments G=xx^T sum, S=feature sum, C=cross-product, Y=target sum, and m=mass only if private. Optional row weights in [0,1], multiplying all five moments. Follows INTERCEPT_WORKLOAD_GAUSSIAN.md and STAR_WORKLOAD_GAUSSIAN.md. A replacement is two symmetric edits; not an add/remove calibration. No production edits or empirical estimator-utility claim.

## 1. Exact angular reduction

Use precisions g,s,b,t on traceless G,S,C,Y respectively. The public invariant score objective from INTERCEPT_WORKLOAD_GAUSSIAN is

    A/g+S_w/s+B/b+Y_w/t+M Var(N_m)+E Var(N_e),

where e=tr G, A=L²*((d+1)/2-1/d), S_w=d*J²+L², B=d*q, Y_w=q, M=J², E=L²/d², with public independent slope/intercept balls L,J>0. Omit mass loss when mass is public. All precisions normalized to unit squared sensitivity; multiply risks by 1/(2 rho). The complete invariant family permits an arbitrary scalar mass/energy covariance. Symmetry averaging preserves feasibility and does not increase the supremum of the score losses, so comparisons extend to all fixed Gaussian covariances on the retained statistic. This is a score surrogate, not nonlinear parameter risk.

Unit-energy old/new rows have feature inner product a in [-1,1] and target inner product z in [-1,1]. Their energy and mass differences vanish. Their squared encoded difference is

    2[g(1-a²)+s(1-a)+b(1-a*z)+t(1-z)].

It is affine in z, so choose z=+1 or -1, both attainable even for q=1. For each sign, maximize the concave quadratic over a at a_z=clip(-(s+b*z)/(2*g),-1,1). Every a is attainable for d>=2. Thus exact angular constraint is R(g,s,b,t)<=1, where

    R = max_{z=+-1} 2[g(1-a_z²)+s(1-a_z)+b(1-a_z*z)+t(1-z)].

This is a necessary constraint for every invariant encoding, irrespective of scalar precision. It also equals the full replacement sensitivity for ordinary blockwise Frobenius precision g on G, and is the same two-inner-product box optimization used in the staging backend, with a simpler endpoint reduction because target Gram is absent. For g=0 use the corresponding linear endpoint. Do not claim exactness of this angular envelope on restricted intercept-augmented or dependent derived domains, or central dimension one.

## 2. Public mass: near-optimality certificate

Dropping the energy loss gives the lower bound

    LB = min A/g+S_w/s+B/b+Y_w/t, subject to R<=1.

This is a strictly convex four-precision problem (R is a supremum of linear forms) with a scale normalization, hence only three independent ratios. The radial certificate in MULTIBLOCK_GAUSSIAN is sufficient to retain exactly R while adding (g+s+b)*(Delta e)^2 to the ordinary full Gram norm. In detail set u,v to old/new feature energies, and j,l to target energies. At fixed inner products, u²+v²+(u-v)²<=2, u+v+(u-v)²<=2, u*j+v*l<=u+v and j+l<=2. Substitute to cancel all additional radial terms. The resulting squared change is bounded by the angular maximum and attains it at unit radii. Thus encode energy at raw-energy precision h_e=g/d+g+s+b, with traceless Gram precision g and other weights unchanged. No other covariance machinery is required.

At an exact reduced optimizer, UB=LB+E/h_e and

    UB/opt - 1 <= E/(h_e LB)
                 <= (E/A)/(1+1/d)
                 = 2/[(d+1)(d-1)(d+2)].

This is the same cubic-in-d bound as the no-intercept star workload. It does not need a bound relating J and L. Optimizing the three ratios numerically in research does not establish that a runtime optimizer is worthwhile; see section 4 for a witness certificate on any candidate.

## 3. Private weight mass: exact reduction with one additional scalar

A weight-w contribution lies in the convex hull of the zero contribution and hard unit-weight rows, so check unit-unit and zero-unit replacement separately. Zero is attainable when the allowed weight range includes zero. A fixed row count does not make mass public. Let H be the precision matrix on (m,e) and c_eff=[1,1]^T H [1,1]. The unit-energy zero-unit witness forces

    c_eff + t + k <= 1,   k=(1-1/d)*g+s+b.

Cauchy-Schwarz gives Var(N_m)>=1/c_eff. Consequently the reduced loss (omitting only E Var(N_e)) has lower bound

    LB = min A/g+S_w/s+B/b+Y_w/t+M/c,
         R<=1, c+t+k<=1, g,s,b,t,c>0.

This bound is attained for the reduced loss by a direct encoding: sqrt(c)*m and sqrt(k)*(m-e) instead of the scalar mass/trace pair. Keep the other four block weights. For zero-unit the squared encoded norm is bounded by c+t+k via the energy corners as in the addition proof. For unit-unit, mass cancels and the added energy precision relative to full Frobenius is k-g/d=(1-2/d)*g+s+b, nonnegative and <=g+s+b, so section 2's radial certificate applies. Weighted replacements follow by joint convexity of squared norm. This requires no extra release. Decode e=m-(m-e); Var(N_e)=1/c+1/k.

Because R>=2(g+s+b+2*t) at a=0,z=-1, and M>0 makes c=1-t-k optimal, c>=k+3*t+2*g/d>=k. Thus

    UB/opt-1 <= E*(1/c+1/k)/LB
              <= 2 E/((1-1/d)*A)
              = 4/[(d-1)²(d+2)].

This is again a cubic-in-d gap, uniform over positive coefficient bounds, and valid when zero and hard rows are attainable. This formulation also applies to a public outer weighted domain when the actual restricted domain's optimum is not claimed. In particular it is not a proof of an optimal design for a fixed total weight, for separately released unweighted count, or for rows that are changed across protected groups.

## 4. Lower-bound certificates without trusting the optimizer

For any candidate positive precisions, construct two actual angular witnesses at a_+ and a_- and target inner product +1 or -1. Their nontrivial block squared norms are

    v_z = (2(1-a_z²),2(1-a_z),2(1-a_z*z),2(1-z)).

For private mass append zero to these and include the unit-vs-zero witness v_0=(1-1/d,1,1,1,1), where the last coordinate refers to c_eff. For any probability vector p over these witnesses, let vbar=sum p_i v_i. Every feasible reduced precision satisfies vbar dot precision<=1. Thus Cauchy-Schwarz gives the lower bound

    L(p)=(sum_j sqrt(W_j*vbar_j))²,

where W=(A,S_w,B,Y_w[,M]). This is a lower bound for the *full* Gaussian optimum, as trace loss was omitted. It is valid even if the candidate and witness-mixture optimizers fail to converge. Maximize L(p) only in research; any probability vector is admissible. For an exact reduced optimum, KKT shows that a mixture of the active angular contacts and (if applicable) the zero-unit constraint attains the reduced optimum. The proof is the usual supporting hyperplane for the convex reciprocal objective: its gradient is a nonnegative combination of active witness vectors; normalize coefficients to obtain p and equality in Cauchy-Schwarz. Compact angular domain and strict feasibility justify KKT. The angular maximizers at given positive g are unique for each sign. Thus at most three witnesses suffice, without large grids or new covariance solvers.

## 5. Comparison against the current trace-aware default

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa linear_model/_make_private_linear_regression.py; previous gaussian.py inspection at that head. Unit feature and response radii, fit_intercept=True, l1_ratio=0, public size. Current base precisions g=.25,s=.5,b=t=4/9 and scalar augmentation k0=g+s+b. For public mass, raw energy precision g/d+k0. For private mass (weighted), baseline mass precision .25, scalar precision [[.25+k0,-k0],[-k0,g/d+k0]], both calibrated with R (which also exceeds the zero-unit squared bound). The comparisons below are against this actual trace-aware baseline, not the older augmented-ball mechanism.

q=1, J=1+L. Optimized reduced weights in research using SLSQP; rescale candidate to satisfy exact R and zero-unit bound, then evaluate the full score objective. For each candidate evaluate the witness-mixture lower bound in section 4. Rounded numerical ratios are diagnostics, not outward-certified numerical enclosures.

| d | L | Public mass score reduction | Private mass score reduction | Public gap UB/L(p)-1 | Private gap UB/L(p)-1 |
|---:|---:|---:|---:|---:|---:|
| 8 | .25 | 8.3975% | 17.0114% | .001686% | .002657% |
| 8 | 1 | 20.0141% | 28.3070% | .011247% | .019665% |
| 8 | 4 | 43.9184% | 48.7834% | .032954% | .060360% |
| 20 | .25 | 9.3783% | 13.3950% | .000106% | .000171% |
| 20 | 1 | 21.4063% | 25.2739% | .000763% | .001316% |
| 20 | 4 | 44.4398% | 46.7397% | .002286% | .004091% |

The two numerical solver failures among these twelve cases were SLSQP status flags for (public,d=20,L=.25) and (private,d=20,L=4); the rescaled candidate and independently evaluated dual bound still give the small gaps shown. The analytic gap bound in sections 2/3 assumes the exact reduced minimizer; for an approximate solution use section 4's explicit candidate/lower-bound pair. No optimizer status flag is a mathematical certificate.

## 6. Reproducible numerical checks

Executed NumPy/SciPy in this pass. Seed 20261129, 50 randomized configurations per adjacency case (100 total); d from {2,4,8,20,64}, q from 1..4, L=exp(U[-2,2]), J=1+L. Each uses 1000 random feasible pairs of independently uniform-ball x,y and optional uniform weights (100,000 pairs total). Maximum normalized squared change .9677891134. All sampled bounds passed. Maximum numerical reduced-loss gap relative to witness LB 4.34e-10; max full-loss gap .0269111 (low-dimensional configurations). SLSQP returned a non-success status for 12/100, despite rescaling and tight witness bounds. This is additional reason not to put an optimizer in the production path. No native tests or actual model benchmark.

Core reproduction for candidate and dual (positive precisions and q,d,L,J public):

```python
import numpy as np
from scipy.optimize import minimize

def allocation(d,q,L,J,private):
    alpha=1-1/d
    W=np.array([L**2*((d+1)/2-1/d),d*J**2+L**2,d*q,q]
               +([J**2] if private else []))
    E=L**2/d**2
    def witnesses(p):
        g,s,b,t=p[:4]
        z=np.array([1.,-1.])
        a=np.clip(-(s+b*z)/(2*g),-1,1)
        V=np.stack([2*(1-a*a),2*(1-a),2*(1-a*z),2*(1-z)],axis=1)
        if private:
            V=np.vstack([np.c_[V,np.zeros(2)],[alpha,1,1,1,1]])
        return V
    def con(p): return 1-witnesses(p)@p
    f=lambda p: np.sum(W/p)
    sol=minimize(lambda p:f(p)/W.sum(),np.full(len(W),.05),
        jac=lambda p:-W/p**2/W.sum(),bounds=[(1e-9,1)]*len(W),
        constraints=[dict(type="ineq",fun=con,jac=lambda p:-witnesses(p))],
        method="SLSQP",options={"ftol":1e-12,"maxiter":500})
    p=sol.x/max(1-con(sol.x))
    g,s,b,t=p[:4]; k=alpha*g+s+b
    # Optimize mass at fixed nontrivial weights, satisfying zero-unit constraint.
    if private: p[-1]=1-t-k
    V=witnesses(p)
    root=lambda a: np.sqrt(np.maximum(0,a@V)*W).sum()
    dual=minimize(lambda a:-root(a),np.ones(len(V))/len(V),
        bounds=[(0,1)]*len(V),
        constraints=[dict(type="eq",fun=lambda a:a.sum()-1)],
        method="SLSQP",options={"ftol":1e-13,"maxiter":500})
    mix=np.maximum(dual.x,0); mix/=mix.sum()
    lb=root(mix)**2
    ub=f(p)+E*(1/p[-1]+1/k if private else 1/(g/d+g+s+b))
    return p,lb,ub,sol.success
```

For sampling, draw independent standard Gaussian directions normalized to unit length then multiply each by U^(1/d) for its dimension, using weights U for private mass and one otherwise. Compute actual Gram, sum and cross differences in isometric coordinates; use the scalar precision from sections 2/3. The validation used the equivalent inner-product formula for squared norms. Proofs are primary; floating-point root evaluation, scaling and accumulation are not certified.

## 7. Library implications and next research

All ordinary intercept regression moments now have a common design: optimize major-block allocation on public loss, then encode trace or mass/deficit with existing small factor. Do not add a runtime SDP, numerical optimization dependency or coefficient-radius parameter solely for this surrogate. Benchmark a few simple public ratio rules, e.g. reference L,J from normalized model and dimension, against both current trace-aware defaults and the best research objective. Use actual decoder covariance for spectral flooring when changing weights. A good score proxy need not produce the best predictions, coefficients or low-rank reconstructions. For any nonlinear estimator comparison, use the actual same clipped objective, matched privacy, and meaningful competing mechanisms. The immediate next question is whether public minimax-regret allocations across reference coefficients give robust defaults without a tuned L/J; that would be more valuable than continuing to refine negligible trace gaps. Preserve independent research agendas; no production changes.
