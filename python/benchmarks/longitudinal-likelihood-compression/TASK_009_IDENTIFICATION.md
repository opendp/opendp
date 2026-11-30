# TASK-009: multirow covariance identification and mean-pilot correction

2026-11-29. TASK-005 completed (scoped) by coordinator; TASK-009 P0 accepted, identification/multirow operator responsibility only. Lead is longitudinal-random-slopes, not this branch. Follow-up to TRAJECTORY_MOMENTS and MATRIX_MOMENTS. Ideal arithmetic, research only. Whole-person addition/removal within stable institution IDs; old records unchanged; one institution per person; independent sampling institutions; exogenous bounded private loadings and regular public schedule. A mean pilot is fixed conditionally for privacy; statistical expectation arguments additionally require a fixed or independent pilot as stated below. No production API, inference or certified floating-point privacy.

## 1. Multirow null test and finite projections

For each person let D_i=[1,ell_i], |ell_it|<=1, T=8 (the proof permits other fixed T>=3). Conditional covariance blocks are

    V_ii=s R_phi + vi 11' + D_i Lambda D_i',
    V_ij=D_i Lambda D_j'  (i!=j in the same institution).

Use physical covariance units in this section; s is residual variance. For a local raw-parameter perturbation h=(a,b,c,S), at a public reference (s,phi,vi,Lambda), the derivative blocks are

    K_i(h)=a R_phi + b s R'_phi + c 11' + D_i S D_i',
    K_ij(h)=D_i S D_j'.

The full conditional covariance Jacobian null is exactly the intersection of K_i(h)=0 and K_ij(h)=0. At interior SPD covariance, the Gaussian Fisher quadratic is positive on every nonzero derivative of V; its null is the same. Raw symmetric S includes directions that can open a zero eigenvalue of Lambda; restricting to relative coordinates may remove them. At a PSD boundary full rank remains sufficient for local covariance identification, but a derivative null need not be an admissible two-sided direction. Global identification uses exact covariance differences rather than derivatives (phi nonlinear). In particular at s=0 the derivative in phi vanishes; near phi=1 the residual/individual intercept nuisance columns approach degeneracy.

Let L_i=D_i/sqrt(2T), H_i=L_i' L_i. A compressed cross block suffices for the *entire cross covariance null*: for any S symmetric,

    D_i S D_j'=0 iff H_i S H_j=0.

Indeed H_i,H_j have the same nulls and row-space supports as L_i,L_j, respectively. Use their spectral projectors, or SVD, to prove the reverse. Also the sum operator C from TRAJECTORY_MOMENTS satisfies

    <S,C(S)>=sum_g (1/n_g) sum_(i!=j) ||H_i^(1/2) S H_j^(1/2)||F².

This vanishes iff every cross block vanishes, with no individual rank-floor assumption. Thus the three symmetric shared cross equations lose no cross-block identification. However the three marginal lags in TRAJECTORY_MOMENTS can lose marginal directions that would rescue a singular cross operator. Use the following finite family when this matters.

### Finite marginal projections and bounded scores

For a symmetric marginal matrix K_i, tests e_t' K_i e_t and (e_t+e_u)' K_i(e_t+e_u)/2 for t<u recover every entry by polarization. T(T+1)/2 unit directions suffice. A smaller *derivative-specific* family is the union of the orthonormal eigenbases of the six marginal derivative matrices A_i,k = partial V_ii/partial theta_k at the public reference. At most 6T unit directions per person, versus T(T+1)/2 for canonical polarization; select the smaller or exploit exact public dependencies. If p' K_i(h) p=0 for every such direction, then <A_i,k,K_i(h)>=0 for all k by their spectral expansions. Since K_i(h) is in their span, <K_i(h),K_i(h)>=0. Thus the union preserves the local marginal null exactly, even if design-dependent eigenvectors are selected by a fixed deterministic convention. Repeated eigenvalues do not affect the span test. Numerical eigensolver error, discontinuous projection selection, and finite-precision sensitivity are separate issues; ideal bounded local addition only requires that the chosen directions depend on that person's unchanged exogenous design and fixed reference.

For cross projections, take nonzero columns of L_i and L_j, normalize them to unit vectors p,q, and test within-pair directions (p,q)/sqrt(2) and (p,-q)/sqrt(2). Their derivative-variance difference isolates 2 p'K_ij(h)q. The span of these columns contains the full cross-block row/column support; if all such cross bilinear forms vanish then the entire cross derivative vanishes. At most 2r² projections per person pair, r=2 here. Include marginal tests so the null of all marginal and pair derivative tests is exactly the full Jacobian null. It is not necessary to evaluate dense group inverse matrices. If the pair score uses just a projection on the sum, or only the mean/time contrast, preservation does not follow unless these tests still span the target; a constant-loading or segregated-direction example can invalidate it. With only one person per institution shared and individual intercept are confounded regardless of temporal slope variation.

At a public covariance pilot let v_p be the variance of a unit projection, with public v_p>=vmin>0. Define w = gradient_theta v_p / v_p in raw symmetric coordinates and bounded score

    w [cos(projected residual/sqrt(v_p))-exp(-1/2)].

For fixed correct mean, unclipped conditional Gaussian model, at the reference the negative population derivative with respect to the true covariance parameters is exp(-1/2) w w'/2. Average nonnegative fixed weights over the finite projection family. As long as every necessary direction has strictly positive weight, the sum over persons and distinct pairs gives a PSD information matrix whose null is exactly the intersection above; use the actual weighted least eigenvalue/target nuisance quotient as conditioning diagnostic, not rank alone. This conclusion concerns local true-covariance derivatives at reference; it is not a claim of global root uniqueness for nonlinear phi, independence of pair observations, or sampling efficiency. A fixed public positive variance floor and bounded raw derivative matrices imply a public bound ||w||<=B; the resulting local score norm <=B(1+exp(-1/2)). For marginal local addition, averaging with nonnegative weights summing at most one keeps this bound. For normalized distinct-person pairs, the actual change is at most d_N times this bound (d_N=3-4/N, N>=2), assuming pair weights are determined only by the two unchanged records and pilot. The score curvature sum of w w' has local/pair atom bound B² and needs separate noise or a public expected curvature, not a free private design release. For N=1 omit cross pairs. This is a stability/identification contract for the lead's bounded-score strategy, not a second estimator implementation.

### Quantitative projection and pilot obstruction

A bounded score using the reference variance can saturate; the exact Jacobian weights at a misspecified true covariance include exp(-v_true/(2v_p)), so full rank can have extremely small derivative signal. Conditioning also depends on mean shifts: for scalar projection with shift m, cosine expectation is cos(m/sqrt(v_p))*exp(-v_true/(2v_p)); the mean factor can suppress or reverse the local covariance derivative. ALG-027 proves second-order confounding for all bounded even scores. The finite projection family does not remove that obstruction. ALG-028 phase invariance removes a common projected shift, not varying-mean shifts with design-dependent projection or variance. Do not assume conditioning on a same-data private mean pilot preserves the conditional Gaussian law.

## 2. A cross-institution correction for projected cross moments

This section gives a different, narrowly scoped remedy for the *shared covariance cross equation* from TRAJECTORY_MOMENTS, not the full marginal covariance model and not a characteristic score. Work in its normalized units: z_i=(residual)/R, lambda=T*svec(Lambda_phys)/R², v_i=L_i' z_i. Suppose after subtracting a fixed/independent pilot, residual mean error is an arbitrary person-local function m(X_i) of the exogenous design. Assume persons' designs (including mean features and raw loadings) are iid within and across institutions, independent of exogenous sizes and shared effects; conditional on the shared effect, individual disturbances and covariates are independent. The Stage B data law has this property for a fixed mean error. Allow heterogeneous realized shifts: projected means need not be common for fixed realized designs. Before clipping,

    E[v_i | b_g]=mu + sqrt(2T)/R * E[H_i] b_g,
    mu=E[L_i' m(X_i)/R],

where b_g has physical covariance Lambda_phys. Across distinct institutions v_i and v_j are independent. Within the same institution, averaging over independent designs yields E[v_i v_j']=mu mu'+2 Hbar Lambda_norm Hbar, with Hbar=E H_i and Lambda_norm=T Lambda_phys/R². This does NOT condition on realized private designs; the expectation includes iid design sampling. For fixed realized heterogeneous designs, the mean terms are products of different projected means and the cancellation below generally fails. Endogenous covariates, institution-specific mean laws or a same-data pilot require new arguments.

Let G be the number of nonempty institutions, n_g their sizes, w_g=n_g-1, W=sum w_g=P-G. Let p_g=(sum_i v_i)/n_g. The usual normalized ordered within-institution response scatter is

    A=sum_g (1/n_g) sum_(i!=j) sym(v_i v_j').

Its expectation conditional on the occupancy vector (not designs) is W mu mu'+2 W Hbar Lambda_norm Hbar. The ordinary C operator expectation is W [S->Hbar S Hbar]. Thus a correction based on independent institutions can remove the mean-error term without estimating a full mean model.

For G>=3 define symmetric signed weights for g!=h,

    t_gh=(w_g+w_h)/(G-2)-W/[(G-1)(G-2)].

Their row sums are w_g, hence total ordered weight W. Define

    B=sum_(g!=h) t_gh sym(p_g p_h').

By independent institutions and the identical projected population mean mu, E[B|sizes]=W mu mu'. Consequently

    E[svec(A-B)|sizes]=2 E[C|sizes] lambda.

This is an unbiased *estimating equation* before clipping; inversion of realized random C need not produce an unbiased estimator. Signed weights are permitted: this is a contrast, not a PSD covariance matrix. It does not alter the target parameter at population level under these assumptions, unlike discarding poorly conditioned institutions. For G=2 there is no symmetric off-diagonal matrix with unequal prescribed row sums; G<3 needs a public fallback, e.g. no correction. No private decision about whether to release statistics. A noisy count may be used for regularized reconstruction with a public floor. The exact identity itself is for integer true G>=3.

### Exact samplewise translation identity

For any common projected shift c added to every v_i, within A changes by

    M_w c' + c M_w' + W c c',   M_w=sum_g w_g p_g.

Because t has the prescribed row sums, B changes by exactly the same matrix. Hence A-B is samplewise invariant to common projected shifts even if c depends on the data or a same-data pilot. This is stronger than just cancelling expected common shifts. It does not imply the noisy decoded statistic from independently noised nonlinear accumulators has a translation-invariant law: the accumulators and their noise transform nonlinearly. It also does not cancel heterogeneous samplewise shifts, or shifts applied before a nonlinear radial clip that changes which records hit the bound. In the independent-pilot iid-design population theorem, heterogeneous shifts cancel only in expectation. The marginal lag error E[m_i m_i'] is a different nuisance, not generally determined by mu mu'; cross correction alone cannot debias it. For a full six-parameter estimator, retain a valid mean-pilot or a separate mean-aware marginal equation; do not silently claim phase/cross correction solves the entire mean problem.

If residuals are clipped person-locally, let f(b)=E[L_i' clip((D_i b+individual error+m(X_i))/R) | b]. Within-pair conditional independence gives E[A-B|sizes]=W Cov_b(f(b)), even under clipping. But f is generally nonlinear; this covariance is no longer 2 W Hbar Lambda_norm Hbar. Thus cross correction removes the common projected population mean contribution to the clipped covariance workload, not the clipping bias relative to raw Lambda. This distinction is important at strong clipping. No raw unbounded-residual privacy guarantee is claimed.

## 3. Compact accumulation and stability (XREV-029/031)

The correction is computable from six small pooled blocks:

    G, W, M=sum p_g, M_w=sum w_g p_g,
    S=sum p_g p_g', S_w=sum w_g p_g p_g'.

Specifically

    B = 2 [sym(M_w M')-S_w]/(G-2)
          - W [M M'-S]/[(G-1)(G-2)].

This uses 12 scalar coordinates at r=2 (1+1+2+2+3+3); if P already released, encode G and P instead of duplicating W=P-G, with the actual count covariance in decoding. Add existing A and C (3+6) for 21 total standalone cross-correction coordinates. If clipped ||z_i||<=1 and ||L_i||op<=1, then ||v_i||,||p_g||<=1. All bounds below are in ideal isometric coordinates.

For person addition to an existing group n>=1, p'=(n p+v_x)/(n+1), so ||p'-p||<=2/(n+1). For new group use p=v_x, w=0. The following are global safe addition radii per block:

| Block | Radius | Reason |
|--|--:|--|
| G | 1 | creation only |
| W | 1 | existing group only |
| M | 1 | 2/(n+1)<=1, creation <=1 |
| M_w | 1 | change = (p+n v_x)/(n+1), creation zero |
| S | 2 | outer-product difference <=2||Delta p||, creation <=1 |
| S_w | 5 | new outer product plus (n-1) times outer-product change, creation zero |
| A, C | d_N each | normalized pair proof |

The bounds cover deletion, empty groups and maximum occupancy, and do not depend on G or N (d_N<=3). Joint block-diagonal Gaussian calibration can divide each by its listed bound, then use radius sqrt(8) for all eight blocks; count G/W changes cannot both attain one so this is conservative. Do not add the count P without accounting for it. If these summaries are released at a conditional DP pilot, compose its rho with this release's rho. Computing B or A-B from noisy blocks is postprocessing; no additional sensitivity cost but potentially substantial noise amplification, ratio bias and PSD repair. No claim that the same-data pilot is statistically independent. The proposed correction requires G large enough for a useful noisy denominator. Sampling institutions and protected persons are distinct.

The lead's general pair projection may be nonseparable (e.g. weights normalized by a pair-specific covariance) and require O(sum n_g²) evaluation. The cross-information and response atoms here are separable. For per-group within-pair numerator avoid subtracting two large nearly equal quantities: accumulate forward in any fixed order by updating numerator with 2 sym(s_old v_x') and cross operator with 2 sym_op(H_old,H_x), where sym_op denotes the self-adjoint operator (H_old S H_x+H_x S H_old)/2 on symmetric S. Then update s_old=sum v and H_old=sum H. Divide by final n; at singleton numerator exactly zero. This produces the same ideal sum-minus-self expression but never subtracts a large self term. The signed response can still exhibit intrinsic cancellation. For any pair statistic with old normalized contribution F_n, actual addition increment is (2 sum_i atom(i,x)-F_n)/(n+1); every previous pair weight changes, even with stable records. Under N=8, d_N=2.5; for creation increment zero, n=1 increment equals the pair atom. For projected cross-correction B the across-group weights depend on G,W; we never directly calibrate their nonlinear recomputation; release only bounded accumulated blocks. Across-group signed product subtraction can be ill-conditioned when the mean is large; compensated summation, centered evaluation or exact/rounded accumulators need a separate proof. No generic pair-kernel API.

Accumulator range: with public per-institution cap N, within-pair numerator norm <=N(N-1), sums of v/H norm <=N, p norm<=1, w p and w p p' norm<=N-1. Global sums scale at most with total person/institution count; a numerical specification needs a public total-size cap or a proven exact/unbounded accumulation method. The ideal change proofs do not give a finite-precision adjacent-change bound, especially for nonlinear clipping, symmetric projection, summation and final encoding. If a uniform numerical error bound e in the actual encoded norm is separately established, add 2e to the ideal radius by triangle inequality. Native Gaussian sampling alone cannot supply that query error bound or justify actual decoder covariance. This answers XREV-031 at the proof-obligation level, not numerical certification.

## 4. Executed independent diagnostics (not lead estimator benchmark)

Executed the exact committed run function in pilot_projection_check.js in the JavaScript tool runtime; node CLI not separately run. Seed 930019, 12 rows x160 replicates=1920 datasets, T=N=8, iid occupancy 4..8, G=32/128, ell=tanh(u+w_t), independent standard normal covariates and Gaussian effects, physical R=4 sqrt(8). Shared covariance [[.5,.1],[.1,.25]], residual variance 1, phi=.65, individual intercept variance .5. Mean error imposed deterministically as

    shift * [1 + .5 xbar_i + .4 b1(t)(x_it-xbar_i)]

for shift 0,.6,1.2. This is a heterogeneous fixed pilot error, not an actual private pilot. Separate raw and radially clipped residual variants use distinct synthetic datasets per row; within each row uncorrected and corrected estimates share the same data and actual exact C inversion, no noise, no PSD repair. Raw variants are explicitly nonprivate diagnostics. No covariance fit to marginal lags, no private reconstruction, no test institutions, no unknown-mean fitting, no reference ML or inference. The lead TASK-009 worker owns the actual matched-budget projected estimator benchmark, so this check deliberately isolates identification and pilot bias instead of duplicating that study. It is not the full common Stage B fixture (known imposed pilot deviation, separate residual clipping rather than primary joint design/response cap, G=128 instead of 256).

Projection ranks from small deterministic-seed fixtures (local derivative rows, tolerance 1e-9): full observation-space tests / full marginal + projected cross / three aggregated lags + projected cross:

| Design | Ranks |
|--|--|
| Ordinary time-varying loadings | 6 / 6 / 6 |
| Constant ell=.5 everywhere | 4 / 4 / 4 |
| Singleton institutions with varying loadings | 5 / 5 / 5 |

The script's projected test uses the 3-coordinate operator rows in both pair orientations rather than explicitly evaluating every cosine direction; the rank equivalence is proven in section 1. These checks do not show that three lags suffice for all designs. In sampled datasets, maximum discrepancy between signed across-group direct pair formula and accumulated formula 8.83e-14; maximum corrected A-B discrepancy after common projected shift (.31,-.19) was 1.78e-13 (computed after projection, not before clipping). The rowSum field is unused and not an additional check; row sums proven algebraically. No certified numerical result.

Shared covariance squared Frobenius MSE, physical units (uncorrected / corrected):

| Institutions | Imposed mean shift | Raw | Clipped |
|--|--:|--:|--:|
| 32 | 0 | .07539 / .07818 | .07097 / .07469 |
| 32 | .6 | .29961 / .07928 | .36214 / .08962 |
| 32 | 1.2 | 3.72752 / .11824 | 3.46187 / .12625 |
| 128 | 0 | .01542 / .01565 | .01857 / .01872 |
| 128 | .6 | .23660 / .02111 | .23510 / .02107 |
| 128 | 1.2 | 3.57667 / .03496 | 3.06305 / .03090 |

At G=128, raw shift .6, paired corrected-minus-uncorrected MSE difference -.21549 (MC SE .01159); shift zero +.000225 (SE .000162). At G=128 clipped shift 1.2, mean physical estimates (Lambda00,Lambda11,sqrt2 Lambda01) were (1.8742,.6096,1.1225) uncorrected and (.4709,.2394,.1040) corrected, versus (.5,.25,.1414) truth; clipping fraction 2.88%. Raw correction removes most imposed bias, clipped residual bias remains. With correct mean the correction slightly increases sampling error, as expected when estimating an unnecessary nuisance. These are not DP MSEs; the extra accumulator noise may erase benefits, especially at small G. Do not deploy the correction by default without a matched-budget check; its main contribution is the precise population and samplewise invariance contract for projected cross moments. Full results including means and paired SE in pilot_projection_results.json.

## 5. Coordination, assignment and handoff

Beginning checks: ASSIGNMENTS.md 0bc6447c3e84f9c68ffc3b88f7a1e74f5c1262d1 (TASK-005 explicitly completed, scoped; new TASK-009 P0 active); CONNECTIONS.md 29176b057b5f100553d4217f6fc73fc9f68c8da3 (new ALG-027–029); SUGGESTIONS.md e7e498c69838cec6d0bd23796820f227a35aeb5a (new XREV-027–031); parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged; TASK-001 BENCHMARK_LADDER.md e56671c6e31e9c77bc7c4394e4c5b0fbf5d80cf4 (Stage A execution milestone, Stage B still extension). Read random-slopes TASK_002 blob 9988cf12467850d024f87f9cc718772497a295d6 and algebra PILOT_GEOMETRY e8cf05ce1587b9e3243d34cb9af0cafcb2c00543.

- TASK-005 completed by coordinator; no more scalar or anchor tuning. TASK-009 accepted, **identification worker's core deliverable supplied in sections 1–4; active joint assignment pending lead's private projected-score and actual mean-pilot comparison**. Do not declare overall completion or run a duplicate lead experiment. Parent TASK-006 may use the finite projection test, stability contract and narrow correction as candidate components, not as an integrated solved Stage B estimator.
- ALG-027 adopted: even-score mean/covariance confounding; section 2 avoids it only by using cross-institution information and exogenous iid design, not by contradicting within-group even-score obstruction. ALG-028 adopted as common projected shift boundary; cross correction extends samplewise common-shift cancellation for the unnoised quadratic and population heterogeneous-shift cancellation under independent pilot/design; no claim of noisy phase invariance or full mean correction. ALG-029 adopted as scoped status, updated by TRAJECTORY_MOMENTS.
- ALG-023/025 remain applicable for fixed public reference local linear compression, not a nonlinear noisy correction. ALG-026 deferred: not the main bottleneck, no scalar proxy optimization requested.
- XREV-027/028 adopted as architecture boundaries, no new codec/API proposed. XREV-029 adopted: separable within-pair accumulation state, exact change formula and cancellation-aware evaluation supplied; general pair weights not covered. XREV-030 adopted as empirical caution, not another duplicate benchmark. XREV-031 adopted as explicit accumulator/error/certification obligations; no finite-precision guarantee.

Broadly reusable:
- LLC-020: multirow local covariance null theorem and finite derivative-specific marginal plus projected pair polarization family. Weighted bounded cosine Jacobian preserves the local raw-coordinate null at a correct public mean/covariance reference. Cross-information operator exactly preserves cross null, not every marginal direction. Boundary and conditioning restrictions explicit.
- LLC-021: symmetric signed cross-institution weights with prescribed row sums allow exact samplewise common projected-shift cancellation and an unbiased population shared-covariance equation under iid exogenous designs and fixed/independent heterogeneous mean pilot error. Stable small accumulators; clipping and same-data-pilot limitations; no noise-invariance/fit dominance claim.
- LLC-022: cancellation-aware forward separable pair accumulation and explicit distinction from nonseparable pair weights and nonlinear across-institution decoding. Ideal sensitivity separate from numerical stability.

Proposed next decision for lead/coordinator: test whether a pilot-aware cross correction is worth its extra noise versus the bounded projection alternative only if actual mean error dominates and iid design assumptions hold; otherwise use the quantified obstruction and report uncertain covariance directions. For marginal lag nuisance, independent mean-pilot correction or odd-score augmentation is still necessary; no claim of general cancellation. No other branches, production code, PRs or issues modified.
