# Optimal degree weights and bounded-response GLMs

Checkpoint 2026-11-28. Companion to THEORY.md, not a new public abstraction.
The benchmark is ideal arithmetic only; NumPy RNG and polynomial root
finding do not provide certified DP numerics.

## Exact diameter including the response block

For canonical loss b(x dot theta)-y x dot theta, let polynomial p have
coefficients a_k and y in [0,Y]. Combine the linear coefficient with
the response moment: release (a_1-y)x/L, where L=max(|a_1|,|a_1-Y|)>0,
and all feature tensors with nonzero coefficients for k>=2. Write
E={a_1/L,(a_1-Y)/L}. For positive degree weights w, the exact squared
replacement sensitivity for d>=2 and ||x||<=1 is

    D(w)=max_{u,v in E, c in [-1,1]}
      w_1 (u^2+v^2-2uvc) + 2 sum_{k>=2} w_k(1-c^k).

Proof: the squared norm of the difference of the encoded rows is
separately convex in the two response multipliers, hence maximized at
endpoints (also valid for integer responses with both endpoints allowed).
Lift ball points into unit vectors as in THEORY.md, keeping multipliers
fixed; orthogonal projection recovers every block and cannot increase
its norm. On the sphere the displayed expression is exact; every c
is attained in d>=2. If L=0, omit the zero linear block. For d=1 the
formula is a valid upper bound. The loss constant a_0 n is irrelevant
to fitting at public n; release a private count if needed for a
different workload. Add/remove has exact squared sensitivity sum w
for the normalized blocks since an endpoint has magnitude one.

The even-degree-only free-information cone is not specific to binary
responses. The normalized multipliers lie in [-1,1], so their linear
difference squared is at most 2(1+|c|) by convexity on that square.
For even k, 1-c^k <= k(1-|c|). Hence D(w)=4w_1 iff
sum_even k w_k<=w_1 when all higher degrees are even. Necessity follows
by taking equal endpoint multipliers of magnitude one and perturbing
c=-1. Every positive odd degree k>=3 adds to the antipodal squared
sensitivity (same endpoint on both rows). Thus Poisson's higher-order
approximations do not generally preserve the standalone linear noise.
This is a statement for independent isotropic degree blocks only.

## Convex pointwise score design

Normalize D(w)=1, release independent Gaussian moments with variance
1/(2 rho w_k) per orthonormal coordinate. At any fixed theta of norm
R, expected squared gradient noise of the mean objective equals

    (1/(2 rho n^2)) sum A_k/w_k
    A_1=L^2 d,
    A_k=a_k^2 k(d+k-1) R^(2k-2), k>=2.

This upper-bounds the pointwise variance at all smaller radii, but
does not bound the expectation of the supremum or estimator risk.
Minimize sum A_k/w_k subject to r^T w<=1 for every constraint vector r
from the diameter formula. It is a convex semi-infinite program. A
finite grid yields a numerical candidate; recalibrate against the
polynomial maximum (endpoints and real derivative roots) to recover
a feasible design in ideal arithmetic. In particular a coarse grid
alone is not a safe calibration.

For any convex combination v of constraint vectors, Cauchy-Schwarz
implies that every feasible w satisfies

    sum A_k/w_k >= (sum sqrt(A_k v_k))^2.

This is a dual lower bound. A single constraint suffices in the study;
maximizing the bound over mixtures could tighten it elsewhere.
The ratio of the recalibrated objective to the lower bound brackets
the optimality gap in this restricted class, subject to numerical
error in polynomial calibration. No exact-arithmetic certification,
global covariance optimality, or risk optimality is claimed.

## Experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python weighted.py 4
    OPENBLAS_NUM_THREADS=1 python test_weighted.py

Ran with NumPy 2.3.5, SciPy 1.17.0. 32 synthetic configurations (16
per family), 4 independent paired datasets per configuration = 128
trials. n=256,2048; d=3,6; R=1,3; rho=.2,1. Standard normal features
scaled by 1/sqrt(d), radially clipped at 1. True coefficient norm .8R,
mean-loss ridge .02, no intercept. Training counts clipped to public
cap 6 for Poisson; held-out counts unmodified. Reference fits the
exact clipped-response objective on the same ball. This does not
estimate error relative to the true Poisson coefficient, and does
not correct clipping bias.

Quadratic/quartic Chebyshev least-squares fits on 128 nodes; logistic
symmetry enforced. The polynomial oracle isolates approximation and
solver error. Isotropic, optimized and even-degree score-preserving
designs share standard Gaussian draws within a degree and dataset;
other methods share datasets only. All private releases imply the
same rho-zCDP under one replacement in ideal arithmetic. No raw-data
operations in the polynomial postprocessor. Local numerical fits use
two starts and check feasibility but not global optimality.

Gradient comparisons are deliberately basic: fixed public stepsize
1/(ridge+max b''), 10 or 100 iterations, final iterate, uniform rho
composition, global gradient norm bound max(Y,exp(R)) for Poisson.
This bound and smoothness constant are conservative, especially at
large R; do NOT use the comparison to infer superiority over strong
private optimization. No OP comparator in this experiment.

### Recorded results

Median predicted score-noise variance ratio (optimized / isotropic)
and maximum numerical upper/lower objective ratio:

| Family | Degree | Variance ratio | Max objective ratio |
|---|---:|---:|---:|
| Logistic | 2 | .977237 | 1.00001112 |
| Logistic | 4 | .780214 | 1.00000929 |
| Poisson | 2 | .912986 | 1.00001647 |
| Poisson | 4 | .757235 | 1.00000449 |

Worst-radius score precision is therefore almost solved numerically
in this restricted design family. Optimizing across degrees improves
the quartic variance more than the quadratic variance. Future gains
require richer precision geometry or a different workload.

Median across configuration mean squared coefficient distances to
exact-objective nonprivate fit (not per-coordinate MSE):

| Method | Logistic R=1 | Logistic R=3 | Poisson R=1 | Poisson R=3 |
|---|---:|---:|---:|---:|
| Gradient 10 | .00673 | .04553 | .12172 | 3.31096 |
| Gradient 100 | .16307 | .17464 | .10540 | .70098 |
| Quadratic oracle | .00011 | .04307 | .00099 | .43402 |
| Quadratic isotropic | .00238 | .05584 | .01655 | .46231 |
| Quadratic optimized | .00231 | .05584 | .01509 | .46318 |
| Quadratic score-preserving | .00242 | .05747 | .01511 | .46436 |
| Quartic oracle | <.000005 | .00085 | <.000005 | .00272 |
| Quartic isotropic | .00880 | .01040 | .03346 | .03316 |
| Quartic optimized | .00658 | .00927 | .01667 | .03408 |
| Quartic score-preserving | .00672 | .01060 | N/A | N/A |

Optimized quartic improves on isotropic in 15/16 logistic and 9/16
Poisson configurations (quadratic 10/16 and 11/16). This is a
workload-dependent benefit, not universal dominance. For Poisson
R=3 even the nonprivate quadratic oracle is poor: geometry cannot
repair approximation bias. R=1 favors quadratic fitting. For Poisson
R=3 optimized quartic is slightly worse than isotropic in median
coefficient error, despite a better precision objective.

Median holdout loss difference from the reference over all 16
configurations per family (logistic, Poisson): quadratic isotropic
(-.001658,.050559), optimized (-.001639,.049835); quartic isotropic
(-.000145,.004251), optimized (-.000166,.003104). Negative values
can reflect sampling or shrinkage, not population superiority.
Only four trials per cell; no robust ranking or uncertainty claim.
The complete per-cell results regenerate in weighted-results.json;
this compact record is retained rather than full JSON.

Numerical verification: 60 randomized precision/endpoint checks,
120,000 ball-point pairs, plus dense spherical-angle grid checks,
all passed. This corroborates the proof but does not certify the
root-finder or the floating-point sampler.

## Next

- Use accelerated/averaged gradients with public iteration and privacy
  schedules and modern Gaussian OP; current gradient baseline is weak.
  Optimize public steps for the clipped Poisson domain, or use a
  separate private pilot to localize smoothness and sensitivity.
- Explore joint harmonic/trace precision and cross-degree information;
  degree weights alone are close to optimal for this objective.
- Compare polynomial degree chosen from public approximation/variance
  bounds with local Newton and direct optimization, including larger
  d, wider response caps, real count data and Poisson clipping bias.
- Use paired repeats with confidence intervals; test fixed-point versus
  uniform score error, local Hessian noise, and inference coverage.

No public GLM API is proposed.
