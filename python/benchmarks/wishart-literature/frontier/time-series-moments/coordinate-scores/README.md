# Higher-order AR: coordinate score variances at unchanged sensitivity

Research only: bounded scalar events, public length n and lag order p>=1,
replacement of one event. No compiled OpenDP or certified numerics. This
extends the [AR(1) adaptive study](../adaptive/README.md), not the
zero-padded Toeplitz estimator: use complete causal windows z_t =
(X_t,...,X_(t-p)), t=p,...,n-1. The finite sample Gram is not Toeplitz.

## Query and exact sensitivity

Let m=p+1, S=p*m/2 (the number of unordered distinct column pairs).
Release the upper triangle of the complete-window Gram G with precision
1 per off-diagonal entry (raw products, not svec) and 8*S/m per diagonal.
For each predictor index i=1,...,p also release upper triangular entries

    H_i[j,k] = sum_t (z_t[i]^2-1)*z_t[j]*z_t[k],

with precision w=1/(24*(m+1)). The total number of additional coordinates
is p*m*(m+1)/2=S*(m+1). Some coordinates are redundant; this simple
prototype does not compress them. The joint squared weighted sensitivity
is 16*S, identical to the Gram alone, and sharp for n>=2p+1. Thus the
Gaussian variances of every Gram entry are unchanged by adding H. This
is a sufficient calibration, not a proof of maximum H precision or
Pareto maximality. It does not compare the complete-window Gram directly
to the smaller zero-extended Toeplitz query.

Proof: change one event x to x'. Write d=|x-x'|, k=2-d. For each
unordered distinct pair j,l let b_jl be the sum of absolute values of
its at most two affected partner observations (missing terms contribute
zero), and L_jl=2-b_jl. Then |delta G_jl|<=d*b_jl and
|delta G_jj|<=d*k. The Gram squared distance is at most

    d^2 * sum_(j<l) b_jl^2 + 8*S*d^2*k^2.

In H_i[j,l] the replaced observation can occupy position i, or a
distinct position among j,l. In position i the affected term is
(x^2-1)*x^r times other factors of magnitude <=1 for r=0,1,2.
Each of these three functions has change at most d*k: for r=0 use
|x+x'|<=k; for r=1 use
|x^2+x*x'+x'^2-1|<=k (substitute d and x+x'); for r=2 use
|x^2+x'^2-1|<=1. For a distinct position j the change is at most
2*d*(1-|partner_i|) <= 2*d*L_ij; when j=l count it twice, since
|x^2-x'^2|<=2*d. Define L_ii=0. Summing affected terms,

    |delta H_i[j,l]| <= d*(k+2*L_ij+2*L_il).

Square using Cauchy-Schwarz to obtain 3*d^2*(k^2+4*L_ij^2+4*L_il^2).
Each unordered distinct pair occurs at most 2*(m+1) times among all
the L terms (two possible choices of instrument, at most m+1 appearances
per instrument counting repeated indices twice). At precision w the
sum of weighted correction distances is bounded by

    (S/8)*d^2*k^2 + d^2*sum_(j<l) L_jl^2.

Now 4-b^2 >= (2-b)^2 for b in [0,2], and
4*(4-d^2)>=9*d^2*(2-d)^2 for d in [0,2] (the scalar
inequality proved in the AR(1) adaptive study). Subtract the resulting
bounds from 16*S to bound the entire query. A sign flip in an interior
all-ones windowed series changes every distinct Gram pair by 4 and
changes no diagonal or correction; this attains the claimed bound.

Use independent centered Gaussian coordinates with variance
16*S/(2*rho*precision). For short series the upper bound remains valid.

## Coordinate self-normalized scores

Under E[X_t | past]=beta^T (X_(t-1),...,X_(t-p)), let v=(1,-beta)
and r_ti=z_t[i]*(v^T z_t). Each r_ti is a martingale difference at
the true beta, with absolute bound R=1+||beta||_1. The sum and sum
of squares reconstruct linearly from the released moments:

    S_i = (G v)_i
    Q_i = v^T (G+H_i) v.

Use the exact Gaussian-corrected e-value from the scalar AR(1) study
for each coordinate, sign and bet. Average all these e-values with
public uniform weights; reject at >1/alpha. Dependence between score
coordinates is allowed. This provides a joint confidence region by
pointwise inversion, not marginal intervals obtained by holding an
unknown nuisance parameter fixed. It assumes a correctly specified
conditional mean, and is not general HAC inference. Dense directional
scores introduce fourth-order products of four distinct coordinates;
they are not covered by the free-coordinate proof above.

## Reproduce

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q test_study.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py

Python, NumPy 2.3.5 and SciPy 1.17.0; three tests passed. The script
generates results.json (not committed, regenerate locally).
48 configurations, 96 paired replicates each, 4,608 releases on
2,304 distinct synthetic paths, each evaluated at two rho values.
AR(2) coefficients (.2,.1), (.5,-.2), (.7,.2); lengths 256,1024,4096,8192;
rho=.25,2; constant or predictable state-dependent amplitude. Independent
Rademacher innovations have amplitude <=1-||beta||_1, so no outcome
clipping is needed. The public grid has 181 points, step .1 within
||beta||_1<=.95. The hull width along the first coefficient projects
the accepted joint grid (not a certified continuous projection).
Coverage is evaluated at the exact true coefficient. The comparator
uses coordinate-wise martingale Hoeffding plus exact Gaussian score
variance and a Bonferroni correction, on the same Gram release.

| n | Hoeffding whole grid | Adaptive whole grid | Hoeffding hull | Adaptive hull |
|---:|---:|---:|---:|---:|
| 256 | .833 | .802 | 1.80 | 1.80 |
| 1024 | .833 | .359 | 1.80 | 1.40 |
| 4096 | .500 | .262 | 1.70 | .65 |
| 8192 | .380 | .092 | 1.50 | .55 |

Whole-grid fractions are configuration averages; widths are medians of
configuration median first-coordinate hull widths. Minimum coverage
across configurations was 1.000 and .9896 respectively; no empty grids.
Both are conservative relative to nominal .95. This is evidence of
utility against a simple baseline, not a state-of-the-art comparison
or a general guarantee of shorter confidence sets.

## Next

Compress duplicate quartic corrections and improve their conservative
precision weights; compare stronger adaptive baselines and mixtures.
Generalize to vector trajectories with explicit norm bounds and
trajectory-level adjacency rather than treating coordinate changes as
event replacements. Avoid full fourth-order tensors or a public
inference API until justified by utility and numerical certification.
