# Subspace-local polynomial moments with quadratic accumulation

2026-11-30. Moment algebra only. Follows ALG-055/056 (ray dictionaries), ALG-058 (index geometry), ALG-059 (polynomial information) and ALG-061/062 (harmonic/radial decompositions). The goal is a computationally smaller moment dictionary that still permits full-dimensional local refitting, rather than exact evaluation of a whole high-dimensional nonlinear objective. Classical symmetric tensor decomposition and Taylor identities; no novelty claim for tensor projections. Ideal arithmetic; no independent private optimizer or native mechanism.

## 1. Selected symmetric tensor moments

Fix a public orthogonal decomposition R^d=E+F, dim E=r>=1, dim F=m=d-r>=1. This may be a frozen, already accounted private reference frame; conditional privacy must hold for every allowed reference. Write u=(z,w), ||u||<=1, theta=(alpha,beta), z,alpha in E, w,beta in F. No assumption of a public realized count or a private reference computed for free. For homogeneous degree j, orthogonally decompose Sym^j(R^d) into components with k transverse factors, k=0,...,j. In the isometric symmetric coordinates, the component atom equals sqrt(binomial(j,k)) z^tensor(j-k) tensor w^tensor k (each smaller tensor is itself isometric). This follows by grouping identical monomial multi-indices by the number of transverse slots.

Retain k<=K=min(j,2). Let P_j be this fixed orthogonal coordinate projection in the symmetric tensor space, and T_j=sum_i P_j u_i^tensor j. Its dimension is

    N_j(r,m,K)=sum_(k=0..K) binom(r+j-k-1,j-k) binom(m+k-1,k).

For fixed r,j,K=2 this is O(d²), not O(d^j). Exact kernel and squared local norm, with a=z'z_other, b=w'w_other, q=||z||², s=||w||²:

    <P_j u^tensor j,P_j v^tensor j>=sum_(k<=K) binom(j,k) a^(j-k)b^k,
    ||P_j u^tensor j||²=sum_(k<=K) binom(j,k) q^(j-k)s^k <=(q+s)^j<=1.

Each inequality is an equality at a unit vector in E. Consequently for a finite weighted degree dictionary with weights sqrt(p_j), p_j>=0, the exact full-ball row addition radius squared is sum p_j, just as for the full tensor dictionary. For stable whole-person convex averages of row atoms this is a safe bound, not a general grouped-change result. Replacement, separate feature/response bounds, actual approximate frame and numerical local mapping need their own proofs. No assumption that a smaller dimension implies a smaller noise scale.

Decode a polynomial loss term by contraction with P_j theta^tensor j. It equals the sum of binomial terms with transverse order <=K. For every theta in E, the value and *all* derivatives through order K, including derivatives in transverse directions, agree exactly with the full polynomial: each omitted term contains at least K+1 factors of beta, and at most K differentiations leave at least one such factor. In particular, retaining only k<=2 keeps the exact polynomial objective, full d-vector score, and full d-by-d Hessian at every point of the reference subspace. It also supports approximate full-dimensional refitting in a tube, rather than forcing coefficients to remain in E. This is not exact logistic loss unless the scalar loss polynomial itself is exact, nor does it retain the full polynomial away from E.

The minimum dimension for a linear dictionary that reproduces the whole homogeneous polynomial jet through transverse order K on an open subset of E is the displayed N_j: matching coefficients in alpha and in derivatives in beta requires all selected monomial functions, which are independent on the full row ball. This is a scoped linear-functional statement, not an impossibility for nonlinear estimators or other approximate moment systems. ALG-061's lower bound for exact evaluation on an open full-dimensional region remains in force.

## 2. A particularly simple quartic consumer

For r=1, let v=e'u with public unit vector e, w=u-ve, alpha=t, beta in e-perp. Retain the quartic atom

    (v^4, 2 v³ w, sqrt(6) v² svec(ww')).

Here svec is the Frobenius-isometric symmetric coordinate map. This is exactly P_4 u^tensor4, not an arbitrary rescaling of the full tensor. The squared norm is v^8+4v^6||w||²+6v^4||w||^4<=1. All three pieces are recovered from a *single ordinary weighted Gram* of v u: its axial entry v^4, mixed entry v³ w, and transverse block v² ww'. Multiply the mixed isometric vector by sqrt(2) and transverse isometric Gram by sqrt(6) to obtain the selected tensor coordinates. Equivalently use the fixed encoder on sum v² uu'. This means the ray-local quartic strategy does not intrinsically need a general tensor accumulator. In a real implementation the actual derived row map, selected factor, coupled radius and numerical conversion must be certified together; an independent unweighted Gram calibration need not have the selected tensor's decoded noise law. Do not invoke a private fit to construct v or use raw-data-dependent reference selection.

For binary logistic u=yx, y in {-1,1}, the log-cosh polynomial degree-4 approximation plus exact degree-1 term has all even moments independent of the label; the linear moment carries the label dependence. With ordinary full degree-2 and first moments retained, the complete selected dictionary for r=1 contains d+2 binom(d+1,2) coordinates and can use one ordinary Gram and one index-weighted Gram, plus vector sum. Both Grams and sum can be formed in one traversal, arithmetic/storage O(d²) per row/state with this natural implementation (not a measured speed claim). Higher fixed degree j similarly retains only v^j, sqrt(j) v^(j-1) w, sqrt(binomial(j,2)) v^(j-2) ww'; even j>=2 uses a weighted Gram with weight v^(j-2), with the associated encoder, if such a workload is scientifically useful.

| d | full degrees 1,2,4 | selected, r=1 | ratio full/selected |
|---:|---:|---:|---:|
|6|153|48|3.19|
|8|374|80|4.68|
|16|4028|288|13.99|
|32|52920|1088|48.64|
|128|11725024|16640|704.63|

These are exact coordinate counts, not actual runtime/memory benchmarks. Do not first materialize a full fourth-order tensor then project it in a production implementation. The diagnostic below intentionally constructs full coordinates to compare the experiments with exactly matched noise, not to benchmark the proposed Gram accumulation.

## 3. Controlled loss of transverse information

For quartic j=4, K=2, abbreviate A=z'alpha, B=w'beta. The omitted part of the per-row quartic loss is exactly

    R4(A,B)=4 A B³+B^4,

with gradient (in E,F coordinates)

    (4 B³ z, (12 A B²+4 B³) w).

For the public tube ||alpha||<=R, ||beta||<=S and ||u||<=1, the uniform per-row value and gradient discrepancy are bounded by

    |R4| <=4 R S³+S^4,
    ||grad R4|| <= sqrt((4 S³)^2+(12 R S²+4 S³)^2).

The latter is conservative; the actual joint axial/transverse energy could sharpen it. Multiplying by |a4| for the quartic coefficient and n/n0 for the normalized sum gives the deterministic approximation allowance. The scalar polynomial approximation error to the true loss is separate (ALG-059). Near E the extra gradient error is quadratic in transverse radius, while the value error is cubic. If the tube shrinks with an accurate public or accounted pilot, the compression can become accurate. If the reference is badly misaligned or S large, discarded information or the public constraint can dominate, even with zero privacy noise. No assumption of a private pilot's accuracy or sample independence.

The true regularized objective, if mu-strongly convex over the public convex tube, has a unique constrained minimizer. The ALG-059 normal-cone argument bounds displacement from this target by (scalar approximation + selected dictionary approximation + uniform privacy score error + valid normal-cone solver residual)/mu. All approximations must be on the actual bounded input and fixed public n0; a public count upper bound is required to report a deterministic public bound on n/n0. Weak/zero curvature, intercepts, unbounded response and errors in the reference frame need separate treatment. Optimizing the already private loss is postprocessing, not a new raw-data optimizer mechanism.

## 4. Same-law comparison: computation is the guaranteed gain

With the same degree-wise p_j and total ideal rho as full moments, the selected release is exactly the public projection of the full isotropic Gaussian experiment. The full release can simulate the selected one (including its chosen nonlinear fit) and can do more off E. At points in E, all decoded polynomial derivatives through order K have exactly the same joint Gaussian law as in the full release: omitted coordinates of their derivative coefficient vectors are zero. At any fixed theta, selected derivative noise covariance is PSD dominated by full derivative covariance, because orthogonal projection contracts the derivative coefficient vectors. This covariance comparison comes with the deterministic omitted-term error off E and says nothing about the fitted risk of arbitrary decoders, data-dependent theta, or improving upon a strong specialized estimator. These statements are ideal Gaussian; rotating or projecting discrete lattice Gaussian noise does not in general give an identical law. Numerical calibration and reference-frame arithmetic remain separate.

This parallels ALG-063 (IV): reducing the workload under the same per-coordinate calibration is primarily a computational and information decision, not an automatic privacy improvement. For a high-dimensional public reference frame with small r, selected polynomial moments can give a richer local experiment than a single score/curvature snapshot, since they retain the entire selected dependence on alpha. For r=1, the ordinary weighted Gram is enough. For r>1, use selected public coefficient blocks or index-weighted products as justified; do not create a generic tensor compiler. The available representation is a candidate to test if the full moment benchmark exposes a dimensional bottleneck.

## 5. Executed diagnostics and limitations

Executed in current local container with OPENBLAS_NUM_THREADS=1, NumPy 2.3.5 and SciPy 1.17.0:
    python -u check_subspace_moments.py
Local git blob 6828ad6ab00ab525cc24281bade4ee8fd091cc04 verified against the committed file. Initial larger d=8, n=256/2048, 30 replicate implementation timed out (200s tool timeout; buffered output not available); no partial results used. Reduced reference d=6, n=128/512, 6 replicates completed. No comparative runtime claim. Seed 291149: 400 algebra tests across (d,r)=(3,1),(4,2),(7,1),(7,3). Max kernel discrepancy 2.78e-16; energy 5.56e-16; value remainder 1.08e-14; gradient remainder 1.58e-14; on-subspace Hessian 7.11e-15. Largest actual/conservative gradient bound ratio .478621. The exact proof, not sampled checks, establishes the identities. No certified numerical privacy map.

Seed 291150: 36 paired synthetic datasets, d=6, n=128/512, public unit first coordinate reference, true coefficient norm 2 at angles 0/30/60 degrees, normalized Gaussian design bounded by radial projection, binary logistic labels. Public planned n used as fixed normalizer n0=n in synthetic data; no raw-count-dependent adaptation. All fits constrained to ||theta||<=3 and ||beta||<=1.2, averaged ridge .02, ideal rho=1. At 60 degrees true transverse norm sqrt(3)>1.2; hence even the exact sample reference has a scientific constraint mismatch. Degree-four Chebyshev interpolation of log-cosh as in ALG-059, exact linear term, shared public weights (.3256608,.4709751,.2033641). Full 153 vs selected 48 coordinates. For each dataset compute full and selected noiseless approximations and both noisy versions using the same full Gaussian draw projected to selected coordinates. They are alternative mechanisms, not a joint release. Nonprivate true constrained sample reference and 256 fresh public synthetic test design vectors, probability prediction MSE against true conditional probability, not observed labels. All SLSQP status flags successful (180 fits including reference); no certified global optimum, native sampler or actual protected-data execution.

Sample-target squared coefficient displacement and paired selected-minus-full noisy difference (MC SE, only six replicates per cell):

| n | angle | full noiseless | selected noiseless | full noisy | selected noisy | paired diff (SE) |
|---:|---:|---:|---:|---:|---:|---:|
|128|0|.00022429|.00019075|.04743590|.04636708|-.00106881 (.00038370)|
|128|30|.00022124|.00012070|.06243015|.06050775|-.00192240 (.00130607)|
|128|60|.00007228|.00007873|.03434321|.03350370|-.00083951 (.00123269)|
|512|0|.00021442|.00021043|.00361465|.00361093|-.00000372 (.00000507)|
|512|30|.00026131|.00018483|.00399120|.00385713|-.00013407 (.00009149)|
|512|60|.00012049|.00007136|.00230024|.00238802|+.00008779 (.00017102)|

Prediction MSE full noisy / selected noisy / true constrained sample reference:
.00873445/.00868233/.00886354; .01069092/.01060931/.00968283; .00736557/.00733110/.00680680; .00382137/.00381827/.00389699; .00509189/.00510153/.00526417; .00456396/.00461249/.00464382. Similar fitted errors under a deliberately shared constraint and paired noise; no evidence of general superiority, high-dimensional utility, or strong specialized competitiveness. No source comparator in this diagnostic (TASK-012 owns that). Approximation may incidentally offset other bias. Do not compare the constrained methods to an unconstrained scientific optimum as if constraint is harmless. A larger tube or stale reference might give different results. This is an informative preliminary within-polynomial cost/information comparison, not sufficient grounds for a default or a further tuning campaign.

## 6. Reproduction audit and coordination

Re-executed the exact committed check_harmonic_moments.py (local and remote blob 2c8984d9c015f87b8a268e158687c90d1b285892). All 500 checks passed, trace discrepancy 2.15106e-16, kernel/reconstruction 2.22045e-16, radial energy 7.10543e-15. At d=4,R=4 same independent/deficit axial SD 1.38352316/.89622634 and transverse 1.03486060/.81642286; at R=8 2.23379699/1.11800357 and 1.54939591/1.05798465. This reproduces the previous harmonic diagnostic to displayed rounding. No other historical benchmark independently rerun here.

All sixteen branch comparisons checked. Validation remains at TASK_012_CODEC_PREFLIGHT; first missed substantive review since transfer and related preflight advancement. No new comparison and no new transfer. Existing minimal TASK-012 stop unchanged; this selected dictionary is optional only. TASK-013 closure retained; compression advanced one checkpoint, no new assignment. Irregular NOISY_MOMENT_INFORMATION supplies an additional useful population minimax deterministic-error duality; independent finite-support experiment reported, not rerun here. Reviewer unchanged through XREV-037, native integration remains unverified. No requirement for new codec/solver, worker or sibling edit. Do not delay the existing validation comparison for a new high-degree study. No production changes.
