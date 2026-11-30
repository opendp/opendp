# Shared quartic spectral certificate for moment change

2026-11-30, ALG-095. Continue GLOBAL_MOMENT_DESIGN, not feature expansion. Ideal arithmetic. No production/sibling changes; agents paused.

## 1. One PSD majorant for arbitrary fixed-shape quadratic changes

Use the shared old/new variables of the previous transition reduction. Normalize each independent private Euclidean block z_a to ||z_a||<=1; append a scalar block c=1 to homogenize fixed public features, constants and shape/count. A block with a different cap is absorbed into the coefficient matrices. All retained change coordinates now have form q_i(z)=z' Q_i z for real symmetric Q_i. This is a property of the selected bilinear moment algebra, not a requirement for time kernels to commute; symmetrize the full quadratic coefficient even for oriented cross-lags.

Let H>=0 be any chosen precision on independent moment coordinates. For symmetric X define the self-adjoint operator
    R_H(X)=sum_ij H_ij Q_i X Q_j.
It maps symmetric matrices to symmetric matrices (use symmetry of H). For the actual rank-one lift S=zz', we have the exact identity
    <S,R_H(S)>=q(z)' H q(z).
Indeed tr(zz' Q_i zz' Q_j)=(z'Q_i z)(z'Q_j z). This rearranged quartic Gram representation differs from the usual PSD operator X -> sum H_ij Q_i <Q_j,X> on arbitrary higher-rank or indefinite X, although they agree on the rank-one lift. The rearranged operator can be indefinite. Do not take its spectral radius/absolute eigenvalue; only an upper Loewner bound matters.

Decompose Sym into orthogonal block-pair subspaces: one symmetric diagonal block per a, and each pair of transpose off-diagonal blocks a<b. Denote the orthogonal projectors by E_g, g=(a,b), and b_g=1 for diagonal and 2 for off-diagonal. The rank-one lift satisfies
    ||E_aa S||F²=||z_a||^4<=1,
    ||E_ab S||F²=2||z_a||²||z_b||²<=2 (a<b).
The factor two is essential in orthonormal svec coordinates. If lambda_g>=0 and
    R_H <= sum_g lambda_g E_g       (operator Loewner order),
then for every admitted z
    q'Hq <= sum_g b_g lambda_g.
This is one sufficient certificate for every such moment workload, with no assumption that the rank-one lift relaxation is exact. In particular, impose sum_g b_g lambda_g<=1 to calibrate normalized precision. These are convex constraints jointly in H and lambda. Any linear transformation of q (selection, exact quotient, trace factor) is handled by transforming Q or H, not deriving a new sensitivity formula.

Equivalently choose any positive probability vector p over block pairs and put D=sum_g (p_g/b_g) E_g. Since <S,D S><=1, a safe squared upper radius for fixed H is max(0,lambda_max(D^-1/2 R_H D^-1/2)). The optimizer is not trusted to produce an upper bound: explicitly verify R_H<=r² D. Using lambda variables is a convex semidefinite formulation for a fixed radius or minimizing radius squared; positive p is just a convenient parametrization for numerical search. One may combine multiple algebraically equivalent quartic representations as additional Gram freedom, but no such search is needed for this result. The ordinary outer-product Gram with diagonal pair majorants was too loose in the diagnostic (radius >1.13 near the floor). The rearranged form captures cancellations that are invisible in that Gram; these are exact polynomial identities, not a new workload.

## 2. Connection to global precision design

This is a direct convex outer constraint on the Gaussian-design problem min tr(W H^-1), in lieu of a sampled contact oracle. It can coexist with exact finite contacts in the commuting orthogonal-mode cases and other stronger analytic certificates. For a fixed public shape or a public finite collection of transition types add the same operator constraint for each, with independent auxiliary lambda per type and common H. No private shape is consulted. For a continuum of public shapes, a certified uniform majorant or separation argument is still required. A feasible H gives a valid ideal-arithmetic upper bound; an actual neighboring contact remains a lower bound. Optimizing the relaxation need not attain the globally optimal mechanism for the exact change body. A full joint H optimization was NOT executed in this iteration; the example fixes source H and optimizes/checks the scalar spectral majorant.

For a linear encoder E, set A_l=sum_i E_li Q_i. Then R_H(X)=sum_l A_l X A_l. An operator-vector product can exploit public path/bulk and shift factors without a fourth-order tensor or expanded lagged data Gram. Nevertheless the symmetric lifted space dimension is n(n+1)/2 where n is the reduced public numerical variable dimension; dense SDP or Cholesky on that space can be expensive even though independent release size is O(p d²). This is an offline geometry candidate, not a suggested new runtime solver. No efficient uniform decomposition in feature width, depth or T established. It does not by itself resolve irregular schedules or deeper normalized shape maximization.

## 3. One-level equal-length normalized longitudinal reference

Use ALG-093/094 three-trajectory reduction (two fields, one old person-bulk mode), T=8, M=128 or F=16 persons, two positive symmetric lags, one raw scalar predictor of radius one, literal intercept normalized energy .5, scalar bounded response. Source count/trace/modal/lag/shape norm unchanged; the independent quotient is isometric. Old average and contrast share field energies; new leaf has separate field energies. On this relaxed sector Frobenius domain use old X (16 coordinates), old y (16), new X (8), new y (8), c (1) for m>=2. Thus n=49 and symmetric lift dimension 1225, only 15 pair weights; smaller for m=0,1. This calculation is for ONE raw predictor; does not certify other feature widths. The previous source analytic radius .66874399035 applies in this case. Attainable constant antipodal witness .54182063454 at m=16.

Uniform occupancy is handled by previous results, not private calibration: m=0,1 explicitly (empty design is zero); for 2<=m<=15 the change for fixed reduced trajectories is affine in x=1/(m+1), so endpoints m=2,15 suffice by convexity, and the relaxed trajectory domain does not change. m=16,17,18 checked explicitly; m>=19 uses previous raw/whole-group certificate (C+R)/(m+1)<=.59832570442. No root search, private occupancy or bound on institution size is needed for this example.

Executed final reference script with four explicit positive integer block-weight arrays, normalized to probability vectors. For each of seven cases independently calculate the largest eigenvalue of the full rearranged weighted symmetric operator and verify Cholesky of .616² I minus that operator. This is ordinary floating-point verification with margin, not outward-certified PSD arithmetic. Also 350 random homogeneous coefficient/lift identities and inequalities, all passed. The first optimizer (straight outer Gram) failed utility; preliminary rearranged power/ARPACK optimization started at an all-ones vector and missed a symmetry sector, producing overly optimistic estimates. Full-spectrum checks caught this. Random start optimization had occasional nonconvergence/overflow; use explicit rational weights checked independently of optimizer. No claims based on the optimizer status. Weights are reused for m2/15 and m16/17/18, simplifying the example.

    m       spectral radius       lifted dimension
    0       .24387095238          153
    1       .35116656971          561
    2       .43040698103          1225
    15      .61520763096          1225
    16      .61559201994          1225
    17      .58326499799          1225
    18      .55415785571          1225
    >=19    <=.59832570442        analytic tail

Uniform numerically verified candidate .616, variance ratio .84848005863 versus previous radius .66874399035 (15.15% less Gaussian noise variance). Radius ratio to actual witness 1.13690760509 (prior 1.2343). This is a numerical candidate for an ideal-arithmetic Loewner certificate, not a new mathematically outward-certified decimal radius. The theorem is exact when PSD condition holds; verify via interval/exact arithmetic before adopting in trusted code. No new fitted risk comparison, no general claim for multiple predictors, no production changes.

Run OPENBLAS_NUM_THREADS=1 python check_quartic_final.py, local executed and committed blob 3230c2428bf2acede6147a3a7ef0091b525d5774. Imports prior transition equations; earlier remote script had a disclosed byte-hash discrepancy from the local version (same relevant functions), so the executed final script itself is byte-verified but its full dependency tree is not. Dense public diagnostic only, not a production benchmark. Source analytic calibration remains fallback.

## 4. Design decision

The most useful result is the common linear PSD constraint R_H<=sum lambda_g E_g, rather than the narrower radius improvement. It integrates with the same global Gaussian precision objective without optimizing a separate nonconvex direction search for every model. Unlike an exact contact theorem it is a relaxation; measure its gap on actual domains and its offline computational complexity. Do not replace the exact finite modal contacts by this heavier certificate. Next gate: compress the operator using symmetries and test a genuinely joint target-loss precision optimization or show that the relaxation/cost is prohibitive. Need broader widths and standalone temporal cases, and a uniform deeper hierarchy shape argument; no feature growth to substitute for these gates. Preserve natural-moment scope and O(p d²) actual temporal accumulation/release. Agents paused.
