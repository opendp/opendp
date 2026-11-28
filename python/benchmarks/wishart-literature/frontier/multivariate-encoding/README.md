# Compact multivariate Gaussian encoding

Checkpoint 2026-11-28. Research implementation and native adapter, not a
production constructor. Separately L2-bound each feature and response row;
all returned moments and regression coefficients are in normalized units.
An intercept is included. The full response Gram supports residual covariance
estimation. No statistical confidence intervals are claimed.

## Addition sensitivity and saturation for k bounded blocks

For z=(x_1,...,x_k,1) with squared energies u_i in [0,1], the Frobenius
Gram contribution has squared norm (1+sum u_i)^2. Add information from
sqrt(k+2)*(1-u_i) for every i and (u_i-u_j) for every i<j. The squared
query norm is convex in the energies. At a corner with j zero blocks,
its value is (k+1-j)^2+(k+2)*j+j*(k-j)=(k+1)^2. All corners attain this
value, so the sensitivity is exact. These saturated contributions span
the moment space: the all-zero corner gives count; single-block unit
vectors of either sign span first moments and rank-one Gram matrices;
two-block corners with sign flips span cross-products. Any PSD precision
increment that preserves the bound must annihilate all such contributions,
hence must be zero. This is Pareto maximality in covariance for this
complete query, not uniqueness or optimality for any downstream loss.

The k=2 contrast observation u-v fills the two remaining slack corners
in the prior complementary-deficit design. In orthonormal trace/count
coordinates (E/sqrt(d),Q/sqrt(q),n), let a=(sqrt(d),0,0), b=(0,sqrt(q),0),
c=(0,0,1). The scalar precision before normalization is
I+4(c-a)(c-a)^T+4(c-b)(c-b)^T+(a-b)(a-b)^T.
The other svec coordinates retain isotropic precision, and squared
sensitivity remains 9. This is a rank-one increment over the deficit
baseline; the practical incremental utility gain is small.

## Replacement

For fixed count, omit its deterministic coordinate. In feature/response
energy units, add K=4I, or K=4I+0.5*(1,-1)(1,-1)^T. In the orthonormal
trace coordinates multiply the energy increment by diag(sqrt(d),sqrt(q))
on both sides. The squared replacement query is bounded by
(1+u+v)^2+(1+u'+v')^2 + Delta^T K Delta where Delta=(u-u',v-v').
The negative squared inner product of the augmented rows is omitted.
Convexity and sixteen corner checks give the bound 18 for either K.
It is attained for unit feature/response rows with augmented inner product
zero, for d,q>=2 (for smaller dimensions it is still a valid upper bound).
This establishes no Pareto maximality for the replacement design.
The independent 4I design is a reasonable simpler fixed-size default.

## Efficient encoder and exact matrix-series variance

`encoding.py` uses a Householder reflection on each Gram diagonal to make
the first coordinate trace/sqrt(d) or trace/sqrt(q); all other diagonal
coordinates and sqrt(2)-scaled off-diagonals are traceless orthonormal
coordinates. Cross-products and first moments have their own multipliers.
The scalar factor is a Cholesky factor of the 2x2 or 3x3 information
matrix. The query has exactly one coordinate per nonpublic moment.
No dense full-query basis or precision matrix is constructed.

For Gaussian coordinate noise variance s², traceless feature-Gram
precision A and feature-sum precision B, let V=s² H_scalar^-1. The
matrix-series variance E[N_G²] is diagonal, with d identical entries
s²*((d+1)/2-1/d)/A+s²/B+V[0,0]/d and intercept entry
 d*s²/B+V[2,2] (omit the latter count term for public count).
Trace/count correlations do not enter this diagonal because their
matrix directions have disjoint supports. The matrix Gaussian tail
bound sqrt(2*max(diagonal)*log((d+1)/delta)) controls the negative
smallest eigenvalue. The implementation takes the minimum of this and
a Gaussian comparison/concentration bound using the largest covariance
eigenvalue in orthonormal augmented-Gram coordinates. The same tail
probability applies to both deterministic public bounds. In exact real
arithmetic this does not depend on observing private eigenvalues.

`native.py` wraps the encoder with existing OpenDP row clamps,
extrinsic transformation and isotropic Gaussian measurement. Input is a
joint dense matrix with a public feature/response column split; the
adapter returns normalized private moments and a public spectral floor.
It uses the actual calibrated multiplier, not the nominal unit-step scale.
It deliberately avoids changing the existing single-target sklearn API.
The adapter requires idealized-numerics, and does not establish certified
floating-point sensitivity. Native integration checks are provided but
were not executed locally because OpenDP is not installed in this runtime.

## Reproduction

In this directory, with PYTHONPATH=../gaussian-regression-next:../.., run
`python study.py` and `python public_data.py`. Uses the existing archived
multivariate data generator and rounded calibration formula. NumPy 2.3.5,
SciPy 1.17.0, threadpoolctl 3.6.0, Python 3.13.5; public-data benchmark
also uses plotnine 0.15.3. `python native.py` requires the OpenDP branch
and its compiled native bindings instead. No network is needed for either
simulation after installing dependencies. Results JSON retains all
configuration mean losses, not just ratios. Strategies are augmented,
deficits, contrast, and (private count only) the previous rounded candidate.

Study: 57 round-trip/variance checks, including scalar dimensions and the
external rounded design; 5,400 random neighbor checks plus exact corner
checks. 192 synthetic configurations, six paired trials each, 4,032
estimator evaluations. Dimensions d=2,8,16; q=2,5; n=128,1024; rho=.25,2;
weak versus well-conditioned and shifted versus unshifted features, both
adjacency regimes. All strategies use spectral flooring and the same
residual covariance PSD/trace projection. Prediction perturbation is
measured on the empirical design. Errors are relative to nonprivate OLS.
The reconstruction is a heuristic (in particular the count is floored
at d+2; all fixed n tested exceed that floor). Results are idealized.

Median error ratios of rounded candidate versus the strengthened
private-count contrast baseline (96 configurations): prediction .8736,
intercept .9104, residual covariance .8165, residual trace .7096.
The 90th percentiles are .9524, 1.0226, .9278, 1.0153. The candidate
improves 94/96, 82/96, 87/96 and 85/96 configurations respectively.
This is substantially stronger evidence than comparison to an unmodified
augmented Gram, but not a covariance dominance claim.
The incremental energy contrast over deficits has median residual trace
ratio .9950 (private count) and .9966 (fixed count); its nonlinear utility
benefit is small despite the addition saturation certificate.

## Observational data

Palmer Penguins: Horst AM, Hill AP, Gorman KB (2020), Palmer Archipelago
(Antarctica) penguin data, https://doi.org/10.5281/zenodo.3960218,
https://allisonhorst.github.io/palmerpenguins/ (CC0; collected by Dr Kristen
Gorman and Palmer Station LTER). Uses the packaged plotnine.data.penguins
snapshot: 333 complete observations. The outcomes are flipper length and
body mass, predicted using bill dimensions, optionally with species and sex
indicators. Public offsets/scales are written into the script; clipping is
rowwise. All missing-record filtering and data are public for benchmarking;
this is not a proposed private complete-case preprocessing pipeline.
Train sizes 128/256, rho=.25/2/8, two feature sets, public/private count:
24 configurations with 120 independently sampled splits and paired Gaussian
draws each, 10,080 estimator evaluations. Prediction perturbation is against
nonprivate OLS predictions on held-out rows; observed held-out MSE is also
reported. The loss is in normalized clipped response units. This is a
small repeated-split observational study, not 2,880 independent populations.

Private-count rounded candidate vs strengthened contrast baseline:

| Metric | Median MSE ratio | Improved configurations |
|---|---:|---:|
| Held-out prediction perturbation | .9085 | 11/12 |
| Observed held-out prediction MSE | .9923 | 11/12 |
| Intercept | .9158 | 12/12 |
| Residual covariance | .8990 | 12/12 |
| Residual trace | .9520 | 12/12 |

Fixed-size contrast versus generic augmented Gram: median residual
covariance ratio .8422, residual trace .6168. Prediction MSE .9995.
The rounded design is not available for fixed-count replacement: it
requires a separate sensitivity analysis. External dataset downloads
failed in this runtime; larger, independent public datasets remain a
validation priority. The present results do not justify a universal
change of default or an inference API.

## Resume

Native integration and production API review remain outstanding. The
research adapter should first be checked against the compiled library.
A production multioutput estimator needs aligned 2-D targets, public
response L2 bounds, sklearn coefficient/intercept shape conventions,
rowwise prediction width and explicit handling of Gaussian vs pure-DP
support. Preserve existing scalar regression semantics; avoid placing
all of this into the existing scalar-regression PR. No production code
changed in this checkpoint. Follow up on fixed-size mixed effects and
larger public multivariate datasets, rather than further tuning the
small energy-contrast improvement.
