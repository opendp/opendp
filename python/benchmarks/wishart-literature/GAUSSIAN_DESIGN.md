# Consolidated Gaussian moment design

Production uses existing Gaussian measurements, dimensionless regression
coordinates, and analytical precision improvements. No runtime optimizer
or new public inference API is introduced.

## Scalar precision refinements

Write a,b,c,e for the encoding weights of the Frobenius Gram, feature
sum, feature-response cross-product and response sum. Put A=a²,B=b²,C=c².
Amplifying feature trace by h adds A(h²-1)(u-v)²/d to replacement
squared sensitivity, with u,v the squared row norms. For d>=2 and
h²<=1+d(1+(B+C)/A), use

    u²+v²+(u-v)² <= 2
    u+v+(u-v)² <= 2.

The remaining inner-product maximization over [-1,1] is attainable by
unit rows. Convexity permits endpoint responses. Thus the prior sharp
replacement sensitivity is unchanged. For d=1 retain h=1.

For a private intercept count under addition adjacency, the original
squared sensitivity is A+B+C+e²+A (the last A is count precision).
Add an observation of the deficit N-E with precision K=A+B+C:
the squared norm is bounded by

    A*u²+(B+C)*u+K*(1-u)²+e²+A.

This convex function has the same maximum at u=0 and u=1. In orthonormal
trace/count coordinates (E/sqrt(d),N), in units of the original Gram
encoding, the information matrix becomes I+k² vv^T where k²=K/A and
v=(-sqrt(d),1). Its upper triangular factor is

    h²=1+d*k²
    mix=d*k²/h²
    F=[[h,-h*mix/sqrt(d)],[0,sqrt(1+k²/h²)]].

Encode by F and decode by F^-1 without adding a noise coordinate.
Both this change and fixed-size trace amplification contract the Gram
covariance in PSD order. Public count is removed from the query.
The original one-sided Gaussian spectral bound remains valid for the
contracted covariance: Gaussian comparison bounds the expected maximum
of the negative quadratic-form process; its Lipschitz constant cannot
increase. The matrix-series variance bound also contracts because
E||N x||² contracts for every x. These are ideal real-arithmetic
arguments. Normalizing units changes solver regularization relative to
the original unit-dependent estimator; no uniform prediction gain
is asserted.

## Correlated inference prototype

Run with NumPy, SciPy and threadpoolctl:

    python correlated_regression.py
    python validate_correlated.py

The prototype targets variable-size regression with intercept. The
query contains traceless Gram, feature sum, feature-response product,
response sum and scalar (E,N-E,N-Q), where Q is response energy.
Let A,B,C,D be the four independent block precisions and H the scalar
information matrix. With u=||x||² and v=y², the squared single-row norm is

    A(1-1/d)u²+B*u+C*u*v+D*v+z^T H z
    z=(u,1-u,1-v).

For PSD H it is separately convex in u and v, so its maximum occurs
at one of four corners. The sensitivity constraints are exact in real
arithmetic. In the strengthened normalized baseline, response deficit
can be released at response-sum precision D: at v=0 it replaces the
lost D term, and at v=1 it vanishes. Fixed-size correlated inference
is not implemented here.

The optimizer derives local Jacobians of predictions, slopes, intercept,
RSS/N and R² at independent public reference models, then minimizes
worst local risk relative to numerically estimated individual optima.
SLSQP searches four positive precisions and six scalar entries, with
precision floor 1e-5. Every design is checked and renormalized using
the corner constraints. These are numerical, not certified global
optima. All individual and aggregate optimizations reported success.

Evaluation draws noise in an orthonormal basis, reconstructs normal
equations and response energy, floors the Gram using a one-sided
Gaussian matrix-series bound for its actual covariance, and solves.
RSS/N and R² are clipped to feasible scalar ranges. This is a residual
variance estimate for the clipped model, not a confidence interval.

First experiment: d=2,4,8,16; 384 configurations; eight trials each;
9,216 paired estimator evaluations. Ratios compare configuration
trial-mean MSE to the strengthened normalized baseline with both
feature and response deficits, not unmodified OpenDP.

| Error | Diagonal scalar design | Optimized correlated |
|---|---:|---:|
| Prediction on empirical design | .9953 | .9587 |
| Slopes | .9780 | .9593 |
| Intercept | 1.3211 | 1.2128 |
| Residual variance | .8310 | .7258 |
| R² | .8175 | .7023 |

At d=8, estimated worst local regret falls from 2.749 to 2.010
(diagonal) and 1.636 (correlated). Finite-sample risks do not dominate
uniformly.

The optimizer suggests a simple rational design:

    (A,B,C,D)=(4,2,6,2)
    H=[[3,3,-3],[3,12,-5],[-3,-5,14]].

Normalize all weights by max(16,17-4/d), the exact maximum corner.
H is positive definite (leading principal minors 3,27,285).
No optimizer is needed at runtime.

Independent validation: d=2,4,8,16,32; n=256/4096; rho=.1,1,8;
two energy levels, three signal strengths, two spectra, two shifts.
720 configurations, four trials, 5,760 evaluations.

| Error | Median MSE ratio | 90th percentile |
|---|---:|---:|
| Prediction on empirical design | .9407 | 1.2243 |
| Slopes | .9247 | 1.1676 |
| Intercept | 1.3546 | 2.1981 |
| Residual variance | .6616 | 1.8940 |
| R² | .6057 | 1.8897 |

The rational design is promising for fit-quality and variance workloads,
but the intercept tradeoff rules out an unconditional replacement.
These are idealized synthetic evaluations, not compiled OpenDP runs.
Fixed-size inference calibration, interval coverage, real datasets,
coefficient-contrast workloads and certified numerical implementation
remain open. Keep the optimizer and prototype out of production.
