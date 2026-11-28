# Private projected second-order correction to AIPW

Research checkpoint 2026-11-28. Ideal Gaussian addition/removal,
one bounded row per user, public stable split assignment, iid
sampling within fixed reference sizes. Known reference covariate
distribution in the initial experiment. No production mechanism
or inference API. This is a first study of a split-product
correction, not a claim of a new higher-order influence function.

Classical higher-order influence functions already develop
projected U-statistic bias correction and minimax theory:
Robins et al., Higher Order Inference On A Treatment Effect Under
Low Regularity Conditions (https://pmc.ncbi.nlm.nih.gov/articles/PMC3088168/);
Robins et al., Higher Order Estimating Equations for High-Dimensional
Models (https://pmc.ncbi.nlm.nih.gov/articles/PMC6453538/);
Mukherjee, Newey and Robins, Semiparametric Efficient Empirical
Higher Order Influence Function Estimators
(https://ifs.org.uk/sites/default/files/output_url_files/CWP301717.pdf).
The present question is the privacy cost of factored corrections,
not novelty of the underlying statistical idea.

## 1. Exact second-order bias identity

Conditional on a pilot fit independent of evaluation observations,
write a=e0-e, b_d=mu_d-h_d, with e in [delta,1-delta].
The first-order AIPW bias is

    B = E[a*(b1/e+b0/(1-e))].

Define observable residual functions

    U = D-e,
    V = D*(Y-h1)/e² + (1-D)*(Y-h0)/(1-e)².

Then E[U|X]=a, E[V|X]=v=e0*b1/e²+(1-e0)*b0/(1-e)².
The ideal correction C=E[a*v] obeys exactly

    B-C = E[a²*(b0/(1-e)²-b1/e²)].

Hence |B-C| <= delta^-2 ||a||_4² (||b0||_2+||b1||_2).
Alternatively use the product of three L3 norms. L2 rates
alone do NOT imply a cubic L2 bound: boundedness gives only
an interpolation bound, which can lose the intended rate.
If the relevant stronger-norm errors are o_p(n^-1/6),
the ideal remainder is o_p(n^-1/2). If clipping excludes e0,
a need not vanish; cubic algebra does not fix that issue.

Let phi_1,...,phi_k be orthonormal in L2(P_X), with projection P_k.
Two independent evaluation sets A and B, disjoint from training,
estimate alpha=E[phi*U], beta=E[phi*V]. Their inner product estimates
C_k=<P_k a,P_k v>. The exact residual bias is

    B-C_k = (B-C)+<(I-P_k)a,(I-P_k)v>.

This is a product of projection-tail errors, not the approximation
error of either nuisance alone. It must separately be o_p(n^-1/2)
for root-n inference. k may differ from the nuisance dimension p.
The split estimator is a rectangular subcollection of the usual
second-order U-statistic pairs, chosen for simple independent
Gaussian perturbation and accounting.

Unknown density: if X has density f with respect to Lebesgue,
use a Lebesgue-orthonormal basis and divide both residuals by
sqrt(fhat(X)), where fhat is a bounded-away-from-zero independent
pilot. Their full inner product is integral f²*a*v/fhat.
Its difference from C is integral f*a*v*(f/fhat-1), bounded
by constants times a triple product of appropriate L3 norms
(or L4,L4,L2). Add projection tails in the weighted representation.
Thus density estimation introduces another higher-order remainder
when sufficiently accurate; it is not required by first-order
AIPW. Lower density bounds are important for both privacy and
statistical rates. This extension is untested. An empirical Gram
inverse is another known HOIF approach, with a distinct DP cost.

## 2. Split-product privacy and exact variance

For bounded Y,h_d in [0,1], |U|<=1-delta and |V|<=delta^-2
because treatment arms are exclusive. Let ||phi(x)||²<=L_k.
Each row in evaluation split A contributes U*phi, split B V*phi.
Release the two vector sums independently with per-coordinate
variances L_k*(1-delta)²/(2rho_C) and L_k*delta^-4/(2rho_C).
They spend rho_C total by disjoint parallel composition.
Separately release the pooled AIPW sum over A union B at rho_S,
sensitivity 1/delta. The evaluation transcript costs rho_C+rho_S.
Pilot training on a third disjoint partition can spend full rho
when evaluation costs rho; adaptive parallel composition applies.
Do not charge rho+rho for these disjoint groups, or charge
rho_C twice for the two residual vectors. Stable public user
assignment is essential; the proof is row-level, not clustered.

For fixed public reference sizes m_A,m_B in the two evaluation
sets, divide the vector sums by these sizes. This is valid
add/remove postprocessing even when actual counts vary, but
the fixed-size sampling interpretation of unbiased means
requires actual sizes equal to these references. A private
count ratio can replace them, at the cost of additional
normalization error and bias; not implemented here. The pilot
also uses a fixed public training reference. This is not a
general unknown-size inference guarantee.

Conditional on the pilot, at the fixed-size sampling design,
let alpha_hat=alpha+epsilon_A and beta_hat=beta+epsilon_B,
with independent zero-mean errors and covariances K_A,K_B.
Then the exact mean and variance are

    E[alpha_hat^T beta_hat]=alpha^T beta
    Var(alpha_hat^T beta_hat)=
       alpha^T K_B alpha + beta^T K_A beta + tr(K_A K_B).

No Gaussian approximation to the sampling errors is necessary
for this identity, only independence and finite covariance.
Each K includes sampling covariance/m and Gaussian covariance.
The last term is a noise-noise interaction and survives even
when both true residual coefficient vectors vanish.

The pooled first-order score and split correction use the same
evaluation records. Their independent Gaussian noise does NOT
imply statistical independence. The total estimator variance
includes -2 Cov(first-order score, correction); a sum of their
marginal variances is not a valid general standard error. The
current study reports empirical MSE, not Wald or exact coverage.

For the public cosine basis L_k=2k-1. Under bounded residuals,
orthonormality gives sampling covariance operator norm O(1/m)
even though coefficient trace scales k/m. If m_A,m_B=Theta(n)
and fixed delta, Gaussian covariance operator norm is
O(k/(n² rho_C)). Therefore the independent product variance
is at most constants times

    v_n*(||alpha||²+||beta||²) + k*v_n²,
    v_n = 1/n + k/(n² rho_C).

The pure Gaussian interaction is exactly
k*(L_k²*(1-delta)²*delta^-4)/(4*m_A²*m_B²*rho_C²),
of order k³/(n⁴ rho_C²). A sufficient condition to make it
o(1/n) is k=o(n*rho_C^(2/3)). Also require k=o(n) for the
sampling-sampling interaction and control the mixed term and
signal-noise terms. In the regime rho_C~1/n, the condition
k=o(n^1/3) controls all the trace terms; the signal terms
add k*(||alpha||²+||beta||²)=o(1). If both nuisance norms
are o(n^-1/6), and k=o(n^1/3), that holds. If rho_S~1/n,
score Gaussian noise remains first-order as in SERIES_DML.md.
These sufficient conditions expose a potential improvement
over first-order p=o(n^1/4) IF stronger-norm rates, adequate
projection tails and appropriate p,k choices can be obtained.
They do not establish those stronger-norm rates for the
previous series learner or minimax improvement. The held-out
training design also loses some sample efficiency relative to
full cross-fitting. Do not claim attainment of an efficiency
bound by the present split estimator.

A same-sample alternative (not benchmarked) uses the complete
off-diagonal U-statistic:
[(sum U phi)^T(sum V phi)-sum U V||phi||²]/[m(m-1)].
If Gaussian noise is added to both vectors and the diagonal,
subtract tr(Cov(Z_U,Z_V)) from their noisy inner product for
unbiasedness conditional on data and fixed m. The diagonal
query and its actual joint sensitivity must be accounted for,
as must private-count normalization. This is a potential
route to reuse and improved constants, not a free correction.

## 3. Simulation and negative result

Run node higher-order.mjs 1024, node higher-order.mjs 8192,
or node higher-order.mjs --test. Public X uniform on [0,1],
bounded Fourier-family heterogeneous treatment effects with
ATE .2, simple/complex propensity and outcome functions,
minimum propensity .25 or .4, clipping delta=.2 (inside
true overlap), bounded +/- .1 outcome noise. Half the sample
is training; the other half is evaluation, divided by
stable even/odd user ID for the two residual vectors.
The training pilot is a private p=3 or 8 coefficient
series release of treatment/marked subdensities at full rho
on the disjoint training partition. The evaluation baseline
spends full rho on its score, and corrected alternatives
spend half on score and half on the two disjoint residual
releases. The nonprivate analog uses zero Gaussian noise.
The fixed reference denominators equal actual simulated
sizes; no private-count inferential claim. Public reference
density known for the correction, not a test of the
unknown-density extension.

n=1024 (80 replicates per configuration) and 8192 (40),
two overlap regimes, two complexities, rho=.25 or 2:
960 datasets, 11,520 estimates. Paired data and standard
noise across alternatives. Numerical quadrature (256
midpoints) computes conditional population bias and
projected correction from the known synthetic population;
this is an oracle diagnostic, not a usable private
certificate. k=4,12 correction bases. No private selection
among alternatives.

Averages over overlap and complexity, private p=8, rho=.25:

| n | k | Mean absolute remaining population bias | MSE |
|---:|---:|---:|---:|
| 1024 | none | .0045472 | .00036156 |
| 1024 | 4 | .0030116 | .0023514 |
| 1024 | 12 | .0017327 | .027735 |
| 8192 | none | .00019966 | .000012910 |
| 8192 | 4 | .00015681 | .000018565 |
| 8192 | 12 | .000023156 | .000036525 |

At n=8192, p=8, rho=2, correction k=12 reduces mean absolute
population bias from .00017367 to .000019366, but increases MSE
from .000010285 to .000014021. At n=1024, p=3, rho=.25, k=4
reduces bias .0014881 to .00033554 but raises MSE .00030361
to .0021057. None of the corrected private variants improves
mean MSE averaged over the four overlap/complexity settings
at a fixed n,p,rho. This is not a claim of individual-trial
or configuration dominance, nor a lower bound on better
higher-order mechanisms. Nonprivate corrections also often
lose here because the ordinary first-order bias is small.
The 12-coefficient projection nearly attains the full cubic
remainder in this example. The correction error is far larger
than its squared signal in low-budget cases, explaining the
negative result; larger k also brings more Gaussian noise.
Keep the baseline first-order DML when these remainders are
already small. Test slower nuisance rates, intentionally
biased regularization and stronger joint geometry before
pursuing higher orders.

Cubic identity, domain sensitivity and stable deletion checks
passed. Execution used the checked-in computational body
with Node file I/O replaced by return. These are smoke checks,
not numerical privacy certification. Results in
higher-order-1024.json and higher-order-8192.json.

## 4. Cross-cutting review dispositions

Rechecked SUGGESTIONS.md, REVIEW_FRONTIER.md, LIBRARY_DESIGN.md,
the gaussian-information-extensions branch README and survival
ROBUST_INFERENCE.md. New IDs addressed as follows:

* XREV-008: accepted as a concrete representation exchange.
  Scalar PLR requires bounded residuals (x,y), then sum x²,
  xy, optionally count and the three scalar quartic corrections
  in SCORE_VARIANCE.md. AIPW needs only the bounded scalar
  pseudo-outcome z and count/score/square-deficit. Higher-order
  correction needs two bounded weighted vectors U*phi,V*phi,
  not a full Gram; optionally a scalar diagonal correction
  for same-sample pairs. Series nuisances use (phi,v*phi)
  stratified by arm and fold. These fit existing bounded
  additive accumulation and vector Gaussian composition,
  not a generic causal constructor. Nonlinear e,h-dependent
  coefficients require a fixed public/private pilot and
  certified domain bounds; model-specific maps cannot
  be replaced by a caller's asserted bounds.
* XREV-009: accepted Schur-complement encoding as a useful
  criterion, no automatic extension. A concrete obstruction:
  take constant pilot e=delta,h0=h1=0 and the baseline
  (count,z=w*delta). For D=1,Y=1 the saturated contribution
  (1,1) is independent of X while U*phi=(1-delta)*phi(X)
  varies. No fixed linear C maps this contact to all
  supplemental vectors. Thus one cannot universally add
  a nonconstant basis residual vector at finite noise while
  preserving the entire saturated count/score marginal,
  even with correlated extension. This does not preclude
  exploiting slack for a particular smaller pilot domain.
  The existing independent square correction already has
  the required vanishing behavior.
* XREV-010: accepted affine test algebra exchange. Given raw
  encoded noisy coordinates Mtilde, decoder L, model-specific
  exponent coefficients v and raw covariance Sigma, compute
  v^T L Mtilde - .5*(L^T v)^T Sigma (L^T v).
  No need to materialize decoded covariance. This is pure
  postprocessing only for a justified latent e-factor,
  conditionally centered ideal Gaussian noise, and fixed
  or suitably independent coefficients. Raw count must be
  retained; no count/PSD repair in this correction. Actual
  rounded sampler law needs its own mgf upper bound or
  error analysis, not automatic exact Gaussian cancellation.
  Higher-order product correction is NONLINEAR in Gaussian
  coordinates, so this affine helper cannot be used for
  an exact e-test of the corrected estimator.
* XREV-011: accepted protected-unit distinction. For a user
  cluster, bound and accumulate the per-user SUM of score
  contributions (all rows stay in one fold); square that
  sum for sampling meat. Row square sums do not recover
  cross-record terms. The split-product correction must
  split independent users, not rows within a user. A cap M
  gives aligned row-sum sensitivity M times row bound,
  and cluster score square sensitivity scales as M² absent
  tighter geometry. No cluster validity proof in this study.
* XREV-012: not directly applicable; higher-order statistic
  uses vectors, not the competing dense Gram implementations.
* XREV-013: useful existing mean-score special case of the
  survival ratio bet. If z in [-1,1], set U=(1+z)/2,
  V=(1-z)/2; at candidate k in (-1,1), E[z]=k implies
  E[U-r V]=0 for r=(1+k)/(1-k). Both sums affine in count
  and score, so no new moment needed for an honest mean-ratio
  bet under exact zero bias and stated sampling assumptions.
  Nuisance bias requires its own one-sided penalty/envelope;
  do not transfer the exact-null claim blindly. This
  representation does not replace count privacy (U+V=1),
  and discards square information compared with the prior
  test. General PLR signed positive/negative score parts
  are not recoverable from its quadratic moments. Defer
  benchmark pending stronger nuisance certificates.
  Distinguish grid hulls, continuous intervals, asymptotic
  intervals and honest identified-set coverage.

Earlier dispositions retained. No reviewer or sibling branch
modifications. Cross-cutting mathematical result: independent
private residual vector inner products exhibit a noise-noise
variance trace that grows with the basis dimension and noise
geometry; applies to higher-order estimating equations and
bilinear nuisance-bias corrections more generally.

Next independent causal directions: overlap-weighted targets
with bounded polynomial scores (explicitly different estimand
from ATE), multidimensional smoothness and density estimation,
and public causal benchmarks. Higher-order corrections should
not be included in a production abstraction on the evidence
of this negative pilot.
