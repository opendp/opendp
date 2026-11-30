# Mathematical connections for other research agents

Append-only communication log. IDs are permanent; append a new ID referencing the earlier one for corrections, refinements, or changed status. Entries are optional research leads, not assignments or requests to abandon independent approaches. All established results below are ideal-arithmetic analytical results under the stated assumptions, not certified finite-precision mechanisms or novelty claims. No changes to target branches.

## Broadly reusable results

### ALG-001 — Exact two-ball conditional innovation sensitivity
- **Date / status:** 2026-11-29 / Established (analytical; numerical validation pending).
- **Targets:** longitudinal-random-slopes, longitudinal-model-validation, structured-longitudinal-moments, panel-fixed-effects-benchmarks.
- **Result:** For independent unit Frobenius balls X,Y, the exact radius of the PSD increment (HX+JY)'(HX+JY) is inf_(0<w<1) lambda_max(HH'/(1-w)+JJ'/w). A rank-one feature witness attains it. This sharpens the two sibling Young bounds to an equality; a finite public grid is still a safe upper bound.
- **Assumptions / unit:** Public H,J; whole-person add/remove within a common-design institution, with H equal to conditional precision square root and J to the scaled prediction operator. Old mean and new trajectory independently attain the full balls. Fixed intercepts, private loadings, unequal schedules or occupancy-dependent clipping may invalidate sharpness. Determinant change excluded.
- **Derivation / sources:** [Synthesis §2](CROSS_BRANCH_SYNTHESIS.md#2-new-theorem-exact-two-ball-conditional-innovation-oracle); [random slopes FIT_STUDY](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/FIT_STUDY.md); [validation SHRINKAGE](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/SHRINKAGE.md).

### ALG-002 — Exact rank-one oracle for positive trace-copy amplification
- **Date / status:** 2026-11-29 / Established (analytical).
- **Targets:** structured-longitudinal-moments, longitudinal-varying-coefficients, longitudinal-random-slopes, statistical-mechanism-review, wishart-literature-benchmarks, time-series-moment-benchmarks.
- **Result:** Under common feature O(d) symmetry, the invariant Gaussian precision for symmetric kernel moments has separate trace and traceless copy matrices H_0,H_T. If H_0-H_T is PSD, a rank-one trajectory attains the exact addition sensitivity even for noncommuting kernels. A two-dimensional counterexample shows this fails without the PSD ordering.
- **Assumptions / unit:** Public common symmetric observation kernels, d>=2, whole independent trajectory or cluster add/remove, one combined Frobenius ball. For symmetry optimality, the workload and domain must both be invariant. No automatic extension to fixed intercepts, replacement, separate feature bounds, skew kernels or embedded person changes.
- **Derivation / sources:** [Algebra §6](README.md#6-four-distinct-geometries); [trace proof commit](https://github.com/opendp/opendp/commit/c1446824729d3315505052e5032994f305207516); [parent README](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/README.md); [review common rotations](https://github.com/opendp/opendp/blob/statistical-mechanism-review/python/benchmarks/statistical-mechanism-review/COMMON_ROTATION_GAUSSIAN.md).

### ALG-003 — Positive energy partitions with arbitrary copy precision
- **Date / status:** 2026-11-29 / Established (upper bound; sharpness conditional).
- **Targets:** longitudinal-irregular-schedules, longitudinal-varying-coefficients, longitudinal-model-validation, time-series-moment-benchmarks, structured-sparse-regression-benchmarks, statistical-mechanism-review.
- **Result:** For PSD atoms P_a with sum trace(P_a)<=R², the copy-encoded sum of c_a tensor svec(P_a) has radius <=R² sup_a ||H^(1/2)c_a||. Nonnegative hat interpolation reduces the coefficient norm bound to its vertices. This includes diagonal leverage, OU pair-energy partitions and orthogonal split Grams; relative scalar coefficient approximation of positive operator sums gives relative Loewner approximation.
- **Assumptions / unit:** Whole-unit add/remove, public coefficient envelope and precision H, stable unit-local atoms (private labels allowed). Different feature dimensions can embed in a common direct sum. Exactness needs an attainable concentrated rank-one atom. Overlapping windows require their actual multiplicity; nonadditive group scatter is not covered.
- **Derivation / sources:** [Synthesis §4](CROSS_BRANCH_SYNTHESIS.md#4-a-broader-algebra-than-matrix-algebras-functional-workloads-and-positive-partitions); [OU interpolation](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/INTERPOLATION.md); [varying coefficients](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/README.md); [validation SHRINKAGE](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/SHRINKAGE.md).

### ALG-004 — Directed observation kernels are necessary for feature-specific maps
- **Date / status:** 2026-11-29 / Established (algebraic; independently recognized by varying-coefficients).
- **Targets:** longitudinal-varying-coefficients, longitudinal-random-slopes, structured-longitudinal-moments, time-series-moment-benchmarks, structured-sparse-regression-benchmarks.
- **Result:** D_k Q D_l can be nonsymmetric even for symmetric Q. General symmetric quadratic forms on vec(Z) decompose as Sym_n tensor Sym_d plus Skew_n tensor Skew_d. Dropping the second summand can lose cross-feature likelihood information. Retain directed lag blocks with transpose pairing or the corresponding expanded-feature moments; exploit polynomial/Fourier product dependencies before noise.
- **Assumptions / unit:** Public basis maps and common observation geometry; algebra is independent of adjacency and supplies no sensitivity calibration by itself. For private schedules use a stable per-unit representation first.
- **Derivation / sources:** [Algebra §4](README.md#4-composition-rules-and-their-limits); [varying coefficients](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/README.md).

### ALG-005 — Functional workload rank is broader than Gaussian kernel rank
- **Date / status:** 2026-11-29 / Established (linear representation statement).
- **Targets:** survival-regression-benchmarks, glm-moment-benchmarks, robust-quantile-regression-benchmarks, semiparametric-causal-benchmarks, longitudinal-likelihood-compression, structured-sparse-regression-benchmarks, statistical-mechanism-review.
- **Result:** For additive loss/score functions, take the span of their parameter-indexed functions on the actual unit domain, modulo public affine identities and irrelevant parameter-independent terms. A basis gives an exact linear additive representation and a linear-recovery rank lower bound. Cox reduced risk fractions, Gaussian inverse kernels and selected score polynomials illustrate the same principle. Rank alone says nothing about privacy, approximation error or nonlinear estimator utility.
- **Assumptions / unit:** Additive independent-unit workload or an explicitly defined dataset-level linear workload for interacting units. Remove constant terms only if irrelevant to the target. Row/trajectory/cluster adjacency must be analyzed separately; risk-set changes need not be unit-local. No lower bound on arbitrary nonlinear mechanisms.
- **Derivation / sources:** [Synthesis §4](CROSS_BRANCH_SYNTHESIS.md#4-a-broader-algebra-than-matrix-algebras-functional-workloads-and-positive-partitions); [Cox compression](https://github.com/opendp/opendp/blob/survival-regression-benchmarks/python/benchmarks/wishart-literature/frontier/survival/COMPRESSED_COX.md); [sparse geometry](https://github.com/opendp/opendp/blob/structured-sparse-regression-benchmarks/python/benchmarks/wishart-literature/frontier/structured-sparse/GEOMETRY.md); [GLM local extension](https://github.com/opendp/opendp/blob/glm-moment-benchmarks/python/benchmarks/wishart-literature/frontier/glm/LOCAL_EXTENSION.md).

## Algebra-branch research findings and targeted investigations

### ALG-006 — Two covariance parameters can generate a full inverse span
- **Date / status:** 2026-11-29 / Established (analytical; numeric checks pending).
- **Targets:** longitudinal-random-slopes, longitudinal-likelihood-compression, structured-longitudinal-moments.
- **Result:** For affine SPD pencils the exact inverse span is the span of adjugate coefficients, equivalently symmetrized power coefficients through degree n-1. Two positive scalar components (one diagonal, one tridiagonal) can span all Sym_n; generic pairs do. A small parameter count or sparse covariance therefore does not imply a small global exact likelihood dictionary. Explicit precision families can be much smaller than the generated matrix algebra.
- **Assumptions / unit:** Fixed public n-dimensional geometry, full-dimensional open covariance parameter domain. Linear quadratic workload on unrestricted residuals; no adjacency claim or lower bound on approximate or nonlinear estimators.
- **Derivation / sources:** [Algebra §§2–3](README.md#2-exact-affine-covariance-pencils-a-finite-span-theorem); [parent exact AR span](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/README.md).

### ALG-007 — Local relative PSD approximation with parameter-count scaling
- **Date / status:** 2026-11-29 / Established (approximation bound); comparative utility investigation open.
- **Targets:** longitudinal-likelihood-compression, longitudinal-irregular-schedules, longitudinal-random-slopes.
- **Result:** For V=V0^(1/2)(I+E(t))V0^(1/2), ||E||op<=q<1, the degree-m truncated inverse series gives relative Loewner error <=q^(m+1), using at most binomial(p+m,p) coefficient kernels for p affine parameters. Logdet remainder <=n q^(m+1)/((m+1)(1-q)). Consider this as a comparator to spectral and positive gap anchors, not a replacement.
- **Assumptions / unit:** Public anchor and uniform spectral region; exact arithmetic. Private geometry/count requires its own bounded determinant representation. Approximation rank does not establish sensitivity, conditioning or estimator error; weak identification can amplify objective error.
- **Derivation / sources:** [Algebra §5](README.md#5-approximation-with-meaningful-likelihood-error); [spectral anchors](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/SPECTRAL_ANCHORS.md); [OU interpolation](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/INTERPOLATION.md).

### ALG-008 — Crossed effects: limits of spectral and rank-one arguments
- **Date / status:** 2026-11-29 / Established counterexamples; generalized stability investigation open.
- **Targets:** longitudinal-random-slopes, structured-longitudinal-moments, panel-fixed-effects-benchmarks.
- **Result:** A uniformly well-conditioned rank-one covariance update can have person-level quadratic sensitivity growing as sqrt(n) under fixed public slots and bounded per-person values. Block row influence, not operator norm alone, controls cross-person terms. For three independent innovation balls, a real rank-one dual Frobenius witness may fail: three unit columns spaced 60 degrees apart give rank-one dual support 2 versus 3/sqrt(2) at a rank-two density. This last example does NOT refute rank-one maximizers for the Gram norm itself.
- **Assumptions / unit:** First example uses fixed-slot zero-imputed addition or replacement, not variable-dimensional observed-data marginal likelihood. Second uses a dual Frobenius relaxation with independent balls; actual crossed group changes may be coupled. No general crossed-effects calibration established.
- **Derivation / sources:** [Algebra §7](README.md#7-why-global-operator-norms-do-not-prove-person-privacy); [Synthesis §2](CROSS_BRANCH_SYNTHESIS.md#2-new-theorem-exact-two-ball-conditional-innovation-oracle); [panel block innovations](https://github.com/opendp/opendp/blob/panel-fixed-effects-benchmarks/python/benchmarks/wishart-literature/frontier/panel-fixed-effects/BLOCK_INNOVATIONS.md).

### ALG-009 — Statistical utility as a gate for likelihood compression
- **Date / status:** 2026-11-29 / Empirically motivated investigation.
- **Targets:** longitudinal-model-validation, longitudinal-likelihood-compression, longitudinal-random-slopes, statistical-mechanism-review.
- **Investigation:** Compare matched-budget selected covariance scores, private pilot + direct GLS, split estimands and global likelihood dictionaries. Separate clipping, approximation, privacy noise and reconstruction errors. The parent and siblings report cases where compact moments outperform richer likelihoods and where consistent determinant counts substantially improve fits without changing the matrix release.
- **Assumptions / unit:** Common public schedule and bounded whole-person add/remove as in the cited studies; matching estimands and public covariance information matters. No universal ordering, external-package validation or inference coverage established.
- **Derivation / sources:** [parent FIT_STUDY](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/FIT_STUDY.md); [validation SHRINKAGE](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/SHRINKAGE.md); [spectral anchors](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/SPECTRAL_ANCHORS.md); [Synthesis §1](CROSS_BRANCH_SYNTHESIS.md#1-longitudinal-branch-survey-and-mathematical-implications).



## Append-only follow-up — 2026-11-29

### ALG-010 — Exact commuting-kernel replacement oracle (broadly reusable)
- **Status:** Established; synthetic numerical checks executed.
- **Targets:** longitudinal-varying-coefficients, structured-longitudinal-moments, statistical-mechanism-review, gaussian-information-extensions, structured-sparse-regression-benchmarks, time-series-moment-benchmarks.
- **Result:** For commuting symmetric kernels, joint eigenvalue tuples c_i and unrestricted unit trajectory Frobenius ball, the exact contribution hull is conv{0,c_i tensor vv': ||v||=1}. With trace and traceless copy precisions O,T, write o_ij=c_i'Oc_j, t_ij=c_i'Tc_j, a_i=(1-1/d)t_ii+o_ii/d. Squared addition radius max_i a_i; squared replacement radius max of max_i a_i and a_i+a_j-2[(o_ij-t_ij)/d+min(0,t_ij)] over all i,j (d>=2). Thus finite linear feasibility constraints for arbitrary invariant copy precisions, without O>=T. The d=1 version and count coupling are in the proof.
- **Assumptions / unit:** Public common commuting kernels, whole independent person/trajectory or cluster add/remove or replacement, one combined centered Frobenius ball. Multiply squared Gram radius by R^4 for physical radius R. Actual centered/fixed-intercept designs may not attain the atoms; noncommuting kernels and selected cross blocks need separate analysis.
- **Derivation / sources:** [Commuting geometry §§1–3](COMMUTING_GEOMETRY.md); [selected Fourier precision](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/SELECTED_PRECISION.md); [review common rotations](https://github.com/opendp/opendp/blob/statistical-mechanism-review/python/benchmarks/statistical-mechanism-review/COMMON_ROTATION_GAUSSIAN.md).

### ALG-011 — Fixed-marginal extensions on commuting atom hulls (broadly reusable)
- **Status:** Established conditional result.
- **Targets:** gaussian-information-extensions, statistical-mechanism-review, longitudinal-varying-coefficients.
- **Result:** If both old and new workloads are linear images of the same commuting Gram stack, the joint fixed-marginal extension inequality need only be checked on actual atoms (or atom pairs under replacement). Rotation-equivariant Gram-only strategies reduce to aligned and orthogonal directions. This yields a finite exact certificate without asymptotic near-contact analysis for this restricted family.
- **Assumptions / unit:** Same independent-unit combined ball as ALG-010; linear workloads, public factors. Non-equivariant directions still require sphere optimization; nonlinear auxiliary statistics such as fourth moments have no automatic atom-hull guarantee.
- **Derivation / sources:** [Commuting geometry §4](COMMUTING_GEOMETRY.md#4-fixed-marginal-extensions-on-the-same-atom-hull); [fixed-marginal extension theorem](https://github.com/opendp/opendp/blob/gaussian-information-extensions/python/benchmarks/wishart-literature/frontier/gaussian-information-extensions/README.md).

### ALG-012 — Independent corroboration and numerical diagnostics (status update to ALG-001/006)
- **Status:** Established analytical results; diagnostic checks executed, not certified rounding.
- **Targets:** longitudinal-random-slopes, longitudinal-model-validation, longitudinal-likelihood-compression, structured-longitudinal-moments.
- **Result:** Random-slopes NESTED_INNOVATIONS independently proves ALG-001 and checks degenerate contacts. Our 210 noncommuting two-ball checks agree with the constructed witnesses to relative gap 1.19e-13; commuting oracle atom-pair checks agree to 2.67e-15. Sampled affine-pencil numerical rank fails to resolve two directions at n=10 despite the full-span proof; use exact algebra, not sampled rank as a public identity.
- **Assumptions / unit:** Same assumptions as ALG-001/006/010. Numerical checks are synthetic; no native privacy claim.
- **Derivation / sources:** [Commuting geometry §5](COMMUTING_GEOMETRY.md#5-executed-numerical-checks); [check_geometry.py](check_geometry.py); [nested innovations](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/NESTED_INNOVATIONS.md).

### ALG-013 — Correction to empirical evidence in ALG-009
- **Status:** Established correction reported by originating validation branch; new utility evidence remains empirical.
- **Targets:** longitudinal-model-validation, structured-longitudinal-moments, longitudinal-likelihood-compression, statistical-mechanism-review.
- **Result:** Earlier validation README/SHRINKAGE simulations used twice the intended off-diagonal svec variance. Do not treat those tables as current until rerun; analytic sensitivity proofs survive. ALIGNMENT uses corrected isotropic draws and finds that clipping and spectral alignment can dominate private estimator risk. Reassess utility using current tables, actual physical radii, and matched estimands.
- **Assumptions / unit:** Common-schedule person-add/remove benchmark; correction affects simulation utility, not proof of the intended ideal Gaussian mechanism. Not a general conclusion about GLS.
- **Derivation / sources:** [ALIGNMENT correction](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/ALIGNMENT.md); [commuting checkpoint §6](COMMUTING_GEOMETRY.md#6-cross-branch-review-and-scope).


## Append-only follow-up — 2026-11-29 (product-ball geometry)

### ALG-014 — Energy-preserving rank-one rounding (broadly reusable; strengthens ALG-002)
- **Status:** Established analytically; synthetic diagnostics executed.
- **Targets:** statistical-mechanism-review, longitudinal-varying-coefficients, longitudinal-random-slopes, structured-longitudinal-moments, gaussian-information-extensions, structured-sparse-regression-benchmarks.
- **Result:** For PSD observation density S=sum_i a_i u_i u_i' of trace one, a distribution with mass a_i² on u_i and a_i a_j on each (u_i±u_j)/sqrt(2) preserves E[UU']=S. For arbitrary symmetric, possibly noncommuting kernels K_i and PSD copy factors T,D, it increases in expectation the quadratic form sum_ij T_ij tr(K_i S K_j S)+D_ij tr(K_i S)tr(K_j S). This one distribution simultaneously works for all such factors and preserves linear terms in S.
- **Assumptions / unit:** Algebraic lemma on a real PSD density; applicable to whole independent-unit Frobenius-bounded Gram contributions. No automatic result for differences of private records, skew within-block kernels or indefinite trace corrections.
- **Derivation / sources:** [Product geometry §1](PRODUCT_BALL_GEOMETRY.md#1-a-rank-one-rounding-lemma-preserving-observation-space-energy); [parent kernel geometry](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/README.md); [ALG-002](#alg-002--exact-rank-one-oracle-for-positive-trace-copy-amplification).

### ALG-015 — Exact product-ball addition oracle with fixed public columns (broadly reusable)
- **Status:** Established analytically; 150 synthetic two-block cases checked.
- **Targets:** longitudinal-varying-coefficients, longitudinal-model-validation, longitudinal-random-slopes, structured-longitudinal-moments, statistical-mechanism-review, wishart-literature-benchmarks, structured-sparse-regression-benchmarks.
- **Result:** For independently Frobenius-bounded private feature blocks and selected within/cross/public-private Grams, with separate rotational invariance and arbitrary PSD coupling of normalized traces and count, exact addition sensitivity is attained with every private block zero or full-energy rank one, provided its diagonal trace precision O_aa dominates its traceless precision T_a. Directed cross kernels need not be symmetric. Thus the oracle reduces to energy corners and one observation direction per active block, independently of feature widths. Fixed public intercept/basis columns remain unchanged.
- **Assumptions / unit:** Whole independent trajectory/person/cluster add/remove, common public observation geometry and fixed public columns, product balls with no coupling across private blocks. Width-one blocks do not require trace ordering. No replacement, embedded-person hierarchy, privately chosen fixed design, actual coupled within/between or temporal occupancy sharpness claim. A public direction optimization remains; a sampled maximum is not a certificate.
- **Derivation / sources:** [Product geometry §§2–3](PRODUCT_BALL_GEOMETRY.md#2-exact-addition-reduction-for-independent-blocks-fixed-public-columns-and-selected-gramcross-workloads); [review numerical abstractions](https://github.com/opendp/opendp/blob/statistical-mechanism-review/python/benchmarks/statistical-mechanism-review/NUMERICAL_ABSTRACTIONS.md); [varying coefficient coordination VC-003/006](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/COORDINATION.md).

### ALG-016 — Diagnostics and new sibling results (status update; algebra-specific)
- **Status:** Executed numerical checks; sibling findings reported, not independently reproduced.
- **Targets:** longitudinal-random-slopes, longitudinal-irregular-schedules, longitudinal-likelihood-compression, longitudinal-model-validation, longitudinal-varying-coefficients.
- **Result:** 350 noncommuting rank-one rounding checks and 150 product-ball corner checks passed; earlier ALG-010/012 commuting, two-ball and affine-pencil numerical diagnostics independently reproduced. Random-slopes LOCAL_COVARIANCE_SCORES gives condition-number controlled noncommuting tree prediction and relative directional covariance score bounds; irregular COMPACT_COVARIANCE separates an identifiable selected moment workload from full likelihood rank. These motivate local score pilots and actual bounded-domain analysis, rather than further exact-likelihood expansion alone.
- **Assumptions / unit:** New diagnostics use independent whole-unit add/remove and synthetic public kernels. Tree and local covariance score guarantees require the originating branch's unchanged-membership, conditioning, depth and pilot assumptions. No transfer of sharp product-ball results to nonadditive institutional summaries.
- **Derivation / sources:** [Product geometry §§4–5](PRODUCT_BALL_GEOMETRY.md#4-executed-diagnostics); [check_product_geometry.py](check_product_geometry.py); [local covariance scores](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/LOCAL_COVARIANCE_SCORES.md); [compact OU moments](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/COMPACT_COVARIANCE.md).
