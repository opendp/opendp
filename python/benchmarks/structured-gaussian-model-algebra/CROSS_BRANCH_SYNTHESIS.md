# Cross-branch mathematical synthesis — 2026-11-29

Scope: read-only survey of sibling research; results and new proofs committed only here. This is a dated snapshot, not an autonomous monitoring promise. Revisit the listed branch heads at each subsequent research session. No new API or production code.

## 1. Longitudinal branch survey and mathematical implications

Paths in this section are python/benchmarks/<branch>/ unless otherwise stated. The parent structured-longitudinal-moments is an ancestor of this branch at the comparison today, with no new files relative to our fork. Read its README, PERSON_HIERARCHY, ANCHOR_DIFFERENCES, TRAJECTORY_LAGS and FIT_STUDY on the first pass. The following current sibling checkpoints were discovered by comparing the branch heads and inspected directly.

| Branch | Checkpoints inspected | Consequence for the algebra |
|---|---|---|
| longitudinal-random-slopes | README, FIT_STUDY | The correction space for public B is span of P B C B' P for symmetric C. For AR(1) there are just five polynomial coefficients per C; polynomial/Fourier B adds only endpoint directions to its shifted span. Spectral scalar anchors avoid a covariance-matrix grid. Direct conditional GLS increments are PSD, a much stronger stability structure than bounding two canceling scatter terms. |
| longitudinal-varying-coefficients | README | Directed kernels D_k Q D_l really do require skew components, independently confirming our observation-space/feature-space tensor distinction. Diagonal and oriented-lag polynomial, Fourier and fixed-degree spline products are O(K) rather than O(K²) for each lag. Exact diagonal leverage oracle is a commuting special case of our copy-precision theorem. Within/between centering before basis multiplication is a statistical choice, not a rewrite rule. |
| longitudinal-irregular-schedules | README, INTERPOLATION | Stationary OU precision has a positive endpoint and edge sum/difference partition of trajectory energy. Public log-gap hat weights give relative PSD error h² exp(h)/8 uniformly in lambda and logdet error per edge h²/8. Private gaps enter stable contribution atoms, not public observation kernels. Parameter increments give a different positive anchor dictionary. |
| longitudinal-likelihood-compression | README, SPECTRAL_ANCHORS | Person additions change one ramp coordinate, rather than move a large group size histogram. Count-consistent decoding improves likelihood fitting substantially without a changed matrix mechanism. Common-design matrix spectral anchors and scalar determinant workload require separate proofs; don't transfer nH to variable private designs. |
| longitudinal-model-validation | README, SHRINKAGE | Continuous profiled ML/REML and dense algebra reference are useful. Sharper GLS innovation bounds do not alone reverse the pooled/split estimator utility comparisons. Orthogonal within/between selected blocks may share one energy budget. The split estimand is intentionally not joint GLS, and varying coefficients can destroy the separation. |

The sibling numerical studies are their results, not independently rerun here. In particular likelihood compression reports an executed transcribed-helper simulation but notes its committed import-based ramp script was not separately executed. Model validation has not cross-checked an external stats package. No claim that their estimators are uniformly preferable.

## 2. New theorem: exact two-ball conditional innovation oracle

Both random-slopes FIT_STUDY and validation SHRINKAGE independently derived a conditional innovation identity and a Young/spectral upper bound. Here is a sharpening: the continuous infimum of the bound is exact, with a rank-one feature witness, on the unrestricted two-ball domain. This result covers arbitrary public PSD shared temporal covariance under a common within-institution geometry. It does not require simultaneous diagonalization.

Let H,J be real matrices with a common output row dimension, and let X,Y be matrices with the appropriate input row dimensions and a common feature dimension d>=1. Both have Frobenius norm <=1. Define A=HH', B=JJ'. For the PSD increment

    Delta=(HX+JY)'(HX+JY),

the exact supremum of ||Delta||F (not its square) equals

    max_(||u||=1) (sqrt(u' A u)+sqrt(u' B u))²
      = inf_(0<w<1) lambda_max(A/(1-w)+B/w).                 (1)

Zero A or B is handled by the endpoint limit. The sign of JY does not matter because Y ranges over a centered ball.

**Proof.** The Gram Frobenius norm is at most the squared Frobenius norm of HX+JY. The supremum of the latter, by duality and independent balls, is

    max_(S>=0, tr S=1, rank S<=d) (sqrt(tr A S)+sqrt(tr B S))²,

where S=UU' for the unit-Frobenius dual matrix U. Relax the rank constraint. Write a=tr A S, b=tr B S. When A,B are nonzero, a maximizing density S_* has a,b>0: mixing an arbitrarily small positive mass of a density with the missing positive trace improves the square-root term by order sqrt(mass), while the other trace changes only linearly. Define

    w_* = sqrt(b)/(sqrt(a)+sqrt(b)),
    M = A/(1-w_*)+B/w_*.

The differentiable function f(a,b)=(sqrt(a)+sqrt(b))² has gradient (1/(1-w_*),1/w_*) at the maximizer. The one-sided first-order condition along every feasible line from S_* implies tr(M S)<=tr(M S_*) for every density S. Hence S_* is supported on the largest-eigenvalue eigenspace E of M, and f(a,b)=lambda_max(M). Choose a real unit vector u in E with u'A u=a. Such a vector exists: a is between the smallest and largest eigenvalues of the restriction of A to E, and their real eigenvectors can be mixed continuously. Since M acts as lambda_max(M) I on E, u'B u=b as well. Thus the relaxed optimum is attained at rank one. For this u, choose X=H'u/||H'u|| times a common unit feature row, and Y=J'u/||J'u|| times the same feature row (zero denominator permits zero). The resulting innovation matrix is rank one and has Frobenius norm at least sqrt(a)+sqrt(b) by its projection onto u, and at most this value by the upper bound. Its Gram Frobenius norm is exactly f(a,b). Finally weighted Cauchy-Schwarz establishes the upper bound in (1) for every w, and w_* attains it. If either matrix is zero, ordinary singular-value maximization gives the assertion directly. QED.

In random-slopes notation, for n old people in a shared institution with individual covariance A_ind and shared temporal covariance C, use

    L_n=C(A_ind+n C)^-1,
    K_n=A_ind+C-n L_n C,
    H=K_n^-1/2, J=-n H L_n.

The trajectory sum S_old/n can be any unit Frobenius-ball matrix: set every old trajectory equal to that matrix. The new person ranges independently over its ball. Consequently (1) gives the exact add/remove Gram radius at fixed occupancy n, multiplied by R² for physical radius R. Maximize over public admissible n, including n=0 (J=0). This converts both siblings' Young bound from merely sufficient to an exact ideal-arithmetic calibration when minimized continuously. A finite public grid remains a conservative upper bound, not an exact evaluator; certified eigenvalue bounds and rounding are separate. Fixed intercepts, occupancy-dependent clipping, exogeneity requirements on the mathematical domain, varying schedules, private covariance loadings, and multiple affected institutions may make the witnesses infeasible; the theorem is then only an envelope if all its input bounds still hold. The determinant increment log det K_n is not included; joint determinant and Gram calibration needs a joint change analysis.

**Limit for three or more independent balls.** The analogous relaxation of the dual Frobenius norm need not have a rank-one witness. In R² let three unit column vectors h_j be at angles 0, 60, 120 degrees and H_j=h_j. For a rank-one density uu', sum_j sqrt(tr H_j H_j' uu')=sum_j |h_j'u| has maximum 2 (maximize over eight signed sums). For S=I/2, the value is 3/sqrt(2)>2. Thus a general multi-source innovation bound cannot simply transfer the two-ball rank-one proof. This is a counterexample to the rank-one reduction for the *dual Frobenius norm* relaxation; it is not a claim about the exact Frobenius norm of the resulting Gram in this example. Grouped cross-effects may have additional restrictions not represented by independent balls.

## 3. Broader research: transferable structures and nontransferable assumptions

Paths below under python/benchmarks/wishart-literature/frontier/ unless specified.

| Branch / inspected checkpoint | Mathematical synthesis |
|---|---|
| wishart-literature-benchmarks / gaussian-mixed-effects/UNEQUAL, gaussian-model-workloads/README (previous pass) | Public hat weights for group contributions and workload-optimized precision are useful, but person additions are not group additions. Reconstruction floors and coefficient units materially affect estimator loss. |
| statistical-mechanism-review / THEORY, COMMON_ROTATION_GAUSSIAN, QUADRATIC_CONSOLIDATION (previous pass), LIBRARY_DESIGN and SUGGESTIONS (current pass, selected sections) | Actual change-set geometry, affine quotients, near-contact slack and witness risk certificates are reusable; no universal sensitivity oracle. Common feature rotation gives copy factors only on actual invariant domains. |
| gaussian-information-extensions / README | Fixed-marginal extension is residualization in query space: for baseline precision A, choose C,B such that (y-Cx)'B(y-Cx)<=2rho-x'Ax. This handles nonadditive query changes as well as additive atoms. It is a separate information-geometry layer from likelihood compression. |
| panel-fixed-effects-benchmarks / BLOCK_INNOVATIONS | Stable nuisance elimination via block innovation, including rank changes, is conceptually related to the Gaussian conditional innovation proof. The electrical-flow bound depends on the period graph and attainable parallel edges; covariance condition numbers alone are insufficient. |
| time-series-moment-benchmarks / var-trajectory/README | Directed lag blocks and block trace amplification under whole-trajectory replacement; event replacement has overlapping windows and distinct geometry. No automatic transfer of the parent add/remove Frobenius theorem. |
| structured-sparse-regression-benchmarks / structured-sparse/GEOMETRY | Public affine quotient and approximate workload residual are closely related to our exact linear-quadratic dimension theorem. Actual feature-domain identities may further reduce the observation x feature workload; sparse data observed privately is not a public identity. |
| glm-moment-benchmarks / glm/LOCAL_EXTENSION | Conditional score and curvature weighted moments have concrete common deterministic accumulation; free correlated Hessian at nonzero logistic pilot follows fixed-marginal extension with a proved near-contact bound. Conditional privacy is not statistical independence. |
| robust-quantile-regression-benchmarks / python/benchmarks/robust-quantile-regression/LOCAL_GEOMETRY | Exact contact risk certificate for radial score/Gram workload can favor *less* trace precision. Huber weight relationships and nonsmooth quantile breakpoints require model-specific stability/approximation; local moments do not imply global Gaussian sufficiency. |
| semiparametric-causal-benchmarks / semiparametric-causal/SCORE_VARIANCE | Fourth-order score polynomial corrections retain baseline marginal and saturate a near-contact obstruction. Score validity depends on nuisance bias and sampling, not just privacy. |
| survival-regression-benchmarks / survival/COMPRESSED_COX | Exact span via distinct rational poles of risk fractions, analogous to our affine-pencil coefficient theorem but for nonquadratic log likelihood functions. Approximation and one-sided latent exponent error are needed for honest continuous inference. Risk-set overlap is not independent person-local aggregation. |

All listed branch names resolved in this pass. This is targeted checkpoint reading, not a complete review of every file or proof. No merging or edits to these branches.

## 4. A broader algebra than matrix algebras: functional workloads and positive partitions

The Gaussian quadratic coefficient theorem and Cox risk fraction theorem share the following elementary structure. Given per-unit loss functions ell_theta(z), remove parameter-independent terms, choose a public reference theta0 if likelihood ratios are sufficient, and consider the linear space spanned by the resulting functions of z as theta varies. Finite dimension k permits exactly k linear additive statistics. Minimality among such linear recoveries follows by linear independence on the actual unit domain, modulo public identities/counts. This is not a guarantee of small k: global logistic objectives, arbitrary continuous schedules and full covariance families may have infinite or growing function rank. For interacting units replace the per-unit functions by dataset-level queries; an additive representation might not exist. A low functional rank does not certify stability or usefulness. This perspective includes determinant ramp decoders and finite risk histograms without demanding they be quadratic observation kernels.

A second recurring pattern is a positive partition of energy. Suppose a unit produces PSD matrices P_a with sum tr P_a<=R² (a may be a variable private list), and each atom has a public-bounded coefficient vector c_a in R^k. The joint statistic is sum c_a tensor svec(P_a), with any signs allowed in c_a. For public copy precision H>=0,

    ||(H^1/2 tensor I) sum c_a tensor svec(P_a)||2
        <= R² sup_a ||H^1/2 c_a||2.

Proof: triangle inequality and ||P_a||F<=tr P_a. This generalizes the diagonal leverage oracle, OU positive edge partitions, and orthogonally split selected Gram releases (different feature dimensions embed in a direct sum). It applies to private labels/atom weights only when the entire unit is added or removed and all coefficients and trace budgets obey public bounds. Sharpness requires a rank-one atom concentrating the entire energy at a maximizing coefficient, which may be impossible for OU pair atoms, within/between transformed rows or fixed intercept. For nonnegative hat vectors summing to one, ||H^1/2 c|| is bounded by max of the norms at vertices. If multiple overlapping windows multiply the energy by a known factor, include that factor; do not presume an energy partition. Nonadditive scatter and determinant ramps need their own stable increment geometry instead.

For relative interpolation, if V(theta)^-1=sum_a f_theta(a) P_a with fixed PSD operator atoms and positive f, uniform |fhat/f-1|<=epsilon implies the relative Loewner bound immediately. Even if the dictionary uses signed *increments* for noise utility, preserve the latent positive representation for approximation and reconstruction analysis. This connects the irregular-schedule branch to low-rank matrix spectral anchors without assuming a common scalar gap variable or that all inverse families are positive sums of a small public atom set.

## 5. Existing implementation: do not conflate model and mechanism

Directly inspected main python/src/opendp/extras/sklearn/__init__.py (lazy decomposition/linear_model exports, SklearnFit descriptors), main extras/sklearn/linear_model/__init__.py (Theil-Sen-oriented LinearRegression and LogisticRegression), main extras/numpy/_make_np_sscp/__init__.py (uncentered X'X transformation, public domain/norm/metric validation, idealized-numerics), and experimental wishart-literature-benchmarks extras/numpy/_make_np_moments/__init__.py (weighted joint Gram, feature sum, feature-response cross, trace/deficit/count sensitivity, distinct fixed/add-remove cases). Review LIBRARY_DESIGN provides additional source-level comparisons with multivariate native adapter and regression structured-Wishart branch. The main SSCP transformation retains its input metric on an SSCP domain; this is not by itself the L2 sensitivity proof for arbitrary person blocks or arbitrary kernels.

Existing OpenDP transformation -> calibrated measurement -> deterministic decode already suffices to express the ideal Gaussian strategies under a proved stability map. Reuse the actual deterministic primitives where the domain agrees. Do not introduce a generalized tensor runtime, formula parser, new estimator interface or callback-based trusted transformation merely from these results. For the eventual library it matters whether there are two concrete consumers with identical proof obligations, not just two equations written using a Gram.

The user message ended mid repository name after 'opendp/opend'; I interpreted that as the named opendp/opendp repo for this pass. If an additional opendp-models implementation was intended, that inspection remains outstanding.

## 6. Next checkpoints and coordination

At the beginning of subsequent research turns, compare branch heads against this snapshot, prioritize new mathematical checkpoints and the reviewer suggestions, and record which were inspected. Do not schedule background work or create issues/PRs. Communicate reusable results by independently reviewable files here; other branches may read them. The two-ball proof is immediately relevant to both random-slopes and model-validation agents, the positive-partition abstraction to irregular-schedules and varying-coefficients, and the functional-rank distinction to survival/GLM. No direct messages to other agents have been sent.

Independent mathematical agenda:
1. Validate exact two-ball oracle and affine-pencil full-span theorem numerically, including a degenerate largest-eigenvalue example where a real rank-one witness needs mixing within the eigenspace.
2. Investigate exact trace-copy geometry for selected feature blocks and replacement, test against the reviewer's common rotation and fixed marginal results. Don't impose a feature rotation when the design has fixed columns or a structured sparse domain.
3. Study approximation width vs sensitivity/conditioning, not merely approximation rank. Compare local polynomial dictionaries with positive log-gap interpolation and spectral anchors, preserving the same statistical target.
4. Seek crossed-effects sensitivity via conditional innovation and graph/block influence. Generalize only when there is a proved common protected-unit change structure.
5. Give statistical utility veto power: compare exact likelihood, selected estimating equations, pilot GLS and split estimands using the validation branch rather than assume richer information is always useful.

No numerical experiments or novelty verification performed in this synthesis. All new results are ideal-arithmetic proofs with stated domain restrictions.