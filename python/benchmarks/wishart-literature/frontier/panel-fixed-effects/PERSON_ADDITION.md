# Entire-person addition in simple panels

Checkpoint 2026-11-28. Follow-up to [block innovations](BLOCK_INNOVATIONS.md)
and [fixed occupancy](FIXED_OCCUPANCY.md). One person is the protected unit;
at most one row per person-period, public time universe of size t, independent
Euclidean row bounds ||z||<=R. Adding a person adds a new unit intercept.
The period subset, number of people and old occupancy are private unless
explicitly stated otherwise. No truncation displacing other users.

## Review coordination

Rechecked SUGGESTIONS.md and REVIEW_FRONTIER.md on statistical-mechanism-review;
unchanged, no new panel-specific suggestions. XREV-001: earlier exact workload
gap retained; no new covariance optimizer here because the representation
changes. XREV-002: deferred to dynamic panels, no transfer of scalar lag
constant. XREV-003: fixed-occupancy contact-slack example retained; new
additive representation below requires its own joint geometry. No changes
to other branches. Generalization to other hierarchical nuisance families
is identified in section 4.

## 1. Eliminate the new person's intercept first

Let S_g denote person g's period subset, r_g its size, and E_g the
r_g-by-t selection matrix for these distinct periods. Let C_r=I-11^T/r.
Define the additive compressed Gram

    G = sum_g [Z_g,E_g]^T C_{r_g} [Z_g,E_g].

The full two-way reduced Gram is the Schur complement of the time block
in G. This is exact, including rank deficiency: first minimize the
least squares objective over individual effects independently at fixed
time effects, then minimize over time effects. The query does not
contain person identities or individual coefficient coordinates.
The time block is a weighted Laplacian: each person contributes a
clique on S_g with edge weights 1/r_g. The linear term is represented
by the same edges with vector target differences z_i-z_j. This follows
from the identity sum ||w_i-mean(w)||^2 = (1/r) sum_{i<j}||w_i-w_j||^2.
An isolated singleton has zero contribution to ALL blocks.

Let an added person visit r distinct periods. The Schur increment is
PSD by variational monotonicity (adding a nonnegative loss to the
profiled objective). Its rank is at most r-1, by block innovation
or because C_r has rank r-1. With old time coefficient vectors b_j,
the new objective at the old optimum is
||(C_r)(Y-E b)||_F^2. We may adjust each old connected component's
common time intercept freely before evaluating this objective. Choose
these shifts so the mean new residual within each occupied component
is the same. Then the upper bound is the sum of within-component
residual scatters on the new person's visits. The same argument works
for any scalar target contrast.

For old connected component with t_c periods, differences b_i-b_j
are electrical predictions on the weighted clique graph. The unit
flow along edges decomposes into directed simple paths, with weights
summing to one; each path contains at most t_c-1 edges and each edge
target difference has norm<=2R. Hence ||b_i-b_j||<=2R(t_c-1).
If r_c new visits lie in that component, the new within-component
residual difference has norm<=2Rt_c. The pairwise variance identity
gives the trace and hence Frobenius bound

    ||Delta Q||_F <= tr Delta Q
        <= 2 R^2 sum_{c:r_c>0}(r_c-1)t_c^2
        <= 2 R^2 (r-1)t^2.

Unused isolated periods are old components of size one. This upper
bound holds when connections change and r is private, using the public
maximum r. For r=1, the increment is zero exactly.

## 2. Exact spectral sensitivity for arbitrary simple panels

There is a sharper scalar characterization. Fix a scalar target
contrast of unit norm. In each connected old time component, sort
the fitted scalar time effects. No consecutive gap in this order
can exceed 2R: a cut between such a pair would have every crossing
edge residual of strictly the same sign, contradicting the sum of
the normal equations on one side of the cut. At least one crossing
edge exists by connectivity. Thus sorted potential gaps lie in [0,2R].

Shift and concatenate the components, inserting a gap 2R between
successive components (arbitrary order). The sum of within-component
new residual scatters is no greater than their joint scatter under
these particular shifts, by the between-group PSD decomposition.
This gives an upper envelope by a single sorted sequence of at most
t potentials with consecutive gaps in [0,2R]. For a fixed selected
subset of r ranks and fixed new responses, the variance of residuals
is convex in the gaps and the new responses. The latter may be taken
as +/-R; for any fixed count of each sign, rearrangement maximizes
variance by assigning the larger residual sign to the larger potential.
Indeed the sum of squares contains the cross term 2 sum b_j s_j,
and the mean of s_j is independent of the permutation. With that
ordering, every pairwise residual distance is nonnegative and
nondecreasing in the intervening gaps, so set all gaps to 2R.

Define, in units R=1,

    B(t,r)=max_{0<=j_1<...<j_r<t, 0<=k<=r}
           sum_i (q_i-mean(q))^2,
    q_i=2*j_i + ( -1 if i<=k else +1 ).

Indices i are one-based. This is a finite exact formula, not a sampled
sensitivity. Efficient evaluation: write the r selected ranks as
i-1 plus a cumulative allocation of t-r unused ranks into r+1 gaps.
The scatter is convex in this allocation for fixed k, hence one
vertex with all surplus ranks in a single gap suffices. Enumerate
(r+1)^2 candidates, O(r^3) arithmetic naively. B(t,1)=0 and B(t,r)
is nondecreasing in r since adding a point cannot decrease scatter.

The upper bound is attained as a supremum: construct old people
each visiting two consecutive periods, with targets -R,+R,
and k_old copies of each adjacent pair (distinct people, no duplicate
person-period). This gives a connected path time graph with fitted
potential differences exactly 2R, and zero old residual. Multiply
all old contributions by k_old. The old time precision grows
unboundedly on the contrast space, so the profiled new objective
increment tends to the residual scatter at the old optimum. Choose
the new subset and signed responses achieving B(t,r). All data satisfy
the simple-panel domain. Collinear targets give the same witness
for any positive target dimension d.

Thus exact scalar and operator-norm sensitivity is R^2 B(t,r).
This is also exact Frobenius sensitivity for r<=2, since rank<=1.
For general d use the certified upper envelope

    R^2 min(2(r-1)t^2, sqrt(min(d,r-1))*B(t,r)).

B is a lower bound for the multivariate Frobenius sensitivity; the
gap between these bounds remains open.

Special cases:

    B(t,2)=2t^2,
    B(t,t)=t(t^2-1)/3 + 4 floor(t^2/4)*(1+1/t).

For r=t the ranks are all fixed. Summing the squared trend, sign
variance and cross term gives the latter expression; the sign split
maximizes k(t-k). In particular whole-person sensitivity is Omega(t^3)
for arbitrary missingness even with at most one row per person-period.
The two-observation lower bound is Omega(t^2) even though there are
only two added records. These results are exact for scalar targets,
not an assertion that all regression-coordinate changes are collinear.

## 3. Stronger restricted public domains

If every old person visits all t periods, the old time block is
m C_t for m old people, and its fit b is the centered average of
their target rows. For an added subset S of r periods, let J have
orthonormal columns spanning the contrasts on that subset, expressed
in time coordinates; J^T C_t J=I. The block innovation formula reduces to

    Delta Q = m/(m+1) (Y-E b)^T C_r (Y-E b).

The centering cancels b's common mean; the rows of Y minus the
un-centered old per-period average are bounded by 2R. Therefore
||Delta Q||_F <=4R^2 r m/(m+1), exact for even r using aligned
opposite old/new signs balanced on S. For the public complete-panel
domain all people including the added person have r=t. For private
m use 4R^2 t (sharp for even t as a supremum). The formula for an
arbitrary new subset is conditional on a balanced OLD design only;
it cannot be used globally on the unrestricted unbalanced domain.
For m=0 the new person alone has zero residual and the formula is zero.

If every person visits exactly two CONSECUTIVE periods, the old
time graph is a subgraph of a path. The new adjacent pair either
connects separate components (zero increment) or has direct old
edge bundles; the fitted difference equals the average old target
difference, bounded by 2R. The innovation for that pair is
outer(e,e)/(2+h), where e is the new target difference minus
the old prediction and h is effective resistance in the old time
graph. Consequently sensitivity <=8R^2, sharp as repeated distinct
people make h tend to zero. This is dramatically different from
arbitrary two-visit panels (bound 2R^2 t^2).

## 4. Compressed additive alternative

Release G from section 1 rather than its Schur complement. Remove
the public time-constant null direction using an orthonormal time
contrast basis. For an added person, Delta G is PSD and

    ||Delta G||_F <= tr Delta G <= r R^2 + (r-1).

The time contribution has trace r-1 exactly, because E E^T=I_r,
and the target within scatter has trace<=rR^2. Thus a public rmax
suffices, regardless of old time connectivity. For rmax=1 sensitivity
is zero, not the loose rmax R^2 bound. No person-coordinate noise is
introduced. The released matrix has dimension d+t-1, rather than
d+t+number of people. It can support different time regularizers,
time contrast workloads and nuisance elimination entirely by
postprocessing. Its matrix noise grows with t, but direct profiling
can have much worse sensitivity. For a public complete panel the
time Gram is a scalar multiple of the public identity on the
contrast space; a stronger compressed representation using a
private person count is worth studying (not used in this comparison).

This is a general hierarchical-nuisance principle: eliminate private
group-local nuisance coefficients before forming additive sufficient
statistics in a bounded public shared nuisance space. It potentially
applies to group-local random slopes/profiles, distributed GLS and
semiparametric models with local intercepts, provided each group
contribution has a separate stability proof. This is not permission
to eliminate a globally overlapping private nuisance system for free.
Flagged for cross-cutting review.

## 5. First comparative utility benchmark (executed)

Run OPENBLAS_NUM_THREADS=1 python person_check.py and then
python person_benchmark.py in this directory (NumPy only; same
BLAS setting recommended). The second script saves person_results.json.
The check script was executed: 44 exhaustive subset comparisons,
500 random block checks, 8 near-attaining chain witnesses (including
one duplicate configuration for t=2), 8 balanced witnesses passed.
Maximum sampled spectral-to-bound ratio 0.25053 on random blocks;
this is not a sensitivity proof.

Benchmark seed 97421, t=4,8,16, m=100,500, rho=.5,2, four public
occupancy domains, 20 trials per configuration, 960 datasets,
1,920 noisy fits. Target dimension 3 (two features and response),
row L2 clipping at R=1. Same synthetic data for both strategies.
Direct Gaussian noise uses the stated domain-specific bounds
(including rank/spectral improvement for unbalanced panels).
Compressed uses isotropic svec noise with sensitivity 2*rmax-1,
followed by PSD projection and nuisance ridge of one. Direct fit
also projects PSD; both use slope ridge of one and slope norm cap 3.
Reference is the same slope fit on the exact reduced Gram. The
metrics are perturbation relative to that reference, not prediction
risk on held-out observations or population parameter error.
No observed occupancy is used to choose a bound. The two methods
use independent Gaussian draws. PSD and ridge are numerical
heuristics, not claims of exact inference.

Median configuration compressed/direct coefficient MSE:

| Domain | Ratio | Compressed wins |
|---|---:|---:|
| Complete balanced | .24552 | 11/12 |
| Arbitrary missingness | .04427 | 12/12 |
| Arbitrary two visits | .01799 | 12/12 |
| Two consecutive visits | .15748 | 12/12 |

The compressed representation is promising even in the consecutive
visit regime with bounded direct sensitivity. However, direct is an
isotropic baseline, not optimized covariance; compressed uses
additional nuisance ridge, and the results depend on this reconstruction.
In arbitrary missingness, the direct multivariate bound may be loose;
in arbitrary two visits it is exact. No universal dominance established.
Next: improve covariance design and compare balanced count-only time
block, realistic panel datasets, nuisance ridge sensitivity/bias,
weak identification and event-study workloads. No production changes.
