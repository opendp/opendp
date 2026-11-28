# Cohort-time contrasts and private event studies

Checkpoint 2026-11-28. Entire-person add/remove, public time horizon T,
public universe of cohort labels (membership private), exactly one
cohort per person, outcomes bounded by |y_it|<=R. Complete trajectories
unless stated otherwise. Ideal Gaussian arithmetic, no production API.
This follows PERSON_ADDITION.md and PARTIAL_GEOMETRY.md but changes the
statistical workload: no covariates in the initial DiD estimator.

## Coordination

Re-read SUGGESTIONS.md and REVIEW_FRONTIER.md on statistical-mechanism-review.
No changes since the second pass. XREV-001: exact workload optimum below
by symmetry and finite envelope, not a sampled covariance search.
XREV-002: no transfer to DiD; dynamic-panel work remains separate.
XREV-003: count/outcome sign symmetry permits an independent count
block for the specified block-diagonal linear workload; count always
changes by one, so no free independent count at saturated trajectory
contacts. XREV-004: no PSD repair needed; compare exact linear risk
and finite-sample ratio reconstruction separately. Count flooring is
heuristic; this is not an optimized repair or boundary experiment.
XREV-005: potentially applicable to additive cohort-specific score
releases, but no validated sampling/bias model or e-value procedure
in this checkpoint. No edits to other branches.

## 1. Cohort-time estimands and sufficiency

For adoption cohort g, baseline b_g=g-1 and never-treated comparison
cohort c, the complete-panel estimator is

    tau(g,t)=(mean_g(y_t)-mean_g(y_b))-(mean_c(y_t)-mean_c(y_b)).

This is an unadjusted cohort-time contrast, not a homogeneous TWFE
coefficient. For identification of post-treatment ATT need appropriate
parallel trends, no anticipation and support; preperiod contrasts are
diagnostics rather than post-treatment effects. Not-yet-treated
controls require eligibility at both dates and explicit weighting.
See Callaway and Sant'Anna (2021), Difference-in-Differences with
Multiple Time Periods, https://psantanna.com/files/Callaway_SantAnna_2020.pdf
and Sun and Abraham (2021), Estimating dynamic treatment effects in
event studies with heterogeneous treatment effects,
https://doi.org/10.1016/j.jeconom.2020.09.006.
These are estimand references, not privacy novelty claims.

Each cohort needs only its count n_g and centered trajectory sum
S_g=sum C_T y_i, C_T=I-11^T/T. All pairwise differences of cohort means,
multiple baselines and public-weighted aggregations are recoverable.
Private cohort-size weights can also be computed from noisy counts,
with nonlinear error; do not use exact confidential weights for free.
A complete trajectory's exact squared sensitivity is

    R^2 [T - (T mod 2)/T].

Indeed squared centered norm is convex, maximized at a cube vertex,
where the count of positive signs is as balanced as possible.
A public orthonormal contrast basis removes the constant direction.
Cohort blocks are orthogonal and only one changes on person addition
or removal, so a mechanism per cohort with the SAME rho budget is
jointly rho-zCDP; no composition over cohorts. Replacement across
cohort labels is a different adjacency. No private support discovery
or release of individual identities.

For the workload of ALL pair contrasts with equal weights, the exact
optimal precision on the centered space is isotropic: the change
set and workload are invariant to time permutations. Convexity of
tr(W H^-1) and feasibility permit averaging the precision over the
permutation group, yielding a scalar on the contrast space (the
commutant of permutation matrices has constant diagonal/off-diagonal).
Saturate the exact centered sensitivity bound. This is optimal for
linear contrast risk, not for arbitrary nonlinear ratio estimators.

## 2. Exact workload optimization for one baseline (star)

Let k=T-1, x_j=(y_j-y_b)/(2R) for j!=b. The convex hull of the change
set is conv([0,1]^k union [-1,0]^k): the outcome cube maps linearly,
and its vertices map to signed subset indicator vectors. All those
witnesses are attainable, so a PSD precision need only be checked
on them. Symmetry over nonbaseline periods allows an optimal precision

    H=h_perp*(I-J/k)+h_parallel*J/k, J=11^T.

This follows by the same convex averaging argument; it loses no
optimality for the equal-weight squared star-contrast workload.
If the sum is also used for other baselines, its workload is different.
For a subset with j ones,

    v^T H v=h_perp*a_j+h_parallel*c_j,
    a_j=j*(k-j)/k, c_j=j^2/k.

Put b=2rho for the contrast block and u=h_parallel/h_perp>0.
At fixed u the largest feasible h_perp is b/f(u), where

    f(u)=max_{j=1..k}(a_j+c_j*u).

The exact optimum for the sum of actual (unscaled) star differences is

    min_{u>0} (4R^2/b) f(u)*(k-1+1/u).

For k=1 choose scalar precision b. For k>1 the objective diverges
at zero and infinity. It suffices to enumerate all positive
pairwise intersections of the affine envelope lines and the
stationary candidate sqrt(a_j/((k-1)c_j)) for each a_j>0.
Proof: on each interval with one active line the objective is
a_j(k-1)+c_j+(k-1)c_j*u+a_j/u, convex; any interior minimum is
the stationary candidate, otherwise an interval endpoint. Taking
the true max f at every candidate makes any selected design
feasible in exact arithmetic. Complexity O(k^3) naively; no
general-purpose optimizer needed. Numerical values below are
evaluations of exact candidate formulas, not interval-certified
floating-point privacy parameters.

The isotropic centered release has star risk 2k R^2
[T-(T mod 2)/T]/b. Its star covariance has eigenvalues proportional
to 1 and k+1 (the latter in the all-ones direction). The optimized
star reallocates common-baseline noise against the perpendicular
space. For large k its risk ratio tends to 1/2: evaluating at
u=k^-1/2 gives f(u)/k ->1/4 and (k-1+1/u)/k ->1;
the j nearest k/2 constraint lower bounds f(u)>=k/4-O(1/k)
and (k-1+1/u)>=k-1. Therefore no unbounded improvement over
centered release for this workload.

| T | Optimal star / isotropic centered linear MSE |
|---:|---:|
| 2 | 1 |
| 4 | .900000 |
| 8 | .828876 |
| 16 | .740132 |
| 32 | .673795 |
| 64 | .623900 |

For the joint count + contrast query, count changes by one and
outcome negation leaves count unchanged. A block-diagonal workload
permits averaging over this symmetry, removing precision cross
terms without worsening linear risk. If b_c+b_s=2rho, and weighted
count risk constant is A and optimal contrast risk constant is B,
minimize A/b_c+B/b_s with b_c:b_s=sqrt(A):sqrt(B) for positive
A,B. These constants depend on the chosen public workload;
private counts and ratios complicate its justification. The
benchmark uses fixed .15/.85 allocation rather than estimating
allocation from confidential group sizes. This is not a proof of
ratio-risk optimality.

## 3. Missingness: distinguish the estimand before compression

When periods are missing, a single cohort count and centered
trajectory do NOT recover the same complete-case pairwise estimand.
Mean differences using different observed subsets may introduce
composition bias. For each pair (s,t), release the pair count
N_st and sum of paired differences D_st, each on persons observed
at both dates. These give pair-specific sample estimands (identifying
population ATT needs additional missingness assumptions).
With r observed dates a person changes r(r-1)/2 pair counts and
the sum of squared pair differences is

    r sum_{observed j}(y_j-mean y)^2
      <= R^2 [r^2-(r mod 2)].

This is sharp by balanced signed outcomes. With nonnegative
weights w_N,w_D, the joint squared sensitivity is exactly
w_N*r(r-1)/2+w_D*R^2*(r^2-(r mod 2)) on the domain with
public maximum r>=2 and unrestricted date subsets. The expression
is monotone in r and the r=1 contribution is zero. Workload
compression exploiting overlaps is open; do not replace this
pairwise query by zero-filled trajectory means without explicitly
changing the estimand. If only a fixed baseline is required, the
star pair counts and differences have exact weighted squared
sensitivity (r-1)(w_N+4R^2 w_D), attained when baseline is observed,
all other outcomes at its antipode. Without observed baseline the
person contributes zero. Here pair counts are distinct and
the complete-panel one-count symmetry reduction does not apply.

## 4. Executed benchmark

Run OPENBLAS_NUM_THREADS=1 python event_study.py (NumPy only).
Seed 17943; T=4,8,16,32; nominal cohort sizes 25,100,400;
rho=.25,1; 3 treated cohorts and never-treated cohort, complete
panels, 100 trials each: 2400 datasets, 9600 noisy estimator
vectors. Random actual cohort counts between half and one and
a half nominal size. Synthetic bounded outcomes with common
time trend, person offsets, noise and staggered treatment
effects; target is exact clipped empirical cohort-time contrast,
not population ATT or inference coverage. Count shared across
strategies with Gaussian noise and public floor 1. Public budget
split .15 count/.85 outcome, identical across strategies.
No outcome or coefficient repair. Contrast MSE averaged over
three treated cohorts and all calendar periods (including the
zero baseline). Four methods: raw trajectory, centered trajectory,
star optimized around treated cohort baseline (never-treated
anchor period zero), hybrid optimized treated star and centered
never-treated control. Common standard normals used across
strategies, independent across cohorts and count blocks.

Median configuration MSE ratios vs centered:
raw 1.000000 (analytically identical for even T; roundoff only),
star .965505 (17/24 wins), hybrid .902575 (23/24 wins).
For raw and center, the same noise after applying pair contrasts
is exactly equal in real arithmetic. Avoid claiming utility gain
from centering in this even-T pure contrast example; centering
removes unused dimensions and can help odd-T calibration.
The star-only optimum is for a single baseline. A shared
control used at several different anchors has a different
workload: the hybrid improves on the all-star design in this
study. The centered control is a simple robust choice, not
the exact optimum for these particular anchor weights. The
exact optimum for general weighted control contrasts, joint
cohort-size-aware linear risk, and private aggregation remain
open. No public dataset or interval coverage experiment yet.

Geometry checks: exhaustive signed-subset vertices for k=3,7
(plus trivial k=1 scalar case, no explicit vertex loop for it);
candidate formulas evaluated through k=63. These corroborate
feasibility but are not finite-precision certification.

## Generality and next steps

The exact star and all-pair designs apply to any bounded repeated
scalar measurement with common-person adjacency and shared
baseline (not necessarily a treatment study), including repeated
measures, longitudinal outcomes, and reference-category contrasts.
The quotient and star convex-hull argument may inform the
time-series and causal branches. Flagged for cross-cutting review;
no claim about their different lag or missingness sensitivity sets.

Next: pairwise missingness workload, public event-time aggregation
weights and shared-control optimal covariance, cluster-level
inference, real panel dataset. For covariate adjustment, return to
cohort-local score or partially profiled Gram release and analyze
the changed identification and contribution domain. No production
changes.
