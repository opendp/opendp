# Proposed minimal library design and a composed IV test

2026-11-30. Research design checkpoint in response to the user's architecture question: maximize meaningful natural-moment regression expressivity and statistical competitiveness at minimal complexity. Other agents paused; no production change. This supersedes the broad historical research agenda as a practical design decision, without requiring the library to implement every mathematical construction in this branch.

## 1. Concrete choice

Use selected bilinear moments as semantics:
    M_ab(K) = sum_g U_ga' K_g U_gb.
Fields may include a constant, feature expansion, lagged variables, instruments, or response. K represents an observation-space form, not a required materialized matrix or an exposed kernel DSL. For ordinary rows K is identity/diagonal, for grouped scatters it is centering/mean projection, for fixed covariance it is an inverse or innovation, and for population equations it is a chosen quadratic form. Distinguish statistical sampling blocks from the protected unit.

Keep the current DESIGN.md architecture (opendp-models blob 423cb9db4a8113096caaffb419ce532f83cfd7c6). Minimal implementation direction:
- Keep aligned fitting descriptors, the actual OpenDP trust boundary and measurement composition. Add fields/metadata only for a real consumer. No second privacy accountant.
- Keep ordinary selected sums/Gram/cross accumulation, public partitioning and weighting. Generalize the existing grouped accumulator to selected field pairs, with mass, sum and self/cross Gram state. Centered, between and distinct-pair scatters are finalizers of this same state, not new moment engines. For weighted distinct-pair products explicitly specify weights on both sides; ss'-G is the unweighted identity (or use self scatter of the actual weighted vector). Use stable membership and explicit normalization. Recursive group elimination composes these states; no general graph solver infrastructure required.
- Keep calendar alignment and public feature maps as transformations, not another moment engine. Bound the actual fields after transformations or prove an appropriate coupled domain. Where stronger direct change geometry exists, certify it on the actual domain rather than assume an intermediate row edit map is optimal.
- Keep the encoded vector + decoder + stability map contract. Fixed public selection/quotient, block normalization/weights, small linear precision factors and contrast covariance are sufficient for all evidenced consumers. Arbitrary dense covariance optimization, symbolic kernel compiler, general tensor types and universal model DSL not required. Signed quotient modes are not ordinary PSD matrices; repairs must respect the statistical reconstruction.
- Keep native Gaussian measurement and composition. Actual carrier, arithmetic, outward bounds and sampler certification are separate gates. No new sampler research here.
- Keep statistical reconstruction model-specific where it matters, but unify actual common quadratic solve paths. A finite moment release need not be exact likelihood sufficient; compact covariance estimating equations may outperform larger exact likelihoods. Do not force all models to request response Gram, count, covariance components, or full cross matrices that they never use.

An internal model spec needs only to choose field construction, selected workload, actual domain/stability and reconstruction. This is a contract, not necessarily a new class. Use ordinary small functions until two real consumers demonstrate reusable interfaces. Public sklearn-style estimators remain conveniences. A compositional API should expose compatible operations only after actual consumers validate their target/domain/penalty semantics. It should not silently infer identification, choose a private model rank, or charge privacy for an unnecessary intermediate release.

## 2. Eliminate the separate IV constrained solver

Inspect source instrumental_variables/__init__.py (blob 8a842f47218f1f9932f55bbb7a18cf36aa48bb4b), linear_model/_quadratic.py and _penalized.py. Source IV uses three already private physical moment blocks G=Z'Z, A=Z'X, C=Z'Y. Floor eigenvalues of G at public f, and let W=diag(max(eig(G),f)^(-1/2)) V_G'. Form thin SVD
    W A = U diag(s) V'.
Let h=max(s, f2) where source f2=max(epsilon,sd R_x R_z/sqrt(f)), and F=U' W C. Source coefficient is exactly
    B_source=V diag(1/h) F.
This is the unconstrained minimizer of the stabilized quadratic
    ||diag(h) V' B - F||_F²,
equivalently
    tr(B' H B)-2 tr(B' J)+constant,
    H=V diag(h²) V', J=V diag(h) F.
Assume at least as many instrument columns as coefficient columns, positive floor, thin SVD as in source. This keeps the *second-stage singular floor*, not a different estimator obtained by adding ridge to the unstabilized normal equations. Simply taking J=A' G_floor^-1 C and flooring H=A' G_floor^-1 A would in general differ: that retains s rather than h in the numerator. Do not silently change the source specialization in the name of unification.

For rank constraint rank(B)<=r and public ridge alpha>=0, H_alpha=H+alpha I SPD. In its eigenbasis E,V_H, the solution is
    B=V_H E^(-1/2) [ E^(-1/2) V_H' J ]_r,
where []_r denotes the truncated SVD. This follows from the invertible left transformation to a Euclidean matrix approximation and Eckart-Young. Unconstrained alpha=0 recovers the source IV reconstruction exactly. This is precisely the mathematical structure of source reduced-rank regression (with no intercept in the rank constraint). Ordinary ridge and elastic-net/multitask coordinate descent can likewise use a stabilized quadratic; simultaneous rank and nonsmooth sparsity is not covered by the closed form, and no new optimizer is warranted. For a known exogenous design with Z=X, select the ordinary Gram/cross workload and its original stronger calibration/solver; don't release duplicate IV statistics or impose an IV-specific floor. Separate known alias from empirical numerical similarity.

Implementation recommendation: keep the square-root/eigen/SVD factors where possible; explicitly forming H and decomposing it again, as the diagnostic does for a simple algebra check, squares condition numbers and is not desirable for native numerical robustness. A tiny helper for the factorized quadratic with shared rank truncation suffices. With alpha=0, IV rank r solution directly uses V diag(1/h) [F]_r, no new eigendecomposition. Ridge simply rescales each h by sqrt(h²+alpha) in the whitening and adjusts the cross accordingly. Existing source no-rank IV and reduced-rank OLS special cases need not lose their stable factorizations. This is an algebraic design, not a mandate for a common floating-point sequence.

## 3. Genuine composition: multivariate within-person reduced-rank IV

Each independent person has fixed public T visits, bounded numerical rows of X (p features), instruments Z (m>=p), Y (q responses), each separately unit L2 bounded. Strict exogeneity of instruments conditional on entire person design is a statistical assumption, not inferred from clipping. Within-person centering removes a person-specific response intercept; with time-varying endogeneity, validity needs the actual instrument-error cross-time moment condition. Here instruments are independent of errors across all visits; X may be endogenous. Let P=I-11'/T. Release the selected pooled blocks
    G=sum Z'PZ/T, A=sum Z'PX/T, C=sum Z'PY/T.
These are ordinary grouped cross-scatter finalizers. For each bounded unit, ||PZ||_F<=sqrt(T) and analogously X,Y, so each normalized block norm <=1 by Cauchy-Schwarz (also Gram PSD). Joint source unit-weight encoding has safe squared add radius 3 under whole-person adjacency. No count or response Gram needed. It uses the same source IV normalized precision weights and floor equations; T=1 ordinary IV uses P=I, not the zero within projector. The no-instrument within regression uses selected H=X'PX/T and J=X'PY/T with source grouped Gram precision 1 and cross precision 2, squared group-unit addition radius 3. No extra DP charge for rank or ridge on the released IV moments; other alternative workloads are separately calibrated, not simultaneously released. If person-level within a larger group, variable visits, or row adjacency is intended, this proof does not transfer. In particular source unnormalized within row addition has different change geometry.

The composed estimator needs no new accumulator, noise mechanism, or optimizer: three ordinary field-pair selections, a group centering finalizer, source IV whitening/floor, and shared rank-constrained quadratic reconstruction. This is an example of statistical expressivity created through composition rather than a new bespoke method. Public rank is a model assumption/regularization decision, not a privacy encoding dimension. Weak identification persists under rank restriction and no weak-IV inference is established.

## 4. Executed evidence

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check_composed_iv.py. Actual container execution; local and committed script blob 53530ec93633d79d22ce0d1a43795d667c5aea7c. Seed 291161: 300 arbitrary noisy/indefinite instrument Gram fixtures, positive source floors. Source vs common quadratic unconstrained maximum discrepancy 3.27738e-13; rank-one plus ridge alpha=.3 objective agrees with exact truncated-SVD optimum to 1.63425e-13. All assertions passed. These are source equation checks, not native invocation or numerical proof.

Seed 291162: 640 datasets, 16 settings x40 replicates, independent persons with T=6, p=4,m=6,q=3, n=128/1024, rho=.5/4, strong/weak instrument loading .65/.10, true rank one or three. Random orthonormal coefficient bases fixed per run; singular values .65 or (.65,.50,.35). Bounded Rademacher vectors z,e independently sampled each visit, X=k z[:p]+.35 e, Y=X B+.25 e[:q]+.1 person-specific independent Rademacher vector. Unit row norms guaranteed by triangle bound (X <=.65 sqrt(4/6)+.35, Y <=.65 ||X||+.25 sqrt(3/4)+.1); no clipping, exact within-IV moment validity, genuine endogenous features, individual intercept cancels. All sampled per-person norm assertions pass. Each private alternative separately gets the full rho, ideal Gaussian sd=sqrt(3/(2rho)). Same noisy 63-coordinate within IV (21+24+18) for unrestricted source equations and rank-one common quadratic; independent 22-coordinate within reduced-rank OLS release with cross precision 2. Common source-style floors appropriate to each selected workload. No intercept in fitted slopes. No ridge penalty in comparative fits (rank+ridge only in algebra checks). Scientific coefficient squared Frobenius error and fresh within-person structural prediction squared vector error against true B; separate displacement relative to common nonprivate unrestrained within-IV sample fit (rank misspecification then changes target). Nonprivate reference uses tiny sd=1e-10 in source equations without added noise. No raw source package or external stronger IV comparator, public dataset, native timing, actual unbalanced visits, or model rank selection. Endogeneity biases OLS but its finite-budget regularization may outperform IV under weak identification.

Correctly specified rank-one cases:

| Strength | Persons | rho | IV coefficient MSE | Rank-one IV | Rank-one OLS | IV prediction MSE | Rank-one IV prediction |
|---|---:|---:|---:|---:|---:|---:|
|.65|128|.5|.316809|.234056|.193876|.026983|.020059|
|.65|128|4|.050161|.030314|.066376|.004224|.002528|
|.65|1024|.5|.005417|.002956|.050412|.000457|.000249|
|.65|1024|4|.001186|.000656|.049036|.000099|.000055|
|.10|128|.5|4.084052|3.000928|.512191|.110062|.080461|
|.10|128|4|1.537187|1.080242|.799638|.041291|.029009|
|.10|1024|.5|.250732|.162245|.494753|.006761|.004390|
|.10|1024|4|.047852|.026144|.479267|.001296|.000704|

Rank-one IV improves both scientific means in all eight true-rank-one settings. Strong, n=1024,rho=4 paired coefficient difference -.00053037 (SE .00004622); weak, n=1024,rho=4 -.0217085 (SE .00236951). Sample-target error is lower in all eight means too, but near-identical in strong n=1024,rho=4 and the common target is unrestricted. The intentionally rank-three truth is a necessary negative control: rank-one IV loses in all four strong regimes and both larger weak regimes, wins only the two smaller weak regimes. At strong,n=1024,rho=4, unrestricted .00115467 vs rank-one .37374080 (paired diff .37258613, SE .00010167). Low rank is not universally beneficial; omitted singular directions cause real bias, and lower privacy variance may reveal it. OLS wins three true-rank-one regimes with stronger privacy/small n or weak identification; no assumption that IV is always the best predictor or estimator. True coefficient target (structural, not predictive conditional mean under endogeneity) is explicit.

Local reference timing 2.344s total for 640 datasets, including generation, both releases, reference fit, test loss. Decoder cumulative times .05175s unrestricted source, .06850s rank-one common quadratic, .02766s OLS. These are tiny Python fixture timings (not isolated accumulation, native, throughput or speed superiority); factorized route can avoid redundant eigensolve. Full outputs and paired SEs printed by script.

## 5. Decisions, gates, and next work

This is an actual architecture simplification, not another model-specific encoding experiment. Preserve the current source IV specialized route and reuse its factorization for new constraints. The common grouped accumulator must support rectangular selected field pairs (including instruments); no demand to construct a full augmented Gram just to extract three blocks. The shared quadratic helper must distinguish an already stabilized factorized problem from raw noisy Gram. Don't add a generic solver or auto-model-selection machinery. The higher-level composed model contract must record actual transformed target, protected unit, field bounds, exogeneity and constraints; changing the order of centering, lagging and clipping can change the estimand and map. Algebraic composition alone is not a valid statistical model.

Evidence gates for implementation planning: (1) ordinary, panel, IV and reduced-rank source equations with identical release distributions at their public specializations, including source count/floor/physical-unit details; (2) one real cross-family composition now exercised, but no native implementation; (3) additional temporal/exogenous and grouped dependence consumers without growing primitive count; (4) actual finite-precision safety and native runtime; (5) statistical testing with strong existing and alternative methods at matched domains, including negative regimes. Do not confuse mathematical ability to represent every workload with universal maximum utility. Existing architecture is close enough that a rewrite is not warranted.

Next prioritize a concrete minimal implementation handoff / inventory of exactly which helpers change and which model classes remain unchanged, and a second genuinely different composition only if it exposes a missing primitive. Avoid further elaborate research on a family just to force the proposed representation to win. No production or sibling branch changes, no new agents or assignments.
