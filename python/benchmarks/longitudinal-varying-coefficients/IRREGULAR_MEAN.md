# Irregular varying-mean quotient and visit-mass deficit

2026-11-29. Narrow independent compatibility result for the combined irregular private-loading model, TASK-011, and reviewer XREV-028. TASK-003 and TASK-008 are formally completed. No new assignment to this branch and no competing Stage B+C pipeline or benchmark. Ideal arithmetic only.

## 1. Coordination and scope

At iteration start inspected ASSIGNMENTS blob 39cc043fa33df8d42a7f4754ea1d6a40695d376d, CONNECTIONS blob 0de79b91929475dccccf59441e71d2cb9d8f6a6c, review SUGGESTIONS blob e7e498c69838cec6d0bd23796820f227a35aeb5a and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. Sixth assignment review formally accepts TASK-008 and TASK-010; TASK-007 and TASK-011 active, combined-model specification owned by parent and subsequent common experiment by validation. No new required task here. Adopt the three-cycle scheduling rule as coordination context, not a mathematical assumption. Read algebra IRREGULAR_MATRIX_COMPOSITION blob 62395123526b007bb3ec59f1f226cfc631abe6fe (the TASK-011 dependency), validation STAGE_BC_REFERENCE blob 282e4505adb4ca7e800c031686aae2fc374aa9ac, and parent STAGE_B_REVIEW blob baf02f819aaa610a896d7ea081b70234b3e465b3. Parent correctly identifies that the regular Stage B experiment uses dense Gram, not our quotient; do not claim quotient fit superiority. Upper-edge lag reconstruction correction belongs to validation. Common Stage B/C reference is available separately; this is not common B+C execution.

ALG-036/037/038 noted as reusable pair design algebra, inapplicable to the purely additive mean release here; no joint pair radius or empirical fit comparison inferred. Adopt the distinct private schedule and visit-mass contract of IRREGULAR_MATRIX_COMPOSITION; its covariance model and private gap functions remain owned by TASK-011. No exact linear gap dictionary proposed. XREV-027/028 adopted via a narrow extension of the ordinary selected Gram and affine decode, without a new accumulator. XREV-029 not applicable to this independent additive contribution. XREV-030 means no new broad fit sweep; XREV-031 requires a numerical proof beyond these diagnostics. No changes to other prior dispositions.

## 2. Actual irregular primary domain

Let k be the number of observed visits of one person, with public integer range 1<=k_min<=k<=T_max, T_max=8 in the intended fixture. For the specified irregular C design use k_min=4; if the admissible privacy domain instead permits 1..8, calibrate with k_min=1 even if the sampling law only generates 4..8. No empty trajectory in this representation; empty institutions permitted separately. Private observed times are sorted in the public duration [-.2,7.2], with public positive gap bounds for the covariance model. The mean proof does not use a gap lower bound. Public b(t)=(t-3.5)/sqrt(5.25) evaluated on actual times, not reorthogonalized per person. Compute w=x-mean_observed(x)1 and a=mean_observed(x). Form

    Z_raw=[b,w,b*w,a*1,b*a,y]
    f=min(1,sqrt(R²-k)/||Z_raw||F)
    Z=f Z_raw, A=[1,Z].

Use the conventional f=1 for a zero raw private block. Preserve literal intercept, all six other augmented columns privately scaled together. R>sqrt(T_max) public as in the benchmark. The privacy unit is actual person addition/removal with unchanged old records, schedules, group memberships and person-local maps. No displacement under group or visit caps. Raw loading [1,tanh(raw x)] remains separate; this mean proof does not bound or release its covariance statistics. Sampling independence of institutions is not needed for this privacy proof. Clipped working mean differs from raw mean; fixed intercept not scaled. No assumption that raw schedules are public or that missingness is ignorable for every population estimand.

## 3. Exact quotient, including visit mass, not person count

Let r²=R²-k_min and G=Z'Z/r². In private-column indices 0..5 as above, only the following regular identities are needed:

    G[1,3]=0,
    G[1,4]=G[2,3].

They follow respectively from observed centering and pointwise multiplication. The regular time-orthogonality zeros G[0,3],G[3,4] and equality G[3,3]=G[4,4] generally fail. Also the private time and between-time columns now have nonzero intercept cross terms. The surviving quadratic identities give a 19-dimensional linear subspace of Sym(6); use the orthonormal Frobenius basis E_j with one normalized matrix per unique nonzero group (same construction as PRIMARY_BASIS). There is no minimality claim beyond this explicit quotient. Let I=(0,2,3,4,5); omitted intercept-W0 cross is exactly zero.

Encode each person with

    q_j=<E_j,G>                    (19)
    l=(Z'1)[I]/sqrt(T_max*r²)       (5)
    h=k/T_max-tr(G)                (1).

The last coordinate is a signed visit-mass deficit, not a nonnegative count deficit. It reconstructs the actual total visit mass M=T_max(sum h+sum tr(G)); hence the intercept-intercept entry is M, cross entries sqrt(T_max*r²) sum l, private Gram r² sum q_j E_j. The entire augmented clipped pooled objective, including yy, is recovered exactly before noise. No access to exact times, actual count or individual clip factors in the decoder. This 25-coordinate strategy replaces a 28-coordinate dense augmented Gram on the same physical domain. It does not itself release the person count P; M/P is private and M cannot be treated as T_max*P. TASK-011 covariance workload already requires its own person count, with its own accounting. If a distinct mean workload needs person count too, appending 1 has safe squared radius increase 1; not claimed optimal.

For ideal independent encoded Gaussian variance sigma² per coordinate, Var(M_noisy)=7*T_max²*sigma² (I_6 belongs to the quotient and has Frobenius squared norm 6); Cov(M_noisy,q_j_noise)=T_max*sigma² tr(E_j). Linear cross coordinates are independent of M noise in encoded space. Preserve full decoder covariance; an independently noised visit mass would be a different experiment.

Regular specialization: if every k=T_max and all schedules exactly the regular grid, recover the additional regular identities and remove five coordinates, obtaining PRIMARY_BASIS's 20-coordinate strategy. Merely observing all eight jittered visits does not restore those identities. The exact clipped normal equations agree with dense release at either domain; noise geometry and fit risk need not.

## 4. Sharp normalized addition radius with private visit counts

Write t=k/T_max and d=tr(G). Then 0<=d<=d_k=(R²-k)/(R²-k_min)<=1. PSD Gram gives ||q||²=||G||F²<=d²; Cauchy-Schwarz gives ||l||²<=t*d. Thus for the whole person

    ||(q,l,h)||² <= d²+t*d+(t-d)²
                 = 2d²-t*d+t².

This is convex in d. A public exact finite envelope is

    Delta²=max_{k_min<=k<=T_max} max{t², 2d_k²-t*d_k+t²}.

In fact the global maximum is at some upper-energy endpoint: k=k_min has d_k=1 and second expression >=7/4, whereas t²<=1. On the primary radial clip image with unbounded raw response, let x=0 and y=L*1, L->infinity for any admissible schedule of that maximizing k. The clipped private block tends to a sole constant response of energy R²-k. Gram rank one and the intercept-response Cauchy-Schwarz attain equality in the limit; therefore Delta² is the exact supremal normalized addition radius on that domain. If there is an additional raw-response constraint, the same certificate remains safe but contact may not be attainable. No claim of optimal Gaussian covariance, replacement sensitivity or interacting-group sensitivity. Conditional ideal Gaussian SD sqrt(Delta²/(2rho_m)); no extra budget for decoding M or the fixed intercept.

For k_min=4 and T_max=8 the formula gives 1.7542533081 at R=2.5sqrt(8) and 1.9053069719 at R=4sqrt(8). For k_min=1, both give 1.890625. For all k=8, gives 2, even with jittered times. These are normalized strategy radii; comparing them without physical decoder scales is not a fit-utility comparison.

The variable visit cap matters in two places: the common physical private energy denominator r², and the individual cross-energy t*d. Do not normalize by a realized per-person r_k then sum without accounting for private k-dependent decoding. One public strategy and decoder suffice here.

## 5. Executed reproducible fixture

Ran OPENBLAS_NUM_THREADS=1 python irregular_mean.py locally in the container using NumPy. Seed 77118. 200 randomly generated trajectories per allowed k at both physical radii and k_min in (1,4,8): 5600 total cases, with jittered subsets of public nominal times, heterogeneous raw covariate and response scales. Check orthonormal basis, physical cap, exact Gram and visit-mass decode, normalized contribution radius, summed decoder and explicit limiting contact for each k. Maximum single reconstruction discrepancy 1.4210854715202004e-14; maximum aggregate discrepancy 4.729372449219227e-11. All normalized radii and limiting contacts agree within 1e-10. Example k_min=4 sample maximum squared contributions 1.4889007129 and 1.4608978095 for the two radii; these random maxima are not the sensitivity certificate. The separate response-only contacts numerically attain the analytical envelope. Deterministic irregular counterexample at times [0,1.1,3.2,6], x=[0,1,2,3], y=0 and larger radius: intercept-time cross -1.6148123877, between-column diagonals 9 and 10.4357142857, time-between cross -2.4222185816. This directly falsifies transfer of the regular zero/equality identities.

This is algebra validation, not an estimator benchmark, not the common Stage B+C generator, no actual Gaussian draws or fit utility measured. No exact numerical sensitivity or finite-precision implementation proof. The local encoding uses ordinary double precision. Under exact additive accumulation and independently bounded per-person encoding error delta, actual sensitivity <=Delta+delta, as in PRIMARY_BASIS; no such error bound established for this implementation. All normalized entries bounded in magnitude by one, including signed deficit, but global accumulation range still needs a public total size bound or exact unbounded accumulation and a justified native noise law.

## 6. Reusable handoff

VC-031: Exact irregular 25-coordinate selected augmented Gram and visit-mass deficit with only literal intercept fixed and common actual physical energy. Regular specialization and explicit nonorthogonality witness. Sections 2–3.
VC-032: Sharp finite public visit-count envelope for that normalized additive encoding (on the unbounded-raw-response primary clip image), exact mass covariance and distinction between visit mass and person count. Section 4.

TASK-011 may use this as an optional compatible mean codec; existing dense Gram at radius R² remains a simpler valid baseline and no change to the integrated specification or benchmark is demanded. No pair covariance proof, new assignment, inference, production code, PR/issue, or sibling edits. TASK-003/008 remain completed; stop further codec tuning without a concrete statistical question.
