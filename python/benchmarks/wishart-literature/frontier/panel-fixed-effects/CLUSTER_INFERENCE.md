# Cluster-level score inference for panels and event studies

Checkpoint 2026-11-28. Follow-up to EVENT_STUDY.md and PARTIAL_GEOMETRY.md.
Ideal Gaussian arithmetic, entire-person add/remove, public cohort and
time dictionaries, one cohort per person, complete trajectories unless
specified. Independent persons conditional on cohort and counts; arbitrary
dependence within a person's trajectory. Random counts may be private but
the sampling model conditional on count must hold. No inference guarantee
for common shocks or dependence across persons (e.g. treatment assigned
at state/employer level), arbitrary sample selection, or arbitrary clipping.
Privacy unit and independent sampling cluster are distinct concepts.
No production code.

## Review coordination

Read SUGGESTIONS.md, REVIEW_FRONTIER.md, PRIVATE_COUNT_INFERENCE.md on
statistical-mechanism-review, third pass. XREV-001: previous exact
contrast workload optimum retained; no workload optimality claim for
the new trajectory second-moment experiment. XREV-002: still deferred
to dynamic panels. XREV-003: explicit count-energy slack augmentation
below, and a near-contact-independent obstruction for all-pair missing
data moments (indeed an exact-contact obstruction). XREV-004: no PSD
repair for the e-value or concentration tests; nonlinear repair would
invalidate the elementary Gaussian correction. Wald repair is kept as
a heuristic comparator. XREV-005: applied the reviewer's Gaussian
correction to the entire affine score exponent, including the private
count. Bias penalty is zero in the stated mean model; the count still
enters both first and second score moments. No cross-fitting needed for
this simple estimand; reusable fold approach remains relevant to
covariate-adjusted scores with independent pilots. XREV-006: read its
scope in SUGGESTIONS/REVIEW_FRONTIER; defer PSD minimax work because
the primary finite-sample test must operate on the unrepaired release.
No transfer of its single-ball Gram minimax result to these joint
count/score/second-moment workloads. No edits to other branches.

## 1. One additive release for all complete-panel contrast variances

Let T>=2, C=I-11^T/T, L=R sqrt(T-(T mod 2)/T), z=C y/L in the public
orthonormal time-contrast coordinates (dimension k=T-1), |y_j|<=R,
R>0. Then ||z||<=1 exactly by the cube-vertex argument in EVENT_STUDY.
Release per cohort (N,S,M)=sum_i (1,z_i,z_i z_i^T). In isometric svec
coordinates the squared norm of one contribution is 1+a+a^2<=3,
where a=||z||^2. Amplify the linear count-energy deficit:

    q(c,s,M)=c^2+||s||^2+||M||_F^2+2(c-tr M)^2.

On a contribution q=3-3a+3a^2<=3. At a=0 and a=1 it is exactly 3.
Thus H=(2rho/3)(I+2 vv^T), v=(1,0,-svec(I_k)), is a certified ideal
Gaussian precision, with covariance

    (3/(2rho))(I-2 vv^T/(1+2(1+k))).

The augmentation is maximal in this deficit direction by a=0.
For a scalar contrast x in [-1,1], apply the same construction with
k=1 directly to (1,x,x^2); contacts x=0,+1,-1 span the query space,
so it is covariance Pareto maximal. No contact span claim for the
complete trajectory cube, whose norm-one witnesses are more restricted
than a Euclidean ball. This calibration protects all cohort blocks
jointly because one person changes just one block. If multiple private
releases (e.g. direct scalar plus full trajectory) are made, compose
their budgets; here they are alternative experiments.

For any bounded scalar contrast x=w^T z with |x|<=1, reconstruct
(N,U,V)=(N,w^T S,w^T M w). For pairwise differences x=(y_t-y_b)/(2R),
||w||^2=(T-(T mod 2)/T)/2 (not one). Set d=||w||^2. Its exact
marginal Gaussian noise covariance is

    Sigma=(3/(2rho))[diag(1,d,d^2) -
                      2(1,0,-d)(1,0,-d)^T/(1+2(1+k))].

For direct scalar release d=k=1. In the reusable release pair
variance noise grows quadratically with T, score noise linearly.
This is the cost of this representation for a specific contrast,
not a universal lower bound on any reusable release. All cross-
contrast covariances can be recovered from the full Gaussian
covariance; different contrasts on the same persons are not
independent. Public aggregation of simultaneously covered contrast
means uses postprocessing. Private aggregation weights need their
own uncertainty analysis.

## 2. Exact finite-sample tests with private counts

Assume conditional on N each eligible person has independent bounded
x_i in [-1,1] with common mean mu in [-1,1] (not necessarily identical
variances). More generally the conditional score mean-zero assumption
can be used in the martingale version with suitable sampling. At a
candidate mu, score s_i=x_i-mu has absolute bound 2, and

    sum s_i=U-mu*N,
    sum s_i^2=V-2mu*U+mu^2*N.

Both are affine in the unrepaired released statistic. For sign q=+/-1
and fixed 0<lambda<1/2, put c=(-log(1-2lambda)-2lambda)/4. By the
logarithm power series, log(1+q lambda s)>=q lambda s-c s^2
for |s|<=2. Consequently the product of exp(q lambda s_i-c s_i^2)
has expectation <=1 under the null, by independence and mean zero
conditional on N (or the conditional supermartingale argument).
Let l=(-q lambda mu-c mu^2,q lambda+2c mu,-c). The corrected e-value

    E_mu=exp(l^T (Ntilde,Utilde,Vtilde)-l^T Sigma l/2)

has expectation <=1, conditioning first on the evaluation data and
then using the preceding inequality. This is the reviewer XREV-005
correction, applied without an additional pilot or bias penalty.
Using a fixed mixture of these values over signs and lambdas retains
the bound; inversion at threshold 1/alpha yields a finite-sample
confidence set by Markov. An alternative Hoeffding e-value has
l=(-q lambda mu-lambda^2/2,q lambda,0), from the bounded range
of width two. Neither requires the noisy count to be positive or
the noisy second moment to be PSD. No data-dependent choice of
lambda, mean repair or covariance using the same release is allowed
in this proof. Not an anytime guarantee for repeated releases.

Inversion over a continuous mean interval is not the same as a finite
grid test. Each corrected exponent is a polynomial in mu of degree
at most four. For a cell of midpoint m and halfwidth h, its lower
bound is p(m)-sum_{j=1..4} |p^(j)(m)/j!| h^j. Taking the mean of
exp(lower bounds) is a lower bound on the mixture throughout the
cell; only reject the entire cell if this exceeds the test threshold.
The hull of retained cells conservatively encloses the acceptance set,
including disconnected sets. Exact arithmetic argument; the NumPy
prototype does not implement directed-rounding enclosures. Empty
acceptance sets remain empty, not silently replaced by full intervals.

For two cohorts, each mean set at failure alpha/2, subtract the hulls:
[lo_g-hi_c,hi_g-lo_c]. The union bound gives 1-alpha coverage for
the mean difference, without needing independence between tests.
For normalized differences the actual outcome-scale DiD effect is
2R times this interval. An alternative if cohorts are independent:
product of cohort e-values is an e-value at each fixed candidate pair;
invert jointly and project onto the difference, retaining any pair
not rejected. A continuous projection proof/enclosure and practical
comparison remain open. Do not multiply dependent e-values across
time contrasts within a cohort. For simultaneous multiple contrasts,
use Bonferroni or a justified joint test; a mixture controls an
intersection null, not every component individually. A confidence
interval for the observed-data population mean contrast is not in
itself an ATT interval without DiD identification assumptions.

## 3. Simpler finite-sample concentration comparator

For one cohort allocate alpha_N+alpha_S=alpha/2. Let

    N_U=max(0,Ntilde+z_(1-alpha_N) sqrt(Sigma_NN)),
    v_max=Sigma_SS+Sigma_NN+2|Sigma_NS|.

Here S in covariance subscripts denotes the scalar sum U. At the
true mu, conditional on N, Utilde-mu*Ntilde is centered subgaussian
with variance proxy N+Var(eta_U-mu eta_N)<=N+v_max, by Hoeffding's
lemma and independent Gaussian privacy noise. Count upper-bound
failure <=alpha_N. By a union bound with the conditional subgaussian
tail, the set

    |Utilde-mu*Ntilde| <= sqrt(2(N_U+v_max) log(2/alpha_S)),
    mu in [-1,1]

has failure <=alpha_N+alpha_S. No conditioning on the observed
N_U is needed or justified. Invert this linear inequality exactly
in real arithmetic (including negative or zero noisy counts), and
subtract cohort intervals as before. No squared moment is required;
we use the same joint release for a controlled inference comparison,
not a newly optimized first-moment mechanism. A tighter variant could
invert the mu-specific noise variance rather than its uniform bound.
No variance adaptivity in the sampling proxy N.

## 4. Missing periods and cluster score moments

For pairwise complete-case event studies with missing periods, release
per eligible pair count, normalized difference x, and x^2. If a person
has r distinct observed periods, m=r(r-1)/2 pairs, then for all pairs

    sum x^2 <= floor(r^2/4),   sum x^4 <= sum x^2.

The first identity/bound follows from the within-person pairwise
variance identity and the cube-vertex maximum; equality in both
at balanced signs y_j=+/-R. Thus weighted squared sensitivity is
exactly w_N*m+(w_U+w_V)*floor(r^2/4) for nonnegative weights and
unrestricted subsets, monotone in public rmax. At r>=3 the same
saturated witnesses have pairs with x=0, count=1; adding positive
independent precision to the sum of squared pairwise count deficits
cannot retain that entire baseline at the same threshold. For a
fixed baseline instead, at most r-1 eligible pairs change and
the scalar count-energy amplification from section 1 works separately
on each pair with joint squared sensitivity 3(r-1), exact when
baseline is observed and other values are antipodal. If baseline
absent contribution is zero. This is NOT parallel composition over
pairs; a person may affect many of them. For one pair, sampling
conditional on eligibility must justify the mean model; composition
bias across pairs or nonrandom missingness is not repaired by DP.

For one-way fixed-effects regression, let G_i be the individual's
within Gram of (X,y). At candidate beta the group score is
G_i,xy-G_i,xx beta. For any fixed direction a the directional
score is a linear functional of v_i=svec(G_i). Its square is a
linear functional of v_i v_i^T. Public cap r and row bounds imply
a uniform bound on ||v_i||, e.g. r R^2; normalize and release
sum (1,v_i,v_i v_i^T) with the same unit-ball count-energy
calibration. This permits exact affine reconstruction of first and
second group-score moments at arbitrary candidate beta and public
directions, and also the cluster sandwich meat at a privately
fitted beta by postprocessing. Fourth-order lift dimension is
O(d^4), so this is not necessarily a practical release. A private
pilot plus targeted score moments, low-dimensional public directions,
or compressed score polynomials may be preferable.

For two-way effects, use the partially profiled Gram in
PARTIAL_GEOMETRY (include y and shared time features) and candidate
theta=(beta,gamma). Directional scores of the centered within
objective are again linear in this group Gram; squared score
moments reconstruct from its lifted Gram. Public bound on theta
and direction gives a public score bound; at the true theta
strict exogeneity conditional on group design suffices for
zero expected score per cluster. Row clipping of X,y can violate
this model; explicitly target a clipped moment model or prove a
bias bound, not merely assert exogeneity transfers. One may invert
tests jointly in beta,gamma and project the accepted set onto
beta. This avoids plugging a privately estimated nuisance or
noisy bread into a finite-sample score test; identification may
be weak and projection may be uninformative. No solved general
projection algorithm, coverage experiment for regression, or
guarantee for plug-in sandwich intervals in this checkpoint.

Potential generality for the cross-cutting reviewer: every additive
bounded cluster-level moment vector that encodes directional scores
linearly has a reusable quadratic lift with exact Gaussian correction
for candidate-parameter tests. This covers hierarchical least
squares, some GMM/IV scores and public-basis local nuisance models,
subject to cluster sampling assumptions and bounded contribution.
It is a representation theorem, not a claim that an arbitrary
nonlinear nuisance fit is affine or that the lift has acceptable
dimension. If sampling clusters contain multiple privacy users,
the outer product of a cluster's summed score is no longer
a single-user additive contribution; new sensitivity required.

## 5. Executed coverage comparison

Run OPENBLAS_NUM_THREADS=1 python cluster_inference.py (NumPy).
Executed in the research container; seed 84723, 54 data configurations
T=4,16,64; nominal cohort n=25,100,400; rho=.25,2; three scalar
two-point distributions: low variance, high variance, skewed.
400 paired trials per data configuration (21,600 simulated two-cohort
datasets). Counts uniform integers between half and one and a half
nominal sizes, independently sampled per cohort. True normalized
means +.2 and -.2 (difference .4). Simulate exact sufficient scalar
moments using binomial draws, then the exact marginal covariance for
one selected pair from either direct scalar or reusable trajectory
release. This is equivalent in distribution to reconstructing that
pair from the full release; no entire trajectory or simultaneous
multi-contrast experiment was simulated. T varies the reusable
mechanism noise, not the scalar outcome distribution. 108 mechanism
configurations; 216,000 total intervals across five methods.
Each method uses same data and standard Gaussian draws, independent
across the two cohorts. Direct and reusable are alternatives, not
a jointly released mechanism. All methods use full rho per cohort
(parallel composition).

Wald: floor noisy count at one, clip mean to [-1,1], floor estimated
variance at zero; 1.96 standard-error interval for difference.
DP-Wald adds delta-method privacy covariance, including count gradient.
Concentration: alpha_N=.005, alpha_S=.02 for each mean; union bound.
Hoeffding e and variance e: fixed uniform mixture of both signs and
lambdas .025,.05,.1,.2,.35,.45; 160 outer-enclosure cells on [-1,1],
threshold 40 per mean, subtract hulls. All widths in normalized
difference units [-2,2]. Nominal 95% coverage. Empty difference
sets handled explicitly; none observed.

Averages across 54 configurations per mechanism; min coverage across
those configurations (Monte Carlo, not a worst-case guarantee):

| Release / method | Mean coverage | Min coverage | Mean width | Full range fraction |
|---|---:|---:|---:|---:|
| Direct / Wald | .83741 | .3950 | .25816 | 0 |
| Direct / DP-Wald | .94542 | .9125 | .34990 | 0 |
| Direct / concentration | 1.00000 | 1.0000 | 1.60905 | .00093 |
| Direct / Hoeffding e | 1.00000 | 1.0000 | 1.76397 | .00458 |
| Direct / variance e | 1.00000 | 1.0000 | 1.74507 | .12157 |
| Reusable / Wald | .70394 | .3975 | .33847 | .00028 |
| Reusable / DP-Wald | .95181 | .9250 | .71525 | .00884 |
| Reusable / concentration | 1.00000 | 1.0000 | 1.83201 | .04597 |
| Reusable / Hoeffding e | 1.00000 | 1.0000 | 1.96832 | .05898 |
| Reusable / variance e | 1.00000 | 1.0000 | 1.96784 | .18333 |

Variance e, n=25, T=64 reusable: average width 3.9329, full
range .7892; n=400 gives width .6409, zero full ranges. Direct
n=400 width about .415 for all T. The variance-adaptive e-value is
not competitive with DP-Wald width in this experiment; the simpler
rigorous concentration comparator is narrower on average than
both e-value constructions. The e-value mixture and split of
error across cohorts are conservative design choices, not lower
bounds on what finite-sample DP inference can achieve. All three
rigorous methods had no observed failures, not proof of 100%
coverage (proof guarantees at least 95% in ideal arithmetic).
No real-data validation, covariate adjustment, or coverage of
causal effects; these are bounded population mean differences.
JSON is generated locally by the script; summary above records
the executed results. No numerical privacy certification.

Next: sharper direct joint test/projection for cohort differences,
variance-adaptive concentration without diffuse bets, simultaneous
event-time contrasts, targeted score lifts for regression, and
realistic larger sampling clusters. Consider dedicated shared-control
covariance before optimizing a giant trajectory lift.

References for context (not novelty claims): Cameron and Miller
(2015), A Practitioner's Guide to Cluster-Robust Inference,
https://doi.org/10.3368/jhr.50.2.317; Waudby-Smith and Ramdas (2024),
Estimating means of bounded random variables by betting,
https://doi.org/10.1093/jrsssb/qkad009. The elementary fixed-output
Gaussian correction follows the reviewer's PRIVATE_COUNT_INFERENCE.md.
