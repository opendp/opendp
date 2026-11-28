# Sharper martingale inference from existing AR moments

Research only, no new private statistic or change in the compact-scores
measurement. All procedures are fixed-horizon ideal-arithmetic e-tests.
The assumption is E[X_t | past]=beta^T a_t for a_t the p bounded lag
coordinates, and |X_t|<=1. This is not general serial-score dependence.

## One-sided bounds and public bet sizes

For the coordinate score r_i=a_i(X_t-beta^T a), and a fixed sign s,
the exact worst negative value of s*r_i over the bounded box is

    R_i(s) = max_(0<=u<=1) [(1+sum_(j!=i)|beta_j|)*u+s*beta_i*u^2].

To attain this, choose a_i=u, X_t=-s and all other a_j=s*sign(beta_j).
The maximum is at u=1 unless the quadratic is concave with its vertex
in [0,1], in which case use that vertex. This improves the symmetric
radius 1+||beta||_1, in particular for the sign opposed to beta_i.
For lambda=s*l, 0<l<1/R_i(s), the inequality
exp(lambda*r-c*r^2)<=1+lambda*r holds with
c=(-log(1-l*R_i(s))-l*R_i(s))/R_i(s)^2. Only the lower bound on
s*r is needed: (t-log(1+t))/t^2 is decreasing for t>-1.
Conditional iteration and the previous exact Gaussian correction
therefore give a valid e-value at the true beta.

Use five public scale hypotheses h in {1e-4,1e-3,1e-2,.1,1}, with
l=min(.8/R_i(s),sqrt(2*log(20)/((n-p)*h+Var(noisy score)))).
These are heuristic bet locations for the nominal 95% test, not
estimates of the private sampling variance. They depend only on
public n, query covariance, and candidate beta. Average uniformly
over coordinates, signs and hypotheses as before.

## Predictable Gram-only comparator

For any public direction u, the score r=(u^T a)(X_t-beta^T a) has
conditional mean zero and conditional range length 2*|u^T a|.
Conditional Hoeffding gives

    E[exp(lambda*r-lambda^2*(u^T a)^2/2)|past] <= 1.

Thus sum S of scores and V=sum (u^T a)^2 suffice for an e-value
exp(lambda*S-lambda^2*V/2). Both are linear in G. This works for
arbitrary dense public directions without any fourth-order tensor.
After adding independent Gaussian measurement noise, subtract half
the variance of the entire noisy exponent (including the covariance
of S and V); its expectation is unchanged. This argument uses a
predictable range-based proxy, not actual predictable variance.

The experiment uses all coordinate directions and (e_i +/- e_j)/2
for i<j, both signs, and the same five public scale hypotheses
without a cap on lambda (Hoeffding allows any real lambda).
The mixture is uniform. A combined test averages this e-value
and the improved squared-score e-value, rather than taking their
maximum or choosing the better method from the private data.
All four methods in the benchmark are postprocessing of exactly
the same compact release; Gram-only inference can also be run on
the corresponding Gram marginal without releasing the corrections.

For each candidate beta, all choices are deterministic and public.
Under the model, each mixture has null expectation <=1. Inversion
at threshold 20 thus gives >=95% pointwise coverage of the full
parameter vector, before numerical approximation. Grid hulls are
only descriptive; no certified continuous projection is claimed.

## Reproduce

From this directory (uses the sibling compact-scores/study.py):

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q test_study.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --reps 128

NumPy 2.3.5, SciPy 1.17.0. Three tests passed, checking the sharp
one-sided radius and attainment, direct reconstruction of directional
scores and predictable proxies, and mixture arithmetic/finite outputs.
They do not prove coverage. The script writes results.json, not
committed; regenerate with seed 611882. The sweep has 48 configurations,
128 replicates, 6,144 releases on 3,072 distinct synthetic paths, each
evaluated at two rho values. Four procedures on each release (24,576
test evaluations, each involving a 181-point grid plus the exact
true parameter). Same data model and public parameter grid as
compact-scores, different seed. Median of configuration median
first-coordinate hull widths:

| n | Original | Sharper adaptive | Predictable Gram | Combined |
|---:|---:|---:|---:|---:|
| 256 | 1.80 | 1.80 | 1.80 | 1.80 |
| 1024 | 1.25 | 1.10 | 1.00 | 1.00 |
| 4096 | .60 | .55 | .60 | .55 |
| 8192 | .50 | .40 | .45 | .35 |

Mean configuration fraction accepting the entire grid:

| n | Original | Sharper adaptive | Predictable Gram | Combined |
|---:|---:|---:|---:|---:|
| 256 | .7624 | .6354 | .4850 | .4961 |
| 1024 | .3457 | .3171 | .2832 | .2969 |
| 4096 | .1921 | .1009 | .0553 | .0573 |
| 8192 | .0579 | .0195 | .0046 | .0065 |

Minimum observed coverage across configurations: .9922, .9844,
.9922, .9844. Mean coverage: .9998, .9972, .9995, .9977.
No empty grids. Still quite conservative; no claim of uniform
improvement. In small samples the Gram-only comparator is
competitive or stronger and avoids quartic releases. The combined
test is most promising at large n. Changing both bet grid and
one-sided radius prevents attributing the entire gain to either
in isolation. The same synthetic family guided the design, so an
independent seed is not independent model-family validation.

## Decision

Keep the Gram-only comparator as a strong baseline for future studies.
The dense directional bound and mixture correction are reusable
beyond AR, e.g. for conditionally mean-zero bounded regression scores.
Further inference tuning should justify gains against these methods;
next evaluate directional/conditional score variance under less
restricted innovation families, continuous projection, and vector
series or trajectory-level adjacency. No general HAC guarantee,
certified sampler or floating-point inference implementation.
