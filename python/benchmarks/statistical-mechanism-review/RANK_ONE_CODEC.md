# Exact rank-one structured encoders for ordinary PCA and regression

2026-11-30. Follow-up to NUMERICAL_MOMENT_CONTRACT, WEIGHTED_LATTICE_GEMM and CHECKED_ROW_KERNEL. Research only. The intended Rust/native measurement integration was blocked: this runtime has neither rustc nor cargo nor the Python opendp package. Instead this checkpoint removes a concrete numerical encoder obstacle for two actual staging workload cases. No production code or native DP claim.

## 1. Coordination and source

Reviewer 26ec4e26089dff2de7e300eeb64880849885bb03; algebra fbd1ad6297f7f3ded5a74bb18f3e24ac417d672f (read ASSIGNMENTS and CONNECTIONS through ALG-054); staging main 5aece5a10c2ab4a5ca5691628f3f119376907280; upstream main 4549351bcd3a877412d8b6fdf41500372d241705 unchanged. Re-read staging src/opendp_models/_moments/gaussian.py, specifically make_encoding, _row_geometry, _row_diameter, _energy_precision and make_codec. Native dispatch remains the prior source audit, not newly executed. Validation head 1e3d6f440fb0e7216da2e31a10dc8715ca9016f3, read STAGE_BC_COMPARISON. TASK-011 completed scoped; TASK-012/013 active under clarified moment-algebra scope (ALG-054). Do not expand into general private optimization or force moment strategies to reproduce existing staging estimators. Reviewer numerical work is a concrete consumer of ordinary moments, independent of ongoing moment-competitiveness investigations.

The combined model comparison is negative/conditional: projected 42-coordinate covariance workload improves shared covariance RMSE in 8/8 rows vs primary but both have weak absolute covariance utility; pooled OU rate RMSE 1.642 vs 1.593, true-oracle mean changes noisy covariance little, noisy rate at endpoint about half the time. No justification for an elaborate hierarchical backend or more gap interpolation. Ordinary row numerical consolidation remains useful regardless of that negative result. Retain existing strategy choices; a better selected score or curvature representation can reuse the same accumulation only if its actual geometry supports it.

## 2. Avoid Cholesky for two concrete rank-one precision cases

Staging's generic scalar precision helper constructs a matrix H and uses Cholesky factor F with F'F=H. In two ordinary cases the normalized block weights are all one and H=I+2 vv'. Use the following symmetric factor instead:

    L=v'v
    a=(sqrt(1+2L)-1)/L
    T=I+a vv'.

Since (vv')²=L vv', T'T=I+2 vv'. T and F differ by an orthogonal left factor, so isotropic ideal Gaussian noise after encoding/decoding has exactly the same covariance in original moment coordinates. Sensitivity is unchanged. This is a statement about ideal real arithmetic and equal common scales, not bitwise equivalence of independent discrete Gaussian noise experiments (a general rotation does not preserve an integer lattice). It is nevertheless a simpler privacy proof and approximate statistical design.

Concrete case A: variable-size unpartitioned weighted PCA with selected normalized feature sum, Gram and mass, default unit block weights, no extra count. _energy_precision adds Gram + sum coefficients (2), v=(sqrt(d),-1) on orthonormal trace and mass coordinates, L=d+1. This follows actual staging code for that requested workload, not every PCA constructor/configuration. At realized row (x,w), t=||x||²<=1, the ideal squared encoded norm is

    w²[t+t²+1+2(t-1)²] = w²(3-3t+3t²) <=3.

This is sharp in the real domain at t=0 or1 and w=1. In ordinary Gram entry coordinates T amounts to adding a(tr G-mass) to each diagonal and subtracting the same quantity from mass. Sum and off-diagonal coordinates unchanged by the rank-one update; svec still scales the off-diagonals.

Concrete case B: fixed-size unpartitioned unweighted no-intercept regression with selected normalized feature Gram and feature-target rectangular cross, unit weights, bounded feature and scalar response separately. The same code yields v=sqrt(d), L=d, no mass coordinate. _row_diameter's star bound D=9/2, and the extra sharp radial correction condition b>=2g is false (b=g=1). The ideal factor adds a tr G to each diagonal. Direct independent proof of the map: r=||x||², s=||x'||², t=x'x' (inner product of the two feature vectors, written t=<x,x'>), both r,s in [0,1]. The squared Gram change is r²+s²-2t². The rectangular cross change with responses in [-1,1] is at most r+s+2|t|. The extra trace precision is 2(r-s)². Their sum is at most 9/2 since the convex function r²+s²+r+s+2(r-s)² is at most 4 on the box (evaluate four vertices), and -2t²+2|t|<=1/2. Sharp for attainable unit feature pair with |t|=1/2 and opposing response signs chosen to maximize cross change (d>=2). This is one replacement, i.e. two symmetric-distance edits on a fixed-size domain; not an add/remove certificate. Do not apply to an appended literal intercept without checking its separate geometry, or to weighted/fixed-size mass cases with additional scalar precision.

## 3. Exact rational contraction with integer square roots

In both cases L is a positive integer. For public integer precision P=2^p, define

    h = isqrt(P²(1+2L))
    a_hat = (h-P)/(P L)
    T_hat=I+a_hat vv'.

The only nonunit eigenvalue is h/P, positive and <=sqrt(1+2L). Consequently T_hat'T_hat<=H exactly. The coordinate implementation avoids irrational v entirely: operate on the integer aggregate trace (minus mass for PCA) and add/subtract rational a_hat times that quantity to the corresponding diagonal/mass entries. For off-diagonal svec replace sqrt(2) by s_hat=isqrt(2P²)/P. This is a commuting contraction because it acts on coordinates orthogonal to v. No entrywise Cholesky rounding, general rational matrix factorization, numerical eigenvalue computation, or dense precision matrix is required. The exact decoder uses actual a_hat and s_hat: inverse rank-one coefficient is -a_hat/(1+a_hat L) (equivalently subtract a_hat/(1+a_hat L) times the encoded trace-minus-mass from diagonal, reverse sign for mass); off-diagonal divide by s_hat. Physical units applied after this inverse. The reference tests the forward map only, not a full reconstruction implementation.

For any public linear contrast, the covariance inflation at equal isotropic noise variance relative to the ideal factor is bounded by

    max{(1+2L)/(1+a_hat L)², 2/s_hat²}.

The relative variance loss bound follows in the common eigenbasis of the two rank-one precisions, and the independent off-diagonal directions. This excludes lattice rounding of the query, sampler variance, saturation, and reconstruction rounding. For actual integer discrete Gaussian covariance before output saturation use sibling INTEGER_NOISE_HANDOFF and the actual scale; do not assume exact rotational equivalence of noise laws or infer confidence coverage from covariance.

## 4. Complete selected integer query, not yet a Measurement

Use the square-root-weight local state from WEIGHTED_LATTICE_GEMM: c and k with ||k||²<=c²<=B², unweighted c=B; scalar response in [-B,B] for case B. Aggregate upper-triangle products k_i k_j and sum products c k_i or response cross k_i y, plus c² for mass. Exact integer accumulation has denominator B²; no need to store irrational svec coordinates. Apply the rational correction above, round the resulting vector at output scale Q by exact integer nearest rounding, and saturate final integer coordinates to i64. Saturation is coordinatewise nonexpansive and thus preserves the actual L2 sensitivity bound; it changes the statistical target if active. Arbitrary-precision aggregate/encoding intermediate values avoid overflow before saturation; resource/time side channels not considered. The selected output dimension is m=d(d+1)/2+d+1 (PCA) or m=d(d+1)/2+d (regression).

For PCA a valid map at integer edit distance e>0 is ceil_sqrt(3 Q² e²)+ceil_sqrt(m). For regression let j=floor(e/2); j>0 uses ceil_sqrt((9/2) Q² j²)+ceil_sqrt(m), with Q even. In zero-change cases return zero. The final rounding costs sqrt(m) once, not per record. Proof as in NUMERICAL_MOMENT_CONTRACT. Use rational/integer arithmetic and outward conversion when supplying a float-valued metric bound. Fixed-size replacement proof extends by a valid fixed-size replacement path under the ordinary row domain; do not assume this path on a constrained institutional domain. A public cap is not required for the stability proof if exact intermediate sums and saturating output are used, but a useful no-saturation statistical range policy must be explicit.

Small integration proposal: typed selected row kernel returns Vec<i64> in integer grid units, fixed vector-domain size m, L2 distance with a representable outward-bound value. Chain current make_gaussian (integer carrier, k unset) calibrated to this map; inverse factor and 1/Q plus physical scales are postprocessing. For native integration test actual constructor and FFI domain/metric, zero map, representable scale and output rails, and evaluate decode covariance under the discrete law. No new noise sampler or public model class. Native Rust build unavailable here; do not represent this pseudocode as a compiled OpenDP constructor. The prior checked C kernel is research evidence only and does not implement the whole path. The exact Python accumulator in the new reference is not a production performance path.

## 5. Executed checks

Run OPENBLAS_NUM_THREADS=1 python rank_one_codec.py. Executed in the current container, Python/NumPy; standard-library exact integer/Fraction forward query, NumPy only for independent floating diagnostic of factor equivalence. B=2^16, Q=2^20, P=2^24. For each d in {2,8,32} and each workload, generate 100 cases with 0–5 existing rows and actual integer domain-constrained candidate records, verify exact squared adjacent encoded change against integer map, and exact permutation invariance. Check positive contraction factors by exact integer/rational inequalities. Compare ideal symmetric factor precision to NumPy Cholesky precision in trace/mass subspace (diagnostic tolerance 1e-12). Also test one synthetic huge state per workload/dimension, multiplied by 2^70, with actual i64 input-query saturation and adjacent changes. These huge states are constructed algebraically, not allocated datasets; the check does not establish rail utility. All 600 adjacent cases and six huge-state checks passed.

| d | workload | one-step radius integer units | squared bound ratio vs ideal | sampled max norm/bound |
|---:|---|---:|---:|---:|
|2|weighted PCA|1816190|1.000003405|.902326|
|2|fixed regression|2224369|1.000003057|.857263|
|8|weighted PCA|1816194|1.000007810|.973984|
|8|fixed regression|2224373|1.000006653|.909419|
|32|weighted PCA|1816211|1.000026531|.973640|
|32|fixed regression|2224390|1.000021938|.917595|

Max inverse-factor nominal variance inflation bound 1.000000034229 for these cases. Maximum rounding-map nominal squared scale overhead 0.0026531%, separate from this factor loss. Random checks do not establish sharpness, nor does float Cholesky comparison prove exact factor equivalence (the algebra does). Not an end-to-end native test, solver/utility benchmark, complete weighted/partitioned codec or performance comparison. No decoder implementation tested. Existing staging defaults unchanged.

## 6. Decision and stopping point

The mature path no longer requires a general certified rational Cholesky implementation for these initial workloads. Use two named cases sharing exact selected quadratic state and a one-direction correction; expand only when actual consumers require a second independent energy direction or copy factor. Keep general staging make_codec for research until appropriate numerical contracts exist. For weighted fixed-size PCA, class partitions, multiple independent feature energy blocks, IV, other weights and intercept-specific cases, rederive the scalar precision structure rather than infer this proof covers them. Strong nonlinear moment/score and IV work in TASK-012/013 may change workload needs, not this numerical result. No further encoder optimization solely for aesthetics; the next important gate is actual Rust/OpenDP build and measurement tests. If unavailable, document the integration specification and move to cross-model library review rather than simulate a native implementation. No sibling edits, production changes, PRs, issues or mathematical assignments.
