# Bounded-count OP profiles and misspecification

2026-11-28. Research only; addition/removal, unit-ball features, fixed
public sum ridge lambda>0. Ideal exact Gaussian and optimization proofs.
No production numerical certification or novelty claim.

## 1. A two-endpoint profile for bounded-response GLMs

Let the row loss be B(t)-yt where t=x^T theta, 0<=B'(t)<=C,
0<=B''(t)<=beta and y in [0,C]. The gradient of a fixed row is
g=a*x with a in [-y,C-y], not necessarily fixed sign. The row
Hessian is PSD rank one. Follow PROFILE.md's change of variables
for D and D plus this row, with perturbation b or b' sampled
under the corresponding direction. The Gaussian norm difference
is a convex quadratic in a, so its upper bound is the maximum
of the expressions at the two endpoints. With q=C/sigma and
standard normal Z (projection of the sampled perturbation on x,
choose sign according to adjacency direction), those expressions
are bounded after maximizing over ||x||<=1 by

    max(0, q_- Z+q_-^2/2, -q_+ Z+q_+^2/2),
    q_-=y/sigma, q_+=(C-y)/sigma.

Indeed for each endpoint the same convexity in ||x|| shows that
the maximum over [0,1] occurs at 0 or 1. No independence of a
and the perturbation is assumed. The Jacobian log ratio costs at
most j=log(1+beta/lambda), by PSD addition and the determinant
lemma. The nonnegative upper bound on both directional privacy
losses is j plus the displayed maximum. At eps>=j, the
hockey-stick integrand at the maximum is at most the sum of
the two Gaussian hockey-stick integrands. Thus

    delta_OP(eps) <= max_y [
        delta_G(eps-j;y/sigma)+delta_G(eps-j;(C-y)/sigma)].

For integer clipped counts the maximum is finite. Define the
Gaussian profile at zero sensitivity to be zero for e>=0.
For e>0, derivative in q>0 of delta_G(e;q) is
phi(e/q-q/2) (differentiate the two normal CDF terms).
The second derivative is
phi(e/q-q/2)*(e/q-q/2)*(e/q^2+1/2), nonnegative for q^2<=2e.
Hence on [0,sqrt(2e)], delta_G(e;q) is convex, continuous and
zero at q=0. Convexity implies f(a)+f(b)<=f(a+b) for a,b>=0
with a+b in that interval. Taking e=eps-j gives

    delta_OP(eps) <= delta_G(eps-j;C/sigma),
    C^2/sigma^2 <= 2*(eps-j).

At larger q the two-endpoint sum remains a bound but the
convexity argument does not apply. This is not an all-orders
GDP or zCDP statement, and is not a replacement proof. It
generalizes the fixed-sign logistic theorem to sign-changing
derivatives with complementary extrema.

For capped Poisson or geometric mean, B'(t) tends to C as t
tends to infinity and B''(t) tends to zero. Take n identical
unit features u with y=C, add one row with y=0. The smaller
perturbed optimum along u solves lambda*t+n*(B'(t)-C)+b_u=0.
For every fixed b_u it tends to infinity since B'(t)<C at
finite t. Its new-row gradient tends to C*u and curvature
to zero. Dominated convergence of the forward hockey-stick
integrand under sampled b gives the Gaussian lower bound
delta_G(eps;C/sigma) on the worst exact OP profile, as in
PROFILE.md. This requires unbounded dataset size at fixed
lambda; it does not bound repaired or clipped outputs from
below. Thus in the convexity regime the upper/lower bracket
differs only by the Jacobian shift.

## 2. Tighter curvature and geometric correction

For capped Poisson mean m_C(mu), h_C(mu)=mu*Pr(Y<C).
Its derivative in mu is F(mu)-mu*p_{C-1}(mu), with F the
Poisson CDF at C-1. Divide by p_{C-1}>0 to obtain
sum_{i=0}^{C-1} (C-1)!/((C-1-i)! mu^i) - mu.
The sum is nonincreasing (strictly decreasing if C>1) and
mu strictly increases. There is exactly one root on (0,infty);
h_C tends to zero at both endpoints. The maximum beta_C
is therefore computable from a single scalar root, in ideal
arithmetic. Numerical values for C=1,2,5,10,20 are
.3678794412, .8399620947, 2.5435343541, 5.8313878769,
13.1305484063. The implementation uses ordinary CDFs and
root finding, not a certified upper enclosure.

For negative-binomial with known shape k, Y is Poisson(mu V)
conditional on V~Gamma(k,scale=1/k). The bounded clipped mean
is E_V[m_C(mu V)], monotone with derivative in t=log mu
E_V[h_C(mu V)] by dominated differentiation, bounded by beta_C
and by mu*E[V]=mu. In particular for geometric (k=1) with
p=mu/(1+mu), survival Pr(Y>=j)=p^j, so

    m_C(mu)=sum_{j=1}^C p^j,
    h_C(mu)=(1-p) sum_{j=1}^C j p^j.

Integrating this mean in t gives a convex quasi-likelihood
with unbiased unregularized conditional score under the
correct distribution, and the same global sensitivity C.
If the assumed shape or law is wrong, the clipped mean need
not match, even when the UNCAPPED conditional mean is
correct. The bias is the difference of the two capped means.
A known mean alone cannot generally identify the uncapped
parameter from a clipped response without distribution or
tail assumptions. No claim that the geometric alternative
is uniformly robust or that selecting the model privately
is free. Ridge can also produce substantial shrinkage.

## 3. Matched approximate-DP calibration

Use the same Gaussian GDP composition for local and gradient
comparators as PROFILE.md; for OP reserve 1% of both epsilon
and delta for approximate-minimizer repair (public tau=1e-5).
The two OP variants use the same beta_C Jacobian bound:
the two-endpoint profile above, or the half-normal envelope
from PROFILE.md. This isolates the sign refinement, not a
comparison against an artificially large curvature bound.
All eight tested calibrations meet the convexity condition.

Delta=1e-6, mean ridge .02; SD of objective perturbation of
the sum objective:

| N | cap | epsilon | Two-endpoint | Half-normal |
|---:|---:|---:|---:|---:|
| 256 | 2 | 1 | 9.96087 | 10.29903 |
| 256 | 2 | 3 | 3.26825 | 3.36194 |
| 256 | 5 | 1 | 34.71904 | 35.94800 |
| 256 | 5 | 3 | 8.89126 | 9.15006 |
| 2048 | 2 | 1 | 8.69834 | 8.98843 |
| 2048 | 2 | 3 | 3.13642 | 3.22564 |
| 2048 | 5 | 1 | 22.61207 | 23.37010 |
| 2048 | 5 | 3 | 7.93803 | 8.16436 |

The two-endpoint improvement is modest (~2.8-3.4% SD).
The larger absolute cost at large caps reflects score
sensitivity, not only curvature. Do not equate different
caps' statistical experiments.

## 4. Paired count experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python count_profile.py 6

Executed locally with NumPy 2.3.5, SciPy 1.17.0. 16 cells x
6 trials = 96 paired datasets, 48 Poisson and 48 geometric.
N=256,2048; cap=2,5; epsilon=1,3; delta=1e-6; d=3, R=3,
ridge=.02, true coefficient norm .9R, unit radial Gaussian
features, holdout size 512. Both laws have conditional mean
exp(x^T theta), geometric variance mu+mu^2. N public,
actual n=N in simulations, adjacency add/remove. Same capped
training counts for all private candidates; test counts raw.

Compare naive local clipped Poisson, corrected Poisson and
geometric local Newton (.25 pilot fraction, h=R/2 for
refinement), both corrected objectives with OP (two profiles)
and 60-step tail-averaged noisy gradients. Local uses separate
score and curvature sensitivities with the new beta_C bound,
conditional on the private pilot; not an optimized joint
or fixed-marginal extension release. Shared standard normal
draws for paired local/OP alternatives; within each mechanism
the second stage or repair noise is independent of first
stage. The methods are alternatives, not jointly released.
Uncapped nonprivate mean-model oracle and two corrected
nonprivate unconstrained-then-clip oracles are included.
OP root solver uses damped Newton on gradient norm, requires
sum gradient residual <=1e-5, then independent Gaussian
repair and public radial clipping. All 384 private solves
met the floating-point residual criterion (max 9.987316e-6).
Finite-range saturation in the Poisson CDF evaluation for
t>50 avoids overflow; it is a numerical approximation, not
a certified residual guarantee. Failure behavior is not
privacy-accounted, nor is uniform solver termination proved.
Curvature and mean derivative checks passed on 1001 points
for each of five caps and both count laws. Roots, CDFs and
Gaussian samplers lack certified arithmetic. The benchmark
does not compare global polynomial releases, exact censored
likelihood, fitted dispersion, or real count data.

Median over four configuration means of squared coefficient
distance to the true parameter, not per-coordinate MSE:

| True law | Cap | Clip rate | Uncapped oracle | Naive local | Poisson local | Poisson OP | Geometric local | Geometric OP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Poisson | 2 | .27474 | .01410 | 2.55777 | .65524 | .63050 | .09499 | .07475 |
| Poisson | 5 | .12502 | .01695 | 1.00686 | .35745 | .12186 | .16236 | .14921 |
| Geometric | 2 | .22640 | .06953 | 3.19092 | 1.66489 | 1.58597 | .50433 | .46609 |
| Geometric | 5 | .10695 | .09043 | 1.22244 | .92052 | .82380 | .21715 | .16976 |

Matched-law OP beats matched-law local in 13/16 cells and
matched-law GD60 in 12/16 cells. In geometric data, geometric
OP beats Poisson OP in all 8 cells; in Poisson data the
Poisson OP wins only 4/8. This is not a contradiction of
the population unregularized score theorem: the estimators
include fixed ridge, finite-sample variation and privacy noise.
In particular for Poisson C=2 the corrected Poisson oracle
median error is .51571 while misspecified geometric oracle is
.05827; the misspecification appears to counteract shrinkage.
Do not interpret this as proof that geometric correction
is statistically superior. Vary ridge and sample size to
separate these effects.

Matched-law GD60 median errors for (Poisson C2, Poisson C5,
geometric C2, geometric C5): .52288, .14807, .49299, .25246.
Matched-law corrected oracle errors: .51571, .07557, .44626,
.16744. Median holdout losses (uncapped Poisson mean loss
without log factorial) for matched-law OP: -.60002,-.69799,
-.69826,-.68956; for naive local: -.06135,-.54342,.04542,-.38050.
These are aggregate exploratory results, six replicates per
cell, no uncertainty intervals or claims of universal ranking.
Full per-cell output regenerates in count-profile-results.json.

## 5. Coordination

Re-read SUGGESTIONS.md (21b7b840...) and REVIEW_FRONTIER.md
(388161b1...), plus LIBRARY_DESIGN.md and the independent
gaussian-information-extensions README. XREV-008/009/010
are addressed with concrete derivations and exchange notes
in LOCAL_EXTENSION.md; XREV-011 concerns structured/cluster
models and is not a direct per-row GLM requirement.
XREV-001–006 retain prior dispositions; XREV-007 accepted
and still deferred for a dedicated inference comparison.

Potential generality: the two-endpoint accountant depends on
complementary derivative bounds for a fixed observed row.
It applies to any convex bounded-response GLM objective with
that coefficient interval and rank-one row Hessians. Smooth
robust models with a symmetric derivative interval of fixed
width may have an analogous sum bound, but not necessarily
the endpoint-complement property at the same sensitivity.
The capped-mean correction also extends to fixed-shape
negative-binomial regression. Neither result justifies a
new public mechanism or an automatic modeling choice.

Next: realistic count data, ridge/dispersion sensitivity,
exact censored-likelihood and matched global polynomial
comparators, and identification-aware inference. Do not
reopen logistic accountant tuning without a new geometry
or privacy target. No other branches or PRs modified.
