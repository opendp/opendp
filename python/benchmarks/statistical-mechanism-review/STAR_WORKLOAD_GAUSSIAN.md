# Data-agnostic workload allocation for star Gram moments

2026-11-29. Ideal continuous Gaussian noise. Fixed linear moment releases; no private tuning, nonlinear minimax risk claim, finite-precision certificate or production implementation. Builds on MULTIBLOCK_GAUSSIAN.md and the general lower-bound discussion in THEORY.md.

## 1. Workload and symmetry

Let x in the unit ball of dimension d>=2, and independent unit-ball leaves z_j of publicly known dimensions. Select G=sum xx^T and C_j=sum x z_j^T, optionally a central feature sum (treated as a separate leaf-like block for the sensitivity and loss below). No mass, unweighted count, leaf Gram/sum, partition or appended constant in this theorem. A public size is allowed. Invariant loss under the independent orthogonal actions on central and leaf fields is additive in the squared errors of the traceless Gram, normalized trace and each selected vector/rectangular block. Independent feature and leaf rotations/reflections imply that symmetrizing the precision preserves feasibility and cannot worsen invariant quadratic loss, as in MULTIBLOCK_GAUSSIAN. Its complete precision family has g on the traceless Gram, h on the normalized trace and b_j on each leaf-like block. Positive public loss coefficients A,T,B_j include representation multiplicities. Normalize the squared sensitivity budget to one; all risks below are in units 1/(2 rho) for a single addition or replacement.

    loss = A/g + T/h + sum_j B_j/b_j.

Put b=sum b_j. Under the independent product geometry the worst-case squared change depends on b, not the individual b_j: the leaf changes can be maximized separately, with the sign of the central inner product chosen for any central first moment. For fixed b the optimal split is b_j proportional to sqrt(B_j) by Cauchy-Schwarz. Thus write B=(sum sqrt(B_j))² and loss A/g+B/b+T/h. This covers the OLS Gram/cross pair, PCA Gram/sum with fixed public n, and IV instrument Gram and both cross-products without appended constants. The B_j are public loss coefficients, not observed statistics or an inferred Jacobian. Constrained intercepts or a separately released mass/count change the calibration problem. Weights in [0,1] with no mass/count coordinate are covered by the convex hull including zero contribution (zero central vector already realizes zero).

## 2. Addition: exact closed-form optimum

For a row with central energy u, the maximum squared information norm is

    [g*(1-1/d)+h/d] u² + b u.

All coefficients are nonnegative; u=1 is attainable. The exact constraint is

    (1-1/d)g + b + h/d <= 1.

Cauchy-Schwarz gives the global optimum for the invariant loss: if alpha=(1-1/d,1,1/d) and W=(A,B,T), the optimal three precisions are proportional to sqrt(W_i/alpha_i), normalized by sum alpha_i precision_i=1. The optimal risk is (sum sqrt(alpha_i W_i))². This uses only block weights and one trace factor. A small or zero trace objective may favor trace *deamplification* for addition; do not silently apply a trace-amplification default. Zero loss coefficients are limits or omission of unneeded subspaces, not singular noise on an identifiable full workload. If h<g, a spectral floor derived under the assumption that all Gaussian direction variances are <=1/g needs adjustment.

## 3. Replacement: a cheap lower bound and closed-form nearly optimal design

For unit-radius central endpoints with inner product magnitude t, the trace difference vanishes, and leaf endpoints independently attain their largest cross/sum changes. Thus any feasible invariant precision obeys

    R(g,b)=2(g+b)+max_{0<=t<=1}(2bt-2gt²) <= 1.

This is attained for the isotropic Gram and is independent of h. In terms of r=b/g,

    R(g,b)=g R0(r),
    R0(r)=2(1+r/2)² if r<=2, else 4r.

This remains the necessary angular constraint for any trace precision. Dropping the nonnegative trace loss gives a global lower bound on the optimum among all fixed Gaussian covariances (not just the chosen family), since symmetry reduction loses nothing for the public invariant objective:

    LB=min_{r>0} R0(r)*(A+B/r).

Assume A,B>0. For r>=2 the expression is 4(Ar+B) and increases. On (0,2) the derivative has the sign of A+B/(2r)-B/r², with one positive root. Hence the exact optimizer is

    r0 = 4B/(B+sqrt(B²+16AB)).

Set g=1/R0(r0), b=r0*g, and h=g+d(g+b). The ordinary radial-slack proof (MULTIBLOCK_GAUSSIAN, or the u²+v²+(u-v)²<=2 and u+v+(u-v)²<=2 inequalities) certifies sensitivity at most one; the unit-angular witness attains it. Split leaves according to section 1. This feasible candidate has loss

    UB = LB + R0(r0)*T/[1+d(1+r0)].

Consequently

    UB/opt - 1 <= UB/LB - 1
                = T/([1+d(1+r0)]*(A+B/r0))
                <= (T/A)/(d+1).

No numerical optimization, cubic root, matrix factorization beyond the existing scalar trace multiplier, or private data is needed. This is an analytic optimality-gap certificate for the specified linear Gaussian workload. More aggressive trace amplification or covariance optimization cannot save more than the certified gap *on this workload*. This does not rule out improvements in other objectives, nonlinear reconstruction, alternative mechanisms or a different moment set.

For normalized Frobenius Gram loss, A=(d-1)(d+2)/2 times its public weight, T is that weight, hence T/A=2/[(d-1)(d+2)]. The uniform gap is <=2/[(d+1)(d-1)(d+2)]. This remains true if cross-product losses have arbitrary positive invariant weights. The bound is 16.6667%, 2.2222%, .31746%, .022784%, .0007400% at d=2,4,8,20,64. Small d or high explicit trace utility may justify the earlier sharp cubic trace amplification or a different full-precision allocation; do not make a small gap on a different loss a stopping rule.

## 4. A model-relevant public objective: ridge score error

Consider normalized no-intercept multivariate ridge with Gram G and cross C, coefficient matrix Theta=(G+lambda I)^-1 C, public lambda>0. The linearized perturbation is (G+lambda I)^-1(N_C-N_G Theta). Unknown Theta and G must not enter mechanism construction. Use public bound ||Theta||_F<=L and the regularization lower bound. If n is public or publicly bounded and normalized row response norm <=1, then L=sqrt(n)/(2 sqrt(lambda)) follows from the singular values of (X^T X+lambda I)^-1 X^T; clipped observation weights in [0,1] follow by using sqrt(weight)X and sqrt(weight)Y. A smaller L can be used if justified independently, or treated as a public design reference instead of a guaranteed envelope. Without any public bound on n, this particular argument does not furnish a finite L. Physical radii and penalty parameters must be translated into normalized units.

For independent invariant Gaussian Gram/cross noise with actual normalized precisions g,h,b, the exact second moment of N_G is

    E[N_G²] = [((d+1)/2-1/d)/g + 1/(d*h)] I.

This follows by orthogonal invariance and the trace of the covariance (dimension of traceless symmetric matrices plus one trace coordinate). For q response columns, E||N_C||_F²=d*q/b. The maximum squared score perturbation over the public coefficient ball is exactly

    A/g+B/b+T/h,
    A=L²*((d+1)/2-1/d), B=d*q, T=L²/d.

The first-order coefficient error is bounded by lambda^-2 times this score loss. The score loss is the exact worst-case over the public coefficient ball, not necessarily over attainable fitted coefficients on the dataset domain. The coefficient error bound is a surrogate (the actual Jacobian can be smaller or anisotropic; noise-dependent spectral flooring and nonlinear reconstruction have different losses). No statistical sampling uncertainty is included. Symmetry of the coefficient ball makes the global Gaussian comparison valid for the score objective: the supremum of the linear covariance losses over the ball is convex in precision and invariant; symmetrize first, then the expression above is exact. This avoids needing the private Jacobian or any private tuning. T/A again equals 2/[(d-1)(d+2)], so the same cubic-in-d gap bound holds uniformly over L>0 and q>0.

For L=0 the score objective ignores Gram noise, and the limiting cross-only optimum is meaningful for that proxy but not a general ridge estimator design. For OLS no public inverse bound is implicit; a public coefficient bound can still define a score design objective but does not yield a uniform parameter-error bound. Intercept and penalties with unregularized subspaces require different geometry/objectives.

## 5. Comparison with the actual staging default

Inspected opendp-models main 2fe0f8c45a2c2874e0394205a8d99e77aa7a4aaa, _moments/gaussian.py, linear_model/_make_private_linear_regression.py and instrumental_variables/__init__.py. Current no-intercept fixed-size linear regression with no L1 penalty uses g=1,b=.5 and trace precision 1+d*(1+.5), calibrated at R0(.5). The following direct formula comparisons use precisely that trace-aware baseline (not an isotropic or composition baseline), q=1, normalized coordinates, no count/intercept or extra moments. New ratio chosen from section 3, L is public proxy radius. No actual datasets, coefficient fits or Monte Carlo estimator errors are involved.

| d | L | New b/g | Score loss new/current | Certified upper gap to best Gaussian |
|---:|---:|---:|---:|---:|
| 8 | .25 | 1.782742 | .669820 | .007054% |
| 8 | 1 | .970285 | .874439 | .059090% |
| 8 | 4 | .310695 | .951158 | .181863% |
| 20 | .25 | 1.790593 | .668582 | .000465% |
| 20 | 1 | .985364 | .869082 | .003995% |
| 20 | 4 | .317243 | .954687 | .012707% |

The potentially useful change is the Gram/cross relative precision, not the more complicated trace optimizer. No claim that the current ratio is poor on its original downstream utility benchmark: the public surrogate may differ from the loss that motivated the prototype. Also no suggestion to add a public user-tunable coefficient-radius argument solely to implement this formula. For a public known n and positive ridge regularization, evaluate the guaranteed L and compare with reasonable publicly justified references in the existing benchmark framework. Reuse existing block-weight overrides. The common decoder needs no new capabilities. If weights change, verify statistical reconstruction uses the actual public Gram noise scale; the current spectral floor assumes the normalized Gram block precision is one (choose that normalization before native calibration). No recommendation to change the default until a useful public design criterion and downstream validation exist.

## 6. Reproducible diagnostics

Analytical proofs are primary. Executed local NumPy/SciPy diagnostic (seed 77163), five dimensions (2,4,8,20,64), 100 pairs A,B=exp(U[-8,8]) each, T/A fixed as in the Frobenius/score objectives. Compared closed-form lower-bound minimizer with scalar numerical minimization over log ratio (-25,10); maximum relative objective discrepancy 6.66e-16. Checked the uniform gap inequality on all 500 cases and sampled 1000 feasible radial/angle triples per case (500,000 total), all passed. Max observed ratio of candidate relative gap to the uniform bound .998906. The numeric minimizer is only a diagnostic, not a certificate. The exact proofs and public comparisons need no SciPy. Reproduce:

```python
import numpy as np
from scipy.optimize import minimize_scalar

rng = np.random.default_rng(77163)
for d in (2, 4, 8, 20, 64):
    for _ in range(100):
        A, B = np.exp(rng.uniform(-8, 8, 2))
        T = 2*A/((d-1)*(d+2))
        r = 4*B/(B+np.sqrt(B*B+16*A*B))
        def R(x):
            return 2*(1+x/2)**2 if x <= 2 else 4*x
        def loss(x):
            return R(x)*(A+B/x)
        lb = loss(r)
        numerical = minimize_scalar(lambda x: loss(np.exp(x)),
                                    bounds=(-25, 10), method="bounded",
                                    options={"xatol": 1e-11}).fun
        assert np.isclose(lb, numerical, rtol=1e-9)
        ub = lb + R(r)*T/(1+d*(1+r))
        assert ub/lb-1 <= 2/((d+1)*(d-1)*(d+2))+1e-12
        u, v = rng.random((2, 1000))
        t = rng.uniform(-1, 1, 1000)*np.sqrt(u*v)
        value = (u*u+v*v-2*t*t + r*(u+v+2*np.abs(t))
                 + (1+r)*(u-v)**2)
        assert np.max(value) <= R(r)+1e-12
```

No native tests, private data, estimator benchmarks or production edits. Current work favors the simple trace certificate for ordinary score/Frobenius objectives but does not supersede exact trace precision for trace-heavy objectives. Next: examine public moment allocation for intercept-aware regressions and count/mass jointly with Gram/sum, where the scalar loss can be material and the star-only gap does not apply. Use the existing corner and contact certificates; compare with current trace-aware baselines. Respect independent research agendas and review branch conventions.
