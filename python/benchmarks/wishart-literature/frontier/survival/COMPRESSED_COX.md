# Compressing the blockwise Cox likelihood workload

Checkpoint 10. Retain BLOCKS.md's public immutable subject slots, stable
disjoint blocks of capacity k, binary static covariates, single terminal
failure/censoring, continuous PH sampling and independent conditional
censoring. No production API or certified numerical mechanism.

## 1. Exact functional compression

At an informative failure with group counts a,b>0 and failing group
y, put p=b/(a+b). The partial log likelihood relative to beta=0 is

    beta*y - log(1-p+p exp(beta)).

Consequently only S=sum y and counts n_p by distinct reduced risk
fraction p are required. The number of distinct fractions for
a+b<=k is sum_{s=2}^k phi(s), where phi is Euler's totient.
Full histogram dimension k(k-1) reduces to 1+sum phi(s):
2/2,12/6,56/22,240/80 at k=2,4,8,16, respectively.

In the full histogram coordinate space this is the exact dimension
of the span of the continuous likelihood-ratio workload. To see
necessity, suppose a linear combination of the reduced coordinates
gives zero log likelihood relative to zero for every beta in an
open interval. Analytic continuation and differentiation give

    S - sum_p n_p p exp(beta)/(1-p+p exp(beta)) = 0.

Taking beta to minus infinity gives S=0; the rational functions of
z=exp(beta) then have distinct poles -(1-p)/p with nonzero residues,
so each n_p=0. This is a linear-span statement, not an identification
theorem for the structural parameter or a claim of minimal sufficient
statistics for all possible joint sampling models. Exact reduction
alone does not imply a utility improvement or a new privacy proof.

## 2. A lower bound on every candidate-rate cell

For the likelihood ratio beta+h against beta, write w_i(beta,h)
for the per-state coefficient (BLOCKS.md). For fixed h its beta
derivative is p_beta-p_(beta+h), so every coordinate is monotone in
the same direction. On a public cell [l,u] use w(u,h) if h>0 and
w(l,h) if h<0. Since exact histogram x>=0, the resulting latent
exponent lower bounds the exact log LR at every beta in the cell.
Its Gaussian-corrected exponential is therefore an e-value under
any null in the cell. Mix the fixed shifts, discard the cell only
if the resulting evidence exceeds 1/alpha, and retain the hull.
Unlike BLOCKS.md's previous lower bound on a *noisy* exponent
throughout a cell, this is a lower bound on the *latent* exponent
followed by the MGF correction of that fixed affine lower bound.
Both are valid procedures; neither uniformly dominates the other.
This construction needs neither a union bound over cells nor a
grid-valued true parameter. Use the identical cell procedure for
the histogram and compressed comparators below.

## 3. Public approximate basis and one-sided residual

For each informative state i let c_i=4p_i(1-p_i)>0. Include
the curvature vector c in the row span of a public strategy A.
It is zero at homogeneous states, which are omitted. Define W as
the matrix of fixed-cell likelihood coefficients from section 2.
Construct a basis with first row v0=c/||c||, then top right
singular vectors of the residual of W/|h| orthogonal to v0.
For row v_j use positive scale sqrt(RMS(W/|h| v_j)).
The scale is a heuristic that emphasizes relative small-shift
accuracy, not a workload-optimal covariance. For each w choose
the encoded coefficient d with d^T A its basis projection.
Let

    epsilon=max(0,max_i [(d^T A)_i-w_i]/c_i).

Subtract epsilon*c via the encoded first coordinate; call the
result d_lower. Then d_lower^T A x <= w^T x for every x>=0.
The finite-state residual check needs no continuous optimization.
This is a one-sided approximation of the *difference* of
log likelihoods, not a difference of two independently
lower-bounded log likelihoods. The correction remains affine;
it is not computed from a clipped noisy curvature statistic.

For Z=A x+N(0,sigma² I) use

    log E = d_lower^T Z - sigma² ||d_lower||²/2.

Correct the entire coefficient, including its curvature penalty.
The exact conditional Gaussian MGF cancels the noise, so this
e-value has null expectation <=1 on its cell by BLOCKS.md's
conditional-failure argument. Approximation can reduce power,
but the real-arithmetic construction retains finite-sample
coverage. All bases, errors, scales, shifts, and grids are public,
chosen without looking at a cohort. The SVD is only an offline
research design, not a proposed runtime dependency.

## 4. Calibrate on attainable block transitions

For arbitrary fixed A, exact squared add/remove sensitivity is

    max_{m<=k, ordered histories, deleted position j}
         || A [hist(history)-hist(history without j)] ||².

Every group/terminal-mark ordered sequence of length m represents
an attainable ordered history (choose distinct increasing times);
empty slots change only m. Singletons and empty blocks give zero.
All histories of lengths 2..k and every deletion position are
enumerated in vectorized chunks. This is an exact finite
optimization in ideal arithmetic, not a sampled lower bound.
The floating evaluation uses a 1e-10 relative safety factor
on its computed maximum and a 1e-12 check of residuals, neither
of which is a certified numerical enclosure. Do not deploy it as
a certified DP or inference implementation.

The number of checked histories-with-deletion is 32,1248,669920
for k=2,4,8. Identity checks recover 2k-3 exactly. Enumeration
cost O(k*4^k) histories (with additional per-history feature
accumulation costs) limits its use to small blocks.

A separate analytic route for larger k: let F(p,y) be a fixed
vector of features, F(0,0)=F(1,1)=0 on homogeneous risk states,
with ||F||<=M and Lipschitz constant L in p for fixed feasible
y. If adding a group-z subject changes an old risk set of size
s, then p changes by (z-p)/(s+1). Until the added subject exits,
each old event occurs at a different s, and after its exit no
old event changes. The added event contributes at most M.
Thus the joint L2 sensitivity is bounded by

    M + L * sum_{s=1}^{k-1} 1/(s+1).

For features defined only on finite states, interpolate in p,
including the appropriate homogeneous endpoint, and bound
the finite slopes to obtain L; repeated p values must share a
feature for this to apply. This gives an O(log k) bound for
fixed Lipschitz features, not a bound uniform in k for the
SVD-derived features (their scaling and slopes may vary).
It can be applied to analytic anchored moments such as
(y-p, p(1-p), p(1-p)*p^j). A sharp scalable joint oracle and
empirical tests at larger k remain future work.

## 5. Executed screening benchmark

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python compressed.py --repetitions 32

Locally executed with NumPy 2.3.5 and SciPy 1.17.0. Seed 20261128.
Uses blocks.py from the preceding checkpoint. Git blob of executed
compressed.py: ca35ded56c2387c7f25938a8b1a9bd2a5dbdb7a7.
Writes compressed-results.json; summary below. 24 configurations,
32 independent cohorts each, 768 total; Weibull shapes 1,2,
baseline .12,.8, n=256/2048, rho=.05/.5/2, binary covariates
equiprobable, true beta=log(2), independent group-specific censor
hazards .3 and 2, public horizon 1. Same public slot restriction as
BLOCKS.md; simulations occupy all slots. Same fixed mixture of
12 shifts and 400 cells on [-3,3]. All comparisons are alternative
releases at the same rho, not a joint release. Each candidate
uses independent noise, including the two identical pair strategies
labelled compact-3 and compact-5 (actual rank 2). All modes use
the same cell-lower-envelope test and cohort. Nonprivate variants
remove Gaussian noise, retaining approximation penalties.

Variance factor below is the public unweighted average of
Delta² ||d_lower||² over the finite shifts and cells; divide by
2 rho for mean Gaussian log-e variance. This is NOT the variance
of the fitted beta or the observed log-e mixture. Strategy
sensitivity squares alone cannot be compared across arbitrary
coordinate scalings.

| k | Strategy | Dimension | Squared sensitivity | Max residual penalty per curvature | Mean variance factor |
|---:|---|---:|---:|---:|---:|
|2|Histogram|2|1|0|.39765|
|2|Compact 5 (rank 2)|2|.57632|<1e-12|.37830|
|4|Histogram|12|5|0|12.07977|
|4|Compact 3|3|1.73667|.14653|3.12025|
|4|Compact 5|5|1.73744|.00117|3.02666|
|8|Histogram|56|13|0|148.49524|
|8|Compact 3|3|3.22348|.75463|16.00716|
|8|Compact 5|5|3.37835|.04267|13.20574|

Mean log-HR hull widths (equal-weight across 24 configurations):

| k | Strategy | Nonprivate | Private | Private coverage / 768 |
|---:|---|---:|---:|---:|
|2|Histogram|2.79086|3.02547|768|
|2|Compact 3|2.79086|3.03291|768|
|2|Compact 5|2.79086|3.01465|768|
|4|Histogram|2.04457|3.33801|768|
|4|Compact 3|2.09471|2.76951|767|
|4|Compact 5|2.04564|2.73785|768|
|8|Histogram|1.75068|4.21469|768|
|8|Compact 3|1.85990|3.09701|767|
|8|Compact 5|1.77104|3.06049|768|

No empty hulls. Five-coordinate design reduces mean private
width by 18.0% at k=4 and 27.4% at k=8. Wins 23/24 and 21/24
configurations, respectively. The mean public variance factor
falls by 74.9% and 91.1%. The maximum residual penalty is much
smaller for five than three coordinates; the nonprivate widths
show the cost of the approximation is modest at five coordinates.
These comparisons do not establish a universal rank optimum.
Coverage is still conservative; the theorem promises 95%, not
the observed near-100%. Small Monte Carlo sample.

Regime averages across baseline and shape:

| n | rho | Histogram k2 | Histogram k4 | Histogram k8 | Compact k4 | Compact k8 |
|---:|---:|---:|---:|---:|---:|---:|
|256|.05|4.946|5.866|6.000|5.322|5.851|
|256|.5|4.225|4.692|5.819|3.816|4.375|
|256|2|4.078|3.919|4.925|3.301|3.477|
|2048|.05|1.855|2.995|4.615|1.796|2.600|
|2048|.5|1.552|1.430|2.510|1.131|1.107|
|2048|2|1.497|1.126|1.419|1.061|.953|

Compact blocks recover much of the benefit of larger risk sets
when sampling information is abundant. In strong privacy/small
cohorts, pairs still have value. The five-coordinate release is
specialized to the chosen inferential workload: it need not
reconstruct exact counts, support arbitrary future shifts at
the same power, or preserve all statistical information in the
full histogram. A direct exactly compressed ratio-count design
was not independently calibrated and benchmarked here; the
comparison is against the previous full-histogram release.
No comparison to optimized direct Cox tests or real-data experiment.

## 6. Research coordination and next

XREV-010: the reusable operation here is only an affine exponent,
an encoded-coordinate noise variance, and a fixed log-mixture.
The cell-specific one-sided residual and Cox conditional-mark
likelihood are model-specific proofs. The actual numerical sampler
and rounding path must support a conservative MGF/tail bound.
Neither a DP guarantee nor a nominal calibrated scale alone
establishes exact ideal Gaussian inference. No shared API needed.

XREV-011: ordered survival mechanisms have three distinct minimal
contribution maps: one marked exit atom for common entry, two signed
boundary atoms for binary occupancy intervals (joint mark separate),
and fractional endpoint q=(1-f)e_(j-1)+f e_j for normalized exposure.
All use a public prefix/suffix transform and optionally a tree.
Delayed exposure uses q(exit)-q(entry). A public irregular grid,
right-closed event bins, zero initial/terminal extensions as specified
in INTERVAL/PIECEWISE, and explicit subject episode/variation caps are
part of the stability contract. Robust ordered residual histograms
can reuse public cumulative/strategy linear maps, not survival's
trajectory or risk-set stability proof. The blockwise Cox experiment
in this note is not an additive individual interval query at all:
it needs stable blocks and a separate local transition certificate.

Next investigate simple fixed analytic features and scalable
sensitivity bounds to replace the offline SVD/enumeration, then
compare direct Cox inference and public cohorts with stable slots.
For eventual implementation, all this remains an explicit bounded
statistic, existing Gaussian measurement, and affine postprocessing,
with model-specific sensitivity and sampling theorems. No universal
workload compiler or inference API. No production or PR changes.
