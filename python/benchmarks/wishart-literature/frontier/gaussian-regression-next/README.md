# Gaussian inference and multivariate regression study

Offline synthetic experiments. Requires NumPy, SciPy and threadpoolctl.
Run `python inference.py`, `python multivariate.py`, `python validate_multivariate.py`.
The other Python files are dependencies copied from the preceding research study.
No native OpenDP integration, private data, or certified numerical implementation.

## Multivariate regression

For ||x||,||y|| <= 1, release the quadratic statistics of (x,y,1),
with separate feature/response traceless Gram blocks, cross-product,
feature/response sums and scalar (E,N-E,N-Q). Here E and Q denote
feature and response energies. The block precisions are A,J,C,B,D.
With u=||x||²,v=||y||² and z=(u,1-u,1-v), exact squared add/remove
sensitivity is the maximum of the four corners of

    A(1-1/d)u²+J(1-1/q)v²+Cuv+Bu+Dv+z.T H z.

Separate convexity follows from positive semidefiniteness. No sampled
sensitivity constraints. This experiment uses d,q>=2 and private count.

The generic augmented Gram encoding has squared sensitivity 9 before
normalization. Adding 2(1-u) and 2(1-v) yields corner values 9,8,8,9;
thus both deficits give additional PSD information at unchanged sensitivity.
In the normalized information matrix the additional weights are 4/9 on
both deficits. A triangular factor could encode the three scalar coordinates
without sampling redundant noise; this simulation directly factors the
information matrix in orthonormal moment coordinates.

The numerical optimizer searches four-corner feasible information matrices
with positive precisions. It minimizes maximum local residual covariance and
trace risk relative to the deficit baseline, with a 5% upper bound on local
prediction and intercept risk for each public reference model. SLSQP success
is not a global optimality certificate. Candidate constraints are checked
and sensitivity normalized. The finite-sample evaluation uses one-sided
Gaussian matrix-series spectral bounds for the actual Gram covariance,
solves by flooring eigenvalues, and projects residual covariance onto the
PSD trace ball. All prediction comparisons are against nonprivate OLS
on the empirical design, not held-out prediction.

Training evaluation: d=2,8,16, q=2,4,8; 288 configurations, eight trials,
three strategies = 6,912 fits. Median per-configuration trial-mean MSE ratios
relative to generic augmented Gram, in order (prediction,intercept,residual
covariance,residual trace):

    deficits  [1.0003,1.0008,.9514,.7080]
    optimized [.8424,.9124,.7735,.4482]

A rounded candidate in arbitrary common precision units is

    (A,J,C,B,D)=(min(1,2/sqrt(q)),1.25,2.5,2/sqrt(q),2.25)
    H=[[1.5,1.25,-1.25],[1.25,5,-2],[-1.25,-2,8]]

Divide all entries by their maximum corner sensitivity. The matrix is SPD.
The formula is empirically chosen from the optimizer's patterns, not a
certified optimum, and does not inherit its local 5% risk constraint.

Independent evaluation: d=3,8,12, q=2,3,6; 648 configurations, four trials,
three strategies = 7,776 fits. Median MSE ratios versus generic Gram:

    deficits [0.9997,0.9989,.9569,.7212]
    simple   [.8474,.9159,.7781,.5121]

90th percentile simple ratios [1.1017,1.2282,.9990,1.6711]. Relative to
always including deficits, median simple ratios [.8587,.9255,.8157,.7698].
No uniform finite-sample dominance. Deficit covariance dominance is an
ideal Gaussian experiment result; the particular nonlinear solver need
not improve every risk. The two multivariate experiments total 14,688 fits.

## Coefficient inference

Fixed synthetic bounded feature design, independent Gaussian residuals,
unit-clipped responses, negligible clipping (zero clipped responses in
this simulation). d=2,8; n=128,512,2048; rho=.25,2; strong/weak designs.
24 configurations, 200 data/noise replicates, two Gaussian designs,
199 bootstrap draws each. 9,600 original fits and 1,910,400 bootstrap fits.
The two mechanisms are the earlier strengthened scalar baseline and
count-preserving correlated inference design. Neither is a new production
constructor. All intervals are marginal nominal 95%, not simultaneous.

Compare naive classical plug-in intervals, DP-aware delta intervals,
and a basic conditional Gaussian parametric bootstrap. Delta adds
J Cov(DP noise) J.T to the usual plug-in sampling covariance; the inverse
of the floored Gram is used as a local surrogate and derivatives of
clamping/flooring are omitted. Bootstrap samples conditional Gaussian
cross-products and independent chi-square RSS from the regularized Gram
and residual variance plug-in, adds fresh DP noise, and repeats fitting.
The regularized Gram is a surrogate, not necessarily a feasible design;
clipping and weak-identification effects are not correctly modeled in
general. This is not a replication of a published bootstrap theorem.

Average configuration-level coefficient coverage, baseline design:
classical .5430, delta .9470, basic bootstrap .9176. Minimum configuration
average .1422,.9283,.8606 respectively. Count-preserving correlation gave
nearly identical coefficient coverage. Median bootstrap/delta mean interval
width ratio .9270. With n=128, coverage .3472,.9401,.8933; n=2048,
.7163,.9490,.9392. These limited synthetic results favor the simple delta
method as a baseline, not as a proven finite-sample interval method.

Next: explicit clipping estimands, weak-identification confidence sets,
coverage for contrasts and variance components, stronger model stress tests,
and native integration. For bounded conditional-mean models one can obtain
conservative coverage by inverting score tests with the DP noise covariance
and a high-probability upper bound on the private sampling Gram; this is not
implemented here. No repository changes in this pass.
