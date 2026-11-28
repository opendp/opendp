# Modern Gaussian objective perturbation comparator

2026-11-28. Research only. Add/remove one aligned unit-ball row,
binary logistic loss, no intercept, public normalizer N. Numerical
experiments are not a certified privacy implementation.

## Privacy accounting

Redberg, Koskela and Wang, Improving the Privacy and Practicality
of Objective Perturbation for Differentially Private Linear Learners,
NeurIPS 2023, https://arxiv.org/abs/2401.00583 (Theorems 3.2 and 4.1,
and Appendix E), explicitly analyze the GLM structure and repair
approximate minimizers. This replaces the earlier pure-DP converted
objective perturbation comparator with a published Gaussian bound.
Do not use the constrained optimizer directly with the unconstrained
change-of-variables proof.

Use sum loss plus lambda ||theta||^2/2, lambda=N*ridge, and add
b^T theta with b~N(0,sigma^2 I). Logistic gradient norm L<=1 globally,
row curvature beta<=1/4. For lambda>beta, the theorem bounds RDP
at alpha>1 by

    j + alpha L^2/(2 sigma^2)
      + log(2 Phi((alpha-1)L/sigma))/(alpha-1),
    j = -log(1-beta/lambda).

This follows from the half-normal MGF. Since log Phi is concave,
log(2 Phi(t))<=sqrt(2/pi)*t for t>=0. Divide the RDP bound by alpha
and use alpha>=1. An all-orders zCDP bound is therefore

    rho_OP = j + L^2/(2 sigma^2) + sqrt(2/pi)*L/sigma.

This is the supremum over alpha>1 of the published upper bound divided
by alpha (the limit at alpha decreasing to one realizes it), not
necessarily the true zCDP parameter. The first-order term in inverse
noise is costly at small rho. Solve the quadratic for L/sigma given
rho_OP>j; otherwise this bound cannot calibrate at the fixed ridge.
In particular that is a sufficient-accountant infeasibility, not an
impossibility theorem for objective perturbation. For a fixed RDP
order alpha=8, invert the actual published expression instead, to
target (8,8*rho)-RDP. The other methods remain rho-zCDP and hence
also satisfy this order-8 guarantee. This second comparison is matched
at ONE order only; it is not matched all-orders privacy nor matched
optimal epsilon/delta. An optimized privacy-profile comparison would
be useful in subsequent work. Do not combine the two OP columns as
if they had the same privacy guarantee.

The approximate-minimizer theorem adds RDP cost
2*alpha*tau^2/(lambda^2*sigma_out^2). Solve the unconstrained perturbed
objective to sum-gradient residual <=tau; add independent
N(0,sigma_out^2 I) with sigma_out=2*tau/(lambda*sqrt(2*rho_repair)).
Strong convexity gives a uniform distance-to-exact-optimum bound
tau/lambda. The published theorem justifies the repair via adaptive
composition; it is not enough to regard a numerical optimizer as
postprocessing of an exact private minimizer without this repair.
Here reserve 1% of rho for repair and set public tau=1e-5. All
methods have public ball R for final evaluation. Clip the repaired
unconstrained OP output to this ball as postprocessing. Radial clipping
is not in general constrained loss minimization, so include a
nonprivate unconstrained-then-clip oracle to measure that discrepancy.
Ridge is fixed across all methods, not tuned privately.

The implementation uses damped Newton steps and checks the residual
in ordinary floating point. It raises on failure to reach tolerance;
a production algorithm would need guaranteed completion (or an
appropriately privacy-accounted failure policy), a certified residual
bound, safe accounting and safe sampling. The privacy statement is
conditional on meeting the theorem's mathematical requirements for
every dataset and perturbation, not certified by successful empirical
checks. There is no release of residual diagnostics from confidential
data. Experiments simulate separate mechanisms with matched data,
not a single joint release. No proof here for constrained OP,
replacement adjacency, unbounded features, or non-GLM objectives.

## Reproduction

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python objective.py 6

Executed with NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0; imports
local.py (the exact existing branch file). 24 cells x 6 repetitions
=144 paired datasets/splits: 96 synthetic (16 cells N=256,2048;
d=3,8; R=1,4; rho=.1,1) and 48 public dataset splits (8 cells).
Public observational datasets: sklearn breast cancer, four features
indices 0,1,4,5 with public scaling 30,40,.2,.4; digits parity, eight
pixels indices 10,13,18,21,42,45,50,53 divided by 16. Radial clipping
to unit norm, 70% training splits, public N, no learned standardization.
No claim these small feature subsets are representative ML benchmarks.
Actual sample size equals N in simulation, not used as a sensitive
normalizer. All fitting uses ridge .02, no intercept. Synthetic beta
norm .8R, normal radially clipped features; 512 independent test rows.
Public datasets have no true coefficient, so the script's third metric
(distance to a zero placeholder) is NOT a meaningful truth metric
there and is not reported. First metric is squared coefficient
distance to the numerical nonprivate constrained reference, not
per-coordinate MSE. Second is mean test log loss. OP variants use
matched standard normal draws, independent repair draws from objective
draws; other mechanisms share datasets and their existing pairing.
No selection of hyperparameters from private data. All computations
are simulated with public or synthetic data.

Numerical accountant checks passed across N=128,256,2048,
ridge=.001,.005,.02, rho=.01,.1,1 and both order modes, skipping
infeasible choices. For all-order designs also checked alpha=1.0001,
1.01,2,8,32,128 against the analytic bound. These finite checks are
sanity checks, not the proof. Max observed OP sum-gradient residual
9.75047208356129e-6 < 1e-5. All 288 private OP solves completed.
Output repair standard deviations for N=256, rho=.1 and 1:
8.73464e-5 and 2.76214e-5, respectively; for N=2048: 1.09183e-5
and 3.45267e-6. Full per-cell summaries regenerate in
objective-results.json.

Objective perturbation Gaussian SD (sum loss, not mean):

| N | rho | zCDP | order-8 RDP |
|---:|---:|---:|---:|
| 256 | .1 | 16.90775 | 2.49363 |
| 256 | 1 | 1.26829 | .71745 |
| 2048 | .1 | 9.17730 | 2.41275 |
| 2048 | 1 | 1.22561 | .71543 |

Median over synthetic configuration means of squared coefficient
distance to constrained nonprivate reference:

| Method | R=1 | R=4 |
|---|---:|---:|
| Global quadratic | .002800 | .172412 |
| Global quartic | .002828 | .010571 |
| Local Newton (.25,.5R) | .002023 | .007105 |
| GD40 tail average | .001560 | .006708 |
| OP zCDP | .040202 | .067769 |
| OP RDP8 | .004608 | .007923 |
| Unconstrained clip oracle | 4.48e-9 | 6.81e-10 |

Local Newton and GD40 tail average each beat the zCDP OP in
16/16 synthetic configuration means and order-8 OP in 12/16.
The latter is a weaker privacy guarantee; the result is not a
comparison of optimal (epsilon,delta) accounting. The order-8
OP is materially more competitive. This primarily reveals the
importance of accountant choice rather than intrinsic inferiority
of OP. Fixed ridge .02, only six trials per cell, no runtime or
uncertainty comparison, no private hyperparameter selection.
Synthetic median true-coefficient distances over 16 cells:
global2 .72277, global4 1.06214, local 1.26348, GD40 .95561,
OP-zCDP 1.47914, OP-RDP8 1.20592. These medians aggregate different
signal strengths; prediction and fidelity remain separate.

Public dataset medians over four configuration means per dataset:

| Method | Cancer coefficient distance | Digits coefficient distance |
|---|---:|---:|
| Global quadratic | .041698 | .081607 |
| Global quartic | .036982 | .007132 |
| Local Newton | .042611 | .003857 |
| GD40 tail average | .026458 | .003475 |
| OP zCDP | .335494 | .044023 |
| OP RDP8 | .030986 | .010946 |
| Unconstrained clip oracle | .002619 | .004072 |

Median holdout loss differences versus constrained exact reference:

| Method | Cancer | Digits |
|---|---:|---:|
| Global quadratic | .002247 | -.007612 |
| Global quartic | .000844 | -.002097 |
| Local Newton | .000789 | .000077 |
| GD40 tail average | .001303 | .000954 |
| OP zCDP | .000981 | .000401 |
| OP RDP8 | .000459 | .000146 |
| Unconstrained clip oracle | .000375 | .00000017 |

Prediction rankings disagree with coefficient fidelity once again.
The OP oracle discrepancy in digits is comparable to the local and
GD40 errors, so the constrained target itself matters. Observational
results use small, manually chosen public feature subsets, no claim
of generalization to high dimension, full feature sets or real private
model selection. Future comparisons should use identical unconstrained
targets where possible and stronger optimization/selection baselines.
None of these results justify a production choice of mechanism.

## Coordination and generality

Read updated SUGGESTIONS.md (18b27ddb...) and REVIEW_FRONTIER.md
(692f62ae...), plus IDENTIFICATION.md. XREV-007 is valid: the
Neyman-Pearson/Pratt bound separates identification, experiment
information loss and test conservatism. Defer the exact noisy
experiment comparison to the next inference investigation; the
fixed-design Bernoulli example is particularly relevant but does
not give a bound on the continuous private-covariate logistic
moment experiment without specifying its joint law. XREV-001
already addressed for the harmonic mixture workload; XREV-002
analogy only; XREV-003 prior exact slack results stand. XREV-004
and XREV-006 remain relevant to repaired Hessian loss but not
the objective perturbation theorem. XREV-005 developed in
INFERENCE.md and TILT.md. No edits to review or other branches.

Potential generality: the same all-orders reduction of the published
half-normal RDP bound and approximate-minimum repair applies to
smooth globally bounded-gradient convex GLMs meeting the theorem.
The capped Poisson quasi-likelihood from POISSON.md is a candidate,
since its gradient and curvature are globally bounded by C. This
is not a guarantee for arbitrary smooth convex multivariate losses
(the GLM structure is crucial) or for nonconvex/irregular objectives.
A useful independent next question is whether the true privacy
profile of logistic OP is much tighter than this worst-case theorem
in the strong-privacy limit, and whether better public ridge/noise
tradeoffs change the utility ranking. Compare at a common full
privacy curve or fixed (epsilon,delta), not only one RDP order.
Also test corrected Poisson OP, real datasets with larger feature
sets and inference against honest identification-aware baselines.
No public API or unified mechanism abstraction proposed.
