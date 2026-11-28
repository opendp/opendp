# Public time workload design and feasible Gaussian reconstruction

Checkpoint 2. Supersedes the simple clipping comparison in [README.md](README.md).
The marked tree with covariance-aware nonnegative reconstruction is the new
strong empirical baseline. No public API or certified numerical mechanism.

## Exact privacy geometry, public design

Let x concatenate censor and event exit histograms on T public bins; each
subject adds a single standard basis vector, including the stratum. For
positive definite H, release x + N(0,H^-1/(2 rho)). Addition/removal
rho-zCDP is equivalent to diag(H)<=1. In particular, the same bound applies
when H is repeated independently across public covariate strata. This is
not a replacement proof.

Let P be the reverse cumulative sum matrix, R=[P P], W=I+R^T R/T.
The public linear loss is sum of squared leaf errors plus mean squared
at-risk error (per stratum). Its expectation is tr(W H^-1)/(2 rho).
W is positive definite. It is a deliberately simple workload, not a
model-specific Jacobian. Compare four designs: identity; a separate
equal-depth dyadic tree for each mark (normalized by depth including root);
the arithmetic mean of identity and tree precision; and the dense optimum
for W. The last design may correlate marks as well as time.

### Dual certificate

For positive diagonal D=diag(d), the Lagrangian is

    tr(W H^-1) + tr(D H) - sum(d).

The minimizing H satisfies H D H=W, so

    H = D^-1/2 (D^1/2 W D^1/2)^1/2 D^-1/2.

The dual lower bound for any d>0 is

    g(d) = 2 tr((D^1/2 W D^1/2)^1/2) - sum(d).

The gradient is diag(H)-1 by the envelope theorem. Strong duality follows
from strict primal feasibility; the optimum has all constraints active
(since W is positive definite, increasing any slack diagonal strictly
decreases loss). Its multipliers are positive because D=H^-1 W H^-1
is positive definite. The code minimizes -g using L-BFGS-B, constructs
H and divides by its maximum diagonal to recover a feasible candidate
regardless of numerical optimizer convergence. Feasible primal value
minus dual lower bound certifies near optimality in ideal arithmetic.
This is a numerical gap check, not interval-certified floating-point proof.

With covariance units 1/(2 rho) omitted:

| T | Identity leaf MSE | Optimized leaf MSE | Identity risk MSE | Optimized risk MSE | Tree risk MSE | Relative primal-dual gap |
|---:|---:|---:|---:|---:|---:|---:|
| 16 | 1 | 1.067 | 17 | 6.967 | 7.513 | 4.9e-8 |
| 64 | 1 | 1.053 | 65 | 15.681 | 12.679 | 2.0e-8 |
| 128 | 1 | 1.044 | 129 | 23.554 | 15.792 | 1.8e-9 |

The optimized linear objective falls from 49/193/385 to
41.110/150.437/290.913. The tree has much larger leaf MSE (3.037/4.247/4.854).
All designs are saturated in exact arithmetic (unit diagonal) and hence
covariance Pareto maximal; workload optimality chooses among tradeoffs,
not a universal improvement over identity.

## Covariance-aware reconstruction

Given the noisy histogram z, fit h>=0 by minimizing (h-z)^T H (h-z).
For H=A^T A this is nonnegative least squares on A h versus A z.
Equivalently, in a redundant dyadic-node release it is constrained GLS on
the original noisy nodes: the least-squares residual decomposes into an
orthogonal residual independent of h and the above quadratic. No additional
privacy budget; no exact total, risk or event count is supplied to the solver.
Nonnegative marked cells imply feasible nested risks and competing hazards.

For every true h>=0, projection is nonexpansive in the H norm:
||fit-h||_H^2 <= ||z-h||_H^2 - ||fit-z||_H^2 (projection variational
inequality). This does NOT guarantee Euclidean or nonlinear downstream
risk dominance. Independent clipping is the identity-precision special
case. An empty cell clipped under marginal Gaussian noise sigma has
expected positive bias sigma/sqrt(2 pi); summing many empty cells can
create spurious risk and events. The tree's jointly observed interval
sums penalize aggregate departures in the constrained fit, which clipping
ignores. This is an explanation to test, not a bias theorem for GLS.

## Experiment

From this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python workload.py --repetitions 32

Ran locally with NumPy 2.3.5 and SciPy 1.17.0, seed 20261129. The script
writes workload-results.json (regenerable; summary here). Same exponential
binary Cox model and 24 configurations as checkpoint 1, fresh datasets,
32 repetitions each (768 datasets, 3,072 distinct ideal Gaussian releases,
6,144 reconstructed estimates). Within each trial, use shared standard
normal draws across strategies to reduce comparison variability. Two repairs
are applied to the same release, not separately composed mechanisms.
All methods have matched individual-addition rho-zCDP.
Truth and nonprivate reference are as in checkpoint 1.

Median ratio of per-configuration mean MSE to identity/clipping:

| Design / repair | KM disagreement | NA disagreement | log-HR disagreement | KM population | log-HR population |
|---|---:|---:|---:|---:|---:|
| Identity / clip | 1 | 1 | 1 | 1 | 1 |
| Tree / clip | 2.130 | 1.655 | 1.702 | 1.764 | 1.637 |
| Half-tree / clip | 1.181 | 1.116 | 1.049 | 1.152 | 1.069 |
| Optimized / clip | 1.026 | 1.019 | .970 | 1.025 | .987 |
| Tree / GLS | .137 | .296 | .151 | .211 | .325 |
| Half-tree / GLS | .233 | .422 | .281 | .326 | .415 |
| Optimized / GLS | .318 | .532 | .481 | .366 | .604 |

Identity/GLS is identical to identity/clipping up to numerical error.
Tree/GLS wins against identity/clipping in 24/23/24/23/24 of 24
configurations for the five losses respectively. At T=16/64/128 the
median KM disagreement ratios are .582/.111/.067, NA .796/.223/.192
and log-HR .338/.095/.078. Median signed KM bias across configurations
is .0731 for identity/clipping, .1299 for tree/clipping, .0261 for tree/GLS.
Median signed log-HR bias is -.1788, -.2645, -.0743 respectively.
Population error includes sampling and binning; disagreement is not an
additive decomposition. No confidence coverage claim.

The reversal between tree/clipping and tree/GLS is the main result.
The linear-workload optimum does not win downstream: nonnegative
reconstruction and the survival estimand matter. Do not continue optimizing
this surrogate without changing the workload or repair model. Equal-depth
tree with GLS is a simpler current candidate, and the dense optimizer is
useful as a reference rather than a production dependency.

## Next

Use a sparse hierarchy and a solver directly over nonnegative leaves
rather than dense precision matrices. Test public level weights, pooled
mark totals, and model-derived workloads only against tree/GLS. Test
delayed entry with consistency of entry and marked exits, recurrent-event
contribution caps, and multivariate continuous covariates (which no longer
fit a small histogram). Then compare public cohorts and direct private
Cox/exposure models. A confidence ellipsoid for the exact finite-dataset
histogram is easy before projection; population inference and sparse
risk identification still need separate analysis. No production mechanism,
real data, or uncertainty evaluation in this checkpoint.
