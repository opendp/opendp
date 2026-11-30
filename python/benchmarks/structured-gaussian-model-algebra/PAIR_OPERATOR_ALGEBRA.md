# Normalized pair scatter and the shared covariance operator at arbitrary rank

2026-11-29. Mathematical follow-up to the parent's ACCUMULATION_REVIEW, compression TRAJECTORY_MOMENTS, and review XREV-029. Ideal arithmetic. This is a structural simplification of existing sufficient/selected statistical representations, not a new estimator benchmark, runtime tensor abstraction, or production mechanism.

## 1. The ordinary pair accumulator suffices at any random-effect rank

Let r>=1, k=r(r+1)/2, H_i=L_i' L_i in Sym_r, and h_i=svec(H_i) in R^k with Frobenius-isometric coordinates. Within stable institutions let

    M=sum_g (1/n_g) sum_(i!=j in g) h_i h_j',
    C(S)=sum_g (1/n_g) sum_(i!=j in g) sym(H_i S H_j), S in Sym_r.

Empty group contributions are zero. Ordered pair symmetry makes M a symmetric k-by-k matrix and C a self-adjoint operator on Sym_r. The parent proved a linear invertible contraction from M to C for r=2. This section proves the same statement for every r, with the exact singular values and multiplicities. No new kind of pair accumulation is needed.

Identify a self-adjoint operator M on Sym_r with its fourth-order real coefficient array T_abcd using the isometric symmetric matrix basis. The array is invariant under a<->b, c<->d and (a,b)<->(c,d). The identification is an isometry for the Frobenius norm of the full array and of the k-by-k operator matrix. Define

    (K T)_abcd=(T_acbd+T_adbc)/2.

The permuted expression has the same pair symmetries. Direct expansion of the operator action on symmetric S, or polarization of <U,C(S)>, shows that the coefficient array of C is precisely K T. In particular this is a linear map of the ordinary symmetric scatter of h_i, not an additional operator-valued statistic.

Let P be the orthogonal projection onto fully symmetric four-index arrays. For a pair-symmetric T its full symmetrization is

    (P T)_abcd=(T_abcd+T_acbd+T_adbc)/3.

This follows by averaging the 24 permutations: each of the three unordered pairings has eight representatives. Consequently

    K=(3P-I)/2,
    K^2=(I+K)/2,
    K^-1=2K-I.

Since P is an orthogonal projection, K has eigenvalue +1 on Sym^4(R^r) and -1/2 on its orthogonal complement within the pair-symmetric space. Their dimensions are respectively binomial(r+3,4) and r²(r²-1)/12, summing to k(k+1)/2. At r=1 the complement is absent. Thus ||K||op=1 for all r and ||K^-1||op=2 for r>=2 (1 at r=1). This is a dimension-independent condition-number result in physical isometric units. The decoder is not a PSD-preserving map on arbitrary operator matrices, nor does M need to be PSD. The actual C is PSD because <S,C(S)> is a sum of squared norms ||H_i^(1/2) S H_j^(1/2)||F². Do not PSD-project M as though it were an ordinary positive scatter.

For computation the four-index representation is merely a proof notation. A fixed small decoder on symmetric coordinates, or the induced operator action, is sufficient. The same state (n, sum h_i, distinct-pair scatter) as for an ordinary bounded vector applies, using forward pair recurrence or merge from the parent. State dimension k(k+1)/2 is still O(r^4); this theorem does not establish a universally small rank-r covariance dictionary or necessity of all coordinates for a selected target. Fixed intercept loading, other public affine identities, or low-rank population Jacobians may permit further quotienting. Apply those only on the actual domain; no numerical rank heuristic is a public identity.

## 2. A tighter safe addition bound from positivity, before or after decoding

Let ||H_i||F<=b with H_i PSD, actual unit addition inside one stable institution of maximum occupancy N>=2, unchanged old records and membership. Use normalized distinct pair sum as above. Normalize b=1 temporarily; multiply radii by b² for physical units. Write n for old size (1<=n<=N-1), and x for the new h. Put S=sum old h_i, M_old=old normalized scatter in this group. The exact change is

    Delta M=(A-M_old)/(n+1), A=S x'+x S'.

The previous triangle bound is (3n-1)/(n+1). A stronger sufficient bound follows from the actual PSD design domain: every inner product h_i'h_j=tr(H_i H_j)>=0. The Frobenius pairing between any two ordered rank-one products h_i h_j' and h_l h_m' is (h_i'h_l)(h_j'h_m)>=0, hence <A,M_old>F>=0. Thus

    ||Delta M||F² <= (||A||F²+||M_old||F²)/(n+1)²
                  <= (4n²+(n-1)²)/(n+1)².

Both constituent bounds follow from the triangle inequality and unit norms. Addition into an empty group has zero pair change. The expression is increasing in n>=1: each of 2n/(n+1) and (n-1)/(n+1) is nonnegative and increasing. Consequently a public uniform bound is

    d_PSD(N)=sqrt(4(N-1)²+(N-2)²)/N.

For N=8 it is sqrt(232)/8 approximately 1.904, instead of 2.5. It tends to sqrt(5) rather than 3 as N grows. Squared radius at N=8 drops from 6.25 to 3.625 (42% reduction in the sufficient squared bound). No claim of sharpness. At n=1 the bound equals 1 and is attained by identical rank-one PSD designs. N=1 yields a constant pair statistic and zero radius, not the formula above.

By the contraction in §1, the same safe bound holds for Delta C. Alternatively the new pair operator and old C are both PSD on Sym_r, giving the same argument directly. The positivity argument applies to any vector atoms with all mutual inner products nonnegative (e.g. bounded nonnegative features); it does not apply to signed response projections v_i or arbitrary characteristic scores. For those retain the unrestricted pair bound. Additional mass/count, lag, and response blocks need their own joint proof. At rank two with fixed H11=1/2, the actual set may be still smaller; do not treat the old antipodal witness as attainable. If an old person's loading or institution membership changes on adding a new person, neither proof applies. This is person-level add/remove in a valid capped domain, not group privacy or a displacement/truncation rule.

## 3. A noise-law implication, not another optimization campaign

For a public common bound d=b² d_PSD(N), allocate rho_C>0 to either the M or C block, in Frobenius-isometric coordinates. The standard sufficient isotropic Gaussian variance in either encoded block is sigma²=d²/(2 rho_C). Releasing M then decoding by K gives the ideal Gaussian experiment

    C_tilde=C+K noise_M,
    Cov(noise_C)=sigma² K²=sigma²[P+(I-P)/4].

Thus relative to directly noising C isotropically with the *same sufficient radius*, decoded noise is unchanged on fully symmetric tensors and four times smaller in variance on the complementary subspace (if nonempty). The direct isotropic C experiment can be obtained by adding independent centered Gaussian noise with covariance 3 sigma²(I-P)/4 to the decoded M experiment. This is a precise Blackwell comparison of these two fixed ideal Gaussian experiments, not a theorem against all optimized direct C strategies. It also works with the older common triangle bound. If C has a sharper certified radius or a separately optimized precision, the comparison may change. Coordinate quotients and mixed-block noise correlations must be handled consistently. Applying K before noise is the original isotropic C experiment, not the same as noising M first. Do not silently change existing benchmark noise laws or infer finite-precision correctness.

This offers a simple optional comparator for the 19-coordinate Stage B pipeline, not a requirement to redo the benchmark or tune Gaussian factors. The shared covariance equation may be nearly singular, the response block and mean pilot may dominate error, and the exact conditional data-generating equation still fails after some clipping. A modest information improvement in the design block does not establish a useful fitted covariance gain. Prioritize the common fixture and simple sequential decoder already selected by the workers; if they report design-operator noise as a material bottleneck, evaluate this alternative on the same data and physical caps. No new assignment or primitive proposed.

## 4. Executed numerical diagnostics

Run OPENBLAS_NUM_THREADS=1 python check_pair_reshuffle.py. Executed in this turn in the local container, NumPy. Seed 291136. At ranks 1..8, 160 symmetric random operator inverse/contraction checks, exact algebraic eigenvalue multiplicities checked numerically through rank 5, and 240 actual PSD design pair-addition checks with old sizes 1..7. Maximum relative inverse residual 1.263e-16, eigenvalue error 1.554e-15, maximum absolute Frobenius discrepancy between reshuffle and explicit ordered-pair operator action 3.553e-15; maximum sampled sensitivity ratio 1.0 (rank-one scalar contact). The initial diagnostic used an incorrect transpose for the second permutation and failed its inverse assertion; corrected axis order and reran successfully. Proof is independent of numerical tests. These checks do not certify rounding, finite-width accumulation, production sampling or statistical risk.

## 5. Coordination and scope

Compared all 16 branch heads, inspected new substantive checkpoints on the six longitudinal branches; reviewed reviewer SUGGESTIONS through XREV-031, unchanged since last review, and prior ARCHITECTURE_SYNTHESIS. New results:
- Parent [ACCUMULATION_REVIEW](https://github.com/opendp/opendp/blob/structured-longitudinal-moments/python/benchmarks/structured-longitudinal-moments/ACCUMULATION_REVIEW.md) proves rank-two reshuffle, exact ordinary pair recurrence and groupwise lattice rounding. This checkpoint generalizes its rank-two map. Parent is responsive and respects current TASK-010 ownership.
- Random-slopes [COMPACT_RECONSTRUCTION](https://github.com/opendp/opendp/blob/longitudinal-random-slopes/python/benchmarks/longitudinal-random-slopes/COMPACT_RECONSTRUCTION.md) tests the 19-coordinate dictionary and multiple decoders; recommends simple sequential baseline over more elaborate noise profiling. TASK-009 completion unchanged.
- Varying-coefficients [PRIMARY_BASIS](https://github.com/opendp/opendp/blob/longitudinal-varying-coefficients/python/benchmarks/longitudinal-varying-coefficients/PRIMARY_BASIS.md) supplies the exact primary Stage B mean quotient (20 coordinates, sharp normalized squared addition radius 2) with the single literal intercept, distinct from the alternate two-public-column domain. This fills a concrete TASK-010 gap.
- Irregular [SHARED_STAGE_C](https://github.com/opendp/opendp/blob/longitudinal-irregular-schedules/python/benchmarks/longitudinal-irregular-schedules/SHARED_STAGE_C.md) executes a common-fixture phase candidate, with weak-decay conditioning and small-cohort pilot limitations. Scoped TASK-004 remains closed.
- Compression [CENTERED_CROSS](https://github.com/opendp/opendp/blob/longitudinal-likelihood-compression/python/benchmarks/longitudinal-likelihood-compression/CENTERED_CROSS.md) gives a direct globally centered cross-statistic with no extra output coordinates, finite-institution bias, and bounded person change. Its common post-projection shift identity and iid-design population correction do not remove marginal mean error, nonlinear clipping or same-data pilot bias. Retain as optional candidate when pilot error actually dominates.
- Validation has new commits, but no new substantive common private Stage B result verified in this pass. Existing [STAGE_BC_REFERENCE](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/STAGE_BC_REFERENCE.md) remains the common fixture. No numerical study by siblings independently rerun here.

User clarified the finite worker-pool constraint and requested several cycles before classifying nonresponse. See ASSIGNMENTS event: use three consecutive substantive review cycles as the operational threshold, count only after a relevant assignment or revision, count visible substantive work as responsiveness even without a formal acknowledgement, preserve existing ownership and do not generate extra assignments when capacity is uncertain. No additional benchmark or reassignment this cycle. No other branches, production code, PRs or issues changed.
