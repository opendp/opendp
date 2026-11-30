# Square-root-weight lattice moments: a faster exact accumulation path

2026-11-29. Follow-up to NUMERICAL_MOMENT_CONTRACT and XREV-032. Research only; no production changes, no native mechanism execution. This is an alternative to storing three integer factors for weighted monomials, not a change to a statistical model or its ideal sensitivity proof.

## 1. Coordination and source baseline

At start reviewed algebra head ad7f5b5ddd36beed898484a88bbfc0b74327b7b5, ASSIGNMENTS and CONNECTIONS through ALG-044. TASK-011 combined specification accepted, validation owns execution; TASK-007 active. ALG-042/043 projected pair factorization and same null space support reuse of ordinary pair state, not additional accumulators. No duplicate benchmark requested. Reviewer head 80af02561aa3cca15d652eafb85825015632f5c6, SUGGESTIONS through XREV-032. Staging main unchanged 5aece5a10c2ab4a5ca5691628f3f119376907280; previous inspected _moments/__init__.py, gaussian.py, _preprocess.py remain source reference. Native main source baseline 4549351bcd3a877412d8b6fdf41500372d241705 from preceding audit, not re-audited here. Random slopes head 58abecb3e45076e717862ee8e8d92e379734f6ad: INTEGER_NOISE_HANDOFF read; accepts final rounding and proves exact discrete Gaussian variance deficit bound and tail bound. Adopt, do not repeat noise-law study. For lattice integer scale t>=2, pre-saturation relative variance deficit is <= about 1.618e-32; for very small t not negligible. Actual native calibration/FFI/rail behavior remains untested. Phase/pair group accumulations are distinct from this row result.

## 2. Replace cubic weighted monomials with an augmented Gram

For every bounded normalized feature block x_f (norm<=1) and weight w in [0,1], use public B=2^b. Define integer c=floor(B sqrt(w)) and integer vectors k_f=trunc(c x_f) coordinatewise, initially ideal arithmetic. Then

    0<=c<=B,  ||k_f||²<=c².

Define realized weight w_hat=c²/B², feature x_hat_f=k_f/c for c>0, otherwise x_hat_f=0. These are valid original product-ball records with a common weight; the case c=0 forces all k_f=0. Weighted monomials exactly equal

    weight mass:             c²/B²
    weighted feature sum:    c k_f/B²
    weighted Gram:           k_f k_f'/B²
    weighted cross-product:  k_f k_h'/B²
    weighted energy deficit: (c²-||k_f||²)/B².

Every ordinary weighted degree<=2 moment is thus selected from an augmented Gram of integer [k_X,k_y,k_instruments,c]. Unweighted moments use c=B. An unweighted count remains a separate exact integer; do not treat private mass as count. Diagonal feature squares need only diagonal entries. The public intercept feature can be inserted as the exact c column, provided the original model's separately reserved energy geometry is respected; do not double-count the intercept or relax any shared block cap. Penalties do not enter the sensitive accumulation.

Compared with prior a*k_i*k_j/B³ representation, individual products are at most B², not B³. This is an exact alternative representation of the quantized record, not an approximation of a cubic product on the same quantized weight. The realized weight differs from direct weight truncation. Because every realized row lies in the original weighted domain, an original ideal addition or replacement proof transfers verbatim before rational encoding. No statistical assumption about how w and features are generated is required for the privacy argument. Any proof that relies on a more restrictive domain (specific nonzero weight, exact public coordinates, shared simplex, fixed partition mass, coupled responsibility) requires an additional check. Hard public partition assignment can be reused; soft partitions require a joint sum of squared integer weight coordinates <= B² and exact pooled identity. Not evaluated here.

Implementation distinction: actual float clipping/normalization, sqrt and multiplication need not be exact for privacy as long as conversion deterministically yields the above integer constraints on every admissible row. Check c range and k component range before fixed-width arithmetic, then exact squared norm; any failed check maps locally to an admissible deterministic fallback. The test uses already bounded synthetic finite inputs and assertion plus zero-block fallback. It is not a total production converter for arbitrary input, and does not certify approximate clipping. For fixed dimension d and chosen B with d B²<=i64::MAX, ordinary squared sum in i64 is exact after component range check. Other widths require checked/wider integer arithmetic. Avoid data-dependent exception or global replacement on failure. Count fallback frequency only in public/synthetic tests, not unaccounted private output.

## 3. Exact chunked products, even with f64 arithmetic

Every individual product has integer magnitude <=B². A chunk of h rows has every signed partial sum bounded in absolute value by h B², by triangle inequality (regardless of cancellation). Thus if

    h B² <= 2^53,

every product and every partial sum is exactly representable in binary64. With ordinary binary64 multiplication/addition or FMA, no nonstandard intermediate scaling, reduced-precision products, overflow or non-arithmetic matrix algorithm, any summation tree evaluates exact integer dot products. This holds for signed cross terms and arbitrary order, not just nonnegative Gram entries. Convert each chunk result exactly to i64, then add to arbitrary-precision state. Do not add chunks in float when total exceeds exact integer range. Use selected rectangular products in the actual constructor; full augmented Gram is a benchmark convenience, not a proposed universal workload.

| b | Safe maximum f64 chunk rows | Safe maximum signed i64 chunk rows |
|---:|---:|---:|
| 12 | 536870912 | 549755813887 |
| 16 | 2097152 | 2147483647 |
| 20 | 8192 | 8388607 |
| 24 | 32 | 32767 |

The f64 exactness theorem is conditional on actual implementation arithmetic. Arbitrary np.matmul or arbitrary accelerator/BLAS is not certified by the theorem alone: backend can use mixed precision, alternative algorithms, nonstandard accumulation or kernel transformations. A tested backend is not a proof for all platforms. For first production candidate use checked native integer arithmetic (possibly vectorized), or a specifically reviewed/proven binary64 dot kernel. Treat float BLAS performance as evidence about potential speed, not a reason to remove idealized-numerics from NumPy code. A backend-independent Python big-integer reference remains useful for tests. No public global size cap needed for exact bigint merge. Peak memory and runtime still scale with input size. A public upper count can permit simpler bounded accumulator if desired, but must not be inferred from private data.

## 4. Approximation and a practical factor certificate

In ideal conversion, r=sqrt(w), r_hat=c/B, |r-r_hat|<=1/B. Let u_f=r x_f, u_hat_f=k_f/B. Then

    ||u_f-u_hat_f|| <= (1+sqrt(d_f))/B = e_f,
    ||u_hat_f||<=r_hat<=1,  |w-w_hat|<=2/B.

Weighted sum r u_f has approximation error <=e_f+1/B; weighted Gram <=2 e_f in Frobenius norm; rectangular cross <=e_f+e_h. Deficit error <=2/B+2e_f (or tighter coupled bound). These bounds follow by telescoping products and unit radii. Approximation can accumulate linearly in n in sum units; it need not become negligible compared to fixed privacy noise at growing n. Actual floating preprocessing and fallback error not covered by the ideal conversion bound. Need total local conversion error theorem if a guarantee of statistical approximation is required. Privacy remains controlled by exact integer validation, not these utility bounds. Public precision selection must depend on public scale/design or be separately accounted; no raw private sample-size tuning.

For general scalar/trace factors in staging make_codec, retain its low-dimensional structure. Let U have orthonormal columns each constant 1/sqrt(n_a) on a disjoint set of n_a selected coordinates, zero elsewhere. A factor acts as

    H = I + U(F-I)U'.

For these disjoint supports, approximate only each scalar correction (F_ab-delta_ab)/sqrt(n_a n_b) by a rational c_ab with certified absolute coefficient error eps_ab. The implemented Hhat adds to each coordinate in support a the exact rational sum over b of c_ab times the aggregate over support b. Then

    ||Hhat-H||op <= sqrt(sum_ab n_a n_b eps_ab²).

Indeed the error is U M U' with M_ab=sqrt(n_a n_b) times coefficient error. It vanishes on the orthogonal complement. No dense m-by-m rational matrix necessary. Exact coefficient interval enclosure of public F, including Cholesky and sqrt factors, is still needed; rounding entries downward is not enough. A simple certified induced norm bound for block weight/svec approximations followed by a telescoping product bound propagates through sequential local and pooled factors. If H_j and Hhat_j have norms <=L_j and Lhat_j, error of product <=sum_j eta_j product_(k>j) Lhat_k product_(k<j) L_k with order H_s ... H_1. For overlapping supports within a single factor the disjoint U argument does not apply without revision; sequential factors may overlap. Use actual rational decoder on retained subspace, or prove inverse exists (e.g. perturbation less than min singular value). One final lattice rounding bound from NUMERICAL_MOMENT_CONTRACT remains unchanged. This is a mathematical implementation recipe, not an executed general codec or verified factor-enclosure library.

## 5. Executed accumulation diagnostics

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python sqrt_weight_moments.py. Actual local container: Python 3.13, NumPy 2.3.5, OpenBLAS 0.3.30 ILP64, x86_64. opendp not installed. Three repeat timings, minimum, include conversion of integer chunk to f64, exact integer casting and bigint merge in exact-float accumulation. Quantization measured separately; ordinary baseline times just precomputed weighted feature matrix product, not feature preparation. Therefore compare incremental overhead rather than complete end-to-end training runtime. Full Gram of d+2 columns, random bounded X, scalar y, uniform weights. Same dataset across b. All 12 timing configurations matched signed integer chunked accumulation exactly; separate object-dtype brute force references include maximal signed products, reversed order, forced chunking and the 32-row f64 exactness boundary at b=24. No fallback on these fixtures. No native sampler. Time variability and memory not characterized.

Selected measured rows:

| n,d | b | ordinary Gram ms | local lattice ms | exact f64 chunk ms | int64 chunk ms | relative full Gram Frobenius error |
|---|---:|---:|---:|---:|---:|---:|
| 10000,16 | 16 | .213 | .775 | .282 | 4.170 | 2.95591e-5 |
| 100000,32 | 12 | 6.425 | 16.258 | 8.189 | 213.050 | 4.65142e-4 |
| 100000,32 | 16 | 6.425 | 15.376 | 8.346 | 215.194 | 2.90710e-5 |
| 100000,32 | 20 | 6.425 | 15.352 | 8.005 | 210.686 | 1.81446e-6 |
| 100000,32 | 24 | 6.425 | 15.528 | 181.372 | 195.741 | 1.13646e-7 |
| 100000,64 | 16 | 19.797 | 52.627 | 27.613 | 1714.706 | 2.86670e-5 |
| 100000,64 | 20 | 19.797 | 56.216 | 22.450 | 1794.551 | 1.78951e-6 |
| 100000,64 | 24 | 19.797 | 54.789 | 722.126 | 839.156 | 1.11815e-7 |

At n=100000,d=32,b=16, exact f64 product+merge 8.346 ms vs integer product+merge 215.194 ms (~25.8x faster), vs baseline 6.425 ms (~1.30x). Include local lattice conversion: 23.722 ms (~3.69x the product-only baseline). For d=64,b=16 accumulation alone ~62x faster than NumPy integer path. These are single-container timings, not a C/Rust kernel benchmark; native SIMD integer dot can be substantially faster than generic NumPy integer matmul. At b=24 chunk overhead dominates, making it unattractive on this backend. Full Gram relative error includes mass, so not necessarily per-block relative precision. Don't choose a public default from this benchmark alone.

## 6. Executed paired fitted sensitivity-to-quantization diagnostic

Synthetic d=12 anisotropic bounded X, scalar bounded response with fixed linear signal and Gaussian errors before clipping, uniform weights, 24 independent datasets per n=500 or 10000. Fit two simple targets: fixed floor 5 in Gram eigenvalues for slope solve (called ridge in script but actually spectral flooring, not additive ridge), and rank-3 projection of centered weighted scatter. For quantized and unquantized moments use same draws of ideal Gaussian noise. PCA sum/Gram/deficit release has squared addition radius 2 (prior contract); regression Gram+cross uses conservative 3, rho=1. These are ordinary ideal-noise simulation baselines; do not claim native lattice mechanism or exact current staging defaults. Centered PCA count is reconstructed from trace and deficit, not publicly assumed. No held-out prediction, population PCA risk, inference or multiple physical radii. No final lattice carrier rounding or rational trace factors simulated.

Report ratio of mean squared fit displacement due to quantization at fixed noise draw, to mean squared fit displacement from privacy noise alone on unquantized moments. For PCA displacement is Frobenius squared difference of projectors, not eigenvector sign-sensitive.

| n | b | Regression quantization/noise | PCA quantization/noise |
|---:|---:|---:|---:|
| 500 | 8 | .000577277 | .000321212 |
| 500 | 12 | 2.04946e-6 | 1.21320e-6 |
| 500 | 16 | 7.87734e-9 | 6.29234e-9 |
| 500 | 20 | 3.03755e-11 | 2.11737e-11 |
| 10000 | 8 | .0125943 | .00841108 |
| 10000 | 12 | 4.86571e-5 | 3.24236e-5 |
| 10000 | 16 | 2.01799e-7 | 1.24658e-7 |
| 10000 | 20 | 7.83131e-10 | 6.48228e-10 |

For these normalized workloads b=16 or b=20 gives negligible additional fitted displacement relative to privacy noise; b=8 becomes less attractive at larger n. This does not bound all statistical regimes: high rho, near singular directions/eigengaps, larger n, small weights, physical scaling and downstream nonlinear fitting can reverse comparison. These are ratios of means over 24 datasets, not additive decompositions or a precision recommendation for arbitrary data. Quantization bias may not vanish at fixed b. A real public-data/radius comparison still worthwhile if necessary to select default. Report actual quantized noise law when native integration possible.

## 7. Implementation decision

The square-root-weight representation removes an avoidable cubic-width bottleneck and gives a common two-factor integer Gram/cross-product state even for weighted PCA, regression, and IV. Prefer this over the earlier cubic reference for the next *research prototype*. It is also compatible with group-local bounded Grams if the group's actual geometry is checked, but not automatically with normalized cross-person pairs or arbitrary soft partition responsibilities. Do not force row, group and pair transformations to use identical domain maps.

Smallest candidate production path remains one native checked selected-moment transformation, ordinary bounded row workloads first, and existing public encoder/decoder with exact rational factors. This iteration supplies a promising faster accumulation route and a small factor error bound, not a production patch. Native execution unavailable, existing BLAS backend not audited, exact arbitrary input converter and general factor interval enclosure still open, integer scale covariance validated only via sibling theorem. Further optimize only to answer an actual runtime or utility blocker. Next: native checked accumulation prototype (or specifically certified f64 dot implementation) and calibrated integer measurement integration; then actual numerical and public-data tests. No new API, mechanism, branch, PR, or assignment.
