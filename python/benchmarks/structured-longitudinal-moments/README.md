# Structured longitudinal and hierarchical kernel moments

Research checkpoint 2026-11-29. Ideal arithmetic, no production mechanism/API, no statistical utility or novelty claim yet. This independent branch investigates the intersection of longitudinal Gaussian likelihoods, panel and mixed-effects regression, public basis functions and hierarchical contributions. Compare with the existing research, without merging or modifying those branches:

- wishart-literature-benchmarks f8f11a21cf879499f1197b40c73f939349f72bdb, gaussian-mixed-effects/UNEQUAL.md: size-dependent likelihood weights, exact/interpolated public size classes.
- time-series-moment-benchmarks b5b569df5f7fe8f47852c9ebe8601969f14e8fc3, time-series-moments/README.md: event-level lag geometry, distinct from whole trajectory privacy.
- panel-fixed-effects-benchmarks 94fd3e5b7431f3d42883df368128e1f27491fe13, panel-fixed-effects/README.md: nuisance elimination, user/row adjacency, dynamic GMM.
- statistical-mechanism-review d649cfc9d1d0494771d62b627c66c8d4f4bf58b9: shared Gaussian sensitivity/encoding and workload comparisons.

Latest follow-up: [Compressed lag moments and trajectory contribution bounds](TRAJECTORY_LAGS.md). Preserve O(p*d²) lag compression and prioritize whole-trajectory/person privacy with occupancy and L0/L1/Linf caps. The kernel representation should extend, not replace, compressed temporal statistics.

New follow-up: [Person-private hierarchical likelihoods](PERSON_HIERARCHY.md). Sharp person-level sensitivity for regularized group-mean scatter; exact common-schedule likelihood and uniform relative quadratic approximation through public parameter anchors, avoiding private size-bin matrix moves.

Latest: [Difference encoding for hierarchical likelihoods](ANCHOR_DIFFERENCES.md). Exact joint scalar-quadratic sensitivity for any public anchor copy factor; adjacent differences substantially reduce local-interpolation variance without a dense covariance optimizer. Estimator utility remains open.

Latest estimator comparison: [Compact covariance moments versus anchored likelihood](FIT_STUDY.md). The executed simulation finds compact lag plus cross-person scatter more competitive for small-sample variance components, despite the strong anchor covariance improvements. Neither full unknown-covariance estimator uniformly improves slopes versus private OLS. Prioritize statistical utility and stable selected moments, not encoder generality alone.

## 1. Exact inverse covariance span for balanced nested random intercepts with AR(1)

Let T>=4 be the common public time count, n the public number of trajectories in a protected top-level cluster. Assume strictly nested balanced partitions of the n trajectories, with group sizes 1=n_0<n_1<...<n_L=n, each dividing its successor. P_l is the orthogonal projection onto vectors constant within level-l groups; P_0=I. Define E_l=P_l-P_{l+1} for l<L and E_L=P_L. These are orthogonal projectors summing to I. All are public and nonzero.

Let R_phi be the T-by-T stationary AR(1) correlation with entries phi^|s-t|, |phi|<1. The covariance of a cluster, after factoring out residual marginal variance sigma², is

    V = I_n tensor R_phi + sum_{l=0}^L lambda_l P_l tensor 11^T,

where lambda_l>=0. For an ordinary random intercept with variance tau_l² shared within groups of size n_l, lambda_l=n_l*tau_l²/sigma². This parametrization uses normalized projectors, not unnormalized group indicator matrices. Each trajectory has a level-0 random intercept. No arbitrary crossed or unbalanced random effects.

Let D be diagonal with one at interior time points, zero at endpoints, A the symmetric nearest-neighbor adjacency, e the endpoint indicator and f=1-e. Then

    R^-1 = (I+phi² D-phi A)/(1-phi²)
    v=R^-1 1 = (e+(1-phi)f)/(1+phi)
    a=1^T v = [2+(T-2)(1-phi)]/(1+phi).

On level E_l the temporal covariance is R+c_l 11^T, with c_l=sum_{j<=l} lambda_j. Sherman-Morrison and the determinant lemma give

    V^-1 = I_n tensor R^-1
           - sum_l [c_l/(1+c_l a)] E_l tensor vv^T

    log det V = n(T-1) log(1-phi²)
                + sum_l rank(E_l) log(1+c_l a).

Hence the exact inverse family lies in the span of three kernels I_n tensor (I,D,A), plus the three kernels E_l tensor (ee^T, ef^T+fe^T, ff^T) per hierarchy level, including the individual level. In total 6+3L. Without random intercepts only three are needed. The log determinant is public per cluster, multiplied by the cluster count; if the number of clusters is private it is part of the release. The sigma² scaling is separate. A private parameter fit uses postprocessing of the same release, with no extra budget for searching covariance parameters.

Minimality for T>=4 and nonzero E_l: I,D,A are independent modulo Sym(span(e,f)). To see this, compare an endpoint/interior adjacent and nonadjacent entry, which isolates the A coefficient; compare distinct endpoint/endpoint and interior/interior entries to isolate the remaining rank-one pieces; diagonal entries then isolate I,D. Restricting a linear relation to each E_l proves independence of the displayed full dictionary. For fixed phi, independent local variation of the strictly increasing c_l in the interior of their feasible region spans each E_l tensor vv^T in differences of inverses. Varying phi spans all three symmetric pieces on span(e,f). Subtracting those pieces leaves I_n tensor R^-1, whose variation spans the three base kernels. Thus this is the dimension of the inverse-family linear span, not just an upper bound on a convenient dictionary. At T=3 the dictionary is redundant (dimension 4+3L); eliminate dependencies. T=1,2 and degenerate levels require separate reductions. This says nothing about minimal nonlinear sufficient statistics.

For cluster data Z=[X,y] (including any chosen fixed-effect design), the quadratic terms for all residual coefficient vectors and covariance parameters follow from the single collection M_j=sum_clusters Z^T K_j Z. Gaussian ML with fixed design and known covariance shape uses those quadratic forms; REML additionally needs the corresponding design Gram determinant and correct rank conditions, also recoverable for this fixed-design common-parameter model. Public constants, dimensions and counts must be handled consistently. Private noise may break PSD and identification, and robust reconstruction remains to be studied. There is no guarantee that a statistically good estimator follows automatically from exact noiseless compression.

## 2. A general sharp whole-unit kernel sensitivity theorem

Let K_1,...,K_k be any Frobenius-orthonormal symmetric kernels on the public observation space. For any matrix Z, define M_j(Z)=Z^T K_j Z. Then

    sum_j ||M_j(Z)||_F² <= ||Z||_F^4.

Proof: for each column pair a,b, Bessel's inequality on the matrix space gives sum_j <K_j,z_a z_b^T>_F² <= ||z_a||²||z_b||². Sum over a,b. Equivalently project the rearranged outer product of vec(Z) along its observation-pair indices. If the span contains uu^T for a unit u, choose Z=u w^T to attain equality. The nested family above contains the global constant projector: E_L has rank one and 11^T belongs to Sym(span(e,f)). Use a Frobenius-orthonormal basis of the span, not arbitrarily normalized nonorthogonal kernels. Sensitivity does not grow explicitly with the dimension of this basis. Reconstruct any public kernel in the span by its inner products with the basis.

For whole-unit addition/removal with ||Z||_F<=R, isotropic isometric symmetric coordinates give exact sensitivity R² when the rank-one witness is attainable. For separate normalized feature and response Frobenius balls, with energies u=||X||_F², v=||Y||_F², the full joint Gram has squared sensitivity at most (u+v)^2<=4, exact when the blocks can share that rank-one observation direction. A selected Gram/cross workload with weights g,b has squared sensitivity <=g*u²+b*u*v<=g+b; equality under the same conditions. Dropping unneeded feature, target or cross blocks is preferable to padding a complete Gram solely to use the theorem.

When a public normalized intercept column a=1/sqrt(nT) is appended, its energy is one. With separately unit-bounded X,Y, the bound is (1+u+v)^2<=9. Its constant-constant kernel coordinates equal a known vector times the private cluster count, so project those coordinates onto that vector (or equivalently keep one count with the appropriate scaling). The constant-cross linear moments also occupy only the span of K_j a, which for the nested AR model is the two-dimensional space of the global person mean times e,f. Remove these exact redundancies before noise. This retains the likelihood workload and cannot worsen the contraction proof. Restore physical units and the actual constant column after decoding. The bound is attained by X,Y along a, which is in the rank-one kernel span. This is whole-cluster add/remove, not adding a time point or individual to an existing institution.

The same projection gives the distribution obtained by taking a full isometric outer-product Gaussian and retaining these kernel moments (isometric on the orthonormal kernel x symmetric-feature tensor space). Thus compression saves representation and unnecessary released statistics, but **does not on its own improve the retained-coordinate covariance** relative to the appropriately projected full Gaussian baseline. Noise dimension and coefficients used to reconstruct likelihood kernels still determine utility. Compare against direct release of the known inverse kernel when parameters are public; releasing a family is unnecessary in that case.

For full Gram and a single combined Frobenius ball, whole-unit replacement of two matrices is bounded by sqrt(2) R², by the same projection applied to the difference of two rank-one vec(Z) outer products. It is sharp if two orthogonal feature directions with a common attainable rank-one temporal projector are available. This replacement result is not for independently clipped product blocks, fixed intercept, or a protected person embedded in a larger protected cluster.

## 3. Cross-kernel precision: reduce matrix-valued sensitivity to a temporal direction

For symmetric kernels (not necessarily orthogonal) and any public positive semidefinite copy precision H, let L_j be the linear combinations of K given by a square root of H. Put

    C = max_{||u||=1} sum_j (u^T L_j u)^2.

For any unit u,v the vector-valued polarization identity yields

    ||(u^T L_j v)_j||_2
       <= (sqrt(C)/4) (||u+v||²+||u-v||²) = sqrt(C).

By scaling, and summing over feature column pairs, obtain

    sum_j ||X^T L_j Y||_F² <= C ||X||_F² ||Y||_F².

Consequently, for any selected weighted Gram and cross blocks sharing this same copy precision, the previous sensitivity bounds multiply by C, and aligned rank-one feature/response matrices attain the bound on unconstrained full Frobenius balls. This reduces a potentially enormous feature-by-time optimization to a public temporal direction problem, independently of feature dimension. For commuting kernels with eigenvalues l_{ji}, write the quadratic vector as a convex mixture of common eigenvalue vectors; C=max_i sum_j l_{ji}² exactly. The nested AR family is not wholly commuting; no generic numerical maximum is a production privacy certificate. The proof is specific to common copy precision and whole-unit addition, not arbitrary mixed feature/trace/copy factors or replacement. It gives a useful research separation oracle target, not a recommendation for dense covariance optimization.

## 4. Free feature-energy refinement survives temporal and hierarchy compression

The kernel span contains the observation identity (I_n tensor I). Therefore total feature and response energies are linear contrasts of the released kernel moments. For a complete Gram with a fixed normalized intercept column, use the count m and raw accumulated energies E_X,E_Y, and add precision

    4*(m-E_X)^2 + 4*(m-E_Y)^2 + (E_X-E_Y)^2.

These are squares of linear contrasts of existing coordinates, not new independent samples. In a unit contribution, the sum of the baseline norm bound and these additional terms is

    (1+u+v)^2+4*(1-u)^2+4*(1-v)^2+(u-v)^2 <= 9.

The expression is convex, so the maximum is at one of the four corners of [0,1]^2; all equal nine. The aligned constant observation direction attains all four. The precision increment is PSD and preserves the sharp radius, hence covariance-dominates the unrefined orthonormal-kernel Gaussian in ideal arithmetic. It is a rank-at-most-three update in the small scalar subspace of energy and count, and can be encoded without extra output coordinates. It does not establish Pareto maximality: constant-direction contacts need not span the full kernel query space. This is an example of independently developed feature-energy refinements surviving the joint temporal/hierarchy construction.

## 5. What this unifies, and the boundaries

With common public schedules, public temporal kernels include identity (ordinary Gram), centering and mean projectors (within/between), lag matrices, diagonal weights and GLS inverse kernels. A public varying-coefficient basis can be included in the design columns; its contribution bound must account for basis norm and basis products. Alternatively, use kernels weighted on both sides by basis evaluation diagonals, then reduce their common span. Those two representations may have very different noise utility and size. Do not assume individual basis-weighted Gram moments suffice for the expanded-design Gram; the products of basis functions matter.

Nested covariance is handled as a cluster contribution only if the top-level cluster is the protected unit (or an appropriately bounded joint contribution). If the intended guarantee is patient-level privacy inside a hospital, group covariance statistics are not additive in patients: mean/projector terms involve cross-patient products and the public occupancy may change. Analyze actual person addition/removal or fixed-slot replacement separately; do not silently inflate the privacy unit or scale cluster sensitivity by a private group size. Public disjoint clusters can be accumulated, but arbitrary crossed random effects, shared nuisance fitting across clusters, missing visits, irregular time schedules, private group counts/sizes, and data-dependent random-slope covariance require additional theory. Unequal-size public knot interpolation is a candidate, not an established extension of the six-kernel identity.

## 6. Executed checks

Run check.py with NumPy, preferably one BLAS thread. Seed 30219. 240 configurations from T=3,4,5,8,12, nested group sizes (1), (1,3), (1,2,4), (1,2,4,8), twelve random parameter/trajectory configurations each. Direct dense inverse, log determinant, projection and reconstructed quadratic form agree to maximum relative errors 1.95e-14, 3.89e-14, 2.18e-14, 8.47e-12 respectively (rounded upward). All four attained energy-corner checks per geometry pass, sampled enhanced norm² max 8.953. Numerical ranks agree with dimension formulas, including redundant T=3. 100 independent diagonal-kernel weighted-cross checks pass. This is a small deterministic diagnostic of the algebra and exact witnesses, not an empirical estimator-utility study, outward-rounded calibration, native DP execution or production test suite. No private data used.

## 7. Research agenda and collaboration

1. Highest priority: person-level privacy in nested longitudinal models. Derive joint sensitivity for additions/removals to an existing public institution and for public fixed occupancy; compare with existing panel innovation and grouped scatter results. Maintain the original intended privacy unit.
2. Statistical usefulness: balanced AR(1) + random-intercept ML/REML, test identification and compare to ordinary mixed-effects and temporal baselines at the same privacy and estimand. Establish when unknown covariance is actually worth estimating jointly rather than using a public covariance or simpler robust estimator. Compare with specialized DP alternatives before recommending implementation. Do not force moment methods into settings with worse utility.
3. Noncommuting temporal precision: find small analytic families or contact certificates that improve the simple projected Gaussian. Keep public covariance design offline and avoid runtime optimizers.
4. Public varying coefficients and hierarchies: compare expanded design vs kernel weighting, then unequal schedules/size classes and random slopes. Include basis products, physical scaling and actual contribution geometry.
5. Dynamic panel GMM: use existing panel research on statistically valid instrument/lag moments rather than fitting biased lagged fixed-effects regression; explore reusable joint kernel representations only where they preserve the correct moment conditions.

No production edits, no issue/PR creation or comments. Dedicated independent branch from main, no slash in branch name. Keep research commits independently reviewable, share pointers and suggestions with the review and sibling branches rather than altering their work. If opening a future PR under user conventions, maintain one continually amended development commit, one new continually amended commit after each human review, and tests nonduplicative, substantive and without subprocess.run. Do not create or edit PRs/issues or comments outside opendp/opendp-audit.
