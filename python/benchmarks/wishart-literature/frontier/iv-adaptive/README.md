# Variance-adaptive IV score tests (2026-11-28)

Resume from the overidentified IV/GMM study. This is an idealized numerical
experiment, not a privacy-certified mechanism or an inference API. It uses
independent bounded observations, public fixed one-hot instrument groups,
and the conditional mean restriction E[y-x*beta | group]=0. The public
parameter space is [-1,1]. This is stronger than arbitrary unconditional
IV orthogonality; no general heteroskedastic- or cluster-robust claim.

## Free sampling-variance statistics under replacement

For a vector w with ||w||<=R, the query (w,svec(ww^T)/(sqrt(2)*R))
has squared replacement sensitivity 4R², exactly that of w alone:
with t=w^T w', bound the squared difference by

    3R²-2t-t²/R² = 4R²-(t+R²)²/R².

This follows by replacing both squared norms by R². For weighted first
moments of (x,y), use w=(sqrt(F)*x,sqrt(R_weight)*y) and radius
sqrt(F+R_weight). The argument also works for separate public group blocks:
a cross-group replacement has squared change at most 3R² (sum of two
squared contribution norms). It does not imply a free quadratic block for
addition/removal adjacency.

In the scalar experiment a stronger query is possible, because x,y in
[-1,1]. For fixed public group membership, release (x,y,x²,xy,y²)
with precisions (F,R_weight,F,J,R_weight), J<=min(F,R_weight). Its
squared replacement sensitivity is exactly 4(F+R_weight). Independently
round the two rows' x and y to signed endpoints, preserving their means.
The expected increase in squared linear-coordinate difference is
F(2-x²-x'²)+R_weight(2-y²-y'²), bounding the added squared differences
of the two energy coordinates. The expected cross-coordinate difference
cannot decrease since independent rounding preserves the mean of xy.
At the corners, flipping both signs costs 4(F+R_weight); flipping one
costs at most this since J<=min(F,R_weight). This proof requires the
replacement to stay within a group (public group membership). Do not
reuse the sharper scalar bound for arbitrary cross-group replacements.

For public groups, the five sums provide score S(beta)=sum(y-x*beta)
and empirical squared score T(beta)=sum(y-x*beta)^2 for any beta. General
instrument directions require weighted squared scores; for arbitrary
private instruments the corresponding second moments can be fourth-order
and high-dimensional. The generic free block applies to bounded linear
score contributions but may be expensive to release in full. Select
public directions before release, rather than assume the full tensor is
necessary.

## Self-normalized tests with exact Gaussian correction

Let independent r_i have mean zero and |r_i|<=R at the true parameter.
For 0<lambda<1/R, set c=(-log(1-lambda*R)-lambda*R)/R². Then

    exp(lambda*r-c*r²) <= 1+lambda*r.

Indeed (t-log(1+t))/t² = integral_0^1 u/(1+ut) du is decreasing for
-1<t; its maximum on [-lambda R,lambda R] is at the negative endpoint.
Independence therefore gives E exp(lambda*S-c*T)<=1. The same holds
with the sign of S reversed.

Let (St,Tt)=(S,T)+eta with centered Gaussian privacy noise independent
of the data. An exact e-value (nonnegative random variable of null
expectation at most one) is

    exp(lambda*St-c*Tt - Var(lambda*eta_S-c*eta_T)/2).

The Gaussian mgf cancels exactly, including correlations if present.
No separate high-probability event bounding the sampling variance or the
privacy noise is needed. Average over a public list of directions, signs
and lambda values, and reject at e>1/alpha by Markov's inequality. The
pointwise test at every proposed parameter defines a confidence set by
inversion; no union penalty over parameter values is required. Public
coefficient-dependent choices of lambda and residual bound are allowed.
This is a finite-sample coverage argument in ideal arithmetic, not a
claim of exact 95% coverage. It does not require known sampling variance.

For a public pooling direction a over one-hot groups, use S_a=sum a_j S_j
and T_a=sum a_j² T_j. If per-group score and energy noise variances are
vS and vT, their pooled variances are vS*sum a_j² and vT*sum a_j^4.
A unit maximum absolute direction weight gives the same residual bound.
The tests use independent first/second moment noise, but the formula is
general. Direction mixtures need not have independent e-values.

The alternative upper-variance Bernstein test splits alpha over a
one-sided Gaussian upper bound on T, a sampling lower-tail bound for T,
and a Bernstein score bound. For V=sum E r_i² and L=log(1/delta),
P(T<V-sqrt(2R² V L))<=delta (bounded nonnegative observations).
Thus V <= (sqrt(Tupper+R²L/2)+R sqrt(L/2))² on the joint good event.
Combine with the public bound on V and use the sub-gamma tail for S plus
independent Gaussian noise. All three events are union-bounded; no
independence between the noisy variance upper bound and score is assumed.

## Reproduce

Run `python adaptive.py --reps 250` and `python pooled.py` in this directory
with NumPy and SciPy. Two independent seeds; each experiment uses 192
configurations and 250 replicates (96,000 simulated datasets total), paired
standard noise within each comparison. n=128,512,2048,8192; identifying
strength .03,.15,.4; rho .25,2; beta 0,.6; two residual scales; homogeneous
and heterogeneous residual variation across four public groups. Independent
row Rademacher variables generate endogenous x and bounded y. The first
two instrument groups have aligned nonzero strength; the last two do not.
The public pooling directions are fixed, but this simulation favors the
first-pair comparator by construction. Do not generalize to arbitrary
orientation without a separate validation. The oracle uses the known
synthetic sub-Gaussian sampling proxy; other methods do not.

The confidence set is evaluated on a 0.02 grid over [-1,1] for approximate
width and whole-grid frequency, not an exact interval solver. Coverage is
computed by testing the exact true parameter separately. The reported hull
can fill gaps; the whole-grid measure is not unboundedness. An empty grid
has width zero. The simulation assumes the public coefficient bound is
valid; it is not selected from private data. Large widths are meaningful.

### Results

Independent pooled experiment (eight fixed directions, 48,000 datasets).
Median of configuration median grid hull widths:

| n | Public Hoeffding | Known proxy oracle | Self-normalized | Variance-upper Bernstein |
|---:|---:|---:|---:|---:|
| 128 | 2.00 | 1.91 | 2.00 | 2.00 |
| 512 | 2.00 | .78 | 1.445 | 2.00 |
| 2048 | 1.71 | .25 | .36 | .51 |
| 8192 | .95 | .05 | .08 | .12 |

Mean whole-grid frequencies for the same methods are 66.0%,18.0%,40.5%,
48.4%; mean coverage 100%,99.51%,99.97%,100%. At n=2048 the adaptive
whole-grid frequency is 30.5% vs 51.4% for public Hoeffding; at n=8192 it
is .84% vs 33.3%. Nominal coverage is 95%; the tests are substantially
conservative in these bounded synthetic models. Coordinate-only adaptive
median widths at n=512,2048,8192 are 2.00,.47,.10; pooling helps but does
not overcome small-sample weakness. First-pair-only results are favorable
because identifying directions are aligned with that public projection.
The upper-variance Bernstein alternative is wider in this comparison.

First experiment: balanced, .25 and .75 first-moment precision fraction
allocations. The adaptive whole-grid frequencies are 48.9%,49.3%,49.1%;
median hull widths 1.975,2.0,1.99; differences are small. Retain balanced
precision rather than fit weights to this simulation. Intersection of the
adaptive and public tests with a Bonferroni split did not improve utility.

### Identification-aware design

For a conventional quadratic score region with curvature
M=Btilde^T Btilde-k*sb² I, a public reference matrix B0 and a justified
sampling deviation bound ||B-B0||op<=r imply by Weyl and the Gaussian
rectangular spectral-norm bound that M>0 with probability at least
1-eta minus the sampling deviation failure probability if

    sigma_min(B0)-r > sb*(sqrt(k)+sqrt(p)+sqrt(q)+sqrt(2 log(1/eta))).

This gives a public lower bound on the precision allocated to B. With
replacement sensitivity 4 and F=a,R_weight=1-a, sb²=2/(rho*a), the
constraint is a>=2*(sqrt(k)+sqrt(p)+sqrt(q)+sqrt(2log(1/eta)))² /
(rho*(sigma_min(B0)-r)²), when the denominator is positive. Strictness
is needed for a strict PD guarantee. If this lower bound is >=1 the
certificate is infeasible, not evidence the actual model is unidentified.
For a finite public reference family take the maximum required fraction.
The score-only minimax objective is convex in a, so constrain its
unconstrained optimum by that lower bound (subject to feasibility).
This is a sufficient design criterion for quadratic regions, not a
certificate for the nonlinear self-normalized set. It has not been
empirically validated here. Avoid treating public reference strengths
as guarantees about an unknown private population.

## Decision and follow-up

The self-normalized e-test is a useful finite-sample research baseline
with no known variance assumption and no additional privacy expenditure
for the fixed-membership scalar group experiment. It remains very
conservative and is not a production recommendation. Next: real public
data and differently oriented instruments; improve mixture construction
and compare established robust/private inference; exact or conservative
continuous nuisance projections; extend to random instruments without
exploding fourth-moment dimensionality. Keep multivariate regression
and balanced mixed effects on the frontier. No production changes.
