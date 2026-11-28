# Compact multivariate cluster score moments

Research only. Fixed public number n of independent protected clusters,
replacement of one entire cluster, through-origin regression with
d>=2 predictors and joint bound ||x||^2+y^2<=1 per observation.
Arbitrary within-cluster dependence is allowed. All mechanisms and
e-tests use ideal real arithmetic and independent Gaussian noise.
No claim of production numerical certification.

## Why the scalar free-moment result does not automatically generalize

Each cluster contributes its normalized augmented Gram M, a PSD
(d+1)-by-(d+1) matrix with trace<=1. Constant clusters attain any
unit rank-one projector P. The full Frobenius Gram has exact
squared replacement sensitivity 2 (unnormalized sum), attained
by orthogonal unit rank-one projectors P,Q. Suppose an additive
auxiliary statistic f(M) is appended with positive independent
Euclidean precision, preserving the original Frobenius sensitivity.
Every saturated pair must satisfy f(P)=f(Q). In dimension >=3
any two rank-one projectors have a common orthogonal unit rank-one
projector, so f must be constant on all unit rank-one projectors.
Consequently the augmented release cannot recover arbitrary
cluster score second moments: for instance the two equal-size
collections with projectors onto e_i,e_y versus onto
(e_i+e_y)/sqrt(2),(e_i-e_y)/sqrt(2) have identical mean Gram and
identical auxiliary aggregate, but at beta=0 their mean squared
i-th scores are respectively 0 and 1/4. This obstruction is
specifically for an append-only independently weighted query
preserving the complete Frobenius Gram calibration. It does not
exclude other Gram information geometries, correlated queries,
weaker workloads, or different public contribution bounds.

## Full and compact score-moment mechanisms

Write k=d+1, m=k*(k+1)/2 and w=svec(M), with symmetric
Frobenius-isometric encoding. Define the average full second
moment F=mean(w*w^T) over clusters. Each contribution is PSD with
trace ||M||_F^2<=1. A direct compact alternative is the block
diagonal matrix of the d predictor row outer products:

    C_i=mean((M e_i)(M e_i)^T), i=1,...,d.

Their combined trace <=||M||_F^2<=1. Both queries thus have
squared Frobenius sensitivity 2, and adding the squared change
of their total trace does not increase it. Orthogonal constant
clusters supported on distinct predictor axes saturate the bounds.
For n public clusters divide sensitivity by n. Split rho by a
public fixed fraction a=.75 for the mean Gram and 1-a for the
second moment. Mean Gaussian variance is 1/(a*rho*n^2)
per svec coordinate. The raw second-moment Gaussian covariance
is (I+t*t^T)^(-1)/((1-a)*rho*n^2), where t is the trace
coefficient vector (one at every diagonal coordinate, zero
elsewhere). This exploits the same trace slack as preceding
studies. The Gram-only comparator spends all rho on the mean.

The direct compact encoding is not the best implementation:
it duplicates some entries, and treating raw row coordinates
as Frobenius-isometric loses the scaling of symmetric off-diagonal
Gram entries.

## Exact workload projection (preferred)

For coordinate score r_i(beta)=e_i^T M v with v=(-beta,1),
let s_i=svec((e_i v^T+v e_i^T)/2). Then r_i=s_i^T w,
and mean squared score Q_i=s_i^T F s_i.
Each s_i is supported on the k entries of w belonging to
predictor row i. Thus in svec(F), retain precisely the union
of upper triangular products within each such support, together
with every diagonal (including the response-only squared
coordinate). Denote the orthogonal coordinate projection P.
This requires

    d*m - d*(d-1)/2 + 1

coordinates, instead of m*(m+1)/2. Each pair of predictor rows
shares one symmetric Gram coordinate, and no coordinate is
shared by three rows; the response-only diagonal completes
the trace. All candidate-dependent coordinate score squares
are exactly reconstructed. Since the full trace t is retained,
projection of the covariance

    sigma^2*(I+t*t^T)^(-1)

equals sigma^2*(I+(P t)*(P t)^T)^(-1) on the retained
coordinate space. The projected query with trace amplification
has the same sensitivity bound (exact by the same orthogonal
predictor clusters) and samples this marginal directly. It
therefore has EXACTLY the same joint law of noisy coordinate
scores and squared scores, for every candidate simultaneously,
as the full fourth-order release at the same budget split.
This is a distributional equivalence for the selected workload,
not a claim about arbitrary dense score directions or the
full sandwich covariance. In particular cross-coordinate
score products may require omitted entries.

| d | Full second moment | Projected second moment |
|---:|---:|---:|
| 2 | 21 | 12 |
| 4 | 120 | 55 |
| 8 | 1035 | 333 |
| 16 | 11781 | 2329 |
| 32 | 157641 | 17457 |

projected.py constructs the support union without enumerating
the full fourth-order matrix, computes its moments in batches
of coordinates, and gives the score-square coefficient vectors
and Gaussian transform. Its reference inference helpers do
not attempt high-dimensional confidence-region projection.
The full benchmark intentionally materializes the full moment
as a comparator. No timing or peak memory superiority measured.

## Finite-sample tests and Gram-only alternatives

At the true beta assume each independent cluster's mean score
has expectation zero. The spectral extrema of
(e_i v^T+v e_i^T)/2 are (-beta_i +/- ||v||)/2; since M is PSD
with trace<=1, these are sharp score bounds. For sign s, let
R=(||v||+s*beta_i)/2. For 0<l<1/R, lambda=s*l,
c=(-log(1-l*R)-l*R)/R^2, the self-normalized e-test uses
exp(n*(lambda*S_i-c*Q_i)), where S_i is the average score.
Its null expectation is <=1 by the preceding scalar argument.
Subtract half the variance of the full noisy exponent to
correct the independent Gaussian moment noise. Mixtures over
coordinate, sign and six public scale hypotheses retain the
e-value guarantee. Inverting at 20 gives >=95% pointwise
coverage of the vector parameter under the stated model.

A stronger Gram-only comparator than a public Hoeffding range
uses the deterministic PSD Cauchy-Schwarz bound

    r_i(beta)^2 <= M_ii * v^T M v <= M_ii * ||v||^2.

Thus Q_i can be upper bounded by ||v||^2 times the corresponding
mean predictor energy. Replacing Q_i by this upper bound in
the noiseless exponent preserves the e-value inequality;
correct the entire affine Gaussian exponent using its actual
covariance, including correlation between score and proxy.
No second-moment release is needed. This is valid even when
the noisy proxy is negative, because the Gaussian correction
is applied before any clipping. The simpler public-range
Hoeffding comparator uses score range length ||v||, and also
accounts for score privacy variance. Neither comparator
requires a within-cluster martingale assumption.

## Reproduce

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --reps 48

Six tests passed locally: exact score reconstruction, trace
calibration and saturation, Gaussian covariance and finite
e-test outputs, Gram-only upper proxy, projected sensitivity
and paired-noise equivalence through d=16. The latter compares
the full release and projection on the same Gaussian draws,
including the reconstructed score-square noise. These tests
support but do not replace the proofs.

Seed 91231. 72 configurations, 48 paired replicates, 3,456
dataset/privacy-budget replicates on 1,728 independent synthetic
datasets. d=2,4,8; n=128,512,2048; feature norm scales .3,.6;
stationary Markov sign persistence 0,.9; rho=.25,2. The true
beta=(.4,-.3,0,...), random bounded constant cluster feature,
32 observations per cluster, residual amplitude .4. The joint
row bound holds without clipping. Four inference evaluations
per replicate (two use the same Gram-only release; the full
and direct compact releases share the same mean Gram noise).
The workload projection is not an additional simulated
mechanism: it inherits the full-moment law exactly, verified
by paired reconstruction. This benchmark is not a comparison
to all existing robust methods, an optimized budget allocation,
or a strong identification-aware model family.

d=2: median across configurations of median first-coefficient
hull widths, projecting the accepted joint grid onto the first
coordinate (public unit ball, grid spacing .1):

| n | Range only | Gram upper proxy | Full / exact projection | Direct row blocks |
|---:|---:|---:|---:|---:|
| 128 | 1.80 | 1.80 | 1.70 | 1.80 |
| 512 | 1.70 | 1.50 | .65 | .75 |
| 2048 | 1.35 | .85 | .05 | .10 |

For d=4,8 only test fixed candidate vectors, not confidence
region projection. For all d report mean power across
configurations at n=2048 against the specified alternative
beta+(.4,0,...), leaving other coordinates fixed:

| d | Range only | Gram upper proxy | Full / exact projection | Direct row blocks |
|---:|---:|---:|---:|---:|
| 2 | 0 | .5000 | .9974 | .9948 |
| 4 | 0 | 0 | .7734 | .6745 |
| 8 | 0 | 0 | .5182 | .4661 |

These are simple-alternative rejection rates, not marginal
contrast power with arbitrary nuisance coefficients.
Minimum observed coverage across configurations is 1 for both
Gram-only comparators, .9583 for full (hence same law for
projection), .9792 for direct row blocks. Mean coverage across
each dimension is >=.9973 for all methods; conservative overall.
There were no empty d=2 grids. Coarse grid resolution means a
hull width of zero can reflect a single accepted grid point,
not an exact singleton confidence interval. The .05/.10
large-n medians should not be interpreted as certified
continuous interval widths. Direct row-block to full Gaussian
variance ratios for reconstructed Q_i at the true beta are
3.304,3.676,3.831 for d=2,4,8 respectively. The exact projected
mechanism eliminates this penalty. Script regenerates
results.json (not checked in).

## Decision

Use the exact projected workload rather than raw row-block
moments when coordinate squared-score inference justifies
additional expenditure; retain the PSD Gram upper proxy as a
cheap valid baseline. Do not claim free covariance on top of
the full Frobenius Gram. Remaining limitations: no continuous
nuisance projection beyond the small joint grid, no general
sandwich covariance, private count, intercept, or certified
numerics. Next investigate selected linear contrasts with
unknown nuisance coefficients (including continuous conservative
inversion or a two-stage DP preconditioner), and single-series
HAC when independent clusters are unavailable. Further
coordinate pruning should be motivated by a smaller specified
workload rather than another weight sweep.
