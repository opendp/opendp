# Finite-sample nuisance certificates and reusable-fold inference

2026-11-28 research checkpoint. Ideal Gaussian addition/removal
privacy; iid units and stable data-independent disjoint folds.
Finite categorical X with KNOWN public population masses pi_j
(uniform in this study), Y in [0,1], conditional exchangeability,
consistency and overlap. No production implementation, certified
numerics, unknown-X-mass extension or continuous inversion yet.

## 1. Nuisance confidence boxes at no extra privacy cost

For each fold, category j and treatment arm d, release
(N,S,Q)=(count,sum v,sum(v²-1)), v=2Y-1. Independent precision rho
in each coordinate has exact squared addition sensitivity 2rho:
1+v²+(v²-1)²<=2. Use disjoint blocks/folds in parallel. Complement
fits use only the opposite fold in the two-fold experiment.
The free square statistic supports the optional reusable-fold
score test below; point estimation and certificates need only N,S.

Allocate failure probability gamma/2 to Gaussian count and sum
errors, gamma/2 to sampling errors. For two folds and G categories
there are 8G Gaussian count/sum coordinates. With actual per-coordinate
precision rho_N, set

    t=sqrt(2 log(2*8G/(gamma/2))/rho_N).

By the Gaussian tail bound and union bound, all true counts and
centered sums are within t of their released values, with probability
>=1-gamma/2. For a cell let l=max(0,Ntilde-t), h=max(0,Ntilde+t).
If l>0, the empirical centered mean is bounded by min and max
of (Stilde +/- t)/{l,h}; convert to outcome scale by (1+v)/2.
If l=0 use the entire [0,1] interval.

Conditional on arm count, the outcome observations are iid in
[0,1] with mean mu_d(j). Conditional on category count, treatment
indicators are iid Bernoulli(e0(j)). Hoeffding and a union bound
over 6G conditional means (both folds, three means per category)
give simultaneous sampling error bounds

    sqrt(log(2*6G/(gamma/2))/(2*n_cell)).

Using the Gaussian-certified lower count l in the denominator
is conservative on the joint good event. For propensities,
bound the empirical treated fraction by
l1/(l1+h0) and h1/(h1+l0), with sampling lower count l0+l1;
use [0,1] if the lower total is zero. Intersect final intervals
with [0,1]. The resulting boxes cover all e0,mu0,mu1 jointly
with probability >=1-gamma. The proof conditions on actual
sampling counts for Hoeffding and then unions events; it does
not condition on a favorable noise-dependent selection.

The training transcript determines both fitted/clipped
predictions and the confidence box. This construction needs no
separate private validation set. It relies on the category
representation being correct for the conditional means; a coarse
category basis that omits within-category confounding does not
automatically identify the original ATE. Unknown population
category weights require a separate confidence region or a
different estimand and are not silently replaced by noisy weights.

## 2. Signed, sharp box bounds on the AIPW remainder

Conditional on a complement pilot, let the confidence rectangle
for (e0,mu0,mu1) in category j be E_j x H0_j x H1_j.
The AIPW bias contribution is

    B_j=(e-e0)*((h1-mu1)/e+(h0-mu0)/(1-e)).

This is multiaffine in the three unknown population parameters.
Its exact extrema on a box occur among the eight vertices.
For known pi_j sum the category lower and upper bounds weighted
by pi_j to obtain signed B_lo,B_hi. This is exact over the
rectangular nuisance confidence set, not a claim of globally
sharp statistical confidence regions. A direct pilot-only ATE
interval is sum pi_j*[H1_lo-H0_hi,H1_hi-H0_lo]; intersect the
two fold intervals on the same joint confidence event.

For a sign q in {-1,1}, use the one-sided bound b_q=B_hi if
q=+1 and -B_lo otherwise, rather than a common max absolute
bias. With centered normalized pseudo-outcome z and target k,
the count penalty becomes log(1+lambda*b_q/r). A signed bound
may legitimately be negative. The score lower bound -R_k
ensures the logarithm is positive in its argument; clamp
b_q/r from below at -R_k, conservative on the valid event.
This improves over a symmetric penalty when uncertainty is
asymmetric, including propensity clipping. No claim that
signed boxes cure the conservative widths observed below.

Each fold's e-test is valid conditional on its own independent
complement pilot on that fold's good event. If E_j is this
event, E[1_{E_j} e_j]<=1. Fixed averaging of fold tests and
the union bound over the joint bad event give rejection
probability <=alpha+gamma at the true target. Do not condition
on all complement fits. The indicator is used only in the proof,
not in the released computation.

## 3. XREV-005: reusable-fold e-test implementation

Accepted the reviewer's reusable-fold extension of the earlier
private-count correction. For each treatment cell the centered
normalized AIPW pseudo-outcome is z=A+B*v for known A,B
conditional on its complement pilot. The affine decoder is

    [N_z,S_z,Q_z]^T =
    [[1,0,0],
     [A,B,0],
     [A²+B²-1,2AB,B²]] [N_v,S_v,Q_v]^T.

Sum the decoded cells. Its exact conditional Gaussian covariance
is sum L_jd L_jd^T/rho. The fold release and complement pilot are
independent before conditioning on the other folds' pilots.
Thus the full covariance correction in ATE.md applies without
a second mechanism. Never repair counts/sums before evaluating
the linear exponent; repairing the complement pilot is fine.
No independent-fold product. With direct adaptive release, use
rho_N=.65rho for training and rho_S=.35rho for fold triples
in parallel, with count precision .4rho_S and score/square
precision 1.6rho_S. Reuse spends full rho on cell triples.
Each design is a separate mechanism. The comparison therefore
includes the budget benefit of reuse, not merely covariance
differences at identical nuisance fits.

XREV-001/003: prior dispositions retained; free square correction
is used for each cell. XREV-002 remains out of scope. XREV-004
is potentially relevant to clipped ratio point estimates, but
reconstruction-aware tuning is deferred here: it cannot be
inserted into the Gaussian e-test decoder without a new proof.
Reviewer PRIVATE_COUNT_INFERENCE.md also allows a single finite
stopping time under a predictable conditional mean assumption;
we accept the analytical distinction but do not use it in this
iid fixed-fold experiment. No review or sibling branch edits.

## 4. Benchmark

Run node inference.mjs or node inference.mjs --test.
Seed 728105. G=4, n=512,4096,32768, minimum propensity .1,.3,
rho=.25,2. Twelve configurations, 120 datasets each (1,440).
Known public uniform category masses, heterogeneous treatment
effects with population mean .2, bounded two-point outcome
noise. Two folds, clipping .15, gamma=.01, alpha=.04.
Direct-oracle and naive use level .05; oracle uses known
synthetic conditional signed bias, naive assumes zero bias
without a certificate and has no finite-sample validity claim.
Pilot-only is a conservative 99% confidence comparator.
Each score e-test averages both signs and seven fixed
normalized bet sizes (.003,.01,.03,.08,.2,.45,.75).
Evaluate the true parameter separately from the grid.
Widths are hull widths of accepted points on [-1,1] at
spacing .005, NOT exact or conservative continuous confidence
interval widths. Narrow widths may be underestimated by grid
discretization. Empty grid has width zero; no empty grids
in the experiment. No numerical outward rounding.

Mean grid hull width across four configurations at each n:

| n | Direct certified | Reuse certified | Direct oracle | Naive | Pilot only |
|---:|---:|---:|---:|---:|---:|
| 512 | 1.94195 | 1.92306 | .29206 | .29266 | 1.72197 |
| 4096 | .37232 | .35633 | .04192 | .04215 | .71804 |
| 32768 | .05502 | .05395 | .00779 | .00788 | .22410 |

All methods accepted the true parameter on all datasets; all
joint certificate boxes covered in the recorded simulation.
This is a conservative synthetic result, not a proof of coverage.
At n=512 direct/reuse returned the whole grid in 68.75%/63.96%
of datasets. At n=4096, weak overlap .1 and rho=.25, mean
absolute actual bias .00282 versus mean certified absolute
bound .28221: a roughly 100x gap. The certificate dominates
the score uncertainty. Reuse slightly improves mean width
despite noisier reconstruction: full training budget yields
tighter nuisance confidence boxes. No universal dominance
claim or confidence interval on the Monte Carlo difference.
Pilot-only can beat corrected scores at very small n, but
is substantially wider at larger n. The model is favorable
to saturated estimation and public category weights.
The naive comparator's observed coverage is not a safety
guarantee; more adversarial misspecification/clipping and
weak identification are required for stress testing.

Execution used the checked-in computation with Node file I/O
replaced by in-memory return. Affine decoder/covariance and
augmentation checks passed. These are numerical smoke checks,
not independent proof of the Gaussian calibration. Results
in inference-results.json.

## 5. Implications and independent next directions

With fixed G, actual positivity at least delta, and nonzero
cell masses, Gaussian errors in cell means are O_p(1/(n sqrt(rho_N))),
while sampling errors are O_p(n^-1/2). At fixed positive rho_N,
the confidence box radii shrink as O(n^-1/2) (fixed failure
probability). If the true propensity lies in the clipping
interval, the bias certificate is O_p(n^-1), so it can be
asymptotically negligible relative to sampling error.
If clipping excludes the true propensity, the deterministic
propensity error can make the bound O_p(n^-1/2) even when
outcome fitting is consistent. These are fixed-dimensional
rates under the stated assumptions, not uniform DML guarantees.

The next direction should address the statistical looseness,
not marginal score covariance tuning: joint likelihood or
concentration regions instead of Bonferroni boxes; exploit
signed cross-category cancellation only with justified joint
regions; known or separately certified overlap; unknown
category masses; contrast the corrected e-test with direct
projection of a joint causal confidence region. Compare
asymptotic private DML intervals separately with explicit
rates and stress tests. Continuous inversion and public
causal datasets remain outstanding.

Cross-cutting reuse: the signed multiaffine remainder bound
and Gaussian confidence boxes apply to finite categorical
orthogonal estimating equations; the affine decoder and
foldwise e-value argument apply to general additive basis
representations whenever the score and square are contained
in their span. This is a mechanism/statistics separation,
not a proposed public abstraction.
