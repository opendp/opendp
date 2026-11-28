# Local GLM likelihood release under addition/removal

Checkpoint 2026-11-28. Research only; all Gaussian privacy statements
are ideal arithmetic. Public normalizer N, unit feature ball, no intercept,
one add/remove event. No private count or actual-size normalization.

## Exact joint conditional sensitivity

For a canonical GLM with negative log-likelihood b(x^T theta)-y*x^T theta,
at a private pilot theta0 (condition on its output) a row contributes
g=(b'(t)-y)x and H=b''(t)xx^T, t=x^T theta0. Under independent
isotropic precisions w_g and w_H (Frobenius coordinates for H),
the squared weighted norm is

    w_g (b'(t)-y)^2 ||x||^2 + w_H b''(t)^2 ||x||^4.

At fixed t,y this increases with ||x||. If d>=2 and R0=||theta0||,
every t in [-R0,R0] can be attained at unit row norm (also if R0=0).
If y is in a public interval [0,Y] with attainable endpoints, the
maximum over y is at an endpoint by convexity. Thus the exact
addition sensitivity is the maximum over a single public scalar
t and the two response endpoints. For d=1 it remains an upper
bound. This reduction assumes no further restrictions on x,y.

For binary logistic, signed feature z=(2y-1)x, p=sigmoid(-z^T theta0),
g=-p*z and H=p*(1-p)*zz^T. Replacing p by 1-p preserves the
Hessian norm and increases the gradient norm when p<.5. Therefore

    D(w) = max_{.5<=p<=sigmoid(R0)}
            w_g*p^2 + w_H*p^2*(1-p)^2.

This is a quartic, calibrated by endpoints and real stationary
points. Standalone score sensitivity is sigmoid(R0), not the
global bound 1; standalone Hessian sensitivity is 1/4.
Under conditional composition these are public functions of the
pilot output, not private estimates of realized sensitivity.
For Poisson b(t)=exp(t) and response cap Y, the same joint norm
is w_g*(mu-y)^2+w_H*mu^2 at unit row norm. Convexity in mu=exp(t)
and y reduces calibration to the four combinations of mu in
{exp(-R0),exp(R0)} and y in {0,Y}. No Poisson fitting experiment
in this round. Unbounded responses require another strategy.

## Local workload allocation and approximation guarantee

The local quadratic score at displacement v from pilot is g+H*v.
With isotropic Frobenius-isometric symmetric-matrix noise, the
expected squared norm of matrix noise times v is (d+1)/2 times
||v||^2 times the coordinate variance. This follows by evaluating
at v proportional to the first coordinate vector: the diagonal
variance is sigma^2 and the d-1 off-diagonal variances sigma^2/2.
At public trust radius h, normalize D(w)=1 and minimize

    F(w) = A/w_g+B/w_H,
    A=d, B=(d+1)h^2/2.

The actual mean-score variance is F/(2*rho_local*N^2).
Only the ratio matters before normalization. Setting w_g=1,
w_H=exp(u), the unnormalized objective D(w)*(A+B/exp(u))
is convex in u: it is a maximum over p of expressions
A*p^2+B*p^2*(1-p)^2+A*p^2*(1-p)^2*exp(u)+B*p^2*exp(-u).
So this is a scalar convex minimization, not an empirical weight
sweep. The implementation searches a bounded public interval;
no global numeric optimality claim outside that interval.
The separately released, optimally allocated gradient and Hessian
have F_sep=(sqrt(A)*sigmoid(R0)+sqrt(B)/4)^2 by Cauchy-Schwarz.
The joint mechanism is at least as good in the ideal objective
(infimum over weights), since the maxima of the two blocks
need not coincide. Conditional calibration may improve both
mechanisms; compare against the conditional separate baseline.

The maximum |b'''| for logistic is 1/(6 sqrt(3)), as follows by
maximizing |p*(1-p)*(1-2p)| on [0,1]. For true normalized objective
F(theta)=sum loss_i(theta)/N+lambda||theta||^2/2, local Taylor
score remainder is bounded by n/N * |b'''|_max * ||v||^2/2.
With noisy score and PSD-projected noisy Hessian (add the public
ridge AFTER projection), define the local feasible set as the
intersection of the public parameter ball and trust ball. If
theta_star is the exact objective minimizer on this same set,
the exact minimizer theta_hat of the noisy local quadratic obeys

    ||theta_hat-theta_star|| <=
      (||noise_g||/N + h*||H_repaired-H||_op/N
       + (n/N)*|b'''|_max*h^2/2)/lambda.

Here H_repaired and H denote unnormalized data Hessians without
ridge. Use the two constrained first-order variational inequalities
and strong monotonicity of the exact objective; bound the score
difference uniformly on the feasible set. PSD projection cannot
increase the Frobenius error relative to the true PSD Hessian,
so the operator-norm term is at most the Frobenius norm of the
unprojected Hessian noise. That bound may be pessimistic.
If the unconstrained-in-trust-region nonprivate reference lies
outside the trust ball, add the distance between the two exact
constrained fits; no guarantee that the pilot is accurate enough
to avoid this localization bias. Approximate numerical minimizers
need a separate optimization-error term. Poisson uses exp(R)
for the third derivative over the public parameter domain.

## Stronger direct gradient baseline

Use conditional sensitivity sigmoid(||theta_t||) and a fixed
public normalizer N. For n<=N and lambda>0, the logistic normalized
ridge objective has Hessian eigenvalues in [lambda,L], L=lambda+.25.
The exact gradient map with step 1/L is a contraction by
q=1-lambda/L; projection onto the public ball is nonexpansive.
The constrained optimum is a fixed point. With conditionally
centered additive gradient noise and worst-case sensitivity
bounded by one, squared error recurrence is

    E||theta_{t+1}-theta*||^2 <=
      q^2 E||theta_t-theta*||^2 + d/(2 N^2 L^2 rho_t).

For T fixed steps, minimize the resulting weighted noise sum
under sum rho_t=rho: allocate rho_t proportional to q^(T-1-t)
by Cauchy-Schwarz. This is a simple public geometric schedule.
It optimizes this upper bound, not actual risk, and does not
use privacy amplification. For n>N the contraction proof does
not apply, though the privacy analysis still holds; alternatively
use a public upper bound on n in L. Compare also uniform privacy
division with tail-averaging of the last half of the iterates.
Neither is a state-of-the-art private optimization benchmark.

## Reproduce and interpret

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python local.py 8

Executed in the research runtime with NumPy 2.3.5 and SciPy
1.17.0. First runs 45 design checks with 450,000 random p
evaluations; maximum observed normalized sensitivity
1.0000000000000002 (floating-point roundoff). The largest
ratio of achieved F to a single sampled-witness Cauchy-Schwarz
lower bound was 1.046405. This is not a certified numeric bound.
An independent sampled-witness lower bound may be loose; no
further scalar tuning justified by these checks alone. The
analytic maximization, not the random check, calibrates noise.
Numerical root finding and Gaussian RNG are not certified.

Then 16 configurations (n=256,2048; d=3,8; R=1,4; rho=.1,1),
8 paired independent datasets each (128). Simulated actual
training size n=N is fixed by design but adjacency is add/remove;
every private mechanism divides by public N, not len(X).
No private size or fixed-size replacement accounting. Features
normal scaled by 1/sqrt(d) then radially clipped; true beta
norm .8R, correctly specified Bernoulli mean, holdout 512.
Public ridge .02 for all coefficients. Nonprivate reference
minimizes exact regularized objective on public ball.

Global quadratic and quartic Chebyshev approximations use
optimized independent degree weights (exact add/remove
D=sum weights; weights proportional to sqrt of pointwise
boundary score workload coefficients). Not the stronger
harmonic geometry; its add/remove counterpart remains a
separate experiment. Local pilot uses noisy degree-two Taylor
objective at zero, then exact score and Hessian at pilot with
remaining budget and optimized joint weights. PSD-repair Hessian,
solve trust-ball constrained quadratic. Test public pilot
fractions .25,.5 and trust radius h=.5R,R. Gradient-only
correction using the same pilot and remaining budget is included.
Gradient baselines 10,40 steps, geometric final iterate or
uniform tail average. No adaptive selection between candidates.
Each candidate has rho-zCDP under one add/remove in ideal
arithmetic. Paired Gaussian draws across polynomial/local
alternatives are for experimental variance reduction; the
candidate outputs are NOT jointly released as a rho mechanism.
Within each local mechanism the second-stage Gaussian draws are
independent of the pilot. Solvers check feasibility but do
not certify global optimality, notably for noisy polynomials.
No compiled OpenDP integration, real data, or Gaussian objective
perturbation yet.

## Recorded results

Ratio of optimized local pointwise score variance to separately
optimized conditional releases, across 9 configurations per
pilot radius (d=2,8,30; h=.25,1,3):

| R0 | min ratio | median ratio | max ratio |
|---:|---:|---:|---:|
| 0 | 1.0000 | 1.0000 | 1.0000 |
| .2 | .9893 | .9950 | .9985 |
| 1 | .8142 | .9147 | .9754 |
| 2 | .6629 | .8068 | .9445 |
| 4 | .5971 | .7453 | .9203 |

Median over configuration mean squared coefficient distances
to exact regularized reference (8 cell means at each R):

| Method | R=1 | R=4 |
|---|---:|---:|
| Global quadratic | .001981 | .175879 |
| Global quartic | .001726 | .014381 |
| GD10 geometric | .007300 | .057729 |
| GD10 tail average | .014267 | .114743 |
| GD40 geometric | .003142 | .007191 |
| GD40 tail average | .003755 | .005074 |
| Local pilot .25, h=.5R | .002911 | .005229 |
| Local pilot .25, h=R | .003248 | .005493 |
| Local pilot .5, h=.5R | .004303 | .007755 |
| Local pilot .5, h=R | .004819 | .008150 |
| Pilot + gradient .25 | .004779 | .021177 |
| Pilot + gradient .5 | .002701 | .020602 |

Local .25/.5R improves on global quartic in 2/8 cells at R=1
and 8/8 at R=4; GD40 tail average in 0/8 and 6/8 respectively.
At R=4, local .25/.5R reduces median coefficient distance to
reference by 63.6% vs global quartic, but GD40 tail average
is slightly better than local by this metric. Local requires
two passes of aggregated queries (pilot and refinement) vs
40 gradient queries. Pilot and refinement cost O(nd^2);
global quartic construction O(n*d^4) naively; iterative
gradients O(T*n*d). These are asymptotic descriptions, no
runtime comparison, and dense Hessian solve may be expensive.

Predictive utility is distinct. At R=4 median cell mean
held-out loss differences from exact reference: global quadratic
-.0078711, global quartic -.0020427, local .25/.5R +.0003438,
GD40 tail average +.0003849, GD40 geometric +.0000761. Median
squared distance to true generating beta: exact 2.244856,
global quadratic 1.430982, global quartic 2.129394, local
.25/.5R 2.262068, GD40 average 2.263529. At R=1 corresponding
true distances: .137175, .133536, .136957, .137574, .146245.
The global approximations can induce favorable shrinkage in
these settings. Do not claim improved population prediction
from better fidelity to exact regularized fits. Vary ridge,
signal and sampling regime before comparing utility more broadly.
Only eight replicates per cell; no confidence intervals,
no private hyperparameter search. Full per-cell output
regenerates in local-results.json.

## Coordination and next questions

Reviewed SUGGESTIONS.md (1611d7f...) and REVIEW_FRONTIER.md
(74e80a1...); unchanged. XREV-001 used previously for the
harmonic workload; single-witness scalar lower bound checked
here but not claimed tight. XREV-003 remains addressed in
REVIEW.md; this local design exploits complementary gradient/
curvature magnitudes, not necessarily free additional information.
XREV-002 remains an analogy, not directly applicable.

Potential generality: the one-dimensional exact conditional
score-curvature sensitivity for canonical GLMs uses only the
scalar prediction t and interval response endpoints. This may
also apply to smooth robust losses (optimize their actual
joint residual range), provided the per-row derivatives are
scalar multiples of x and xx^T. The projected-gradient
contraction schedule applies to other publicly strongly convex
smooth objectives with bounded per-row gradients. Neither is
a reason for other branches to abandon independent approaches.

Next: Poisson local release with clipping bias analysis, stronger
Gaussian OP and optimization comparison, public approximation
degree/trust selection, realistic data and ridge variation,
noise-aware inference. Addition/removal harmonic global
comparators remain open; the earlier replacement Pareto
amplification cannot simply be transferred. No generic public
GLM or local-quadratic API proposed.
