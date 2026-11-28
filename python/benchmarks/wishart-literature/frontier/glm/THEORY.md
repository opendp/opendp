# Geometry and approximation notes

All statements concern ideal real arithmetic; independent Gaussian noises on
orthonormal tensor coordinates. Normalize ||x|| <= 1; other radii follow by
rescaling. Fixed-size replacement means one old row and one new row, not
distance one in OpenDP symmetric distance. Add/remove is explicitly identified
where used. These derivations are initial results, not claims of literature novelty.

## 1. Exact joint diameter

Let T_k(x)=x^{tensor k} in Sym^k(R^d) with inherited Frobenius inner product.
The isometric monomial coordinates are sqrt(k!/alpha!) x^alpha,
|alpha|=k. Dimension binom(d+k-1,k), norm ||x||^k, inner product (x dot y)^k.
For a direct sum of tensors with positive information weights w_k, define
S(x)=(sqrt(w_k) T_k(x))_k. Add/remove squared sensitivity = sum w_k.
For d>=2, the exact replacement squared sensitivity is

    D(w) = max_{-1<=c<=1} 2 sum_k w_k (1-c^k).

Proof: on the unit sphere this follows by inner products and all c are
attainable. For arbitrary ball points x,y, lift to unit vectors
(x,sqrt(1-||x||^2)), (y,sqrt(1-||y||^2)) in R^{d+1}. Projection onto the
first d coordinates in each tensor factor is contractive and recovers S(x)
and S(y). Hence the spherical maximum is an upper bound as well.
For d=1, this is still an upper bound but need not be sharp.

Release each unweighted moment sum with covariance D(w)/(2 rho w_k) I.
This is exactly rho-zCDP in worst case. Polynomial stationary points yield
a finite calibration problem; floating-point root finding is not certification.
The same geometry works for arbitrary positive weights across degrees, not
just logistic parity. It does not assume independent row norms across blocks.

## 2. Sharp logistic parity cone

For binary y, z=(2y-1)x fills the unit ball and
log(1+exp(-z dot theta)) = log(2 cosh(z dot theta/2)) - z dot theta/2.
Thus only T_1(z) and even T_k(x)=T_k(z) are needed for any even polynomial
approximation. With w_1>0 and positive even weights,

    D(w) = 4 w_1  iff  sum_even k*w_k <= w_1.

Proof: 1-c^k <= k(1+c) for even k (factor 1-(-c)^k or use the
tangent inequality for the convex even power). Therefore
2w_1(1-c)+2 sum w_k(1-c^k) <= 4w_1 under the stated condition.
The antipodal pair attains it. If the condition fails, the right derivative
of the diameter objective at c=-1 is positive; exact calibration increases.

Consequently the signed first-moment covariance can remain at the optimal
standalone isotropic value 2/rho I while even moments are added with finite
noise. This is a sharp *conditional* optimality statement for degree-diagonal
isotropic precision, not global optimality of the mechanism. It is impossible
to add positive information about odd powers while keeping that same
independent-block linear noise: antipodal differences saturate all odd blocks.
Correlated odd-degree encodings may exploit contractions and need separate analysis.

## 3. Deficits and saturation certificates

For add/remove, augment the joint tensor release by scalar radial deficits
F_j(x)=1-||x||^{2j}, with information weights a_j. Their sums encode
n - trace contractions of T_{2j}. They are new linear observations of count
and moment combinations, not exact values. The squared baseline sensitivity
is unchanged whenever sum_j j*a_j <= sum_k w_k: set r=||x||, use
(1-r^{2j})^2 <= j(1-r^2) and 1-r^{2k} >= 1-r^2.
The same proof permits bounded tensor-valued deficits
(1-r^{2j}) T_l(x), since the extra squared norm only decreases.
On fixed size data deficits are equivalent to additional trace measurements.

Replacement has a related slack even when the parity cone is saturated.
Write r=||x||, s=||y||, c=cos(x,y) (arbitrary if either is zero),
u=2-r-s. For even k,
||T_k(x)-T_k(y)||^2 = (r^k-s^k)^2+2(rs)^k(1-c^k)
 <= k*u + 2rs*k*(1+c)
because |r^k-s^k| <= min(1,k|r-s|) and |r-s|<=u.
The unused linear sensitivity is
4-||x-y||^2 = (2+r+s)u+2rs(1+c).
Under sum k*w_k<=w_1 this leaves at least w_1*u of weighted slack.
A scalar deficit difference squared is <= 2j*u. Thus
sum_j 2j*a_j <= w_1 is a sufficient free-deficit certificate (not claimed
sharp). For a tensor deficit (1-r^{2j})T_l, the difference norm is <=
min(2,2j*u) and squared norm <=4j*u, giving a joint sufficient allocation
sum_scalar 2j*a_j + sum_tensor 4j*a_j <= w_1.
Antipodal unit rows saturate the augmented release as before.

To relate to parent saturation results, let information P be feasible when
v^T P v <= 2rho for every adjacent difference v. If Q-P is PSD and Q feasible,
then each saturated v satisfies (Q-P)v=0. If those v span the whole statistic
space, P is covariance-maximal among feasible nonsingular designs (inversion
reverses Loewner order). If not, this is only a necessary condition for
improvement. Parity-cone antipodal witnesses span only first degree, which
explains the opportunity to add even-degree information. On the sphere,
contractions T_k -> T_{k-2} are exact, and symmetric tensors decompose into
traceless harmonic pieces of degrees k,k-2,... . Shared harmonics can be fused,
and radial deficits account for departure from the sphere. Determine optimal
precision in those small multiplicity blocks rather than redundant coordinates.

## 4. Approximation and dimensionality are different costs

For canonical GLM loss b(x dot theta)-y x dot theta, approximate b by p on
[-R,R]; release sum y*x plus feature tensors with nonzero coefficients.
If p is nonconstant polynomial of degree k, the k-th moment is required
for exact representation of its homogeneous top-degree term for all theta:
powers theta^{tensor k} span Sym^k by polarization. This is an obstruction
to exact linear compression of the universal workload, not a lower bound
against approximate, nonlinear, or data-dependent mechanisms. If features
are public, b-sum is public and only y*x needs protection: exact GLM
likelihood, no high-degree problem. Finite public feature support similarly
admits a histogram plus response moment; count-vector dimension replaces
tensor dimension. For logistic, signed degree one suffices for the label term;
Poisson requires public y in [0,Y] for a finite contribution bound.

Logistic b(t)=log(1+exp(t)) has complex singularities at odd multiples of
i*pi; polynomial approximation on bounded logits converges geometrically
for each fixed R. The Bernstein ellipse for t/R may have parameter
q < pi/R + sqrt(1+(pi/R)^2). Larger R requires higher degree. For exp(t)
(Poisson) a degree m Taylor error <= exp(R) R^{m+1}/(m+1)!; score error
requires approximating exp itself or bounding the derivative error. The
exponential scale makes large R problematic. Noncanonical links and
unbounded responses need independent analysis. Rational approximants
can be accurate at large R but generally do not have finite additive
tensor representations: sum_i P(t_i)/Q(t_i) is not a ratio of sums.
Feature maps approximating the kernel, a bounded public dictionary,
or quadrature on a private histogram may offer alternatives.

Suppose sup|b-p|<=eta0 and sup|b'-p'|<=eta1, and exact mean objective with
public ridge lambda is lambda-strongly convex on the public ball.
The unnoised approximate minimizer has parameter error <=2 sqrt(eta0/lambda)
by comparing objective gaps. If first-order conditions hold for approximate
solution, monotonicity and the two constrained variational inequalities
give <=eta1/lambda. A noisy approximate stationary point adds the supremum
of gradient noise / lambda to the latter bound (and optimization residual
if applicable). For a fixed polynomial degree, approximation error need
not vanish with n; this is a reason not to use a fixed degree at arbitrary
accuracy even when DP noise vanishes.

For independent isotropic degree-k moment noise variance sigma_k^2 per
orthonormal coordinate, at fixed theta of norm r the contraction has
variance sigma_k^2 r^{2k}, and its gradient squared norm expectation is

    sigma_k^2 k(d+k-1) r^{2k-2}.

Proof: differentiate theta^{tensor k}; choose theta=r e_1. The radial
derivative has squared norm k^2 r^{2k-2}; each of d-1 orthogonal
derivatives has squared norm k r^{2k-2}. This refutes the naive inference
that statistical score variance must grow as d^k just because storage does.
For p(t)=sum c_k t^k, gradient noise of the mean has expected squared norm
sum c_k^2 sigma_k^2 k(d+k-1) r^{2k-2}/n^2. This is pointwise, not an
adaptive-optimizer/uniform error bound; control a Gaussian process or use
separate pilot data. Full tensor storage and formation still scale as
binom(d+k-1,k) (and naive construction as n times this).

Within the score-preserving cone, fixing w_1=1 and minimizing this pointwise
gradient bound at r=R gives w_k proportional to
|c_k| R^{k-1} sqrt(k(d+k-1))/sqrt(k), normalized by sum k*w_k=1.
This is a simple analytic baseline (positive nonzero c_k only), not globally
workload optimal. Optimize D(w) times the same loss over all weights next.

For a public linear sketch A on moment coordinates, the sensitivity is
bounded by ||A|| times the original bound; a tighter rank-one diameter can
be much smaller. For contraction workload v, projecting to a subspace
P causes error <= ||(I-P)v|| times n (unit feature norm), plus Gaussian
variance in Pv. A data-derived basis requires private selection or
composition; cannot assume observed low rank is public. Sketching the
features themselves changes the regression model, unlike sketching the
tensor workload. Evaluate approximation, privacy and computational costs
separately.

## 5. A local alternative

Given private pilot theta0, evaluate exact score and Hessian at theta0.
Conditioning on pilot output, each is an ordinary bounded row statistic.
For logistic, replacement sensitivity <=2 for score and <=sqrt(2)/4
for Hessian (difference of two PSD rank-one matrices each of norm <=1/4).
Compose pilot and joint score/Hessian release, repair Hessian PSD and
add public ridge. Third derivative of logistic b has magnitude <=1/4,
so mean quadratic Taylor remainder on ||theta-theta0||<=h is <=h^3/24,
and score remainder <=h^2/8. For Poisson replace 1/4 by exp(R) on the
bounded domain. Local release reduces degree/representation cost but pays
pilot budget, localization error and potential curvature estimation error;
a trust region or damping may be necessary. This is a research candidate,
not equivalent to exact global likelihood.

## 6. Inference first principles

A noisy polynomial is not a likelihood for the released statistic. For
Bayesian inference model its sampling distribution and convolve with
the *actual joint noise*, following noise-aware GLM inference. For
frequentist score inversion, consider fixed candidate theta under the
well-specified logistic model conditional on bounded features. The exact
unregularized score sum has mean zero. Approximate b' with uniform error
eta1, yielding coordinate bias <=n eta1. At fixed candidate the approximate
score noise is Gaussian with covariance obtained by the linear contraction
of the released moments. For each coordinate use Hoeffding sampling
threshold sqrt(n log(4d/alpha)/2) (conditional Bernoulli ranges <=1),
plus Gaussian threshold sd_j sqrt(2 log(4d/alpha)), plus n eta1.
Union bound gives acceptance probability >=1-alpha at the true candidate;
invert these tests to obtain a conservative confidence set on the public
domain, without a normal approximation. Use unregularized score even
if fitting used ridge. This does not ensure small or connected confidence
sets, and assumes independent responses conditional on X, correct logistic
mean and true parameter in the domain. Sharper joint tests may exploit
released score covariance and identification, as in parent IV/GMM work.
No coverage experiment yet.
