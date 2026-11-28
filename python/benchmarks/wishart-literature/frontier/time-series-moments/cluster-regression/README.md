# Fitted regression and cluster-robust inference from one release

Research only: scalar regression through the origin, fixed public
number n>=2 of independent protected trajectories, replacement of
one complete trajectory, public bound x_t^2+y_t^2<=1. Trajectories
may have arbitrary serial dependence. All privacy calculations
assume ideal real arithmetic and independent centered Gaussian noise.
This extends [HAC versus cluster covariance](../hac-cluster/README.md)
from fixed-parameter scores to fitted coefficients.

## Exact regression contribution geometry

For each trajectory define A=mean(x_t^2), C=mean(x_t*y_t).
By Cauchy-Schwarz, C^2<=A*(1-A). Therefore the reparameterization

    w = (2*A-1, 2*C)

lies in the unit disk. Every point on its boundary is attainable
by a constant trajectory with x=cos(theta/2), y=sin(theta/2).
This is sharper than independently bounding A and C. In particular,
the mean of (A,C) has exact replacement L2 sensitivity 1/n.

Apply the joint mean/second-moment construction in the preceding
HAC-cluster study to w:

    (w, svec(w*w^T)/sqrt(2), sqrt(3/2)*||w||^2).

Its squared replacement sensitivity is 4, the same as w alone,
attained at antipodal unit vectors. Release the average over n
clusters. Decode to raw coordinates M=(mean(w), mean(svec(w*w^T))).
The two mean coordinates have independent Gaussian variance
2/(rho*n^2), independent of the three second-moment noise
coordinates, whose covariance is

    4/(rho*n^2) * (I + 3*t*t^T)^(-1),  t=(1,0,1).

Here svec multiplies the off-diagonal coordinate by sqrt(2).
No need to sample the redundant trace coordinate. Consequently
Abar,Cbar have independent noise variance v=1/(2*rho*n^2), the
same as a direct mean-only Gaussian mechanism at the entire rho.
This is a one-shot mechanism, not a query of the raw data after
observing the private fit. The fixed-count/public-n assumption is
essential for this encoding and the subsequent affine decoding.

For any candidate beta the mean cluster score S and its mean
square Q are reconstructed from M using

    r_g(beta)=C_g-beta*A_g=(w_1-beta*w_0-beta)/2,
    S(beta)=mean(r_g(beta)), Q(beta)=mean(r_g(beta)^2).

In raw coordinate order (w_0,w_1,w_0^2,sqrt(2)*w_0*w_1,w_1^2),
S has coefficient vector (-beta/2,1/2,0,0,0) and offset -beta/2;
Q has coefficient vector
(beta^2/2,-beta/2,beta^2/4,-beta/(2*sqrt(2)),1/4)
and offset beta^2/4. This avoids releasing a high-dimensional
fourth-order tensor of individual observations. For general
multi-feature regression a full second moment of each cluster's
Gram statistics can still grow as O(d^4); no claim that the
scalar disk geometry or compactness immediately generalizes.

## Approximate sandwich inference

Fit beta_hat=Ctilde/Atilde, flooring Atilde at .01 and clipping
the fit to the public interval [-.95,.95]. These are estimation
heuristics, not justified inference transformations. In the
unregularized interior with nonsingular population bread, the
linearization of the noisy normal equation is

    beta_hat-beta ~= (S(beta)+eta_C-beta*eta_A)/E[A].

For independent clusters with E[r_g(beta)]=0, estimate the
sampling variance of the mean score by Qtilde(beta_hat)/(n-1).
Use the plug-in variance

    (max(0,Qtilde(beta_hat))/(n-1)+v*(1+beta_hat^2))/Atilde^2.

The added term is exactly the Gaussian score-noise variance at a
fixed beta; evaluating it and the score covariance at a noisy fit
is only an approximation. In particular the score-square estimate
evaluated at beta_hat is not unbiased in general, the random
denominator can be poorly conditioned, and the fit can hit the
floor/clip. The 1.96 standard-error intervals are diagnostic
Wald intervals, not valid finite-sample confidence guarantees.
Compare against the same joint release with the privacy variance
term omitted, a nonprivate fit, and a two-stage private fit.
The two-stage method splits rho equally between the mean release
and the score-square release conditional on the first private fit.
The exact range of r(beta)^2 is [0,Rmax^2] on the disk,
Rmax=(sqrt(1+beta^2)+abs(beta))/2, so its mean sensitivity is
Rmax^2/n. Sequential adaptive composition is valid even though
the fitted beta is data dependent. The mean-noise variance in
Abar,Cbar is then 1/(rho*n^2). No optimized split is claimed.

## Finite-sample score inversion

There is also a valid alternative which does not rely on the
private inverse, plug-in bread, asymptotics, or nonnegative noisy Q.
Require each independent cluster's mean score to have expectation
zero at the true beta; an unconditional population restriction
for identically distributed clusters suffices. No within-cluster
conditional mean or stationarity assumption is needed.
For a public candidate beta and sign s in {-1,+1}, the lower
bound on the signed score is -R_s, with

    R_s=(sqrt(1+beta^2)+s*beta)/2.

For public l in (0,1/R_s), put lambda=s*l and
k=(-log(1-l*R_s)-l*R_s)/R_s^2.
The pointwise inequality exp(lambda*r-k*r^2)<=1+lambda*r
and independence give E exp(n*(lambda*S-k*Q))<=1.
The noisy exponent is affine in M; subtract half its Gaussian
noise variance using the full covariance above. The resulting
e-value has expectation <=1. A uniform mixture of both signs
and six public scale hypotheses, with
l=min(.8/R_s,sqrt(2*log(20)/(n*h+Var(n*noisy S))))
and h in {1e-5,...,1}, is again an e-value.
Invert at threshold 20 for at least 95% coverage at the exact
true parameter, in ideal arithmetic, provided it is in the
public parameter range. No extra privacy budget or release of
individual cluster scores. This does not cover arbitrary
cross-cluster dependence, outcome-dependent contribution
normalization, or clipping that invalidates the score moment
restriction. Grid hulls below are descriptive and not certified
continuous confidence sets.

## Reproduce

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --reps 128

Three tests passed: disk containment and saturation, score and
covariance reconstruction, and numerical Gaussian MGF correction.
The test is a numerical check, not the proof. Seed 319842;
72 configurations, 128 replicates, 9,216 data/privacy-budget
replicates (4,608 independently simulated datasets, each at two
rho values). 18,432 private mechanism evaluations of joint and
two-stage releases, with paired data and standard noise.
n=64,256,1024; L=16,64; public synthetic feature scale .25 or .6;
residual sign persistence phi=0,.5,.9; rho=.25,2; true beta=.5.
Each cluster has a random constant bounded feature and stationary
Markov residual signs of amplitude .4. Hence x^2+y^2<=1 even
at extreme outcomes, and E[C-beta*A]=0 without a martingale
assumption within clusters. The score range in the privacy
calibration is the full public disk, not the smaller simulation
support. Coverage for e-tests is evaluated at the exact beta;
hulls use a 191-point grid on [-.95,.95]. Wald widths are not
truncated to that parameter interval, so width comparisons
against e-hulls are not strictly like-for-like.

Mean observed coverage and median configuration median interval
widths (nominal .95):

| n | Nonprivate coverage / width | Joint naive | Joint corrected | Split corrected | Joint e-test |
|---:|---:|---:|---:|---:|---:|
| 64 | .9492 / .2138 | .4118 / 0 | .9551 / .7981 | .9655 / 1.1123 | .9987 / 1.435 |
| 256 | .9512 / .1085 | .5768 / .0853 | .9489 / .2326 | .9489 / .3017 | .9984 / .5975 |
| 1024 | .9544 / .0544 | .7611 / .0488 | .9525 / .0798 | .9469 / .0920 | .9993 / .180 |

Across all configurations, mean coverage .9516,.5832,.9521,.9538,
.9988 respectively; minimum .9063,.1797,.8906,.8984,.9922.
The joint fit's median coefficient MSE ratio to the split fit
is .6325, with 71/72 configuration wins. This comparison does
not establish an optimal budget allocation: the split mechanism
could spend a larger fraction on the mean. Ignoring mean privacy
noise leads to severe undercoverage. Including it restores
near-nominal aggregate coverage but not uniform coverage.
The finite-sample e-test is very conservative, although valid
under the assumptions above; no empty grids in this sweep.
128 replicates/configuration limit precision of coverage estimates.
The script regenerates results.json (not checked in). All data
synthetic, no compiled OpenDP samplers or certified numerics.

## Decision

Keep the one-shot construction as a strong reference for scalar
cluster regression; it gives both point estimates and exact
candidate-dependent score moments without reducing mean accuracy.
The most significant remaining tasks are a compact generalization
to multiple regressors and nuisance-parameter inference, better
calibrated finite-sample tests, and single-series HAC for cases
without independent protected clusters. A production estimator
would also need a justified treatment of clipping, intercept,
regularization, variable count and numerical error. Avoid treating
a private plug-in sandwich as a confidence guarantee.
