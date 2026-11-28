# Individual addition/removal without a maximum group size

Research checkpoint, 2026-11-28. Realized group sizes and number of groups
are private and arbitrary finite nonnegative integers. The protected unit
adds/removes rows in at most L0 groups, at most L1 rows overall and Linf
per group. Other users' rows and keys do not change. Bound each z=(x,y)
by ||z||<=R (R²=2 for separate unit L2 feature and absolute target bounds).
The same bounded contribution domain must hold on both neighbors. No
maximum group size, truncation, public group membership or group counts
are required. Ideal Gaussian arithmetic, not a native mechanism.

## Exact finite-grid GLS query

For nonempty group g of size m, let Z have augmented rows (z,1), and
V=I+lambda*11^T for lambda>=0. Release the sum of Q_lambda=Z^T V^-1 Z
and the log determinant J_lambda=sum_g log(1+lambda*m) for a finite
public grid containing zero. The raw row count is Q_0[-1,-1]. The
negative twice profiled likelihood at a grid point is, up to constants,
Nrows*log(RSS_lambda/Nrows)+J_lambda; the fixed-effect normal equations
come from Q_lambda. This is exact sufficiency on the grid prior to
privacy noise, not exact optimization over continuous lambda.

Partition V for n old and r added rows. By the block inverse identity,
the increment of Q is E^T S^-1 E, where

    E = Z_added - c*1_r*mean(Z_old), c=lambda*n/(1+lambda*n),
    S = I_r + lambda/(1+lambda*n)*1_r*1_r^T.

For n=0 use c=0. This is PSD, and S^-1 <= I in PSD order. Its Frobenius
norm is bounded by the trace of E^T E, at most
r*(R²*(1+c)^2+(1-c)^2), using the augmented intercept coordinate.
This convex expression on c in [0,1] is bounded by
r*max(R²+1,4R²). For lambda=0 use r*(R²+1). For any lambda>0 the
4R²r branch is attained as a supremum by taking n to infinity with old
rows aligned and new rows antipodal. The previous pooled unnormalized
scatter bound is likewise at most 4R²r, with the same supremum, from
USER_ADDITION.md without maximizing over a finite M. For sums over
shared coordinates multiply the linear bound by T=min(L1,L0*Linf).
The full triple cannot improve that linear envelope by itself.

J_lambda increment per group is nonnegative and at most log(1+lambda*r),
attained by new group creation. With h=min(L0,T), q=floor(T/h), s=T mod h,
concavity gives the exact maximum (h-s)*log(1+lambda*q) +
s*log(1+lambda*(q+1)), taking zero if h=0. All grid coordinates share
this maximizing allocation; the L2 norm of these coordinate maxima is
an exact sensitivity for the J vector (assuming all group creations
are allowed). This uses the entire triple, not a product shortcut.
For R²=2 and Kgrid points including zero, the independent isotropic
svec Q-vector sensitivity is at most T*sqrt(9+64*(Kgrid-1)). The matrix
and logdet blocks use .9 and .1 of rho in the experiment. This is a
simple valid reference, not a covariance-optimized grid mechanism.

## Compressed size coordinates with an unbounded tail

Use public dyadic size knots k=1,2,...,K. K is an approximation scale,
NOT a bound on the input group sizes. Release four independent blocks:

1. pooled unnormalized within scatter W, sensitivity 4R²T;
2. raw augmented Gram Q_0, sensitivity (R²+1)T (includes exact pre-noise
   total row count and supplies the lambda=0 likelihood);
3. augmented group-mean Grams B_j, weighted by piecewise-linear size
   hats up to K, with all m>=K assigned to last knot, and encode by sqrt(k_j);
4. H=sum_g max(log(m_g/K),0).

Group creation contributes zero before addition. For H the per-group
increment is <=log(1+r/K), so its sensitivity upper envelope is the
balanced concave allocation above with lambda=1/K. It need not be
attainable when group sizes and integer constraints are considered.
For B use the PSD overlap and common-weight bounds in USER_ADDITION.md.
Let C=R²+1, D=2*sqrt(R²*(4R²+2)); for n>0 and weighted hats a,b before
and after addition the bound is

    min(C*sqrt(||a||²+||b||²), ||min(a,b)*D*r/(n+r)+C*abs(b-a)||_2).

The formula also holds for n=0 with a=0 and b the new weights. For
n>=K, the constant hats do not move, and the mean-change bound decreases
with n. Enumerate n=0..K (not a domain restriction) to obtain a global
bound b(r). Maximize sum b(r_g) under the complete triple using the
existing integer allocation recurrence. This permits arbitrary large
realized sizes and any finite public Linf. The experiment uses independent
noise budget shares .4,.15,.4,.05 for W,Q_0,B,H respectively. No optimized
joint sensitivity or budget split claimed.

For lambda>0 reconstruct the GLS matrix with weights
f_lambda(k)=k/(1+lambda*k), add W with zero intercept rows/columns,
and J=sum log(1+lambda*k)*B_j[-1,-1]+H. At lambda=0 use Q_0 and J=0.
For m<=K the prior finite-size interpolation bounds apply. For m>K,
the relative underestimate of f_lambda(m) by f_lambda(K) is bounded
by 1/(1+lambda*K). The excess logdet approximation over the true
logdet is log((lambda+1/K)/(lambda+1/m)), bounded by log(1+1/(lambda*K)).
These error bounds hold uniformly over unbounded sizes for each positive
lambda. For fixed positive lambda_min, choose K from the desired
accuracy, not observed sizes. For example to make relative tail weight
error <=epsilon, require K>=(1/epsilon-1)/lambda_min. No guarantee
uniform as lambda approaches zero; zero itself is exact. Error bounds
are on the pre-noise likelihood components, not fitted parameters.

An optional reciprocal tail splits the last hat between K and infinity,
with weights K/m and 1-K/m for m>K; both have multiplier sqrt(K). For
lambda*K>=1/4, interpolate f=1/(lambda+t) at t=1/K and 0, and interpolate
log(lambda+t) likewise, adding log(m) via the logtail correction. The
relative f overestimate is (t-a)*(b-t)/((lambda+a)*(lambda+b)) <=
1/(4*lambda*K*(1+lambda*K)), where a=0,b=1/K. This is smaller than the
constant-tail bound when lambda*K>=1/4. The logdet underestimate is at
most log(1+1/(lambda*K)). For smaller lambda*K collapse the two hats
back to the constant tail. This rule depends only on public lambda,K.
For n>=K the common weight norm <=sqrt(K), and the weighted hat movement
norm <=sqrt(2*K)*r/(K+r). Thus bound the remaining infinite range by
min(C*sqrt(2*K),sqrt(K)*r/(K+r)*(D+C*sqrt(2))), in addition to the
finite enumeration up to K. The extra hat adds noise and is optional.

## Experiment and limitations

Run python unbounded.py from this directory. NumPy and threadpoolctl;
reuses user_addition.allocate and unequal.err. Seed 77831; 96 public
configurations (128/512/2048 groups, d=2/8, rho=.25/2, tau=0/.15,
triples (1,1,1)/(2,8,4), two lognormal size distributions with median
8/32 and log sd 1.2), four paired replicates; 384 datasets, 2304 private
fits. Synthetic sizes rounded and capped at 1024 solely for memory and
runtime; all privacy calibration is independent of this cap. No actual
user IDs or contribution-preprocessing simulation. Grid zero plus 25
geometrically spaced positive ratios .002..128. Exact independent grid
baseline and five compressed candidates. Same clipped data, PSD
projection, spectral floor from pre-projection noise scale and profile
solver; no guarantee on postprojection tail or coverage. All nonprivate
oracles use the exact same grid, no privacy noise or noise-dependent
floor. Use the noisy raw Gram count (floored at 1); no projected knot
counts. Prediction is empirical-design coefficient perturbation, not
held-out or population risk. 480 sampled pairs (including group
creation, sizes around each knot, and sizes through 4096) check PSD
increments, sensitivity envelopes and approximation inequalities.
These checks corroborate the real-arithmetic proofs, not floating-point
certification.

Median per-configuration MSE ratios vs independent exact-grid release:

| Metric | Constant 32 | Constant 128 | Constant 512 | Reciprocal 128 | Reciprocal 512 |
|---|---:|---:|---:|---:|---:|
| Prediction | .3060 | .3800 | .3893 | .4531 | .4984 |
| Within variance | .2289 | .3841 | .4773 | .5998 | .4997 |
| Random-intercept variance | .1153 | .1140 | .1189 | .1374 | .1120 |
| Total variance | .2579 | .3418 | .5066 | .4783 | .5308 |

Constant 32 wins 83/84/67/73 of 96 configurations respectively. Its
p90 ratios are 1.15,1.25,24.83,3.34: especially at a boundary, small
reference MSE can make ratios unstable, and no uniform risk guarantee.
At tau=.15 the median ratios are .1846,.0927,.2767,.2875. The smaller
size-distribution subgroup has more mixed performance: .4136,.3037,
.7857,.4458. Reciprocal interpolation reduces approximation error in
some configurations but is usually not worth the additional noise.
Retain constant-tail as the simple candidate, not a universal default.
No cap does not imply uniformly small approximation error. The benchmark
is against an independently noised grid with conservative block bounds,
not an optimized covariance baseline. The exact-grid result is a
fallback if the approximation is unacceptable. Next improve shared
profile-query covariance, compare simple public allocations and grid
spacing, assess realistic contribution bounding and public grouped data,
and improve boundary-aware ML/REML reconstruction. No production changes.
