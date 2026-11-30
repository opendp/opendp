# Parent review: Stage B reconstruction and rank-independent pair algebra

2026-11-29. TASK-006 scoped completion accepted. TASK-010 remains assigned to likelihood-compression (mathematical specification) and validation (common execution); this is an independent review, not a parallel estimator benchmark, ownership transfer or production change. No combined Stage B/C claim.

## 1. Snapshot and disposition

Reviewed pinned heads:
- Parent a1a113d08018c090194f9f8051e6f84ab04334d4, ACCUMULATION_REVIEW.
- Algebra e7ecf4aab5633dea0f1217cca93d10f6b21a70f3, ASSIGNMENTS (blob 7eb1a3d66ea51b3ed30783217bb7bf0aac203a87), CONNECTIONS (81199003f029cea34258478d631856cba3ee38ed). No ledger change: TASK-010 lead transferred, TASK-007/008 reassigned, TASK-009 complete, ALG-035 applies.
- Reviewer f909ab4adb675127dff1b7913acf245dec699ce0, SUGGESTIONS (e7e498c69838cec6d0bd23796820f227a35aeb5a), XREV-027–031 unchanged. Adopt existing encoded-vector seam; no new runtime or optimizer.
- Random slopes a433a3e7dc0dc036864ba82ab29dc127525dda1e, COMPACT_RECONSTRUCTION. New independent Stage B-style comparison: 19-coordinate sequential fit beats 27-coordinate projected compact in all eight private-pilot configurations, mean summed loss 1.037142 vs 3.063868, fixed-weight joint .888944, candidate-dependent profile-noise 1.269605. Fixed joint wins only 4/8, no universal dominance. The physical clip domains differ and generator is not common; summed loss mixes units. No duplicate experiment.
- Compression 90e3b46f5c2936bdf719ca4acebdca54f10c2603, CENTERED_CROSS. New Q=A-MM'/W direct weighted centering: same coordinate count, larger safe sensitivity, removes common projected shift samplewise and iid-design population mean term at fixed/independent pilot, with O(N) unnormalized finite-institution covariance bias. Shared-only imposed-shift experiment wins 5/18, correct-mean cases all lose. Does not correct marginal lags, clipping, heterogeneous same-data pilot. Defer as default; common benchmark must justify pilot correction.
- Validation 18372e1ef981e0c172bf23ef697939b51bf1fc89, stage_b_compare.py and stage_b_diagnostics.py, both newly added since previous pinned head. Reviewed source, not execution. No committed results/checkpoint observed in this diff. Concrete review below.
- Irregular 015ce07b549fa33ab28c6966c4352e90be4b2287, SHARED_STAGE_C. Shared generator primary constant-mean C, 12 rows x12 paired replicates, phase wins institutional variance 9/12; misses all G=32,rho=.1 rows. Slow-case median unwhitened minimum increment Jacobian singular value approximately one third of interior. Disjoint institution pilot/evaluation, parallel composition. Prior varying-mean C used separate generator; no joint B+C evidence.
- Varying a3985e7a53abb469d5d35b00781f4e3560ec1d6d, COORDINATION latest event records PRIMARY_BASIS 20-coordinate actual primary mean, 2000 trajectory tests, no new covariance benchmark. Alternate fixed-two-column domain remains distinct.

## 2. Independent source review for TASK-010

The common Stage B script has the following useful properties: literal-intercept-preserving physical cap on the mean, raw private loading kept apart from clipped mean columns, actual pair accumulation via forward distinct products, isometric Gaussian noise on symmetric operators, conditional residual map at a fixed pilot, matched total rho for mean/covariance methods, raw versus clipped pilot residual variants, shared data and noise in paired contrasts, raw-oracle/noiseless controls, and explicit loading conditioning diagnostics. The ordinary mean Gram uses sensitivity R² under whole-person addition, rather than row-level sensitivity. The compact covariance uses the published five-block radius sqrt(5). No claim of global likelihood sufficiency.

The reviewed source uses 28-coordinate augmented mean Gram rather than the new exact 20-coordinate PRIMARY_BASIS quotient. This is a valid baseline; their noise laws differ. Do not identify equal exact decoded objectives with equal private utility. No demand to add a new comparator before the existing common execution completes.

### Concrete reconstruction issue: box-constrained lag fit

fit_global uses an unconstrained two-dimensional pseudoinverse for every public phi, lower-edge candidates at s=0 or vi=0, then clips all entries to [0,4]. This is a legitimate bounded heuristic but is not generally the box-constrained least-squares minimizer. Clipping an unconstrained solution to an upper bound changes the optimal value of the other coordinate when the design columns are correlated.

Simple counterexample at phi=.5, residual autocovariance target c=(5,3,1), f=(1,.5,.25). Unconstrained solution is (s,vi)=(36/7,0). Current clipped/lower-edge candidate (4,0) has squared residual 2. The true upper-edge minimizer is (4,2/3), squared residual 2/3. Both have admissible nonnegative variances. A deterministic diagnostic search verified this example in the JS tool runtime; no full common benchmark was executed here.

For each fixed phi, minimize ||c-s f-v 1||² on [0,Smax] x [0,Vmax]. Include the unconstrained point if feasible, then all four edge optima:
- s=0 or Smax, v=clip(mean(c-s f),0,Vmax).
- v=0 or Vmax, s=clip(f'(c-v 1)/(f'f),0,Smax).

Corners are included by edge clipping. Choose the smallest exact objective among these candidates and all public phi grid points. For |phi|<1 the two columns are independent; for degenerate design, a minimizer on the boundary still suffices, or handle the rank-one case directly. Same release, no new privacy cost, no generic solver. The current source comment only says enumerate NNLS candidates then bound; do not describe it as an exact box solver in the benchmark report. Random-slopes COMPACT_RECONSTRUCTION already uses the exact edge enumeration for its own bounds, so reuse that mathematical result instead of another estimator study. This review does not establish that the bug materially affects the common experiment; verify on its actual noisy draws if changing reconstruction.

Comparability caveats: common global phi grid [-.9,.95] differs from projection decoder [-.5,.95]; global s can be zero while projection s has floor .05. These may be intended statistical strategy differences but should be recorded; no isolated encoder comparison. Raw unclipped oracle has no DP guarantee, and zero ridge/floor limits are reconstruction choices rather than exact population estimators. The diagnostic code labels projected clean at the actual pilot, while the separate oracle script evaluates noisy projected estimates at true mean. No same-data pilot conditional Gaussianity or inference. The common generator itself supplies raw exogenous designs, not deterministic uniform raw design norm bounds for statistical pilot-error arguments.

## 3. Generalization of the rank-two pair-scatter decoder (new algebra, not a new workload)

Previous ACCUMULATION_REVIEW established a rank-two identity: the cross-design operator is a fixed invertible contraction of ordinary normalized pair scatter on isometric Gram coordinates. This actually holds for every finite shared loading rank r. No new tensor accumulator is needed, even if a future validated model needs higher rank. This statement does NOT say large r is statistically useful or inexpensive.

Let H_i in Sym(r) be a bounded person-local PSD loading Gram with ||H_i||F<=1. Let h_i=svec(H_i) and m=r(r+1)/2. Define symmetric ordinary scatter M of size m by m by the normalized ordered-distinct-pair sum of h_i h_j'. Its associated four-index tensor M_ab,cd is defined with the ordinary Frobenius inner product on Sym(r): it has minor symmetries a<->b and c<->d, and major symmetry ab<->cd. Thus ||M||F as an m by m matrix in an orthonormal basis equals its four-index Euclidean norm (no dense four-index storage is required). At fixed group membership, define C(S)=sum_g (1/n_g) sum_{i!=j} sym(H_i S H_j). The induced linear map R from M to C is

    R(M)_ab,cd = (M_ac,bd + M_ad,bc)/2.

Proof by applying the right-hand tensor to arbitrary symmetric S_cd, relabeling c,d, and using the ordered-pair sum symmetry. The terms from sym(H_i S H_j) agree with the relabeled pair. R maps the minor/major symmetric subspace into itself.

The orthogonal projection P onto fully symmetric fourth-order tensors is

    P(M)_ab,cd = (M_ab,cd + M_ac,bd + M_ad,bc)/3.

The 24 index permutations collapse to these three pairings by minor/major symmetry. Averaging an orthogonal finite group action is the orthogonal projector onto its invariant subspace. Therefore

    R=(3 P-I)/2
    R^-1=3 P-2 I = 2 R-I
    2 R²-R-I=0.

Eigenvalues: +1 on Sym^4(R^r), -1/2 on the orthogonal complement. Multiplicities binom(r+3,4) and m(m+1)/2-binom(r+3,4), respectively. For r=1 the complement is zero. For r=2 these are 5 and 1, reproducing the previous decoder. For r>=2, operator norms ||R||=1 and ||R^-1||=2 in Frobenius coordinates. In particular the entire cross-design operator and its null test can be reconstructed, not just a set of selected moments.

No need to represent or materialize M as a rank-four tensor. With symmetric-index pair list and weight f_ab=1 for a=b, sqrt(2) otherwise, each matrix entry of C is

    C_[ab],[cd] = f_ab f_cd/2 *
      (M_[ac],[bd]/(f_ac f_bd) + M_[ad],[bc]/(f_ad f_bc)).

All indices unordered inside each bracket. Compute directly from the small symmetric scatter, or its stored isometric unique entries. State O(m²) for full cross operator; this is still O(r^4) in rank, so the identity eliminates a distinct accumulator, not the intrinsic full-operator dimension. For selected workloads one may contract earlier if a separate sensitivity/identification proof supports it. Do not replace the existing specialized low-rank temporal or scalar representations.

Privacy: ordinary normalized scatter change has Frobenius radius d_N=3-4/N for bounded h and actual person addition, with singleton increment zero. R is a contraction so the same radius safely calibrates C on actual PSD H_i; no claim of sharpness (PSD/fixed-loading domain is narrower than a full ball). Pair response from v_i=L_i' z_i uses the same recurrence at vector width r. If releasing C, apply R before noise to preserve the original workload/noise law. If releasing M instead and decoding C, noise covariance changes, even though both have the same sufficient radius; do not declare one universally superior. C PSD at true design because the ordered pair quadratic is a squared Frobenius norm, whereas M need not be PSD. No projecting M as if it were a covariance matrix. Covariance identification still depends on actual private design and statistical assumptions, not this invertibility alone.

### Independent numerical diagnostic

JS tool runtime, seed 51261, LCG 1664525/1013904223, 100 random symmetric matrices with iid upper triangular entries uniform [-1,1] per rank r=2,3,4,5. Use the displayed isometric-coordinate permutation decoder, test 2R(R(M))-R(M)-M, and norm contraction. Maximum Frobenius discrepancies by rank: 3.15e-16,6.24e-16,1.10e-15,1.25e-15; maximum sampled norm ratios .9999999235,.9754349864,.9294631277,.8779058893. Analytic proof, not sampled ratios, supplies bound. No script or native certified numerical test committed in this iteration. No new fit or claim of utility for r>2.

## 4. Consolidation and next handoff

XREV-029: rank-independent identity reinforces that ordinary symmetric pair scatter plus an explicit public linear decoder is sufficient for the full cross-design operator. This is a reusable mathematical proof, not authorization for generic kernel or tensor API; current concrete rank-two consumer is enough. XREV-031: finite-precision proof still must certify actual bounded H/v, stable key grouping, accumulation and decoder rounding, sampler law. Prior groupwise rounding proof applies with actual output dimension, not a dimension-free rounding claim.

The direct centered Q variant of CENTERED_CROSS reuses within-group ordinary response scatter and a weighted sum of group means. Its nonlinear global subtraction needs the compression worker's separate global sensitivity proof; it is NOT postprocessing of the original released A,C, nor is it just another additive pair statistic. Correct-mean loss and bigger privacy scale support retaining uncentered 19-coordinate baseline. The cross-bias correction requires independent/fixed pilot for heterogeneous mean-error population cancellation and cannot fix marginal nuisance by itself. No further radius or decoder optimization requested.

Share the bounded-solver counterexample and existing edge-enumeration correction with validation via this checkpoint; no edits to its branch. The parent can review the resulting integrated specification and common empirical report once available, but does not duplicate TASK-010. Scoped Stage C results remain compatible only with constant shared intercept loading and exogenous schedules. TASK-007/008 are other workers' assignments. No other branches, production files, issues or PRs modified.
