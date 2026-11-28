# Joint nuisance certificates and direct conditional ATE inference

Research checkpoint 2026-11-28. Ideal Gaussian addition/removal,
single-row users, stable disjoint folds, iid sampling conditional
on fixed fold sizes, bounded outcomes Y in [0,1], public finite
categorical support with known population masses pi_j (uniform in
the benchmark), consistency, conditional exchangeability and
positivity. No production mechanism, certified floating-point
inversion or unknown-population-mass guarantee.

## 1. A joint confidence region without coordinatewise union bounds

Use the existing per-fold treatment cell release
(N,S,Q)=(count,sum v,sum(v²-1)), v=2Y-1, with independent Gaussian
variance 1/rho per coordinate. Ignore Q for the nuisance region.
Let G denote category count. In one fold let n_jd be true arm
counts, n_j=n_j0+n_j1. Empirical conditional means are e_emp,j
and h_emp,jd. For a zero count define the corresponding
standardized error as zero.

Consider the 3G-dimensional sampling error vector

    E = (sqrt(n_j)*(e_emp,j-e0,j),
         sqrt(n_jd)*(h_emp,jd-mu_jd)).

Conditional on category assignments, treatment indicators are
independent Bernoulli within each category. Conditional on category
and treatment assignments, the outcome observations are independent
with the indicated conditional means. Each standardized error is
sub-Gaussian with variance proxy 1/4 by Hoeffding. For a scalar
X with that proxy, the Gaussian integral identity gives

    E exp(t*(2X)^2) <= (1-2t)^(-1/2), 0<t<1/2.

Apply this first to outcome errors conditional on treatment
assignments, then to propensity errors conditional on category
assignments. Products of the conditional bounds are deterministic
even when an arm count is zero. Therefore

    P(4||E||² > C(3G,eta)) <= eta,
    C(d,eta)=d+2*sqrt(d*log(1/eta))+2*log(1/eta).

This is the usual chi-square upper-tail bound obtained from its
mgf, not a claim of an exact chi-square distribution of bounded
sampling errors. The conditioning order matters: no assertion
of independence between treatment counts and propensity errors.

Independently, the 4G count/sum Gaussian errors eta_N,eta_S
satisfy ||eta||<=q=sqrt(C(4G,eta)/rho) with probability 1-eta.
Allocate eta=gamma/4 for each of the two events in each of two
folds; total certificate failure probability <=gamma. Use lower
counts l_jd=Ntilde_jd-q, l_j=l_j0+l_j1. When any lower count is
nonpositive, the implemented joint certificate falls back to
the universal bias range from the bounded score and target.

For positive lower counts, use clipped-to-[0,1] noisy ratio
predictions m_j and h_jd. Here m_j is the UNCLIPPED-TO-OVERLAP
propensity prediction; clip it to e_j in [delta,1-delta] only
after constructing the region. Since Ntilde_jd>q>0, the
denominator guard 1 in the pilot is inactive if q>=1.
The benchmark and current certificate assume that condition.
For general rho, replace lower counts by zero/fallback when
any noisy arm count <=1, so the algebra below applies.
(The implementation enforces this explicitly.)

For the propensity ratio error relative to empirical e_emp,
the Gaussian numerator is eta_N1*(1-e_emp)-eta_N0*e_emp.
By Cauchy-Schwarz its square is at most eta_N0²+eta_N1².
For each centered outcome ratio, the numerator is
(eta_S - (2*h_emp-1)*eta_N)/2, whose square is at most
(eta_S²+eta_N²)/2. Dividing by the noisy count and multiplying
by sqrt(l) yields the bounds

    l_j*(m_j-e_emp,j)² <= (eta_N0²+eta_N1²)/l_j,
    l_jd*(h_jd-h_emp,jd)² <= (eta_S²+eta_N²)/(2*l_jd).

Projection onto [0,1] cannot increase the distance from the
empirical probability or mean. Consequently the weighted
joint error vector (A,H), with

    A_j=sqrt(l_j)*(m_j-e0,j),
    H_jd=sqrt(l_jd)*(h_jd-mu_jd),

obeys

    ||(A,H)|| <= R =
      .5*sqrt(C(3G,gamma/4))+q*sqrt(L),
    L=max_j [1/l_j+1/(2*min_d l_jd)].

The sampling part follows since l<=n on the Gaussian event.
The Gaussian part follows by adding the two ratio-error
inequalities and bounding every noise-coordinate coefficient
by L. Triangle inequality combines them. This is a
data-dependent confidence ellipsoid centered at the repaired
nuisance pilot; the confidence statement is proved before
conditioning on the noisy release.

## 2. Bounding the orthogonal remainder on the joint region

Write e_j=m_j+c_j, where c_j is the overlap clipping shift.
The population AIPW bias has exact representation

    B = A^T M H + d^T H,

with disjoint category rows

    M_j,(j,1)=pi_j/(e_j*sqrt(l_j*l_j1)),
    M_j,(j,0)=pi_j/((1-e_j)*sqrt(l_j*l_j0)),
    d_(j,1)=pi_j*c_j/(e_j*sqrt(l_j1)),
    d_(j,0)=pi_j*c_j/((1-e_j)*sqrt(l_j0)).

The operator norm of M is the maximum Euclidean row norm
because the rows have disjoint support. Therefore

    |B| <= ||M||op*R²/2 + ||d||*R.

This follows from ||A||*||H|| <= R²/2. A stronger bound
could maximize ||M||op*t*sqrt(R²-t²)+||d||*t over 0<=t<=R,
or solve the actual trust-region problem; neither is needed
for the initial study. The clipped-propensity shift is
explicit rather than incorrectly assumed second order.
The symmetric joint bound can lose to the exact signed box
bound on sparse/weak-overlap cells; do not assert dominance.
Taking the minimum of independently valid bounds requires
joint failure accounting (or a shared confidence event);
the benchmark compares them separately.

These certificates are used in the reusable-fold e-test
from INFERENCE.md. Each fold's complement certificate has
the appropriate independent sampling/noise guarantee.
No additional privacy budget or conditioning on all pilots.

## 3. Alternative: direct conditional ATE contrast interval

In this correctly specified finite-category problem the
population category weights are known. A simpler estimator
is standardization of treatment-stratified outcome means.
It avoids propensity estimation, orthogonal-score bias
certificates and cross-fitting.

For a pooled private cell release with coordinate variance
1/rho_eff, let ntilde_i,stilde_i denote the count and sum of
v for i=(j,d). Let signed weight pi_i=+pi_j for treatment,
-pi_j for control. Since sum pi_i=0, the contrast estimate

    theta_hat = sum_i w_i*stilde_i/2,
    w_i=pi_i/ntilde_i

equals the usual difference of outcome means reconstructed
with private counts. In the implementation, if any ntilde_i
<=q, return the whole [-1,1] parameter space.

Spend alpha/2 on the event ||eta_N||<=q with

    q=sqrt(C(2G,alpha/2)/rho_eff).

On this event counts are positive on the nonfallback branch.
Conditional on the actual category/arm assignments and the
Gaussian count noise, the weights are fixed and independent
of the outcome values and sum-coordinate Gaussian noises.
At the true parameter theta=sum pi_i*mu_i,

    theta_hat-theta =
      sum_i w_i*[sum_{r in i}(Y_r-mu_i)+eta_Si/2]
        - sum_i w_i*(mu_i-.5)*eta_Ni.

The first term is conditionally centered sub-Gaussian with
variance proxy V=(sum w_i²*n_i+||w||²/rho_eff)/4 by
Hoeffding and the independent Gaussian mgf. On the count
event,

    V <= Vupper =
      (sum w_i²*ntilde_i + q*||w²|| + ||w||²/rho_eff)/4.

Here ||w²|| is the Euclidean norm of coordinatewise squared
weights. The remaining count-error term has absolute value
<=.5*q*||w|| by Cauchy-Schwarz and mu_i in [0,1].
Thus a valid continuous interval in ideal arithmetic is

    [theta_hat +/- (sqrt(2*Vupper*log(4/alpha))
                    +.5*q*||w||)] intersect [-1,1].

The second failure probability is alpha/2 conditional on
the assignments and count noise; combine by union bound.
For a zero/negative lower count, whole-space fallback
retains validity. The proof requires independent Gaussian
count and sum noise and correct conditional means. The
numerical implementation clips interval endpoints to
[-1,1], which is conservative if the intersection is empty.
No public total sample count is required, and privacy
uses ordinary additive cell sensitivity, not a ratio
sensitivity proof. With private unknown category masses
this formula alone is insufficient.

Pool already-released independent two-fold cell statistics:
rho_eff=rho/2. Alternatively release one pooled histogram
at full rho_eff=rho, an independent mechanism without fold
redundancy. The nonprivate reference has rho_eff=infinity
and q=0; it deliberately retains the same split tail
allocation (conservative even though no count noise exists).
This is a finite-sample honest-test comparator in response
to XREV-007, not an information-theoretic lower bound or
exact optimal test.

## 4. Empirical comparison

Run node joint.mjs or node joint.mjs --test. Helpers imported
from inference.mjs, same seed 728105 and data family.
12 configurations, 120 replicates each, 1,440 datasets:
G=4, n=512,4096,32768, minimum propensity .1,.3, rho=.25,2.
Paired standard Gaussian draws within each comparison.
The one-shot noise uses the sum of the two independent fold
standard normals divided by sqrt(2). Methods are alternative
mechanisms, not jointly released. Different random-draw
consumption from the earlier inference study, so compare
the box comparator recorded in this study rather than claim
exact trial pairing to inference-results.json.
All methods use nominal coverage at least 95%, with
gamma=.01, alpha=.04 for certified e-tests and alpha=.05
for direct contrasts. Nonprivate comparator is conservative.
Orthogonal-score widths are discrete grid hulls (spacing
.005), direct widths are continuous endpoints; no certified
outward rounding. This distinction can favor the grid
methods, especially for narrow intervals.

| n | Box reuse | Joint reuse | Direct contrast, reuse | Direct contrast, one-shot | Nonprivate contrast |
|---:|---:|---:|---:|---:|---:|
| 512 | 1.92190 | 1.74485 | .84476 | .65963 | .32627 |
| 4096 | .35504 | .26510 | .14194 | .13323 | .11310 |
| 32768 | .05408 | .03938 | .04327 | .04228 | .03992 |

All methods covered the true target on all datasets; observed
coverage is conservative and not a proof. At n=512 the joint
method returns the whole grid in 74.58% of replicates versus
64.17% for the boxes: it improves substantially in favorable
configurations but its lower-count fallback can be worse
under weak overlap. One-shot contrast whole-space frequency
12.08% at n=512 and zero at larger n. At n=4096, overlap .3,
rho=2 the mean absolute joint bias bound is .02129 versus
box .07038. Under weak overlap .1, rho=.25, joint .26881
versus box .26411. Joint confidence geometry helps but
does not eliminate rare-cell difficulty. At n=32768 the
variance-adaptive e-test may benefit from the actual low
outcome variance while the direct contrast uses Hoeffding;
the width comparison is additionally affected by grid
discretization. No universal superiority claim.

The deterministic smoke checks cover joint bias and
contrast calculations and zero-count fallback. They are not
a formal numerical certificate. The checked-in computation
was executed with the Node imports/file I/O replaced by
in-memory evaluation of the same helper bodies.

## 5. Coordination and next directions

Review SUGGESTIONS.md and REVIEW_FRONTIER.md checked again.
XREV-007 accepted as a diagnostic: honest nonprivate
and one-shot private direct contrast baselines added.
Do not infer an optimality gap from their comparison;
exact private-experiment testing lower bounds remain open.
XREV-006 is specific to PSD reconstruction, not applicable
to scalar categorical mean inference. XREV-004 relevant
only to alternative nonlinear point reconstruction, not
inserted into an affine Gaussian correction. XREV-005
retained for the reusable score comparator. XREV-001/003
prior dispositions unchanged; XREV-002 out of scope.
No other branch modified.

Potential generality: hierarchical conditional sub-Gaussian
squared-norm bounds give joint error certificates for
sequential conditional mean models without multiplying
unjustified independence assumptions. The direct conditional
contrast technique applies to arbitrary public linear
contrasts of independently sampled bounded cell means
with privately noisy counts, including stratified experiments,
standardization and grouped regression adjustments. It
requires the stated sampling and independent count/sum
noise assumptions. It is not a replacement for flexible DML
when categorical standardization is infeasible.

Next: consider a variance-adaptive direct contrast and
unknown population cell weights, and compare asymptotic
private DML with explicit nuisance rates on less favorable
continuous nuisance models. Finite categorical examples
have reached diminishing returns for covariance tuning.
Public causal datasets and certified continuous e-test
inversion remain outstanding.
