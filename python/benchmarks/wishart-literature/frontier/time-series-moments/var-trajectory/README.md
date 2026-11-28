# Vector autoregression and trajectory-level privacy

Research only. Compare two separate replacement adjacencies: a vector
event in one trajectory, or an entire trajectory among a fixed public
number n of trajectories. Each vector observation has L2 norm <=1;
all trajectories have common public length t. Ideal Gaussian noise.
The query is the sum of per-trajectory average complete-window Grams.
It does not model insertion/deletion of an event that shifts alignment.

## Vector-event replacement

Let p>=1, m=p+1, L=t-p, and S=m*p/2. For the complete-window
vector z=(x_current,x_lag1,...,x_lagp), consider the unnormalized
sum of outer products. If x is replaced by x', put r=||x-x'||<=2.
Each off-diagonal block changes by at most two outer products with
one factor x-x', hence its Frobenius change is <=2r. Each diagonal
block changes at most once by D=xx^T-x'x'^T. We have

    ||D||_F^2 = (r^2 ||x+x'||^2 + tr(D)^2)/2,
    ||x+x'||^2 <= 4-r^2,
    |tr(D)| <= r*(2-r).

For the trace bound put a=||x||, b=||x'||. If r<=1 use
|a-b|<=r and a+b<=2-|a-b|, and monotonicity of q*(2-q) on
[0,1]. If r>=1 use a+b>=r and |a-b|<=2-(a+b), and monotonicity
on [1,2].

The baseline half-Frobenius norm weights raw off-diagonal blocks
by 1 and diagonal blocks by 1/2. The enhanced squared norm is

    sum_(j<k) ||G_jk||_F^2
    + p sum_j ||G_jj||_F^2 + (3p/2) sum_j tr(G_jj)^2.

Its squared change is bounded by

    4*S*r^2 + S*r^2*(4-r^2) + 4*S*r^2*(2-r)^2 <= 16*S.

After the first two terms the remaining slack is S*(4-r^2)^2,
which dominates the last term since (2+r)>=2*r. An interior
sign flip in a constant unit-vector series saturates both
calibrations for t>=2p+1. Boundaries only remove terms.
Divide sensitivity by L for the implemented normalized query.
In an orthonormal symmetric basis, precision is p on diagonal
traceless coordinates, p+(3p/2)*d on diagonal trace coordinates,
and 1/2 on cross-block coordinates. Baseline precision is 1/2
everywhere. All Gaussian coordinate variances weakly decrease;
cross-block variances are unchanged. No claim of Pareto maximality
or improvement over the specialized scalar calibration.

## Trajectory replacement

Each normalized trajectory Gram A is PSD and has block energies
u_j=tr(A_jj) in [0,1]. Its trace is sum u_j<=m. For two such
contributions A,B, with energies u,v,

    ||A-B||_F^2 + m*||u-v||_2^2 <= 2*m^2.

Indeed tr(AB)>=0, so the first term is bounded by
(sum u)^2+(sum v)^2. Also (u_j-v_j)^2<=2-u_j-v_j, and
s^2+m*(m-s)<=m^2 for 0<=s<=m. This proves the claim.
The enhanced bound is sharp replacing a constant unit-vector
trajectory by a zero trajectory; both baseline and enhanced
bounds are sharp for d>=2 replacing constant orthogonal
unit-vector trajectories. Baseline unit Frobenius precision
is increased to 1+m*d on each normalized trace coordinate;
other coordinates are unchanged. No length factor in user
sensitivity, because each trajectory Gram is normalized by L.

For addition/removal, (A,sqrt(m)*(1-u)) has squared contribution
norm <=m^2 by the same argument. This is an analytical extension
only, not implemented or benchmarked. For unequal public lengths,
per-trajectory normalization retains the contribution bounds,
but a distinct length-weighted sampling proxy is required for
the inference below. The experiments assume fixed public count
and common length.

## Point estimation experiments

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q test_study.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --reps 16

NumPy 2.3.5, SciPy 1.17.0; five tests passed, covering basis and
covariance ordering, randomized and saturated sensitivity cases,
bounded simulation, score/proxy reconstruction and finite outputs.
Seed 723411; 108 configurations per adjacency, 16 paired replicates,
6,912 mechanism evaluations. d=2,4,8; VAR(1) with .4I or .85I,
VAR(2) with .5I and .25 times a cyclic rotation, rho=.25,2,
constant or predictable heterogeneous innovation amplitudes.
Independent uniform sphere directions and bounded amplitudes ensure
the unit ball and conditional mean model without clipping. Event:
one trajectory, t=256,1024,4096. Trajectory: n=32,128,512, t=32.
Compare equal privacy semantics within each adjacency, not across.
Both methods share data, Gaussian coordinates and conservative
spectral floor on the predictor Gram (one-sided Gaussian matrix
series bound via isotropic covariance domination, failure
probability .05, or .001*n if larger). Residual covariance is
the quadratic residual moment projected onto the PSD cone. The
nonprivate reference uses the original Gram with .001*n floor.
Forecast disagreement is against that reference on a held-out
synthetic design, not the prediction error against future outcomes.

Median per-configuration MSE ratios, enhanced/baseline:

| Adjacency | Gram | Block energy | Coefficients | Forecast disagreement | Residual covariance |
|---|---:|---:|---:|---:|---:|
| Event | .7013 | .0625 | 1.0000 | 1.0000 | .5476 |
| Trajectory | .9567 | .1111 | 1.0000 | 1.0000 | .9031 |

Event wins in all 108 configurations for Gram, energy and residual
covariance; trajectory wins 108,108,91 respectively. Coefficient
and forecast effects are negligible at this common floor, which
can dominate the noisy normal equations. Smaller covariance does
not imply smaller nonlinear estimation risk. No conclusions about
small differences from 16 replicates.

## Directional martingale inference

For public candidate VAR matrix B, lag vector a, response y,
public predictor direction u and unit response direction v, put
r=(u^T a)*v^T(y-B^T a). Under E[y|past]=B^T a, this is a
martingale difference with conditional range length 2*|u^T a|.
Conditional Hoeffding therefore gives

    E[exp(lambda*r-lambda^2*(u^T a)^2/2)|past]<=1.

Let A,C be the predictor Gram and predictor-response cross block,
normalized by L and summed over trajectories. The normalized
score and predictable range proxy are

    S = u^T (C-A B) v
    V = u^T A u / L.

The extra factor 1/L in V is essential (squared weight of each
score increment). Concatenate independent trajectories in a
deterministic order and iterate the conditional inequality.
Dependence across trajectories requires the conditional mean
restriction in the enlarged filtration. No independent-window
assumption within a trajectory is needed.

Both S,V are linear in G. For independent centered Gaussian
measurement noise, subtract half the variance of the whole noisy
exponent lambda*S-lambda^2*V/2, accounting for shared coordinates.
Average e-values over public bets and directions and reject
above 20 for >=95% fixed-horizon pointwise coverage. The
public-range comparator for VAR(1) uses V<=n/L for unit u and
otherwise identical bets. Neither is a general HAC guarantee.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python inference.py --reps 128

Seed 55542; d=2,p=1, public one-parameter submodel B=beta*I
(beta=.2,.5,.85). Not a general joint matrix region or a
projection with unknown nuisance coefficients. Four directions
(basis vectors and normalized pair sums/differences), five public
scale hypotheses and both signs. 72 configurations, 128 paired
replicates (9,216 data/privacy-budget replicates, 18,432 releases
across encodings, 36,864 test evaluations). Same size, rho and
innovation families. Pointwise coverage at the true coefficient;
widths are descriptive grid hulls on 191 public points in
[-.95,.95], not certified continuous inversion.

Median configuration median hull widths:

| Adjacency | Size | Baseline public | Baseline predictable | Enhanced predictable |
|---|---:|---:|---:|---:|
| Event | 256 | 1.900 | 1.565 | 1.508 |
| Event | 1024 | 1.900 | .715 | .725 |
| Event | 4096 | 1.490 | .375 | .370 |
| Trajectory | 32 | 1.900 | 1.900 | 1.900 |
| Trajectory | 128 | 1.738 | 1.010 | .990 |
| Trajectory | 512 | .773 | .325 | .315 |

Mean observed coverage .9998,.9988,.9990; minimum
.9922,.9844,.9844, respectively. No empty grids. The range-adaptive
test rather than moment amplification is the consequential gain.
Coverage remains conservative. No production implementation.

Both scripts regenerate results.json and inference-results.json
(not checked in). The explicit dense basis is a reference
implementation, not intended to scale to large dimensions.

## Decision

Retain the analytical covariance improvements but do not promise
uniform prediction or inference improvements. The normalized lag
Gram and predictable tests generalize to vector and fixed-length
trajectory privacy without quartics. Next investigate unequal
lengths with correctly weighted proxies, variable group count,
and models with unknown nuisance coefficients or observational
data. General serial-score dependence, numeric certification
and API integration remain open.
