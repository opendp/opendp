# Feature-rotation reduction of the common quartic certificate

2026-11-30, ALG-098/099. Follow GLOBAL_MOMENT_DESIGN and the committed ALG-096/097 JOINT_PRECISION_DESIGN. Scope: reduce verification complexity and expose a width-dependent relaxation defect, not add features or tune the scalar model. No production/sibling edits; agents paused. Ideal arithmetic.

## 1. Rotation-invariant operator in slot coordinates

For a fixed public transition, write its numerical variables as a direct sum of S_a tensor F_a, where S_a is the reduced observation slot space of dimension s_a and F_a is an independently rotating feature space of width d_a. Old/new or path/bulk copies of the same feature field rotate together; their energy budgets can differ on disjoint public slot sets. A homogenizing constant is a scalar field (one slot); use its sign symmetry only when the quadratic operator and precision preserve that symmetry. The reference satisfies this by separate private field reflections and global sign. Assume the selected moment space and precision preserve the product of the full orthogonal groups (not arbitrary anisotropic target precision). The majorant is likewise invariant. This can accommodate precision mixing copies of the same irrep; use a square root of each small copy block to obtain encoded kernels. A fixed public anisotropic loss may break symmetry, so restriction to invariant precision then has to be compared as a restriction, not claimed optimal.

For the symmetric lifted matrix space, the same feature irreps as in the earlier Gram decomposition recur:
- joint scalar sector: one Sym(S_a) per field, times normalized I_{d_a}/sqrt(d_a), with coupling across fields; dimension sum_a s_a(s_a+1)/2;
- field a symmetric traceless sector: Sym(S_a) tensor Sym_0(F_a), slot block size s_a(s_a+1)/2, multiplicity d_a(d_a+1)/2-1;
- field a skew sector: wedge²(S_a) tensor wedge²(F_a), slot block size s_a(s_a-1)/2, multiplicity d_a(d_a-1)/2;
- cross-field a,b sector: S_a tensor S_b tensor F_a tensor F_b, slot block size s_a s_b, multiplicity d_a d_b. Symmetrically embed the off-diagonal pair with 1/sqrt(2) in each half. Use full O(d), including reflections (important for small widths).

This decomposition is exact for the quartic rearranged operator and also for the ordinary outer-Gram representation. The block matrix dimensions are independent of feature widths, though the scalar coefficients and multiplicities depend on them. It is not necessary to build dense feature basis matrices or enumerate all their copies. This follows from orthogonal invariance or the explicit contraction formulas below. If there are multiple trivial fixed slots, combine into one trivial slot space. Treating a fixed multi-column feature design as independently rotating private fields is not valid.

## 2. Direct action formulas, no feature-dimensional allocation

After invariant precision factoring, an encoded symmetric coefficient Q has one of three types:
1. Scalar: block diagonal K_a tensor I_{d_a}, with any normalization in symmetric slot matrices K_a. On a diagonal slot block L the rearranged action is K_a L K_a; on a cross slot block L it is K_a L K_b.
2. Self: K tensor F where K is symmetric and F runs over an orthonormal symmetric traceless basis, or both K and F are skew. In both cases Q is symmetric. Sum over the feature basis analytically using
    sum_sym0 F X F = (X^T+tr(X)I)/2-X/d,
    sum_skew F X F = (X^T-tr(X)I)/2.
These follow by expanding symmetric/antisymmetric matrix-unit pairs and removing the normalized identity. On a slot block L the action is K L K times the following scalar, according to the feature irrep of X:
    feature of X       symmetric-traceless kernel     skew kernel
    trace              (d+1)/2-1/d                    (1-d)/2
    symmetric-traceless 1/2-1/d                       1/2
    skew               -1/2-1/d                       -1/2
There is no skew or traceless family when d=1.
3. Cross: Q_ab=K tensor E_ij /sqrt(2), Q_ba=Q_ab^T, E_ij a rectangular feature matrix unit. In the scalar sector the b-to-a transfer is L -> sqrt(d_a*d_b) K L K^T/2, and reverse is its adjoint. On the matching cross-field slot sector action is L -> K L^T K/2. Other sectors get zero. This follows from sum E_ij X E_ij^T=tr(X)I and sum E_ij X^T E_ij=X, with the 1/sqrt(2) embedding.

For the ordinary outer-Gram representation, a nontrivial family instead acts only on its matching slot sector by L -> K <K,L>. Every convex mixture of these two polynomially equivalent quartic representations is valid on actual rank-one lifts. The implementation compares pure rearrangement and a hybrid using ordinary Gram for all nontrivial families; the hybrid turns out too loose.

For a slot-pair majorant diagonal on slot entries, apply it entrywise in each sector. If the weights depend on the feature irrep, apply the corresponding slot majorant only there. Slot bases for symmetric, skew and rectangular matrices are orthonormal; formulas construct small dense verification matrices in this diagnostic, not a proposed runtime encoder. Invariance of the *actual* privacy domain is needed to average precision without weakening a rotation-invariant loss. Here the Frobenius relaxation and separate row caps are invariant; fixed intercept is separate. Public features, heterogeneous feature caps or arbitrary coordinate penalties can break invariance. Time-reversal and contrast signs can reduce the remaining slot matrices further as in ALG-096; not necessary to establish width independence.

## 3. Repair an intrinsic looseness of the unrefined spectral majorant

Simply reducing the operator does not fix its relaxation gap. Its trace-sector eigenvalues increase with width because the self symmetric-traceless family contributes a factor (d+1)/2-1/d and the cross families transfer trace with sqrt(d_a*d_b). A slot-pair majorant with the same weights for every feature irrep pays for trace as though a rank-one lift could put all its energy there. This is false.

For a single rotating field of width d, split its slots into budget groups A,B (e.g. old and new). Let Z_A,Z_B be their slot-by-feature matrices and e=||Z_A||F²||Z_B||F², c=||Z_A Z_B^T||F². Thus 0<=c<=e. Each block of zz^T on this pair is an outer product of feature rows. Project its feature matrix part pointwise to trace, symmetric traceless and skew. The exact energies are
    E_trace = c/d,
    E_sym = (e+c)/2-c/d,
    E_skew = (e-c)/2.
For a distinct slot-pair group use factor two for its transpose as in the earlier svec majorant; for a diagonal group the formula includes all ordered entries, already accounting for symmetry. Proof: for each pair of row vectors x,y, Frobenius norm² of xy' is ||x||²||y||²; symmetric/skew energies are (||x||²||y||² +/- (x'y)²)/2, and the trace contribution is (x'y)²/d. Sum over rows. This holds irrespective of any additional constraints on e,c; endpoint bound may be conservative but valid.

Let nonnegative majorant coefficients for a same-field slot pair be l0,l+,l-. Its contribution is affine in c. For d>=2 it is bounded by e times max of
    (l+ + l-)/2,
    l0/d+(1-1/d)l+.
Hence the same budget gamma assigned to this pair can support both linear inequalities
    l+ + l- <= 2 gamma,
    l0/d+(1-1/d)l+ <= gamma.
This is convex and can be included with the existing R_H<=D and sum b_g gamma_g<=1. No extra nonconvex constraints. For d=1 simply l0<=gamma. Different-field cross-pair energies are unchanged. The split is derived from exact identities of rank-one lifts, not from another model-specific change inequality. It captures both endpoints of a common energy relaxation.

A simple family saturates both inequalities: l+=u gamma, l-=(2-u) gamma, l0=d[1-u(1-1/d)] gamma, with nonnegative coefficients. In particular u=1/2 gives
    l0=(d+1)/2 gamma, l+=gamma/2, l-=3 gamma/2.
The resulting rank-one energy contribution is exactly e gamma for every c. This can be used without any optimization of the split.

## 4. Numerical reference, and an all-width endpoint certificate

Same one-level longitudinal workload as ALG-095: T=8, floor M=128, two symmetric positive lags, unit raw feature/response caps, scalar response, literal intercept energy .5, fixed source trace/count/modal precision. Vary raw predictor width d. Slot spaces are 24,24,1: old mean, one old contrast and new trajectory for each private field, plus literal. Old mean and contrast share per-field Frobenius budgets. For m=1 the three-trajectory formula is a valid relaxation with old contrast absent in actual data (indeed unused below floor); m=0 handled by whole-group radius/floor. No new estimator or change of estimand. Use the previously committed scalar integer pair weights P2 for m=1,2,15 and P16 for m=16,17,18; never use private shape. The previous occupancy endpoint theorem handles 2..15 and tail (C+R)/20 <= .598326 for m>=19; the whole-group certificate handles m=0 (R/16). All these old bounds are independent of raw predictor width in this domain.

The direct construction uses the slot kernel w tensor Q for within, (w-root) tensor P and root tensor P for between/root, w tensor symmetric shift for lag (all divided by T). w=diag(m*(1/s-1/s0),m*(1/s-1/s0),1/s); root=(m,0,1)(m,0,1)'/((m+1)s) minus m/s0 on its first diagonal. Map raw x and y slots by sqrt(T/2) and sqrt(T), literal by (ones,zeros,ones)/sqrt(2). Source norm has full augmented Gram svec, count, design and extra trace contrasts. Self trace Q=K/sqrt(d) tensor I and matching self symmetric traceless Q=K tensor F form a complete symmetric Gram basis; cross Q use the normalized embedding above. Additional scalar trace/count factors are unchanged.

Executed check_rotation_reduction.py: 60 random arbitrary slot operators, widths 1..4, mixed ordinary/rearranged representations, compared entire spectra with multiplicities against independently constructed full feature operator (max discrepancy 3.73035e-14; max full dim 190). 300 random feature pair energy identities, max relative discrepancy 3.26148e-16. Reproduce scalar ALG-095 at m=16 .61559201994. Full operator dimensions for reference d=1/2/8/32/128 are 1225/2701/23653/314821/4797253; largest reduced block 601 for all, cross block 576. These are dimensions of operator verification, not release. Dense full matrix storage would square the full dimension; the script does not construct it for large widths.

Fixed scalar pair weights, m=16 only:
    d   unrefined radius   best of 9 split weights
    1   .61559202          .61559202
    2   .65456177          .62144814
    4   .73343925          .62013982
    8   .87682458          .62043813
    32  1.47617036          .62021446
Hybrid ordinary Gram for nontrivial families gives 2.03810 for all these widths, no utility justification. Retain rearranged certificate with split majorant. The width deterioration in unrefined certificate is a genuine limitation of that majorant, not sensitivity itself.

We can do better than checking sampled widths: fix u=.5, then for this source norm the reduced majorant comparison matrices are affine in t=1/d after congruence rescaling the predictor trace slot block by 1/sqrt(d). Proof:
- For a complete symmetric self-Gram family, trace-sector factor before congruence is 1/d+(d+1)/2-1/d=(d+1)/2. Thus its rescaled coefficient is (1+t)/2. In the symmetric-traceless and skew sectors the corresponding sums are respectively +1/2 and -1/2, independent of d.
- Additional scalar trace/count Q are width-independent on raw x,y,literal slot blocks, so their predictor trace action after congruence is multiplied by t; all other actions remain constant.
- Cross transfers from predictor trace to scalar fields contain sqrt(d), canceled by congruence. Cross-sector transpose actions are independent of d. Other source Gram/trace actions on cross-sector blocks are either zero or width-independent (each separate self-Gram trace Q acts on only one field).
- Same-field trace majorant coefficient after congruence is (1+t) gamma/2, nontrace weights gamma/2 and 3 gamma/2. All others are fixed. No d-dependent factors elsewhere.
Consequently for d>=2 all relevant PSD comparisons lie on the line segment between t=0 (infinite width limit) and t=1/2 (d=2). If both endpoints meet a given bound, convexity of PSD cone certifies every intermediate width, not just sampled integers. Width one has missing irreps and is checked separately. This exact affine proof is for this source precision family; arbitrary optimized copy precisions and multiple growing widths need a separate dependence check, not automatic endpoint equality. It is especially useful for fixed copy factors with matched trace/traceless Gram base and width-independent extra trace directions.

The script forms endpoint matrices using exact affine identity (in floating point, extrapolate R0=2 R4-R2), independently checks R8=.75 R0+.25 R2 and same for D across every sector. Largest generalized eigenvalue square roots:
    m     t=0            t=.5
    1     .41138234949   .41138234949
    2     .43094542595   .43065016604
    15    .61552803619   .61535544402
    16    .61885496529   .61702746478
    17    .58634286339   .58461966887
    18    .55707063979   .55544040944
Separate scalar m=1/2/15/16/17/18 gives max .61559201994; m0 and tail lower. Thus a single numerical candidate bound .620 covers every positive predictor width for the stated reference source norm via the mathematical affine reduction. This is not an outward-certified decimal PSD check. Its margin over the largest computed radius is .001145, not an exact numerical error certificate. Compared with .66874399 previous dimension-uniform analytic bound, candidate ratio (.620/.66874399)^2=.85952, about 14% Gaussian variance reduction; same bound for all widths. Attainable scalar antipodal lower witness embeds at every width. No need to optimize weights by feature width. No claim that the bound is exact or improves fit at all widths.

Executed OPENBLAS_NUM_THREADS=1 python check_rotation_reduction.py, NumPy 2.3.5/SciPy 1.17.0, seeds 291190/291191, standalone script executed blob 4938db90c923b3a30af732eae71008818b6e02da verified remote. It also records sampled widths with grid-split choices, but the all-width endpoint proof supersedes those choices. No native sampler, joint target-loss optimization or fitted-risk comparison in this iteration. Prior ALG-096/097 scalar target-loss results are committed and remain the fitted evidence, not evidence for the larger-width reference.

## 5. Decision

The common certificate is substantially more practical in feature dimension: irreducible slot matrices independent of width, exact split-pair energy constraints preserving the semidefinite program, and a width-uniform source check with one fixed split. This directly addresses the earlier complexity objection. The remaining complexity is slot dimension (trajectory length/depth), not feature width. Retain exact finite contacts when available; for general invariant quadratic moment workloads the same reduced Loewner majorant can consume selected kernel copies, linear precision and public loss. Need test joint invariant target-loss design for multi-feature regression, strong ordinary/panel/IV and temporal comparators, deeper uniform shape and irregular-schedule geometry, and offline solver/certification cost. Arbitrary noninvariant loss is not covered by exact symmetry reduction. Do not add estimator-specific factors or production code on the basis of one reference. The global research objective remains a small mathematical core, not complete optimality over arbitrary moments.
