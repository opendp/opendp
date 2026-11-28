# Structural Cox inference from stable blockwise risk states

Checkpoint 9. Research only; fixed public subject-slot universe and blocks
of capacity k>=2, common entry, binary static covariates, one terminal
failure or censoring, subject addition/removal. Unlike exposure-rate
inference, the target is the structural PH coefficient with arbitrary
shared baseline hazard. No new API or certified sampler.

## 1. Stable partition and exact addition sensitivity

Partition public slots into disjoint blocks of at most k slots. A present
record has one unique public slot (vacancy is allowed). Partitioning must
not depend on the private data, covariates, outcomes or observed ranks.
Within a block, sort exit times without changing slot assignment.
For each failure with both covariate groups at risk, count the state
(a,b,y): a>=1 and b>=1 are the two risk counts and y in {0,1} is the
failing group. Sum this histogram over blocks. There are k(k-1) possible
coordinates (two failure labels per positive pair a+b<=k).
A homogeneous risk set contributes nothing to the conditional likelihood
ratio, so omit it. No event times or block membership counts are released.

Within a block the total number at risk strictly decreases between
failures, hence every informative event occupies a distinct histogram
coordinate, and there are at most k-1 such events. Adding/removing one
subject affects only one block, with at most k-1 informative events on
the larger side and k-2 on the smaller side. Each coordinate difference
belongs to {-1,0,1}, so squared Euclidean sensitivity <=2k-3. This is
sharp: for k>=3 take k-1 old subjects whose failure order is group zero
for the first k-3, group one next, and group zero last; add a group-one
subject who fails after all old subjects. All old failures except the
last are informative before addition, all old failures are informative
after addition, and the added subject's own last failure is uninformative.
At equal total risk sizes the old and new states differ by replacing a
zero with a one, except at size two, where the two states have the same
risk counts but opposite failure marks. Therefore there is no overlap
between informative coordinates and the difference has 2k-3 unit squares.
For k=2 one newly comparable pair attains one. Exhaustive enumeration of
ordered failure/censor and group sequences with deletion at each position
verifies the bound for k=2,3,4. The proof also covers partially occupied
blocks since the upper bound is monotone in occupancy. For deterministic
ties sorted by stable slot order the privacy bound is still valid, but
the sampling inference below assumes no tied failures.

Release histogram Z=C+N(0,sigma^2 I), sigma^2=(2k-3)/(2 rho). This has
ideal rho-zCDP under subject addition/removal. Do NOT interpret the
simulation's dense arrays as a domain permitting shifting rows after
deletion: indices are immutable public slots, and a removed record is
replaced by an empty slot. A public slot universe entails a public
capacity, not disclosure of occupied slots, actual cohort size or risk
counts. The bound does not depend on capacity or actual cohort size.
With arbitrary private IDs, a stable assignment, capacity policy and
valid sampling assumptions must first be proved; naive packed sorting,
private covariate matching or outcome-dependent block selection can
alter other blocks or the conditional sampling law. A replacement bound
would need a separate proof (two add/remove edits give a safe bound).

This is block-local rather than subject-additive. The general mechanism
pattern is to compress a small nonadditive experiment into an additive
histogram over independent, stable public blocks. Contribution geometry
then depends on the local experiment's possible transitions.

## 2. Exact partial-likelihood ratio e-values

Assume independent subjects conditional on covariates, continuous
failure times with hazard lambda_0(t) exp(beta*g), independent right
censoring conditional on covariates, and a fixed administrative horizon.
The shared baseline can be any nonnegative locally integrable hazard
with no failure-time atoms (no tied failures almost surely). One can
allow different fixed baselines per public block. Condition on occupied
slots, covariates and the individual censoring cutoffs under the stated
independence model. Neither observed times nor risk histories are
public. For a failure, given the preceding history and the next failure
time (or that none occurs before cutoff), its group has probability

    p_beta(a,b)=b exp(beta)/(a+b exp(beta)).

This is the ordinary Cox conditional failure distribution, not the
distribution conditional on the entire future risk trajectory. For a
candidate beta and a fixed alternative beta+h, multiply the conditional
failure likelihood ratios at informative failures; at all other steps
use one. At each step the next mark's likelihood ratio has conditional
mean one; if there is no further failure the factor is one. Iterated
conditioning gives expectation one up to the finite block horizon
(padding after the last event). Equivalently the product is a
nonnegative marked point-process likelihood-ratio martingale. Under
the stated independent-subject model the block products are independent
conditional on slots, covariates and censor cutoffs. Their product has
expectation one. Do not assume marks are independent conditional on
the entire risk-state histogram, which itself contains future
outcome-dependent information.

The log ratio is exactly linear in the histogram:

    log LR(beta,h) = sum_(a,b,y) C_(a,b,y) ell_(a,b,y)(beta,h),
    ell_(a,b,y) = h*y - log[(a+b exp(beta+h))/(a+b exp(beta))].

For each fixed beta,h define E=exp(ell^T Z - sigma^2 ||ell||^2/2).
Conditional Gaussian expectation gives LR(beta,h), so E has null
expectation one. A public probability mixture over h is an e-value;
inverting at 1/alpha gives a finite-sample population confidence
set for the structural beta without specifying lambda_0. The
same release supports all beta and all fixed alternatives without
additional privacy expenditure. Data-dependent maximization over h
is not valid for this statistical test; independent pilot tuning
or a preassigned mixture is possible. No correction after repair.

For numerical inversion use the public continuous domain [-3,3]
partitioned into 400 equal cells, and a uniform mixture of shifts
+/- {.05,.1,.2,.4,.8,1.6}. Each ell coordinate is monotone in beta:
its derivative is p_beta-p_(beta+h), of fixed sign. For each cell
the corrected term ell Z_i - sigma^2 ell^2/2 is concave in ell;
its minimum occurs at an endpoint of the coefficient range. Sum
the separate minima across coordinates, then exponentiate and mix,
to obtain a valid (possibly loose) lower bound throughout each cell.
Retain every cell whose bound does not exceed 1/alpha and return
the hull. Coverage of the continuous beta does not require the
true value to be a grid point. This is an analytic bound in real
arithmetic, not a floating-point interval-arithmetic certificate.

Relation to prior work: the Cox failure distribution and partial
likelihood are classical; see On partial likelihood (2024),
https://academic.oup.com/jrsssa/article/187/3/567/7591912.
Hung and Yu (https://arxiv.org/abs/2605.16906) already develop
private Cox partial-likelihood and score tests with finite-sample
guarantees. This is a different candidate construction, not a claim
of first private Cox inference. Their algorithms and minimax results
are important future direct comparisons.

## 3. Pairs: exact binomial sampling and a second honest confidence procedure

At k=2 only a mixed-group pair whose first exit is an observed failure
is informative. Conditional on covariates and censor cutoffs, the
density for first failure from group one is exp(beta) times that of
group zero throughout the time when both remain at risk. Hence the
winner conditional on comparability has probability logistic(beta),
independent of baseline and censor cutoff. Conditional on the
comparability indicators across independent pairs, winners are
independent Bernoulli with this same p. Consequently, conditional on
the number of comparable pairs, W1~Binomial(W0+W1,p). This special
binomial conditional law does not extend to larger blocks by
conditioning on all their informative-event counts.

In addition to the e-test, use ordinary nonprivate Clopper-Pearson
(CP) conditional binomial intervals as an honest sampling comparator.
For the private analogue, place a simultaneous 99% Gaussian confidence
rectangle around the two exact integer counts, using a two-sided
Bonferroni quantile z_(1-.01/4). Intersect with nonnegative integer
counts. Take the union hull of 96% CP intervals over every pair of
counts in that rectangle. CP endpoints are increasing in successes
and decreasing in failures (by stochastic ordering of their beta
quantile distributions), so the extrema are at opposite corners.
If there are zero comparable pairs, the binomial confidence set is
all [0,1]. The rectangle is permitted to contain zero or to be empty.
By a union bound on the sampling and Gaussian failures, the resulting
logit-transformed hull has >=95% unconditional coverage. Intersect with
the public beta domain, assumed to contain the truth. The procedure
does not require knowing the actual number of comparable pairs,
and consumes exactly the same private release as the e-test. It is
a conservative test, not an exact inversion of the noisy binomial
experiment or its optimal expected-length bound.

## 4. Executed screening experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python blocks.py --repetitions 64

Ran with NumPy 2.3.5 and SciPy 1.17.0, seed 20261128. The script
writes blocks-results.json (regenerable, 192 configuration/method
summaries). Git blob of the executed code:
7f05933fc98a2f00582ca334c141ba70f87cfdc7.
24 configurations, 64 independent cohorts each, 1,536 cohorts total.
Binary covariates iid equiprobable; true beta=log(2), Weibull cumulative
baseline hazard a*t^shape with shape=1,2 and a=.12,.8. Group-specific
independent censor hazards .3,2, administrative horizon 1.
Occupied slots n=256 or 2048 by simulation design, public stable blocks
k=2,4,8 (all slots filled in simulated cohorts); rho=.05,.5,2.
Every private alternative uses its own rho-zCDP release, not a
joint release over multiple block sizes. Nonprivate e-test comparator
sets noise to zero. Pair CP and pair e-test are alternative
postprocessings of the SAME noisy pair counts. No fit/tuning on
private outputs, and no sample size used in inversion.

Pooled coverage and mean widths over configurations (1536 cohorts
per method; 768 cohorts per shape), clipped to public beta domain
of width six. Informative-event fraction is the mean of per-config
ratios of mean informative events to mean total observed failures.

| k | Method | Covered / 1536 | Mean width | Boundary touched | Informative-event fraction |
|---:|---|---:|---:|---:|---:|
|2|Nonprivate CP|1497|1.8947|.1523|.2683|
|2|Nonprivate e|1535|2.7855|.2871|.2683|
|2|Private CP envelope|1530|2.9240|.3698|.2683|
|2|Private e|1534|3.0538|.3776|.2683|
|4|Nonprivate e|1535|2.0351|.1439|.5523|
|4|Private e|1535|3.3306|.4635|.5523|
|8|Nonprivate e|1536|1.7338|.0703|.7566|
|8|Private e|1535|4.2186|.6465|.7566|

No empty hulls observed. The theorem gives 95% coverage, not the
observed near-100% coverage of the conservative e-tests. The
nonprivate CP comparator is closer to nominal. The mean-width results
are conditional on the public bound and design; they do not establish
optimality or unrestricted parameter-space informativeness.

| Shape | Private pair CP | Private pair e | Private k=4 e | Private k=8 e |
|---:|---:|---:|---:|---:|
|1|2.6554|2.7946|3.1102|4.0263|
|2|3.1927|3.3129|3.5510|4.4109|

Structural coverage of private pair e is 767/768 for each shape.
Unlike the earlier exponential working model, shape 2 is not
misspecification here. Compare to INFERENCE.md and ROBUST_INFERENCE.md
for the identification distinction, not a direct same-domain width
ranking: those studies use different public parameter ranges and
different random draws. This checkpoint does not rerun the exposure
comparators on the same cohorts.

Increasing block size improves the nonprivate e-test widths, but
generally worsens private widths. The k=4 private e-test wins over k=2
in 10 of 24 configurations; k=8 wins in 4 of 24. At n=2048,rho=2,
averaged over shape and baseline, private e widths are 1.506,1.124,
1.411 for k=2,4,8 respectively; at n=256,rho=.05 they are
5.033,5.915,5.975. The larger histograms have more noise per coordinate
and more noisy directions. The full-cell bound and fixed mixture
also contribute conservatism. This is a negative result for the
simple iid histogram design, NOT a lower bound on blockwise Cox
inference or a claim that pair sampling is optimal.

## 5. Generality and next

Flag for reviewer: stable blocks can turn local nonadditive estimating
experiments into globally additive statistics with exact subject-level
sensitivity based on their local state transitions. The two-subject
Cox case yields a private binomial experiment with unknown random trial
count and an exact conditional sampling law, independent of the
baseline. This differs from a fixed-size Bernoulli experiment and may
be a useful XREV-007 test case. General finite categorical covariates
admit histograms of risk-count compositions and failing category;
the same strict decrease in risk cardinality gives 2k-3 if one
retains only informative mixed-category failures, but dimension
grows rapidly and sharpness requires at least two available categories.
Continuous covariates need a different encoding or certified
likelihood approximation. Event-time ties, delayed entry, repeated
events, outcome-adaptive block selection and dependent subjects
need separate sensitivity and inference arguments.

Next: exploit the restricted functional span of the risk-state
likelihood coefficients rather than separately noising every state
and mark; compare direct private Cox martingale scores and Hung/Yu's
tests, exact noisy-binomial inversion with unknown comparable count,
and larger public datasets with genuinely stable subject IDs.
No real-data experiment in this checkpoint, no public API, PR or
native sampler changes.
