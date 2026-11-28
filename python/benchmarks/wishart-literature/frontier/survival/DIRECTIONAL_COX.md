# Directional calibration and fixed analytic Cox features

Checkpoint 11. Retain BLOCKS.md's stable public subject slots, block
capacity k, common entry, terminal failure/censoring, binary covariates,
and independent continuous PH sampling for inference. Ideal arithmetic;
no new production API or certified numerical sampler.

## 1. A polynomial-time support oracle for arbitrary fixed features

Let F(a,b,y) be the encoded vector for a failure in a risk set with
a group-zero and b group-one subjects, failing group y. Set F=0 for
homogeneous states. Censoring contributes zero. The full feature table
can be any public A times the histogram in BLOCKS.md; no regularity,
polynomial or sign assumption on F is needed.

Fix direction u and added subject group z in {0,1}. Write e_z for its
unit group-count increment. Let V_z(a,b) be the maximum directional
change over all ordered histories with a,b old subjects in the suffix
that also contains the inserted subject. Construct the history
backwards; after the inserted subject exits there is no change.
For n=(a,b), define

    I(n)=max(0, u^T F(n+e_z,z)).
    G_y(n)=max(0, u^T [F(n+e_z,y)-F(n,y)]).

The recursion is

    V_z(n) = max( I(n),
                  max_{y:n_y>0} [V_z(n-e_y)+G_y(n)] ).

At n=0, I=0. The first option puts the added subject's exit before
all the old subjects in this suffix: choose event or censor, old
contributions cancel. The second places one old exit earlier than
the added exit, choosing event or censor to maximize the incremental
directional change. At that exit old and new risk counts are n
and n+e_z. The smaller suffix can independently attain its optimum.
This exhausts every possible ordering and terminal-mark assignment;
every constructed path is attainable by choosing strictly increasing
exit times. Induct on a+b. The exact support function of the set of
addition changes is max_{z,a+b<=k-1} V_z(a,b). Removals negate the
change. The maximum norm is identical for additions and removals.
A symmetric direction set covers both signs.

For encoded dimension r, one direction costs O(k^2 r) arithmetic,
O(k) working DP memory plus the O(k^2 r) public feature table; for
fixed r this is O(k^2) instead of O(k*4^k) histories. Exact for a
fixed direction, not a claim of exact Euclidean norm maximization
in polynomial time in both k and r.

## 2. Deterministic norm bounds from a direction net

Use normalized nonzero integer vectors on the boundary of
[-m,m]^r, with m=2 in the experiment. For any unit direction v,
scale to x=m v/||v||_infinity and round each component to nearest
integer, producing y with one coordinate exactly +/-m. Hence
||x-y||<=sqrt(r-1)/2 and ||x||>=m. The angle between x and y is
acute (a maximal coordinate has matching sign and magnitude);
its sine is at most ||x-y||/||x|| by distance to the line through y.
Thus their squared cosine is at least c=1-(r-1)/(4m^2), if positive.
The direction net is symmetric and has (2m+1)^r-(2m-1)^r points.

Let H=max over net directions of the exact support oracle.
Since every direction is unit, H<=Delta; apply the covering
inequality to the direction of an attaining change to obtain

    H^2 <= Delta^2 <= H^2 / c.

For five coordinates and m=2, 2882 directions give c=.75:
the squared bound is at most 4/3 the true sensitivity square.
For rank two it is at most 16/15. This can be tightened by
increasing m, at cost exponential in encoded dimension, not
block capacity. It is a deterministic bound, not a random
direction search used as an upper bound. O(k^2 r |net|) total.
Numerical DP, SVD and coefficient calculations are floating
point; the small safety multiplier is not an interval certificate.

Checks: exact directional values compared against exhaustive
ordered histories and deletions for capacities 2,3,4; norm
brackets compared to exhaustive calibration at small k for
analytic and SVD features (up to k=8 in the experiment).
Do not apply this recurrence to delayed entry, repeated events,
arbitrary time-varying covariates or unstable partitions.

## 3. Fixed analytic basis

Write p=b/(a+b), c=4p(1-p). For an informative failure use

    (y-p, c, c T_1(2p-1), c T_2(2p-1), c T_3(2p-1)),

where T_j are Chebyshev polynomials. All coordinates vanish
at the corresponding homogeneous states. For shift h the
latent log LR coefficient is h(y-p)+c times a smooth
residual as a function of p. Interpolate that residual at four
public Chebyshev nodes. Scale coordinates by square root of
the RMS coefficient after normalization by |h|, a heuristic.
Use COMPRESSED_COX.md's monotone cell endpoint and one-sided
residual subtraction via c; check on every attainable risk
fraction for the public k. The interpolation is not itself a
valid lower bound, and this finite check must be repeated if
k changes. Gaussian correction uses the full lower-bound
encoded coefficients and the calibrated noise scale.

This basis has k-independent storage and fixed scale weights.
It is only one analytic candidate. Poor conditioning of the
workload in these coordinates is not a theorem against all
analytic encodings. The SVD basis is still public and may
be designed offline, but its table and scale vary with k.
For pairs the analytic release deliberately retains five
coordinates even though its workload rank is two.

## 4. Executed benchmark

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python analytic.py --repetitions 16

Executed code blob 34d0a22eb6c702f00797d860e1931a88ef56faf9.
Writes analytic-results.json. 24 configurations, 16 repetitions,
384 cohorts, same design family as COMPRESSED_COX.md (shape 1/2,
baseline .12/.8, n=256/2048, rho=.05/.5/2, true beta=log 2).
Separate alternative mechanisms, not joint releases. Public
parameter grid [-3,3] with same 400 cells and shift mixture.
The SVD strategy is tested through k=32, analytic through k=64.
All private net-calibrated runs use the upper bound; the
small-k exact SVD comparator uses the exhaustive maximum.
The implementation's feature accumulation goes through the
full histogram for convenience; no runtime sparse encoder or
large-k SVD scalability claim. The DP, not the entire benchmark,
has the stated O(k^2) cost in fixed feature dimension.

| k | Analytic Delta^2 upper | SVD Delta^2 lower | SVD Delta^2 upper | SVD exact if enumerated |
|---:|---:|---:|---:|---:|
|2|1.4472|.5688|.6067|.5763|
|4|8.7391|1.7244|2.2992|1.7374|
|8|27.4657|3.2952|4.3937|3.3783|
|16|58.7585|5.6278|7.5037|--|
|32|113.0923|8.7120|11.6160|--|
|64|193.5459|--|--|--|

These are strategy-coordinate quantities, not comparable
alone across arbitrary coordinate scales. Compare the mean
log-e variance factor Delta^2 * mean ||d_lower||^2 (divide by
2 rho for variance) and actual confidence hull widths:

| k | Analytic variance factor | SVD net variance factor | Analytic private width | SVD net private width | SVD exact private width |
|---:|---:|---:|---:|---:|---:|
|2|2.740|.398|3.584|3.029|3.018|
|4|16.494|4.005|3.611|2.785|2.735|
|8|51.551|17.175|4.506|3.189|3.039|
|16|110.441|63.261|4.934|3.630|--|
|32|214.723|218.449|5.307|4.370|--|
|64|485.257|--|5.447|--|--|

Nonprivate SVD widths at k=2/4/8/16/32:
2.807/2.035/1.762/1.702/1.798.
Nonprivate analytic widths:
2.873/2.097/1.866/1.725/1.652/1.624.
All private methods cover 384/384 except analytic k=4 and
exact SVD k=4 (383/384). No empty hulls. The theoretical
coverage guarantee is 95% under BLOCKS.md assumptions; observed
near-100% coverage is evidence of conservatism, not nominal
calibration. Only 16 replicates per configuration. Results
are equal-weight means across configurations, not an optimized
block-size choice or an uncertainty estimate of the differences.

The analytic basis loses badly despite compactness: for k=8
its variance factor is 3x that of net-calibrated SVD.
At k=32 the factors are similar but the analytic width is worse;
the average variance factor ignores different directions,
one-sided penalties and mixture nonlinearities. The SVD net
calibration at k=8 increases the mean width only about 5%
compared with exhaustive calibration. The fixed rank-five SVD
also loses utility as k grows past eight on these regimes,
despite polynomial-time calibration. Larger blocks need not
be better once both sensitivity and approximation are included.
This is a negative result for the tested basis and weighting,
not a general limitation of polynomial approximations.

## 5. Cross-cutting and next

The support-oracle recursion is the more reusable result:
additive path increments over a finite-state local experiment
can yield exact directional sensitivity by dynamic programming.
A low-dimensional encoded workload permits a deterministic
norm certificate without enumerating paths. Transfer only
where the actual neighboring transitions admit the state
recursion; this is not a row-additive stability theorem.

XREV-013: the bounded ratio bet of ROBUST_INFERENCE.md can
apply to signed bounded scores if their positive and negative
parts are already representable and their population means
agree under the null. For a score S in [-M,M], use
U=S_+/M,V=S_-/M,r=1. It is not free to reconstruct these
from the sum of signed scores alone (e.g. scores (1,-1) and
(0,0) have equal sum and different positive/negative sums).
A moment-null test for a working estimand does not identify
the Cox coefficient, and point coverage does not imply
simultaneous coverage of an identified set. No common
confidence-region class proposed.

Next compare direct Cox inference in the literature and
consider whether stable-block assumptions are practical on
larger public cohorts. Explore a simple analytic feature
scaling based on transition geometry rather than solely on
workload coefficients, but do not keep sweeping ranks if the
statistical identification or sampling information dominates.
No production code, APIs or PR changes.
