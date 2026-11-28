# Conditional cumulant and variance-adaptive score tests

2026-11-28. Companion to INFERENCE.md. Ideal Gaussian arithmetic;
correctly specified logistic model, independent responses conditional
on X,n, fixed candidate theta and unit direction u. Public feature
and parameter bounds, private sample count, addition/removal adjacency.
No numerical certification or inference API.

## 1. Tilt the exact conditional likelihood before approximating

Let b(t)=log cosh(t/2), and S=sum (y_i-1/2)x_i. For a scalar bet a,

    log E[exp(a u^T S) | X,n]
       = sum_i [b(x_i^T(theta+a u))-b(x_i^T theta)].

This identity removes the Hoeffding step entirely. If a public
polynomial h_theta,u,a(x) upper-bounds each bracket, and its sum is
linear in the released feature moments, then

    L=a u^T S - sum_i h_theta,u,a(x_i)

satisfies E[exp(L)|X,n]<=1 under the null. If Z is the original
Gaussian moment release, write L=l^T T and correct by
exp(l^T Z - l^T Sigma l/2). A public mixture over bets and directions
remains an e-value, and inversion uses only the original release.
The bound is one-sided; no need to uniformly approximate the
conditional log-MGF from below. In particular theta+a*u=-theta
makes the exact bracket identically zero. Approximating the two
cumulants separately needlessly loses this cancellation.

For scalar x, divide the bracket by x^2 (continuous value
((theta+a)^2-theta^2)/8 at zero). With f from INFERENCE.md,

    [b((theta+a)x)-b(theta*x)]/x^2
       = integral_theta^(theta+a) v f(v*x) dv.

The integrand derivative in x has magnitude <=v^2/(12 sqrt(3)).
Hence the quotient has Lipschitz constant at most
abs((theta+a)^3-theta^3)/(36 sqrt(3)).
Fit an even polynomial to the quotient, then add a constant to
majorize the quotient over [-1,1]. The correction is maximum grid
residual plus half mesh spacing times the sum of the quotient and
polynomial Lipschitz constants, truncated below at zero. Multiply
by x^2 to yield a polynomial upper envelope represented by existing
even moments. All numerical evaluations in tilt.py use floating
point without outward rounding; near x=0 cancellation in the direct
log-cosh difference is possible. The tiny numeric cushion is not a
certified arithmetic bound. The proof is for an actual upper envelope.

Multivariate extension: integrate a directional derivative along
theta+s*u, s from 0 to a. Approximate f over a public domain containing
the entire segment, by P with error eta. Integrating the polynomial
derivative yields a difference of polynomial cumulants at the two
parameters, exactly representable by the same even tensors. The
absolute residual is bounded by

    eta * integral_min(0,a)^max(0,a)
          sum_i |u^T x_i| |(theta+s*u)^T x_i| ds.

Use Young's inequality with any public positive weight k(s), giving
a Gram-linear envelope with matrix coefficient
eta/2 * integral [k(s) u u^T
                + (theta+s*u)(theta+s*u)^T/k(s)] ds.
A constant k avoids singularities. The tilted segment is public
even if it leaves the candidate parameter ball. This extension
is analytical only; the scalar direct quotient fit generally
has a different error envelope. The identity also applies to
canonical exponential families with known cumulants wherever
the conditional MGF exists. Non-Bernoulli bounded transformed
responses require their own conditional cumulant.

## 2. Direct confidence tests instead of e-value mixtures

For a fixed null candidate, let approximate score S_a and bias
bound B=eta |theta| G in scalar regression, G=sum x_i^2.
The noisy approximate score is Z_s=S_a+xi, with known Gaussian
variance v_noise computed from its full coefficient vector.
Conditionally on X,n, the centered exact sampling score and xi
are independent. Hoeffding gives sub-Gaussian variance proxy
G/4 + v_noise for Z_s-E[S_a|X,n]. With probability >=1-delta
a noisy Gaussian upper confidence bound G_up=max(0,G_noisy+
sd_G Phi^-1(1-delta)) covers G. For t=log(2/(alpha-delta))
accept if

    |Z_s| <= eta |theta| G_up + sqrt(2*(G_up/4+v_noise)*t).

Proof: conditional on X,n, a deterministic threshold using
true G has error at most alpha-delta, by two-sided tails and the
approximation bias. On the upper-envelope event the observable
threshold is at least that deterministic threshold. Union bound
gives size <=alpha unconditionally. Correlation between G_noisy
and Z_s is permitted; no conditioning on the observed noisy
variance is used to apply the score tail bound.

## 3. Variance adaptation with the same release

Conditional sampling variance of the logistic directional score is

    V=sum_i (u^T x_i)^2 sigmoid(t_i) sigmoid(-t_i).

In scalar regression fit an even polynomial U(t^2) to the
conditional Bernoulli variance with a one-sided uniform residual
bound eps_v. The derivative of sigmoid(t)sigmoid(-t) is bounded
by 1/(6 sqrt(3)), so the same grid-Lipschitz construction applies.
Then V<=sum_i x_i^2[U(theta^2*x_i^2)+eps_v], a linear functional
of the existing even moments. Its noisy observation plus a one-sided
Gaussian quantile is an upper confidence bound V_up, clipped below
at zero. No need for label-dependent squared-score statistics.
Allocate delta/2 to each of the G_up and V_up envelopes.

The exact centered sampling terms are bounded in absolute value by
1 (unit covariates/direction), so the standard Bernstein MGF bound
for |a|<3 is a^2 V/(2(1-|a|/3)). Independent centered Gaussian
score noise adds a^2 v_noise/2, which is bounded by the same
sub-gamma form with variance factor V+v_noise and scale 1/3.
Thus a two-sided tail bound has threshold sqrt(2*(V+v_noise)*t)+t/3.
Use the observable acceptance rule

    |Z_s| <= eta |theta| G_up + sqrt(2*(V_up+v_noise)*t) + t/3.

The same union argument proves size <=alpha. A multivariate direction
has row bound ||u|| and Hoeffding proxy u^T G u/4; its variance
envelope is a mixed tensor contraction. The Young bound in INFERENCE
controls approximation bias. This does not establish a simultaneous
multi-direction confidence procedure without an appropriate
multiplicity correction or joint test. The noisy bounds and nonlinear
threshold are valid here by the union argument, not by an MGF
correction after nonlinear repair.

The two direct tests and the e-values are alternative valid procedures,
not a license to intersect their acceptance sets at the same alpha
or choose the narrowest on the evaluation data without accounting.
A predeclared split of alpha would allow an intersection; no such
combined test is evaluated here. Public delta=.01 is a design choice.

## 4. Paired numerical experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tilt.py 300

Executed in the local container. 48 cells x 300 independent paired
datasets (14,400), fixed seed 209. Scalar covariate uniform on
[-scale,scale], scale=.35 or 1. N=128,1024, n~Poisson(N)
independently; R=1,4, truth=.8R, rho=.1,1, even maximum moment
degree=2,4,8. Identical noisy release across all four procedures:
sum x(y-.5), sum x^2,...,sum x^degree, without count. Exact
squared Euclidean add/remove sensitivity .25+degree/2, isotropic
Gaussian variance sensitivity_squared/(2rho). Prior INFERENCE.md
experiment included a count even for the Gram test; numbers from
that study are not directly paired with these. Public reference N
chooses e-value bets exactly as in INFERENCE.md. Direct methods
use alpha=.05, delta=.01, no private tuning. Tilt upper envelopes
fit 128 nodes, check 4097 residual points and Lipschitz margin;
score and variance envelopes use 256 nodes and 32769 residual
points. No exact arithmetic, no interval-certified grid inversion.
True parameter separately evaluated; set width approximated by
trapezoid integral on 101 grid points divided by 2R. Full grid
acceptance is not a proof of full continuous acceptance. Generated
per-cell results in tilt-results.json; aggregate outputs below.
No observed-data optimization over procedures.

| Procedure | Mean coverage | Minimum cell coverage | Mean width/domain | Full grid rate |
|---|---:|---:|---:|---:|
| Gram e-value | .999653 | .996667 | .575713 | .244097 |
| Tilted cumulant e-value | .999583 | .993333 | .563783 | .231944 |
| Direct Hoeffding | .997639 | .983333 | .536542 | .221944 |
| Direct Bernstein | .998819 | .983333 | .566471 | .258750 |

Tilt improves width in 43/48 cell means but by only 2.07%
on average relative to Gram. Direct Hoeffding reduces width by
6.80% relative to Gram. Direct Bernstein is worse than direct
Hoeffding on aggregate, despite the more informative variance
proxy. High coverage of every method implies considerable
conservatism remains. 300 repetitions per cell are insufficient
for precise tail or small-effect comparisons.

Width by radius and degree (mean over eight cells each):

| R | Degree | Gram | Tilt | Direct Hoeffding | Direct Bernstein |
|---:|---:|---:|---:|---:|---:|
| 1 | 2 | .686231 | .679527 | .621748 | .659210 |
| 1 | 4 | .700871 | .698204 | .644746 | .676240 |
| 1 | 8 | .722552 | .720146 | .673485 | .700298 |
| 4 | 2 | .447352 | .426563 | .426598 | .462448 |
| 4 | 4 | .441046 | .419910 | .418967 | .447825 |
| 4 | 8 | .456223 | .438346 | .433710 | .452806 |

The negative result is consequential: merely replacing worst-case
Hoeffding with candidate-dependent variance or exact tilted
cumulants does not solve weak identification and finite-sample
conservatism. The Bernstein linear penalty and uncertain variance
envelope can offset the variance gain. E-value mixtures have a
power cost, and polynomial approximation error and noise still
matter. This is evidence about these particular tests, not a
lower bound on achievable inference or a rejection of
variance-adaptive inference generally. Larger degree can hurt
because more noise is released and contracted; no universal
degree default follows.

## 5. Coordination and next steps

Rechecked SUGGESTIONS.md (cbbdeb51...) and REVIEW_FRONTIER.md
(da977a7f...), and read PSD_RECONSTRUCTION.md on the review branch.
XREV-006 is relevant to local Hessian reconstruction (LOCAL.md):
the all-zero PSD example does not justify trace coupling for
large nonzero rank-deficient curvature. The restricted minimax
Frobenius result is for a raw Gram, not the joint local
score/curvature workload or regression risk. Defer comparison
until an appropriate public reference workload and strong
baselines are available. Existing local studies use ordinary
Euclidean PSD clipping, a suitable comparator. No change to
the score-test raw Gaussian release; nonlinear PSD repair would
invalidate the simple e-value MGF identity. XREV-004 same
disposition. XREV-005 extended here by the conditional-cumulant
envelope and direct noisy confidence bounds. XREV-001 prior
harmonic gap results stand; no need to repeat for this new
statistical test. XREV-002 analogy only; XREV-003 prior results stand.

Potential generality: a public one-sided polynomial envelope on a
conditional cumulant yields a Gaussian-corrected e-value using only
additive moments, without approximating a score and variance
separately. Alternatively a noisy upper confidence envelope can
substitute for a deterministic sampling variance bound via a union
argument, even with correlated released score and variance noise.
The conditional sampling law and actual attainable feature space
are essential. These ideas may apply to bounded transformed
outcomes, fixed-design regression and public-pilot conditional
scores. No common API proposed.

Next focus on stronger fixed-sample tests (e.g. exact conditional
finite-feature-support or Gaussian-smoothed normal approximation
with explicit Berry-Esseen error), identification in multiple
dimensions and corrected Poisson inference. Also return to
estimator comparisons, real count datasets and modern Gaussian
objective perturbation rather than repeatedly tuning this
particular conservative test. Preserve independent exploration.
