# Sharper Wishart regression spectral floor

The current normal-equation mechanism adds a scaled principal submatrix of
a Wishart difference. Write its noise as

    q W = q (AA^T - BB^T),

where A and B are independent standard Gaussian p-by-m matrices, p is the
solver Gram dimension (including intercept), and m = p+2. All bounds below
are in units of q, not the Laplace privacy scale 2q.

The existing bound at failure probability delta is

    (sqrt(m) + sqrt(p) + sqrt(2 log(4/delta)))^2.

The subtracted lower singular-value bound in the current implementation is
always zero for m=p+2 and 0<delta<1.

## 1. A joint Gaussian comparison bound

For a public r in [0,1), define

    F_r(A,B) = max_{||x||=1} (||A^T x|| - r ||B^T x||).

Apply Gordon's Gaussian comparison inequality to the max-min process
indexed by unit vectors x, u and v:

    X(x,u,v) = u^T A^T x - r v^T B^T x + sqrt(1+r^2) z,
    Y(x,u,v) = sqrt(1+r^2) g^T x + h^T u - r k^T v,

where z is standard normal, g has dimension p, h and k have dimension m,
and these auxiliary Gaussians are mutually independent and independent of
A and B. The max indices are (x,u) and the min index is v. The two processes
have equal variances; writing a=x^T x', b=u^T u', c=v^T v', their covariance
difference is

    Cov(X,X') - Cov(Y,Y') = (1-a) [(1-b) + r^2 (1-c)] >= 0.

It vanishes within each max group. Gordon's inequality (in max-min form)
therefore bounds the expected max-min of X from above by that of Y. The
added common centered scalar does not change the expected max-min, and the
comparison process separates:

    E F_r <= sqrt(1+r^2) E||g|| + E||h|| - r E||k||
          <= sqrt(1+r^2) sqrt(p) + sqrt(m) - r sqrt(m-1).

The lower bound on E||k|| follows from Gaussian Poincare (variance at most
one), and the upper bounds follow from Jensen. As a function of (A,B),
F_r is sqrt(1+r^2)-Lipschitz in Frobenius norm. Gaussian concentration gives
the upper bound

    F_r <= C = (sqrt(p)+t) sqrt(1+r^2) + sqrt(m) - r sqrt(m-1)

with failure probability at most exp(-t^2/2). For t=sqrt(2 log(2/delta)),
apply the same bound with A and B swapped and union bound the two events.

For any x of unit norm, put a=||A^T x|| and b=||B^T x||. On the event above,
a <= C+rb and hence

    a^2-b^2 <= (C+rb)^2-b^2 <= C^2/(1-r^2).

Taking both signs proves ||W||_op <= C^2/(1-r^2) with probability >=1-delta.

Choose r explicitly (no optimization loop):

    s = sqrt(p)+t
    r = sqrt(m-1)/(sqrt(m)+2*s)

This is a near-minimizer, always in [0,1). In fact the derivative of
(C/sqrt(1-r^2)) has numerator
2*s*r/sqrt(1+r^2)+sqrt(m)*r-sqrt(m-1), nonpositive up to the chosen r.
Thus the new bound is no larger than the r=0 bound (the standard one-sided
Wishart singular-value bound, with only two tails), and improves the
existing bound for all p>=1 and 0<delta<1.

For fixed delta as p tends to infinity, the bound divided by p converges to
(sqrt(10)+2)^2/8 = 3.33114, versus 4 for the old bound. No asymptotic
random-matrix result is needed for the finite-dimensional inequality.

Reference: [Gordon comparison and Gaussian concentration](https://elliotpaquette.github.io/high-dimensional-probability/lectures/12-gaussian-comparison.html).

## 2. Exact fourth moment for small dimensions

An independent bound is

    P(||W||_op > t) <= E tr(W^4)/t^4.

Use the equivalent representation W=UV^T+VU^T with independent standard
Gaussian p-by-m factors. Conditional on U, rotate into the eigenbasis of
UU^T. With eigenvalues lambda_i, W has independent centered Gaussian upper
triangle, entry variances v_ij=lambda_i+lambda_j for i!=j and
v_ii=4 lambda_i.

Wick's formula yields

    E[tr(W^4) | U] = 2 sum_i (sum_j v_ij)^2 + sum_ij v_ij^2.

Writing T=sum_i lambda_i and Q=sum_i lambda_i^2, this equals

    (2p^2+10p+20) Q + (6p+10) T^2.

The ordinary Gaussian Wishart moments are E Q=mp(m+p+1) and
E T^2=mp(mp+2) (the latter is a chi-square moment). Substitution gives

    E tr(W^4) = 2mp [p^3+6p^2+21p+20+2m(2p^2+5p+5)].

Taking the fourth root after division by delta gives a bound valid at the
same confidence. Both this bound and the comparison bound are deterministic
functions of public parameters; taking their minimum needs no union bound,
because the smaller bound is selected before sampling.

When the public intercept count is restored, retain the existing
2/sqrt(3) operator-norm correction for zeroing a diagonal entry. The bound
continues to apply to the matrix actually used by the solver. These are
utility bounds, not changes to the DP proof.

## 3. Paired local experiment

Run:

    python wishart_floor.py

Requires NumPy and threadpoolctl. It uses seeded, idealized Gaussian factors
and synthetic data, not certified sampling or OpenDP native bindings.
The script compares four floors while keeping the dataset, entire matrix
noise realization, spectral decomposition, coefficient scaling and
prediction oracle identical. Dimensions 1,2,4,8,16,32,64; n=256 or 2048;
epsilon=0.25,1,4; flat or decaying spectrum; known or unknown size;
intercept or no intercept. 336 configurations, 32 trials each, 43,008
solver evaluations. Empirical 95th percentiles use an independent public
bank of 4,096 draws per Gram dimension; they are diagnostic, not certified
tail bounds.

Unit-scale floors at delta=0.05, without intercept restoration:

| p | Old | Joint comparison | Min(comparison, fourth moment) | Empirical 95th |
|---:|---:|---:|---:|---:|
| 1 | 32.404 | 28.494 | 10.954 | 7.102 |
| 2 | 40.636 | 35.788 | 17.270 | 11.618 |
| 4 | 54.907 | 48.329 | 30.887 | 19.497 |
| 8 | 80.123 | 70.305 | 61.751 | 34.429 |
| 16 | 125.508 | 109.539 | 109.539 | 62.225 |
| 32 | 208.751 | 180.953 | 180.953 | 119.043 |
| 64 | 364.216 | 313.430 | 313.430 | 228.225 |

Ratios of trial-mean excess empirical prediction MSE to current floor,
aggregated across configurations:

| Floor | Median | 10th percentile | 90th percentile | Strict wins |
|---|---:|---:|---:|---:|
| Joint comparison | 0.9703 | 0.8673 | 1.0000 | 236/336 |
| Min(comparison, fourth moment) | 0.9660 | 0.6793 | 1.0000 | 232/336 |
| Empirical | 0.9533 | 0.6296 | 1.0551 | 191/336 |

Median ratios by feature dimension (not augmented Gram dimension):

| d | Joint comparison | Combined | Empirical |
|---:|---:|---:|---:|
| 1 | 1.0000 | 1.0000 | 1.0000 |
| 2 | 0.9796 | 0.8983 | 0.9066 |
| 4 | 0.9241 | 0.7977 | 0.7853 |
| 8 | 0.9411 | 0.9222 | 0.8938 |
| 16 | 0.9547 | 0.9547 | 0.9163 |
| 32 | 0.9703 | 0.9703 | 0.9425 |
| 64 | 0.9818 | 0.9818 | 0.9664 |

The joint comparison improves the median by 3.0%, the combined bound by
3.4%, and the empirical comparator by 4.7%. The fourth-moment bound is
especially helpful at d=2 and d=4, but the aggregate improvement is modest.
Lower floors are not uniformly better for prediction: the empirical floor
loses in some configurations despite being closer to the noise quantile.
These results isolate the effect of regularization; they do not compare
different mechanisms, and the MSE is measured relative to nonprivate OLS on
the training design, not on held-out data.

## Recommendation

Replace the current bound by the joint comparison, optionally taking the
minimum with the exact fourth moment for small dimensions. This adds only
constant-time public scalar arithmetic. Keep the existing intercept
restoration correction, privacy calibration, and solver. No production code
is changed on this benchmark branch. A native regression test run and review
of the floating-point utility-bound arithmetic remain necessary before
adopting the formula.
