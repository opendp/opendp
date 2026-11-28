# Delayed entry, recurrent episodes and exact tree calibration

Checkpoint 3. Subject addition/removal; fixed public grid, fixed public cap
m on maximal contiguous binary risk runs, at least one empty bin between
episodes, at most one event per run, at its last bin. Static binary covariate
(stratum); all subject preprocessing local and deterministic conditional on
public parameters. No assumption of independence between a subject's episodes
is used for privacy. These restrictions exclude adjacent distinct episodes
with no observed gap, overlapping risk multiplicity, and events during a run
without exiting it. Do not apply the bounds to those settings.

## Representation and feasibility

Write r in {0,1}^T for occupancy of one person, d_j in {0,1} for its event
counts. Extend r by zeros outside the grid; entry a_j=(1-r_(j-1))*r_j and
exit b_j=r_j*(1-r_(j+1)). Event d_j<=b_j; censor c=b-d.
The signed difference Dr=(r_0,r_1-r_0,...,-r_(T-1)) telescopes.
The sum of the positive entries equals the negative absolute sum, and each
equals the number of runs. Thus ||Dr||^2<=2m, ||d||^2<=m,
and the joint first-difference/event strategy has squared sensitivity <=3m.
For separate entry and marked exit counts, squared sensitivity <=2m.
These are exact for m feasible separated singleton runs, all marked as
events when needed (T>=2m-1). Direct risk/event squared sensitivity <=T+m
is conservative for m>1; the exact maximum for this restricted model is
T+1, since each extra run needs at least one gap. The benchmark retains
the conservative T+m direct baseline; see limitation below.

For a dyadic node [s,e], the signed difference sum is r_e-r_(s-1).
Its squared value is 0 or 1, irrespective of the number of visits in
the interior. At a level of N nodes, <=min(2m,N) nodes can be nonzero.
The root is zero, including the terminal boundary. By contrast an event
tree node can contain many events: with width k and m distinct event
cells the sum of squared node counts is bounded by
floor(m/k)*k^2+(m mod k)^2. Summing these bounds is safe but can be loose
because the maximizing configurations of entries, exits and signed
differences are not independent. Separate entry and marked exit trees
have at most twice the packed bound. Marking all exits as events achieves
the maximum over marks for either tree: splitting nonnegative counts
into causes cannot increase their sum of squares.

## Exact finite-state calibration

For T=2^h, define the maximum strategy energy of a block by the state
(p,f,l,n,A,B), where p and n are the occupancy immediately before and
after the block, f and l the first and last occupancy within it, A is
the number of entries and B is the number of exits. Entries and exits
are counted at the first and last bins of each run, respectively.
Keep A,B<=m. Leaves enumerate all eight triples (p,f,n) with l=f.
Leaf energy is (f-p)^2+B^2 for the signed tree or A^2+B^2 for the
separate entry/marked-exit tree.

Join two states only if the last occupancy of the left equals the
previous occupancy of the right, and the next occupancy of the left
equals the first occupancy of the right. Add their entry and exit
counts and discard states exceeding m. For the merged state, add the
parent node energy (l-p)^2+B^2 (signed) or A^2+B^2 (separate) to the
sum of child energies and retain the maximum. Induction on depth:
each feasible block has exactly such a compatible split and every
compatible pair yields a feasible block, so retaining maxima is exact.
Identical subblocks reuse the same state table. At the root require
p=n=0, A=B<=m. The signed tree has T+1 leaves padded to 2T:
the right half contains only -r_(T-1) and hence contributes
(h+1)*l^2; the global root is zero. Include that term in the final
maximum. The event tree is unpadded on T leaves. All computations
are integers, not sampled maxima or floating point optimization.
This applies also to any public nonnegative level weights with a
weighted parent energy (use depth-specific weights).

The state space has at most 16(m+1)^2 entries; the straightforward
pairing algorithm costs O(log(T)*(m+1)^4) with a constant boundary
factor. This is an example of a reusable finite-state separation
oracle for structured Gaussian sensitivity. Extending to general
covariance matrices with cross-node couplings requires a new argument.

Exact squared sensitivities, from the dynamic program:

| T | m | Signed tree | Separate marked tree | Signed levelwise bound | Separate levelwise bound |
|---:|---:|---:|---:|---:|---:|
|16|1|15|10|15|10|
|32|1|18|12|18|12|
|64|1|21|14|21|14|
|16|3|47|58|59|70|
|32|3|58|76|74|88|
|64|3|69|94|89|106|

At T=64,m=3 the exact signed bound reduces every strategy-node noise
variance by 22.5% versus the levelwise bound. Exhaustive occupancy
enumeration at T=8,m=1,2,3 verifies both recurrences; all single-run
marked atoms at each experimental T are independently enumerated.
For fixed m, tree sensitivity grows logarithmically in T, but event
energy can grow quadratically in m from coarse levels; this is not
an event-level guarantee.

## Common target and reconstruction

The release target is risk/event counts (r,d), not entry/exit pairing
or individual survival trajectories. Separate endpoints are mapped
to this target by cumulative entries minus strictly previous exits,
with event counts retained. The benchmark draws Gaussian noise with
the analytically projected covariance; this is the distribution of
linear GLS from iid noisy strategy nodes, followed by the target map.
Projection can lose information and may reduce actual privacy loss;
comparisons use matched certified rho-zCDP bounds for the strategies,
not matched exact divergences of every projected experiment. The
marked mechanisms could retain entries/exits for richer reconstruction.

Every method uses the same covariance-aware projection onto r>=d>=0:
set r=s+d, and fit s,d>=0 by NNLS with a square root of the target
precision. This ensures pointwise feasible hazard, but does not impose
global recurrence cap or reconstruct a feasible integer subject table.
It does not use private n. Unlike common-entry histograms the target
alone cannot identify the entry/exit marginals.

## Results

Reproduce in this directory:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python interval.py --repetitions 32

Executed locally with NumPy 2.3.5 and SciPy 1.17.0. Seed 20261128.
The script writes interval-results.json with all 120 configuration/method
summaries. T=16,32,64; m=1,3; n=256,2048; rho=.05,.5; 32 trials each,
768 independent synthetic cohorts and 3,840 mechanism evaluations.
Entry uniform in the first half of the grid, exponential event rate
1 or 2 by binary stratum, exponential censor rate 1, horizon 2.
After either event or censoring, a public one-bin gap precedes a new
spell if the cap/horizon permits. This is a synthetic episode model,
not a population survival or recurrent disease model.

Median per-configuration mean MSE ratio to direct risk-iid, by cap.
All metrics are disagreement with the nonprivate *binned* target.

| m | Method | Risk | Event | Product-limit | Nelson–Aalen | Cox score root |
|---:|---|---:|---:|---:|---:|---:|
|1|Difference iid|.517|.125|.215|.106|.260|
|1|Difference tree|.364|.298|.225|.038|.078|
|1|Marked endpoints|1.855|.085|.232|.095|.872|
|1|Marked tree|.815|.216|.155|.041|.165|
|3|Difference iid|1.343|.287|.503|.298|.502|
|3|Difference tree|1.128|.853|.332|.154|.115|
|3|Marked endpoints|6.529|.194|.424|.405|1.844|
|3|Marked tree|4.687|1.015|.428|.346|.666|

Signed tree beats the direct baseline on Cox score-root MSE in all
12 configurations for each cap; it wins on Nelson–Aalen in 12/12 for
both caps, on product-limit in 12/12 and 9/12. At m=3 it wins raw risk
only 4/12, event counts 7/12. The direct baseline is slightly
conservative at m=3 (T+3 rather than T+1); a sharper comparison is
needed, though this alone is unlikely to explain an order-of-magnitude
score-root gap. Neither tree dominates every statistical workload.
For m=3 the product-limit and cumulative hazard are descriptive
functions of episode occupancy, not individual first-event survival
or a validated recurrent-event estimand. Cox score roots use a pooled
Breslow-like estimating equation with public coefficient bounds [-4,4].
No population bias/coverage claim. Censoring and event frequencies,
real data and varying dimension are not yet independently varied.

## Variable covariates and next steps

For a subject-local feature moment trajectory z_j=r_j phi(x_j), zero
outside the grid, signed node sums telescope to z_e-z_(s-1), including
when x varies. If ||phi||<=C and there are J interior changes in
addition to at most 2m endpoints, the number of nonzero node sums
at a level is at most min(J+2m,N). Each is bounded by 2C in norm;
hence a conservative weighted tree bound is
4C^2 sum_level w_level min(J+2m,N_level), omitting the root.
Alternatively total variation V=sum_j ||z_j-z_(j-1)|| bounds
the sum of norms at each level by V; its squared energy is at most
min(V^2,2CV). Public bounds on variation or segment counts, not just
pointwise norms, recover duration-independent leaf sensitivity.
This is not an exact calibration for continuous vector moments.
Time-varying strata may multiply the number of segments; use
a single joint subject bound across strata, not parallel composition.

Next compare a sharper direct baseline and exact weighted tree
allocations, including pooled marks, then test continuous covariate
moments and additive exposure likelihoods against score perturbation.
Extend the state machine to repeated events without risk exit and
adjacent spells before claiming more general recurrence coverage.
Public cohort validation and sampling inference remain outstanding.
No public API or PR changes. Ideal Gaussian covariance and NumPy
randomness only; not a certified implementation.
