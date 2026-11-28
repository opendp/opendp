# Gaussian model-derived workload design

Offline research only. Python 3, NumPy 2.3.5, SciPy 1.17.0, threadpoolctl.
Run `python study.py`, `python validate.py`, `python intercept.py` in this directory.
All data and reference workloads are synthetic, all noise is idealized Gaussian,
and the experiments do not execute native OpenDP. All experiments are fixed-size,
one protected row replacement, feature radius and response bound both one, and
regression includes an intercept. Baseline precision matches the current Gaussian
unit-radius strategy. Both baseline and alternatives use the same one-sided
Gaussian tail methodology (minimum of isotropic domination and a block bound);
thus this is not a bit-for-bit reproduction of OpenDP's solver floor. The floor
bounds the negative eigenvalue, not the absolute operator norm.

## Exact real-arithmetic sensitivity separation

Use precisions (A,B,C,D,T) for traceless symmetric Gram, x, xy, y and energy.
For d>=2 and responses bounded by one, convexity lets y and y' be signs.
By scaling both feature rows until one has norm one, the squared distance
cannot decrease (quadratic and linear feature blocks each have nonnegative
squared norm, and the response sum is unchanged). Put z=||x'|| in [0,1],
t=x·x', s=y*y', and w=B+s*C. Squared encoded distance is

    A*(1+z^4-2*t^2-(1-z^2)^2/d)
    + (B+C)*(1+z^2)-2*w*t+2*D*(1-s)+T*(1-z^2)^2.

At fixed z, t is the clipped value -w/(2*A) in [-z,z]. In the interior regime,
the objective is convex in z^2, hence the maximum is at z=1 or the clipping
boundary. In the collinear regime z<=min(1,abs(w)/(2*A)), the objective is

    M*(1-z^2)^2 + L*(1+z^2) + 2*abs(w)*z + 2*D*(1-s),
    M=A*(1-1/d)+T, L=B+C.

Check the endpoints and the real roots of
4*M*z^3+(2*L-4*M)*z+2*abs(w)=0 in this interval. This is exact in real
arithmetic, not a certified numerical bound. The optimizer uses sampled
linear constraints and adds separating constraints, then rescales at the
analytical maximum. d=1 requires a different exact oracle (collinearity).

## Optimization and validation

`study.py`: public reference designs, first-order quadratic loss from regression
prediction, slope norm and intercept; PCA projector, centered covariance,
trace, mean and reconstruction. Minimize maximum risk relative to individual
workload optima. Nine final minimax solves succeeded. Some individual SLSQP
status flags were unsuccessful, but independently computed feasible primal
and Cauchy-Schwarz dual bounds bracket every individual optimum to within
0.01% relative gap. The minimax optima themselves are numerical candidates,
not formally certified solutions. Independent test datasets use different
seeds, signal strengths, means and energies. 768 regression configurations,
96 PCA configurations, four trials, 25,728 solver/estimator evaluations.

`validate.py`: simple precisions A=C=2, B=D=1, T=2/d or 5+2/d, divided by
57/4. The latter uses free trace amplification; in the former the ordinary
isotropic Gram has no amplification. Equal-unit rows attain sensitivity²
57/4 (s=-1, t=1/4). For amplified weights collinear objectives are
14+2*z-11*z²+7*z⁴ on [0,1/4], and 10+6*z-11*z²+7*z⁴ on [0,3/4]; both are
bounded by 57/4 (replace z⁴ by endpoint²*z² and maximize the quadratic).
This gives a simple proof for d>=2 without numerical optimization. The
unamplified weights have the same sensitivity. 2,304 independent configurations,
four trials, 55,296 evaluations. Key result: median prediction MSE ratio .7991
without trace amplification, .7983 with it; little reason to include the
trace refinement for regression. Ratios compare trial means before aggregation.

`intercept.py`: additional 1,536 configurations, four trials, 43,008 evaluations.
The simple unamplified mechanism is unchanged; vary only the solver congruence
D=diag(1,...,1,gamma), or use the public-count Schur complement. Solve in scaled
coordinates with D G D and D c, rescale coefficients with D. This changes
regularization, not unregularized least squares or the privacy mechanism.
The public tail bound dominates svec covariance by its largest eigenvalue
in scaled coordinates, with an alternative 2x2 block bound; use the minimum
of valid deterministic bounds at identical failure probability. Gamma=1/sqrt(2)
has median prediction ratio .8269, 90th percentile 1.0153, wins 1311/1536,
median slope ratio .8532, median intercept ratio 1.0870 and 90th percentile
2.0826. No candidate uniformly dominates all losses. Public-count Schur
complement (including approximate bias correction after clipping) is less
compelling. Further testing with actual OpenDP and private-count adjacency,
other public feature scales, real data and coefficient inference is needed.

## Interpretation

PCA: free fixed-size private-mean trace amplification improves median centered
trace MSE by 20.7%, with virtually unchanged covariance and projector error.
Further model-minimax calibration harms mean and covariance accuracy; prefer
free amplification. The exact trace ceiling at B/A=1/2 is only slightly higher
than the simple proven bound; avoid cubic-root calibration at runtime.
Regression: consider the simple balanced calibration in dimensionless coordinates
for fixed public count. Prefer evaluation of prediction and coefficient losses
together rather than prediction-only optimization. All tests are idealized,
using four paired trials per configuration, so tail estimates are exploratory.
No production changes.
