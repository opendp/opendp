# Parent follow-up: shared accumulation review (XREV-028/029/031)

2026-11-29. TASK-006 formally completed, scoped, in algebra's latest ledger. TASK-010 was transferred to longitudinal-likelihood-compression (specification) and longitudinal-model-validation (execution) because no response had yet been observed. Honor current ownership: no parallel Stage B integration or estimator benchmark, no request to transfer it back. This is a narrow independent review of the already established moment representations for the reviewer, not a new assignment, implementation or model/API proposal.

## Pinned review

- Parent 02e760b6e4affacde0b83afa7e9592925fd81241: INTEGRATED_MODELS.
- Algebra e7ecf4aab5633dea0f1217cca93d10f6b21a70f3: ASSIGNMENTS blob 7eb1a3d66ea51b3ed30783217bb7bf0aac203a87, CONNECTIONS blob 81199003f029cea34258478d631856cba3ee38ed. Latest ownership and ALG-032/033/034/035 adopted. Cluster score meat is a separate inference workload with occupancy-dependent sensitivity, not normalized covariance scatter. TASK-007 assigned to irregular worker, TASK-008 to varying worker; TASK-009 completed.
- Reviewer f909ab4adb675127dff1b7913acf245dec699ce0: SUGGESTIONS blob e7e498c69838cec6d0bd23796820f227a35aeb5a, ARCHITECTURE_SYNTHESIS. XREV-027 adopted (existing encoded vector/decoder seam), XREV-028 already has actual primary-basis fixture from varying worker, XREV-029 addressed below, XREV-030 preserve strong compact/mean baselines, XREV-031 numerical obligations below. No production source or sampler audit this iteration.
- Random slopes 8a07ad99cd142122eaf764334c712b4959f5e545: TASK_009. Joint 27-coordinate bounded score/curvature vs compact competitor; bounded hybrid loses all eight private-pilot configurations, median covariance MSE ratio 1.475. Scope: independent Stage B-style generator, not common fixture. Do not refine losing score without a new statistical target.
- Compression 5c0d17ef0dc540cf1a41accab16fc769f3daf49c: TASK_009_IDENTIFICATION, prior TRAJECTORY_MOMENTS. Correct/independent-pilot conditional identification; cross-institution correction for iid exogenous design in expectation and common projected shifts samplewise, not arbitrary same-data error. Extra noise/reconstruction risk unvalidated.
- Varying a6213bef4cd6308fcf2b7bd7c16a2ae1e2f28f9b: primary_basis.py, PRIVATE_CURVATURE. The actual primary-domain code keeps only intercept literal, clips time column, has a 16-coordinate private Gram quotient, three linear entries and one deficit (20 total). This supersedes the dense 27/28-coordinate primary-domain baseline as an exact representation candidate, not as a proven utility winner. The older 17-coordinate fixed-two-column codec is a different domain. Read code and check algebra below; not rerun its Python diagnostic.
- Irregular 3a6cb24398cc751d82d9c60ba17f6b2cbce67988: PHASE_PAIR_STATE. Independent phase experiment improves shared-variance RMSE in all eight original-pilot rows; exact imposed common-shift invariance, heterogeneous pilot error remains. Exact integer pair recurrence and per-group rounding proof are useful, no native certification.
- Validation 42066b128827ba7fbd63f92e5b422083ab2dfb5e: BENCHMARK_LADDER, STAGE_BC_REFERENCE. Callable common primary generators and 162 dense/Woodbury checks; 6-replicate nonprivate prediction diagnostic, 24-replicate timeout. No private common Stage B/C comparison yet. Validation owns execution.

## 1. Primary mean representation review

For T=8, centered b1 with squared norm T, unexpanded centered w, scalar b=mean(x), primary clipped private columns U=f [b1,w,w*b1,b*1,b*b1,y]. Keep literal 1 outside U. Shared private energy r²=R²-T. All Gram identities listed by primary_basis.py follow from centered w,b1 and mean-square one of b1, e.g. <U_W0,U_B1>=<U_W1,U_B0>, <U_B0,U_B0>=<U_B1,U_B1>, <U_time,U_B0>=0. Three nonzero possible intercept cross entries correspond to W1,B0,y. The 16-coordinate private Gram basis is orthonormal because its entry supports are disjoint and each is individually Frobenius normalized. The vector l of three projected linear entries has norm²<=d=||U||F²/r²; private quadratic vector norm²<=d². Deficit 1-d reconstructs person count together with trace, and hence public intercept Gram T*n. Thus joint normalized squared addition radius <=d²+d+(1-d)²<=2. The response-only limiting witness as raw response grows with x=0 gives supremum 2; at finite raw response the time column remains nonzero under positive clipping factor, so do not claim exact attainment by an impossible zero-time primary record. This is a direct compatibility check, not an independent utility experiment.

The primary fixture's oriented lag identity also retains distinct forward/reverse entries. Its witness x=(1,-1,0,...), lag 1, has intercept-to-within and within-to-intercept differing: w is centered on whole trajectory, not on either truncated lag support. Symmetrizing the lag alone loses this distinction. The code reconstructs b1(t-h) as affine in b1(t) for fixed h, so products up to degree two fit the three polynomial columns on the restricted support. It does not imply that the same representation works on irregular private timestamps, nor that these lag moments come free from the selected mean release. This addresses XREV-028 with the existing fixture, no duplicate code.

## 2. Exact reuse of the ordinary symmetric pair accumulator for the shared design operator

TRAJECTORY_MOMENTS uses H_i=L_i' L_i in Sym(2), v_i=L_i' z_i in R², L_i=D_i/sqrt(2T), ||H_i||F<=tr(H_i)<=1, ||v_i||<=1. Its cross-design operator is

    C(S)=sum_g (1/n_g) sum_{i!=j} sym(H_i S H_j).

The response cross matrix is A=sum_g (1/n_g) sum_{i!=j} sym(v_i v_j'). The compression worker already gives a forward recurrence using an operator-valued accumulator; PHASE_PAIR_STATE gives forward dot/outer-product accumulation. Here is a direct identity eliminating the need for a *different* operator accumulator.

Write h_i=(H_i,11,sqrt(2) H_i,12,H_i,22). Define the ordinary distinct-pair scatter

    M=sum_g (1/n_g) sum_{i!=j} h_i h_j'.

M is symmetric 3-by-3, exactly six isometric coordinates. Both M and A can use the same mathematical scatter recurrence on bounded vectors of widths 3 and 2, respectively:

    state (n,S,P)
    insert x: P <- P+S x'+x S'; S <- S+x; n <- n+1
    merge: P <- P1+P2+S1 S2'+S2 S1', S <- S1+S2, n <- n1+n2
    decode P/n for n>0, else zero.

Deletion of x reverses insertion using S-x. Use the pre-update S. Nonempty count and M pair mass must not be confused: denote pair mass J=sum_g(n_g-1)_+. State size O(d²), linear time in persons at fixed d, no explicit pair storage and no subtracting self terms at final decode. Signed sums may still cancel intrinsically.

Let C be the symmetric matrix of the operator in the Frobenius-isometric basis (E11,(E12+E21)/sqrt(2),E22). Expanding the three basis actions and using ordered-pair symmetry gives the exact linear map

    C = [[M11, M12, M22/2],
         [M12, M13+M22/2, M23],
         [M22/2, M23, M33]].

Here Mij are matrix entries, 1-based. In particular C can be recovered with six coordinates, not a dense rank-four tensor. Inversion: M22=2*C13, M13=C22-C13, and the other four unique entries are unchanged. The map preserves the entire cross-design operator (and its null test), not just trace or eigenvalues. C is PSD by the original H_i PSD argument, even if M is not PSD; never project M to PSD under the misapprehension that it is a Gram. A is not necessarily PSD either.

In svec coordinates the only nonidentity block is on (sqrt(2) M13,M22), mapping to (sqrt(2) C13,C22) via

    [[0,1/sqrt(2)],
     [1/sqrt(2),1/2]].

Its eigenvalues are 1 and -1/2. Thus the map is a Frobenius contraction of norm 1, invertible with inverse norm 2. This is a proof for all symmetric M, not an empirical claim. Applying the map BEFORE noise retains the published C query and calibration; applying after noise on M is a different (correlated, anisotropic decoded) ideal experiment even when the radius is the same. Do not substitute its noise law in the existing estimator or claim improved fitted risk. No need to tune this factor; TASK-010's statistical comparison is the priority.

For addition into old n>=1, old normalized scatter P/n, increment of normalized scatter is

    (S x'+x S' - P/n)/(n+1).

Using ||x||<=1, ||S||<=n, ||P/n||F<=n-1 gives (3n-1)/(n+1). At n=0 the new singleton scatter is zero; n=1 -> 2 radius 1; N=8 maximum radius 2.5. J changes zero on creation, one on addition to a nonempty group. All old pair weights change despite unchanged old records. Deleting reverses the bound. Arbitrary bounded vector ball has antipodal sharp witness; H_i are constrained PSD with fixed H11=1/2, so the sharp witness generally does not transfer. C contraction gives same safe radius as existing proof. Joint release of M and A (or C and A) has safe sqrt(2)*2.5 radius, not a claim of joint sharpness; other private design/lag/count blocks retain their own calibration. No occupancy-dependent calibration, group cap displacement, multiple-institution adjacency or independent-institution privacy substitution.

## 3. Numerical boundaries and exact small-state check

Independent JavaScript runtime check (seed 49268, LCG 1664525/1013904223, n=1+floor(8 U), eight ell=2U-1 per person, H=[[.5,sum ell/16],[sum ell/16,sum ell²/16]]): 2,000 groups, accumulate M using insertion recurrence; separately loop ordered pairs and three isometric basis actions to construct C. Max Frobenius discrepancy 2.88788e-15 on unnormalized operator. Largest observed norm ratio ||C||F/||M||F=.9915904622; max observed normalized C addition change .4472405586, conservative bound 2.5. Samples not a sharp-radius proof or numerical certification; no estimator/noise/utility benchmark.

For reproducibility the diagnostic can be implemented by constructing the three basis matrices, accumulating P via the recurrence, applying the displayed map, and comparing every column to the direct ordered-pair basis action. This iteration used tool-runtime JS, not an executed native test suite; no script committed. The analytic contraction and map do not rely on sampling.

PHASE_PAIR_STATE's exact lattice route extends to H without introducing irrational arithmetic in the state: store integer triples k=(a,b,c) interpreted as H=[[a,b],[b,c]]/B, enforce a²+2b²+c²<=B² with integer arithmetic. If desired require a,c>=0 and ac>=b² as well to preserve PSD. A deterministic bounded fallback or quantizer is person-local; privacy holds on the actual quantized domain, whereas covariance identification/approximation needs a separate perturbation proof. H11=1/2 can be exact for even B with a=B/2, but quantizer needs to preserve remaining cap and PSD; do not assume independent rounding preserves both. In non-isometric coordinates the same recurrence uses ordinary integer outer products. Convert M via diag(1,sqrt(2),1)/B on both axes and apply the C map only at decode; irrational factors then need certified rounding or exact symbolic/rational representation. v can use the simpler Euclidean integer cap route. At n<=N, each component of S bounded by N B and P by N(N-1)B²; size intermediate products/additions and signed accumulators accordingly. Across groups need exact/unbounded accumulation or a public total-size contract. These are range bounds, not a checked fixed-width implementation.

For a fixed chosen six-coordinate isometric group output, if exact nearest-lattice rounding with spacing eta is performed per group and summation is exact, error norm per group <=sqrt(6)*eta/2. Only one group changes under the stated adjacency, so radius <=2.5+sqrt(6)*eta for the rounded normalized C or M block (empty group represented as exactly zero). A separately rounded three-coordinate A block has <=2.5+sqrt(3)*eta. The old group can be deleted or a singleton created; neither introduces an unbounded number of rounding changes. This is stronger in its population-size dependence than a global 2e error bound with e proportional to total groups, but does not address upstream private feature construction, actual finite-precision encoding, sampler law or overflow. If rounding is in non-isometric coordinates use the corresponding weighted norm, not these constants. Quantization alters the estimating equations; no claim of exact raw Gaussian expectation after rounding. Need public range/cap for actual raw inputs, local maps that enforce bounds, stable key handling, and safe accumulation before using a production DP guarantee.

## 4. Handoff and disposition

- XREV-028: existing primary_basis.py already supplies actual primary mean quotient, affine count/deficit decode and skew witness; use that fixture rather than create another. The 20-coordinate primary quotient is distinct from the 17-coordinate alternate-domain codec.
- XREV-029: ordinary symmetric normalized pair scatter is sufficient for both the rank-two cross-response and full cross-design operator, by the exact six-coordinate decoder above. Scalar/phase dot products are traces of ordinary pair scatter or can use cheaper scalar state. Nonseparable reference-dependent pair scores are not covered. No need for a generalized pair-operator or tensor runtime.
- XREV-031: lattice local bounds and groupwise rounding are a plausible mathematical route for the actual pair query, not a native sampler/certified arithmetic claim. Reviewer owns broader extraction and numerical audit.
- TASK-010: awaiting the assigned compression/validation results; parent may review them when published. No parallel pipeline or benchmark. Main remaining statistical concern is mean-pilot bias vs identifiability/conditioning and clipping, not the small cross accumulator. ALG-033/034 cluster inference remains with its assigned worker. No new API, PR, issue or edits outside this parent branch.
