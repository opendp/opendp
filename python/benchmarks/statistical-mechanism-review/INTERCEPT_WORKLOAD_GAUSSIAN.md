# Private mass and intercept-aware Gaussian workload allocation

2026-11-29. Ideal continuous Gaussian noise, fixed public covariance, row addition/removal adjacency. No private Jacobian, model benchmark, finite-precision guarantee or production implementation. Follows STAR_WORKLOAD_GAUSSIAN.md. This result does not cover fixed-size replacement with private mass.

## 1. Geometry and public score objective

Normalize feature x in the d-dimensional unit ball (d>=2), target y in the q-dimensional unit ball (q>=1), with clipped weight w in [0,1]. Select the weighted Gram G, cross-product C, feature sum S, target sum Y and mass m. Write e=tr G. These suffice for ridge with an unregularized intercept. All analysis is in normalized physical units; transform the regularization and coefficient bounds accordingly. The independent orthogonal actions on x and y imply that an optimal Gaussian precision for an invariant quadratic loss has scalar precisions g,s,b,t on the traceless Gram, S,C,Y, respectively, plus one arbitrary positive definite 2x2 precision on (m,e) (raw energy, not normalized trace). This uses the same symmetry argument as MULTIBLOCK_GAUSSIAN. A public affine mass should be removed instead; a private ordinary count alongside a weighted mass is a different workload.

For one row define u=||x||²,v=||y||². With unit weight the squared information norm is

    g*(1-1/d)*u²+s*u+b*u*v+t*v+[1,u]^T H [1,u].

Maximize over v at one, then over u at either zero or one by convexity. Scaling by w cannot increase the maximum. Thus exact feasibility with squared sensitivity budget one is determined by two constraints. The corners are attainable under independent full balls and w=1. On a restricted domain this is an upper envelope, not necessarily tight.

Let Theta be the normalized slope matrix and a the intercept vector. Define the public score objective

    sup_{||Theta||_F<=L, ||a||<=J} E[||N_C-N_G Theta-N_S a^T||_F²
                                    +||N_Y-Theta^T N_S-N_m a||²].

Here N denotes centered noise on the corresponding statistic. This is an objective on the perturbed augmented normal equations, not a confidence statement or the full nonlinear estimation error. It uses no private realized coefficients. For a weighted ridge solution with positive mass and public bound n on row count, L=sqrt(n)/(2 sqrt(lambda)) is sufficient when lambda>0 penalizes the slopes in the normalized summed objective: use weighted centered X,Y, whose centered weighted response norm is <=sqrt(n), and the usual singular-value bound. The intercept is mean_y-Theta^T mean_x, so J=1+L is sufficient. If no public n bound is available, L,J can instead be public reference radii, not guaranteed bounds on fitted coefficients. An empty or zero-mass dataset has no identified intercept; no uniform inverse bound for the augmented normal equations is implicit.

For invariant Gaussian noise, the score loss is exactly

    A/g + S_w/s + B/b + Y_w/t + M Var(N_m) + E Var(N_e)
    A=L²*((d+1)/2-1/d), S_w=d*J²+L²,
    B=d*q, Y_w=q, M=J², E=L²/d².

All quantities above omit the common factor 1/(2 rho) for a unit sensitivity budget. To see the formula, E[N_G²]=((d+1)/2-1/d)I/g+Var(N_e)*I/d². S noise contributes d*||a||²+||Theta||_F² times 1/s. All cross terms within a score block vanish by distinct orthogonal representations; possible covariance of mass and trace does not appear because they occur in different score blocks of a squared Euclidean loss. The supremum is attained over the independent public coefficient balls by taking both norms maximal; that coefficient pair need not be attainable on a particular dataset. For noninvariant covariances, averaging precision over the symmetry group cannot increase the supremum of the convex inverse-precision score losses. Thus the following comparisons are against all fixed Gaussian covariances, not just invariant ones.

## 2. Simple near-optimal allocation with direct mass/deficit encoding

Assume all displayed loss weights are positive, with limits when a weight is zero. Put alpha=1-1/d,

    K0=sqrt(alpha*A)+sqrt(S_w)+sqrt(B),
    Z=K0+sqrt(Y_w)+sqrt(M).

Drop only the nonnegative trace/energy error. The unit-energy contact requires

    alpha*g+s+b+t+[1,1]^T H [1,1] <= 1.

Cauchy-Schwarz implies Var(N_m) >= 1/([1,1]^T H [1,1]), since the mass functional applied to (1,1) is one. The global lower bound for the remaining score loss is therefore LB=Z² (ordinary square-root allocation). This argument does not assume independent mass and energy noise.

Choose actual precisions

    (g,s,b,t,c)=(sqrt(A/alpha),sqrt(S_w),sqrt(B),sqrt(Y_w),sqrt(M))/Z,
    k=alpha*g+s+b=K0/Z.

Encode the traceless Gram, S,C,Y at the indicated block weights and the two scalar coordinates independently as sqrt(c)*m and sqrt(k)*(m-e). At unit weight the squared contribution is

    alpha*g*u²+s*u+b*u*v+t*v+c+k*(1-u)².

At v=1 both energy corners are exactly one. Separate convexity proves the radius for all u,v,w. A raw normalized Gram can be split into its traceless and trace components in the existing scalar codec; the scalar factor is simply an invertible map between (normalized trace,mass) and (mass,deficit). There are exactly as many noise coordinates as requested nonpublic moments. Decode e from m minus the deficit. No additional Gram information or privacy release is needed.

This mechanism attains LB for the score loss with its trace term omitted. It has Var(N_m)=1/c and Var(N_e)=1/c+1/k. Hence

    UB=LB+E*(1/c+1/k),
    UB/opt-1 <= UB/LB-1 = E/Z*(1/sqrt(M)+1/K0).

Since Z>=K0+sqrt(M), K0>=sqrt(d)*J, and M=J², for J>=L>0,

    UB/opt-1 <= E/(J*K0) <= d^(-5/2).

This bound applies uniformly over q>=1, L>0 and J>=L. It is looser when d is small; at d=20 it is .055902%, independent of L and q. No numerical solver is needed. The covariance is not asserted to dominate the current baseline; the choice optimizes a particular public score loss. For explicit count/energy fidelity or a nonlinear reconstruction that substantially weights scalar information, use the full scalar design in section 3 or another objective. There is no guarantee against arbitrary non-Gaussian mechanisms.

The same construction applies to any positive invariant loss with additive weights (A,S_w,B,Y_w,M,E), with the exact displayed gap rather than the ridge-specific dimension-only bound. For a Gram/sum/count workload omit absent vector blocks (and their weights); use K0 for the remaining nontrivial energy-dependent blocks. If K0=0 or M=0, the construction is a limit; do not use a singular covariance on the identifiable full moment space.

## 3. Exact one-dimensional dual for the entire addition workload

A stronger research certificate is available without even optimizing a 2x2 matrix numerically. Use scalar coordinates f=(m-e,e), in which the two endpoint contributions are the two basis vectors. Let W_s be any positive definite scalar quadratic loss matrix in these coordinates. For the score objective,

    W_s=[[M,M],[M,M+E]].

For mixing weight p in [0,1], define a witness distribution which chooses a zero-energy x with probability 1-p, a uniformly random unit x with probability p, and an independent uniformly random unit y. These are attainable row contributions; Haar rotations/reflections can be replaced by their second-moment distributions. Its invariant second-moment matrix M_p is diagonal by representation: the total traceless Gram second moment is p*alpha, S and C each have total p, Y has total 1, and the scalar block is diag(1-p,p). The feature Gram scalar cross terms with traceless/vector representations vanish by invariance.

The general Gaussian lower bound in THEORY.md gives the squared root-trace certificate

    F(p)=[ K0 sqrt(p)+sqrt(Y_w)
           +sqrt((1-p) W_s[0,0]+p W_s[1,1]
                   +2 sqrt(p*(1-p)*det(W_s))) ]².

For score risk the inner scalar expression simplifies to M+pE+2 sqrt(p*(1-p)*M*E). Then

    opt = max_{0<=p<=1} F(p).

Proof of equality: on the nonpublic query space with positive retained loss weights, an interior maximizer exists when W_s is PD and an energy-dependent nontrivial block is present (the square-root terms have positive inward derivative at zero and the scalar determinant term has positive inward derivative at one). Let R=tr sqrt(M_p^(1/2) W M_p^(1/2)), where W is the full loss matrix. Construct

    H*= M_p^(-1/2) sqrt(M_p^(1/2) W M_p^(1/2)) M_p^(-1/2)/R.

It has tr(M_p H*)=1. Differentiating R at an interior optimum gives tr((M_1-M_0) H*)=0 (the derivative follows from differentiating the trace square root or its equivalent variational minimum). Thus tr(M_0 H*)=tr(M_1 H*)=1. By invariance these are the squared norms of the two endpoint contributions, and section 1 proves feasibility everywhere. The covariance loss equals R²=F(p). This is a global exact optimum by the lower bound, not a heuristic optimizer. The root-trace objective is concave in p, as is also apparent from the displayed scalar expression before squaring. The boundary/zero-weight cases can be treated by limits on the appropriate retained span; not needed for the positive-score case.

This certificate is an actual one-dimensional problem, not a generic SDP, for all invariant mass/energy losses with the specified selected star geometry. Numerical maximization is a diagnostic; the lower bound F(p) is valid for any chosen p, without a certified maximizer. No need to expose this optimizer in the library. The simple allocation is already close to exact for the score loss; a trace-heavy objective can justify the exact scalar factor. Public n (unweighted) removes the mass coordinate under replacement, and a different angular/corner analysis is needed there.

## 4. Comparison to the current intercept-aware default

Reopened opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, linear_model/_make_private_linear_regression.py; previously inspected _moments/gaussian.py at that exact head. For unit feature and response radii, variable size, fit_intercept=True and l1_ratio=0, the current implementation has base precisions g=.25,s=.5,b=.5,t=.5,c=.25, squared sensitivity 2, and adds 1.25*(m-e)^2. Compare against that *trace-aware* baseline, including its original trace term .25*e²/d. Use q=1, J=1+L, and normalized score loss. This is not a comparison against the earlier appended-constant implementation.

| d | L | New/current score loss | Analytic gap upper bound UB/LB-1 |
|---:|---:|---:|---:|
| 8 | .25 | .833801 | .01014% |
| 8 | 1 | .790731 | .06871% |
| 8 | 4 | .600360 | .19094% |
| 20 | .25 | .758694 | .00106% |
| 20 | 1 | .737554 | .00714% |
| 20 | 4 | .570436 | .01967% |

The exact dual numerical optimum is even closer to the candidate (at d=20 all six-or-fewer-digit reported ratios are within approximately 1e-7 relative; this numerical difference is not an outward-certified gap). The analytical gap above does not depend on numerical optimization. Actual prediction/coefficient error could prefer different public references. In particular a worst-case L derived from small lambda and large n can strongly prioritize Gram accuracy. These are public surrogate comparisons only, not data-adaptive tuning or a recommendation to add a public hyperparameter.

For production, reuse the current named moments, scalar factor and covariance adjoint. Public block weights and actual trace variance must be carried into spectral regularization correctly: the existing augmented spectral floor assumes the preexisting Gram/sum/mass weight normalization, so do not swap allocations without accounting for those noise scales. The score bound provides no uniform augmented inverse guarantee with an unregularized intercept. No default change proposed yet.

## 5. Executed diagnostics and handoff

Executed local NumPy/SciPy with seed 82915, five d values (2,4,8,20,64), 100 configurations each, L=exp(U[-4,4]), q uniformly integer 1..8, J=1+L. For each configuration calculated LB, UB, the numerical scalar dual maximum and 1000 sampled (u,v,w) triples. All 500,000 sensitivity samples satisfied the bound (max squared norm .996335397442461). All 500 analytical uniform gap checks passed; maximum ratio of the actual analytic gap bound to d^(-5/2) was .5524707625008887. Numerically checked LB<=dual<=UB to relative tolerance 1e-8. These are idealized diagnostics, not certified arithmetic. No noise sampled, native tests, actual estimator fits or private data. The analytical derivations establish the bounds independently.

Reproduction (NumPy and SciPy):

```python
import numpy as np
from scipy.optimize import minimize_scalar

rng = np.random.default_rng(82915)
for d in (2,4,8,20,64):
    for _ in range(100):
        L=np.exp(rng.uniform(-4,4)); q=int(rng.integers(1,9)); J=1+L
        A=L*L*((d+1)/2-1/d); E=L*L/d**2
        W=np.array([A,d*J*J+L*L,d*q,q,J*J])
        alpha=np.array([1-1/d,1,1,1,1.])
        roots=np.sqrt(alpha*W); Z=roots.sum(); K0=roots[:3].sum()
        g,s,b,t,c=np.sqrt(W/alpha)/Z; k=K0/Z
        lb=Z*Z; ub=lb+E*(1/c+1/k)
        def F(p):
            return (K0*np.sqrt(p)+np.sqrt(q)
                    +np.sqrt(J*J+E*p+2*np.sqrt(p*(1-p)*J*J*E)))**2
        res=minimize_scalar(lambda p:-F(p),bounds=(0,1),method="bounded",
                            options={"xatol":1e-15})
        dual=max(F(0),F(1),-res.fun)
        assert lb<=dual+1e-8*lb and dual<=ub+1e-8*ub
        assert ub/lb-1<=d**(-2.5)+1e-12
        u,v,w=rng.random((3,1000))
        Q=w*w*((1-1/d)*g*u*u+s*u+b*u*v+t*v+c+k*(1-u)**2)
        assert Q.max()<=1+1e-12
```

Next: fixed-size intercept-aware replacement. The target sum no longer simply maximizes independently from cross-product because both use y, and the feature sum likewise couples to the Gram/cross geometry. The previous star-only bound should not be transferred. Start with the existing exact two-inner-product box quadratic and public mass removal, then derive a lower-bound allocation using angular contacts and inspect whether the existing radial trace certificate yields a small gap. For weighted mass, include zero-vs-hard transitions explicitly. Do not introduce general optimization infrastructure merely to cover that case. Preserve independent research agendas and review-only branch conventions.
