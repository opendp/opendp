# Compressed lag moments and trajectory contribution bounds

2026-11-29. Follow-up to README.md, with user guidance to preserve the O(p d²) Toeplitz representation and prefer whole trajectories as the protected contribution. Read time-series-moment-benchmarks b5b569df5f7fe8f47852c9ebe8601969f14e8fc3, time-series-moments/README.md, var-trajectory/README.md and unequal-trajectory/README.md. The first analyzes zero-extended lags under event replacement; the second and third use complete-window averaged Grams and trajectory privacy. Do not conflate their targets. This note establishes new sharp addition/removal bounds for raw zero-extended pooled lag moments under occupancy caps. Ideal arithmetic; no implementation or estimator-utility claim.

## 1. The representation should be small first

On a public grid of T slots, let z_t in R^d, zero outside the grid, and define C_h=sum_t z_t z_(t-h)^T, 0<=h<=p<T. C_0 is symmetric, C_-h=C_h^T, but positive-lag C_h need not be symmetric. The full zero-padded lag Gram is block Toeplitz, recoverable exactly from d(d+1)/2+p*d² isometric coordinates (svec for C_0, ordinary vec for other blocks). A dense lag Gram of width (p+1)d has (p+1)d*((p+1)d+1)/2 coordinates. For p=12,d=20 these are 5010 vs 33930. Never release redundant Toeplitz entries separately unless needed for a different workload. Note that the Frobenius norm of the reconstructed full Gram has lag multiplicity weights p+1 and 2(p+1-h), not unit weights on compressed coordinates.

Complete-window causal regression differs: each block is a restricted lag sum with endpoint corrections. Exact compression can exploit common interior lags and selected boundary terms; do not silently substitute zero-padding, whose regression target may differ. AR(1) inverse-family likelihood in README uses symmetric nearest-neighbor kernel, which only needs C_1+C_1^T. General VAR uses the full oriented C_h. The kernel abstraction should support nonsymmetric kernels for cross/lag blocks (with transpose equivalence), not just symmetric quadratic forms. The preceding polarization result is specific to symmetric kernels and cannot be transferred unchanged.

## 2. Sharp sparse-trajectory addition radius

Suppose each trajectory has support A subset of the T-grid, |A|<=s, and each occupied slot has Euclidean norm <=B. Missing values are zero for the stated query, not necessarily zero observations in a statistical likelihood. Bound the slot values after stable per-unit preprocessing. For positive lag h let n_h=|A intersection (A+h)|. Triangle inequality gives ||C_h||_F<=B² n_h, with n_0=|A|.

For any set H of k distinct positive lags, order the occupied slots increasingly. The i-th slot has at most min(i-1,k) earlier partners at lags in H. Hence

    sum_(h in H) n_h <= sum_(j=1)^k (|A|-j)_+.

This is weak majorization of any vector of selected positive-lag counts by ((s-1)_+,(s-2)_+,...). Squaring preserves weak majorization for nonnegative vectors; summing with nonincreasing nonnegative weights preserves the inequality (summation by parts). Rearrangement handles the ordering of the actual lag counts. Therefore for positive lag weights w_1>=...>=w_p>=0, any w_0>=0,

    D(s)= B^4 [w_0 s² + sum_(h=1)^p w_h (s-h)_+²]

is the sharp squared addition/removal radius for the weighted compressed Gram, provided s<=T and the full slot-norm cap and consecutive support are attainable. Choose s consecutive slots with all values B times the same unit vector to attain simultaneously every bound. In particular unweighted D(s)=B^4[s²+sum_(h=1)^min(p,s-1)(s-h)²]. The Toeplitz multiplicity-weighted Frobenius metric also has nonincreasing positive-lag weights. For arbitrary nonmonotone weights sorting them first gives a valid upper bound, not necessarily exact for the specified lags.

This is substantially different from event-replacement calibration and from a triangle bound over lagged windows. It explicitly uses occupancy and per-slot norm caps. If the only bound is a trajectory Frobenius cap, or if the query averages each trajectory by its own number of windows, use the corresponding separate proof; do not transfer the raw-sum estimand automatically. Dividing all moments by a common PUBLIC normalization divides the radius by that factor. If multiple events can occur within a slot, first define a bounded slot aggregate (e.g. sum of <=c events of norm <=b gives B=c*b); treating such aggregation as a change of the time grid or a mean with private denominator requires separate semantics. An occupancy cap must be stable per protected unit, not a global truncation displacing other units.

## 3. L0/L1/Linf contribution constraints across trajectories

Distinguish the slot cap s from the user-level bounds: L0 bounds the number of trajectories a protected user contributes, L_inf bounds occupied slots per trajectory, and optionally L1 bounds total occupied slots across that user's trajectories. This is one natural interpretation of L0/Linf for multi-trajectory data; if L0 instead counts active time slots in one trajectory, section 2 directly covers that case. A separate per-slot numerical bound B is required. If trajectory is the privacy unit, L0=1. Multiple rows per slot, non-disjoint units, and a user whose records modify an existing trajectory belonging to other users are not covered by treating trajectories as additive. Define trajectories within the protected unit.

Let S=min(L_inf,T), M=min(L1,L0*S) (omit L1 by taking M=L0*S), q=floor(M/S), r=M-q*S. Assume positive integer S; zero cap yields zero query contribution. Two practically distinct output geometries:

### Separate public trajectory/partition blocks

If each trajectory contributes to a distinct orthogonal output block, squared addition sensitivity is

    q D(S)+D(r).

Proof: sum D(s_i), and D is convex nondecreasing with D(0)=0. Pack the occupancy into q full trajectories and one remainder. Exact when that packing and aligned consecutive full-norm values are attainable. If several trajectories accumulate in the same partition block, this independent-block formula cannot be used directly.

### Pooled population lag moments

If all trajectories are summed into the same lag vector (with no cross-products between trajectories), the sharp bound is instead

    B^4 sum_(h=0)^p w_h [q (S-h)_+ + (r-h)_+]².

Proof: for any set of k positive lags, sum the prefix count bound in section 2 over trajectories. For each h, sum_i(s_i-h)_+<=q(S-h)_++(r-h)_+, by convex packing under the caps. Thus pooled counts are weakly majorized by the displayed decreasing packed profile. Apply weighted squares as above. The lag-zero count is at most M. Consecutive occupied slots within every packed trajectory, all using the same unit feature direction, attain the bound. This exact result can improve on triangle-composing the individual lag-vector radii when the remainder trajectory has a different profile. It does not require all users to have the same length or all trajectories to occur simultaneously. If the user's L0 partitions contain multiple trajectories, use a bound on the total contribution within each partition; do not count them as orthogonal outputs just because the underlying records are distinct.

Both are addition/removal of the whole protected user. For replacement, twice the addition radius is a safe generic bound; do not claim sharpness or carry over event-level amplification. Public fixed per-user count, weighted lengths, and hierarchical cross-trajectory kernels require separate bounds. If using mean-per-trajectory statistics, the packing result applies only after translating the actual public normalization and weights, not directly to private length-dependent denominators.

## 4. A free scalar energy-deficit refinement

In the pooled case let E=tr(C_0)/B² be normalized energy, <=M. The lag-zero squared contribution is at most B^4 E², while the upper bound for positive lags from section 3 does not depend on E. Thus replacing the upper bound M² with E²+(M-E)² remains safe. If the private protected-user count m is requested, add base precision on m and the extra square

    w_0 B^4 (M*m - tr(C_0)/B²)².

Squared sensitivity remains the original packed radius plus base count precision; saturated all-full packed trajectories attain it. This is a PSD precision increment on existing count and lag-zero trace coordinates, not additional independent noise coordinates. The same proof works for a single trajectory, M=s. If m is public and fixed, addition/removal is not the actual adjacency; do not apply the addition result without new replacement analysis. This is a conservative free increment, not sharp scalar optimality.

## 5. Architectural implications

The core representation should first identify exact workload compression: lag blocks, boundary corrections when needed, selected numerical fields, and public hierarchy/kernel spans. Accumulate whole bounded trajectories within the protected unit; then aggregate over public partitions or the population. The encoding can mix compressed lag/copy directions or scalar contrasts only after establishing the actual contribution geometry. This preserves O(p*d²) storage for stationary lag models rather than materializing p²*d² window Grams. It also distinguishes an additive within-unit temporal likelihood from shared institutional random effects that couple trajectories belonging to different protected people.

The immediate research agenda is exact boundary correction compression for causal complete-window regression and AR(p) likelihoods, and per-person sensitivity for shared hierarchical cross-products under L0/L1/Linf constraints. Public basis expansion should preserve the lag structure where possible; if weights vary with time, Toeplitz equalities can disappear, so identify the actual span before asserting storage complexity. Whole-unit bounds should be preferred for longitudinal privacy, not event privacy converted by a loose group-privacy multiplier. Benchmark only actual matched statistical workloads against specialized private alternatives. No generic tensor encoder or public API proposed.

## 6. Executed diagnostics

Executed local Python/NumPy in this pass, not native OpenDP. Exhaustively enumerated all 4083 nonempty slot supports for T=1..11 and verified every prefix inequality for sorted positive-lag counts. Seed 87, 500 random capped multi-trajectory configurations (T=1..24, S<=T, L0=1..5, random L1 and p, decreasing positive-lag weights, three-dimensional slot values); verified the pooled weighted squared norm plus the normalized energy-deficit term against the packed bound. Both checks passed. These diagnostics support the algebra, not a numerical privacy certificate or utility benchmark. Reproduction in check_lags.py.
