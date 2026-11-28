# Orthogonal scores under Gaussian privacy (initial checkpoint)

Research only. Parent: wishart-literature-benchmarks, DESIGN_FRONTIER.md,
Gaussian information design and iv-adaptive. Related time-series work:
compact-scores and cluster-projection. All privacy statements below
refer to ideal real-arithmetic Gaussian mechanisms, addition/removal of
one user unless specified. No production API or certified sampler.

## Literature and scope

* Chernozhukov et al. (2018), Double/debiased machine learning,
  https://doi.org/10.1111/ectj.12097: orthogonal scores and cross-fitting.
* Mackey, Syrgkanis and Zadik (2018), Orthogonal Machine Learning:
  Power and Limitations, https://proceedings.mlr.press/v80/mackey18a.html:
  higher-order orthogonality and its limitations.
* Schröder et al. (2025), Differentially Private Learners for
  Heterogeneous Treatment Effects, https://mcml.ai/publications/smf25/:
  two-stage orthogonal CATE learners.
* Schröder, Hartenstein and Feuerriegel (2025), PrivATE: Differentially
  Private Confidence Intervals for Average Treatment Effects,
  https://arxiv.org/abs/2505.21641: private ATE and variance estimation.
* Differentially private estimation of weighted average treatment
  effects for binary outcomes (2025),
  https://www.sciencedirect.com/science/article/pii/S0167947325000210.

Do not claim novelty for private orthogonal learning, double robustness
or private confidence intervals. The proposed contribution is the
joint study of attainable score moment geometry, reusable Gaussian
fold statistics, privacy allocation and bias-aware score inversion.
This is an initial literature map, not an exhaustive novelty review.

## 1. Exact PLR nuisance remainder

Assume iid observations, Y=theta0 D+g0(X)+eps,
E[eps|D,X]=0, m0=E[D|X], l0=E[Y|X], V=D-m0,
J=E[V²]>0. Condition on a pilot independent of the evaluation sample.
Set a=mhat-m0, b=lhat-l0, u=V-a, v=theta0 V+eps-b.
The partialling-out score s(theta)=u(v-theta u) satisfies exactly

    s(theta0)=V eps - a eps + V(theta0 a-b) + a(b-theta0 a).
    E s(theta0)=E[a(b-theta0 a)] = B.
    E u²=J+||a||_2².
    theta_pilot-theta0=B/(J+||a||_2²).

Hence |B| <= ||a||_2 ||b-theta0 a||_2, no mean-zero or independence
assumption on DP noise in the two nuisance fits is needed. A perfect
treatment nuisance eliminates bias for any lhat; a perfect outcome
nuisance does NOT eliminate the -theta0 ||a||² term. An alternative
structural score (D-mhat)(Y-theta D-ghat) has remainder E[a(ghat-g0)]
but requires a structural outcome fit, not lhat. Compare both; do not
confuse their robustness properties.

If a=a_stat+a_DP and c=b-theta0 a=c_stat+c_DP, the remainder has four
terms. Pure privacy contribution <a_DP,c_DP> is quadratic but mixed
terms are linear in the privacy perturbation for fixed statistical
errors. Even zero-mean parameter noise need not produce zero-mean
prediction noise after inversion, clipping or regularization.
Correlated nuisance estimates can align or cancel errors; the sign
and covariance matter, and should be reported.

Conditional on each independent pilot and bounded variables, the
centered empirical difference between s(theta0) and V eps has
standard deviation O((||a||_2+||c||_2)/sqrt(n_eval)), by boundedness
and the preceding identity. This is a stochastic first-order term,
not deterministic second-order stability of the sample objective.
The empirical mean of the oracle score is O_p(n_eval^-1/2).
With finitely many balanced folds, foldwise conditioning and union
bounds suffice for these remainder rates; no joint independence
of fitted folds is required.

For fixed K, sufficient conditions for the usual oracle first-order
expansion are max fold ||a||,||c||=o_p(1),
max fold ||a|| ||c||=o_p(n^-1/2), denominator convergence to J>0,
and final sum-noise SD=o(sqrt(n)). With bounded scores the last
condition holds if n*rho_score -> infinity for a fixed-dimensional
well-conditioned release. For a fixed positive privacy budget this
last noise is asymptotically negligible, not necessarily in finite
samples. The oracle asymptotic variance is E[V² eps²]/J²; this is
the efficient variance under conditional homoskedasticity, not in
general under arbitrary heteroskedasticity (weighted orthogonal
scores need separate analysis). These are sufficient conditions,
not a uniform DML theorem for arbitrary increasing folds or learners.

## 2. Compact Gaussian residual moment release

Conditional on the fixed pilot, enforce |u|<=U, |v|<=L through
public data/prediction domains (prefer this to residual clipping).
Define x=u/U, y=v/L and additive query (A,B)=(sum x²,sum xy).
For information diag(a,b), a,b>0, the exact rectangle squared
sensitivity is a+b, since a*x^4+b*x²*y² <= a+b and corners attain it.
Thus a+b<=2*rho; actual binary-treatment supports can be smaller.
The target is (L/U)*B/A, with a public denominator safeguard.

A free count-deficit coordinate C=sum(1-x²) is available at precision
a+b. Indeed for t=x² in [0,1], the weighted squared norm is bounded by

    a*t²+b*t+(a+b)*(1-t)² <= a+b

by convexity and equal endpoint values. Reconstruct count A+C.
This improves the experiment over adding an independently budgeted
count (not a claim of strict improvement for a workload that ignores
count). The precision diagonal in these three coordinates is saturated
by (x,y)=(0,0),(1,1),(1,-1), whose query vectors span R³:
any nonzero PSD precision increment violates one constraint. This
is a compact addition/removal analogue of the parent energy-deficit
geometry, not a replacement proof.

More generally, any PSD 2x2 H on (x²,xy) has exact rectangle
sensitivity H11+H22+2|H12|. For t=x², maximize over y endpoints,
then the bound H11*t²+2|H12|*t^(3/2)+H22*t is increasing.
For an estimated theta near public/pilot theta_c use the sheared
coordinates (x²,xy-k*x²), k=theta_c*U/L. Optimize local score and
denominator risk over the same exact transformed constraints. Direct
single-score release at fixed k has sensitivity 1+|k| on the normalized
rectangle; it cannot be inverted for arbitrary theta without a second
query. Correlation and shear do not create information for free.

For local delta risk at target theta, normalized noise contribution
is proportional to (k²/a+1/b), where a,b are actual precisions.
With a+b=2*rho, the optimum a:b=|k|:1, provided k!=0. At k=0 the
formal optimum discards curvature precision; constrain a below by an
identification requirement instead. This is local, not uniform ratio
risk. The denominator can be noisy or negative; report the guard rate.

For binary D and bounded pilot outputs, tighter per-X attainable
points are x=(d-mhat(X))/U for d in {0,1}, y endpoints from the
outcome domain shifted by lhat(X). For any PSD H the maximum over
Y occurs at endpoints (convexity in Y). A finite public X domain
permits exact constraints over these points, conditional on the DP
pilot. A sampled covariate grid is not a sensitivity certificate
for continuous X. Restrict to public envelopes or prove a bound.
The same construction extends to the variance workload
(sum u²,uv,u^4,u³v,u²v²), because sum s(theta)² is a quadratic
in theta with those three fourth-order coefficients. Exact joint
precision beyond the rectangle diagonal is future work.

## 3. Fold accounting and reusable training statistics

Use fixed public or data-independent stable user-to-fold assignment;
never recompute rank-based folds after adding a user. All records
of a user stay together. In a simple holdout, train on A at rho_N,
then evaluate on B at rho_S conditional on the pilot. By considering
which partition changed, joint output is max(rho_N,rho_S)-zCDP:
both stages can spend the full total rho. This is not sequential
composition on a shared dataset. Training on A and evaluating B
does not itself permit evaluating on A with the same budget.

For K-fold complement training, each user's data enter K-1 training
mechanisms. With per-fit rho_N and a single joint evaluation-stage
release at rho_S, bound (K-1)rho_N+rho_S by adaptive composition.
If individual evaluation outputs have different rho, conditional
parallel composition uses max across evaluation folds; releasing a
single sum can be more accurate than summing K noisy fold releases.
With all pilots fixed, one user's evaluation contribution touches
one fold. Conditioning here is a privacy argument, NOT a claim of
statistical conditional independence of evaluation rows given all pilots.

When training depends on additive sufficient statistics, instead
release per-fold statistics once with disjoint parallel rho_N and
reconstruct K complement fits by summing their noisy blocks. Each
person enters only one nuisance mechanism. Then release the pooled
score moments at rho_S, giving rho_N+rho_S total. This works for
categorical moments, least squares and fixed-basis approximations.
Complement fits share noise; variance of a complement sum of K-1
independently perturbed folds scales K-1, not one, so accounting
improvement is not automatically a utility improvement. Reusing the
same statistics also permits reconstructing residualized moments
without another DP release if the basis spans the nuisance functions;
the necessary cross-moments can be high-dimensional and the target
noise correlated with fitted nuisance errors. Compare end-to-end risk.

For user-level bounded groups, a sum of at most M row contributions
has worst-case whitened norm <=M times the row bound; equality is
possible for aligned contributions. For inference, use independent
user clusters and the SQUARE OF THE CLUSTER SCORE, not a sum of
within-cluster row squares. The parent trajectory results supply
the relevant projection geometry. If users span multiple folds,
parallel accounting is no longer valid.

## 4. AIPW and clipping

With consistency, ignorability and overlap, let e0=P(D=1|X),
mu_d=E[Y|D=d,X], theta0=E[mu1-mu0]. For fixed pilot e, h1,h0,
AIPW pseudo-outcome w=h1-h0+D(Y-h1)/e-(1-D)(Y-h0)/(1-e).
Its exact population bias is

    E[w]-theta0=E[(e-e0)*((h1-mu1)/e+(h0-mu0)/(1-e))].

If e in [delta,1-delta], the bound is
||e-e0||_2*(||h1-mu1||_2+||h0-mu0||_2)/delta.
With Y,h_d in [0,1], conditional on d=1 w is in [-1/e,1/e];
for d=0 it is in [-1/(1-e),1/(1-e)]. Direct w release therefore
has magnitude <=1/delta, not the loose sum of both inverse weights.
If count is private release count and w jointly and guard the ratio.
Conditional on a finite public X domain and pilot, exact w endpoints
follow from Y=0,1. A score variance release needs (count,sum w,sum w²),
not all nuisance moments. Noisy count cannot be silently treated as
public fixed sample size.

IPW has generally first-order propensity bias:
E[D Y/e-(1-D)Y/(1-e)]-theta0
=E[(e0-e)*(mu1/e+mu0/(1-e))].
Outcome-only regression adjustment has first-order outcome bias.
Clipping propensity predictions preserves the AIPW identity but if
e0 is outside the public clipping interval, propensity consistency
is impossible; outcome consistency can still remove bias. Clipping
Y changes the outcome estimand; clipping the final score generally
breaks exact orthogonality. Trimming by a fixed public region changes
the target to that population; pilot-dependent trimming creates a
random target, and an inference claim for the original ATE needs
additional control. PLR under heterogeneous effects generally
identifies a conditional treatment-variance-weighted effect, not ATE.

## 5. Inference with nuisance bias

Conditional on a genuinely independent pilot, suppose a PUBLIC
deterministic bound |E s_i(theta0)|<=b0 is justified (e.g. nuisance
L2 error certificates), and |s_i(theta)|<=R(theta) over the parameter
region. For fixed 0<lambda<1/R, c=(-log(1-lambda R)-lambda R)/R²,
exp(±lambda s-c s²)<=1±lambda s pointwise. Thus for n independent
evaluation rows the expectation of exp(±lambda S-c T) is at most
(1+lambda*b0)^n. Let (St,Tt)=(S,T)+Gaussian noise with known conditional
covariance Sigma(theta). The e-value

    exp(±lambda St-c Tt - Var(±lambda etaS-c etaT)/2
        - n*log(1+lambda*b0))

has null expectation <=1. This extends the parent's Gaussian-corrected
score tests to approximate orthogonality, without pretending nuisance
bias is mean zero. For private counts, replace n by a public upper
bound for this penalty or derive a joint noisy-count correction;
do not plug in a noisy count without accounting for it. For fixed
public n under replacement the stated formula applies directly.
If nuisance error bounds hold with probability >=1-gamma over the
pilot, conditional validity on that event gives coverage >=1-alpha-gamma.
The certificate must come from public assumptions or a properly
accounted independent/private procedure; estimated training loss is
not automatically such a certificate. Bounds can make intervals
uninformative; report this rather than claiming finite-sample efficiency.

For cross-fitting, a per-fold e-value conditional only on its own
complement pilot has marginal validity; average e-values across
folds (dependence allowed). This requires fold-specific score and
squared-score releases, not just the pooled statistic. A product
of fold e-values is not justified. For high-probability nuisance
certificates use a union failure bound and multiply e-values by the
good-event indicator in the proof only. The observed mixture then
has rejection probability <=alpha+sum gamma_k, with no independence
assumption. A pooled moment Wald interval instead needs a DML
asymptotic expansion; add the known Gaussian score variance to
sampling variance and account for the nuisance remainder at the
appropriate scale. Do not condition on all complement pilots to
derive exact pooled finite-sample coverage.

## 6. Allocation hypotheses

A stylized equal-size sequential risk model (not a universal law):
if both nuisance errors are dominated by fixed-dimensional Gaussian
prediction noise of order 1/(n sqrt(rho_N)), squared orthogonal bias
is order C/(n^4 rho_N²), while final score variance is order
D/(n²(rho-rho_N)). Ignoring sampling and mixed terms, an interior
optimum satisfies 2*C*(rho-rho_N)²=D*n²*rho_N³. For fixed rho the
optimal nuisance fraction decays at n^(-2/3); consistency and
identification constraints still apply. If ordinary training error is
O(n^-1/2), mixed terms and centered empirical fluctuations can have
order 1/(n³ rho_N), changing the optimum. Strong regularization,
increasing dimension, small overlap and shared noise alter constants
or rates. On a one-way split privacy does not trade off in this
fashion; both disjoint stages can use full rho, but train/evaluate
sample fractions still trade off. Choose allocations using public
simulations, not private realized target errors.

## 7. Initial empirical checkpoint and next studies

The first experiment is a categorical-confounding PLR pilot, with
known bounded outcomes, fixed two-fold assignment, ideal Gaussian
noise, and a saturated nuisance model. Compare one-way split at
full budget on both disjoint stages, two-fold residualized scores across nuisance allocations,
nonorthogonal holdout regression adjustment, nonprivate and
private oracle residualized scores. See study.mjs/results.json.
The benchmark uses public fixed simulation sizes (including the denominator
floor and regression adjustment normalization); it does not yet certify
private-count addition/removal for these implementations. Fold assignments
represent stable public user IDs, not ranks recomputed on neighboring data.
The benchmark deliberately does not yet test AIPW, real data,
user clusters, variance releases or interval coverage. Next:
compare direct vs reconstructed score with fold-sufficient
statistics; implement the AIPW exact range mechanism and test
heterogeneous effects and positivity; add Gaussian-corrected
bias-aware inference, then public ACIC/IHDP data (respect simulated
counterfactual assumptions). No production changes.

### Executed initial benchmark

Run node study.mjs in this directory. The recorded result was generated
by executing the checked-in computational body with its Node file I/O
replaced by an in-memory return. Seed 182736, 36 configurations,
120 replicates each (4,320 datasets, 43,200 estimates). Unweighted means
of configuration MSE: nonprivate oracle .000374, nonprivate crossfit
.000609, private oracle .006005, holdout .023723, adjustment .036425;
crossfit nuisance fractions .05/.15/.35/.65/.85 give
.030616/.022793/.017283/.017936/.027102 respectively. The .35 and .65
allocations are close; no uncertainty estimate or optimality claim.
All configurations share synthetic design assumptions. The oracle uses
known synthetic nuisances, not an attainable general private fit.
This initial pilot uses public fixed sizes for normalization and does
not establish add/remove privacy for arbitrary varying realized sizes.
The ideal Gaussian RNG is not a production sampler. Next use a private
count or fixed public normalization/floor independent of realized size,
and add an explicit adjacency test and paired Monte Carlo comparisons.

## Cross-cutting review checkpoint

Reviewed statistical-mechanism-review/SUGGESTIONS.md and REVIEW_FRONTIER.md
on 2026-11-28. See [SCORE_VARIANCE.md](SCORE_VARIANCE.md) for explicit
XREV-001/002/003 dispositions and model-specific proofs: free simultaneous
quartic corrections to residual Gram and count, exact diagonal feasible
region, near-contact covariance maximality, and exact rank-one workload
optimality. The quartic construction also applies to bounded scalar OLS;
possible extensions to product-structured IV and local GLM scores require
checking their score identities. No edits to review or sibling branches.
Retain independent causal priorities: reusable fold statistics vs direct
scores, nuisance-induced bias, AIPW, overlap, and inference.

## Adaptive compression checkpoint

[REUSE.md](REUSE.md) derives exact reusable treatment-cell statistics,
conditional endpoint calibration, fixed-pilot decoder variance scaling,
and dependence caveats. Paired PLR and heterogeneous AIPW simulation
([reuse.mjs](reuse.mjs), [reuse-results.json](reuse-results.json)) uses
14,400 datasets and public design-reference guards (not realized count).
Direct scores strongly improve PLR with growing strata; AIPW benefits
less and is sensitive to sparse nuisance fits. Four decoder/deletion
checks passed. Rechecked review files: no new IDs; XREV-003 also yields
free scalar pseudo-outcome variance given a joint count/score release.
Next benchmark that joint AIPW encoding and structured nuisance fits,
then misspecification, clipping and bias-aware coverage. No sibling or
production changes.

## Structured ATE and private-count inference checkpoint

[ATE.md](ATE.md) develops propensity clipping error decomposition,
centered exact-endpoint score calibration, joint private count/score/free
square release, local workload allocation and an exact private-count
Gaussian correction to bias-aware e-values. [ate.mjs](ate.mjs) and
[ate-results.json](ate-results.json) compare 8 correct public groups
against 64 saturated categories, AIPW/IPW/outcome regression, clipping
and nuisance misspecification on 1,200 datasets (129,600 paired
comparisons). Endpoint, augmentation and double-robustness checks
passed. Stronger clipping and correct grouping markedly improve the
synthetic AIPW risk; outcome regression can dominate lightly clipped
AIPW. Oracle structural grouping and nuisance truths are diagnostics,
not deployable private model selection. The count-aware e-value is a
mathematical result, not yet a coverage benchmark. Review files have
no new IDs; the private-count penalty correction may generalize to
other bounded mean scores. Next: practical nuisance-error certificates,
coverage and continuous inference inversion, then public causal data.

## Finite-sample nuisance certificate checkpoint

[INFERENCE.md](INFERENCE.md) derives simultaneous nuisance confidence
boxes from the existing private training statistics (no extra privacy),
exact signed multiaffine bias bounds over those boxes, and foldwise
Gaussian-corrected inference using reusable quadratic cell statistics.
[inference.mjs](inference.mjs) and [inference-results.json](inference-results.json)
compare direct vs reusable certified e-tests, oracle/naive diagnostics
and pilot-only intervals on 1,440 datasets. All accepted the true
parameter, but certified widths remain very conservative, and reuse
slightly improves widths in this fixed-small-G regime. Widths are grid
hulls, not continuous confidence intervals. Known public category masses
and correct conditional category representation are essential assumptions.
Review XREV-005 accepted and implemented; XREV-004 deferred for inference
because nonlinear repair invalidates the simple Gaussian correction.
Prior dispositions unchanged. Next improve nuisance joint confidence
regions and compare direct projection, unknown category masses and
asymptotic intervals. No production or sibling changes.

## Joint certificates and direct conditional contrasts

[JOINT_INFERENCE.md](JOINT_INFERENCE.md) derives hierarchical joint
sub-Gaussian confidence ellipsoids for the nuisance errors, a bilinear
operator-norm bias certificate with explicit clipping shift, and an
honest continuous direct ATE contrast interval with private counts.
[joint.mjs](joint.mjs) and [joint-results.json](joint-results.json) compare
box/joint reusable e-tests, direct contrasts from reused and one-shot
histograms, and a conservative nonprivate comparator. All methods covered
on 1,440 synthetic datasets. Direct one-shot inference is substantially
narrower at small/moderate n; joint e-tests become competitive at large n.
The joint certificate can lose under weak overlap due to rare cells.
Known public category masses and correct conditional means are required.
Grid e-test hulls and continuous contrast widths differ in discretization.
XREV-007 accepted as diagnostic (not a lower bound), XREV-006 not applicable;
prior dispositions retained. Next: variance-adaptive direct inference,
unknown population cell weights, and less favorable continuous nuisance
models with asymptotic DML inference. No production or sibling changes.

## Continuous-series DML checkpoint

[SERIES_DML.md](SERIES_DML.md) derives a private orthonormal series
learner for unknown covariate density and marked arm subdensities,
without dense Gram matrices. The nuisance rate is
O_p(sqrt(p/n)+p/(n*sqrt(rho_N))+approximation error). Equal-rate
root-n orthogonality imposes p=o(n^.5) and
p=o(n^.75*sqrt(rho_N)); at rho_N of order 1/n this is p=o(n^.25).
The compact private count/score/square release supports asymptotic
Gaussian-aware Wald intervals, including the regime n*rho_S -> t>0.
[series.mjs](series.mjs) and series-results-{512,2048,8192}.json
record 800 datasets (11,200 estimates), with 40/40/20 replicates
per configuration after the original full sweep exceeded execution
limits. Basis sensitivity, stable deletion and score checks passed.
Gaussian variance correction helps, but clipping-induced bias
and excessive series complexity can cause severe undercoverage.
The study is continuous but finite Fourier-family, not high-dimensional
or real-data validation. Review rechecked: no new stable IDs;
XREV-005/007 dispositions refined, no review/sibling changes.
Next: multivariate smoothness/dimension regimes, overlap estimands,
public causal data and higher-order remainder mitigation.

## Projected higher-order correction checkpoint

[HIGHER_ORDER.md](HIGHER_ORDER.md) derives a split-product AIPW bias
correction with an exact cubic remainder, projection-tail error and
conditional product variance. The pure Gaussian interaction scales
as k^3/(n^4*rho_C^2) for the bounded cosine basis. At rho_C~1/n,
k=o(n^1/3) can suffice for the correction variance under stronger
nuisance-norm rates and projection conditions; these rates are not
established for a general learner. [higher-order.mjs](higher-order.mjs)
and higher-order-{1024,8192}.json record 960 datasets, 11,520
estimates: correction reduces population bias but worsens average
private MSE in every n,p,rho group tested. Fixed public reference
sizes, known uniform X distribution, and held-out training are
explicit restrictions. Cubic identity, sensitivity and stable
deletion checks passed. No corrected-estimator interval claim.
Review XREV-008 through XREV-013 addressed in the note, including
minimal local statistics, an obstruction to free correlated basis
extensions, affine inference and cluster contracts, and a bounded
mean-ratio bet mapping. No production or sibling changes.
Next: overlap-weighted estimands, multivariate nuisances, public
causal data, and improved correction only in genuinely bias-dominated
regimes. Retain first-order DML as the current practical baseline.
