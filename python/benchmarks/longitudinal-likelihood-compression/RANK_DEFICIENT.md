# Rank-deficient trajectories: an obstruction and a stable selective likelihood

2026-11-29. Follow-up to UNEQUAL_INFORMATION.md. Person/trajectory add/remove, stable institution IDs, one institution per person, known individual whitening A_i, public occupancy cap N for finite anchors. Arbitrary positive semidefinite shared random-effect covariance Lambda; no lower bound on individual information matrices. Ideal arithmetic. No production mechanism or estimator utility claim.

## 1. A size-independent sensitivity guarantee is impossible in general

Even a single known scalar random-effect variance can have an unbounded person-level quadratic sensitivity with unequal designs. For each n>=1 take n old people, each with one observation, whitened design D_i=1/sqrt(n), and response Y_i=1. Add one person with D_x=1, Y_x=0. All design and response magnitudes are <=1. Old group information H=1, cross moment B=sqrt(n), ordinary Gram G=n; new H'=2, B'=B, G'=G. At fixed Lambda=1,

    Q_old=G-B²/(1+H)=n/2,
    Q_new=G'-B'²/(1+H')=2n/3,
    Delta Q=n/6.

Both groups satisfy all boundedness conditions except an information floor proportional to occupancy. The old person's design can depend on n because sensitivity is a supremum over datasets, not a stochastic model of sample growth. These are actual add/remove neighbors, not fixed-slot replacement. Thus the sensitivity is Omega(N) with a finite public cap N (choose n=N-1) and unbounded without it, even at one fixed public covariance candidate. Contrast ALG-008's fixed-slot crossed-effect counterexample. No need for crossed effects, ill-conditioned Lambda, or a large random-effect dimension.

In particular, no sequence of uniformly size-independent sensitive scalar approximate queries can have fixed relative error eps<1/7 on all these datasets: the allowed value intervals are separated by n*(1-7eps)/6. For any fixed Lambda=lambda>0, the two exact quadratics are n/(1+lambda) and n*(1+lambda)/(1+2lambda). Their ratio grows without bound as lambda increases; no uniform relative tolerance eps<1 works over all positive covariance candidates with a sensitivity bound independent of N at each fixed candidate. The latter assertion means for any chosen eps there exists a fixed finite lambda large enough to separate the two intervals by a constant times n. It is a lower bound for the decoded scalar query, not for arbitrary representation dimension or nonlinear methods with N-dependent decoders.

There is also an accuracy obstruction for arbitrary DP mechanisms, not just linear encodings: if a mechanism returns a scalar within those disjoint relative intervals on each neighbor with probability >=1-beta, then (epsilon_DP,delta_DP)-DP implies 1-beta <= exp(epsilon_DP)*beta+delta_DP by testing membership in the old interval. Hence beta >= (1-delta_DP)/(1+exp(epsilon_DP)). This particular two-point lower bound is not an estimation risk lower bound under an exogenous stochastic design; it concerns worst-case relative accuracy on every admissible dataset. Clipping both D and Y does not fix the issue. A physical-unit constraint on their combined norm would only scale the example by a public constant.

The determinant differs: at a fixed public Lambda, for 0<=H_i<=K I, its increment is nonnegative and at most logdet(I+Lambda^(1/2) H_x Lambda^(1/2)) <= r log(1+K||Lambda||op). This follows from the matrix determinant lemma and (I+Lambda^(1/2) H Lambda^(1/2))^-1<=I. Thus the same counterexample does not force large determinant sensitivity. A finite parameter envelope is still needed for a direct joint determinant-anchor release.

## 2. Why adding a ridge does not resolve the obstruction

Consider the natural regularized split with H_alpha=H+n*alpha I and M_alpha=H_alpha^-1 B, alpha>0. Let W_alpha be the ridge residual Gram, including n*alpha M_alpha^T M_alpha. Applying the exact positive decomposition to augmented zero-response pseudo-observations with design sqrt(n*alpha) I gives

    Q_alpha = W_alpha+M_alpha^T(Lambda+H_alpha^-1)^-1 M_alpha
            = G-B^T Lambda^(1/2)
                  (I+Lambda^(1/2) H_alpha Lambda^(1/2))^-1 Lambda^(1/2) B.

The original response coordinates have effective covariance I+D Lambda_eff D^T with

    Lambda_eff=Lambda^(1/2)(I+n*alpha Lambda)^-1 Lambda^(1/2).

One can derive this directly by conditioning the augmented model on the zero pseudo-responses. It is equivalent to shrinking/capping the random-effect covariance, not merely stabilizing an exact reparameterization of the original likelihood. Singular Lambda is allowed. Consequently

    Q <= Q_alpha <= (1+n*alpha||Lambda||op) Q

in PSD order, but no size-independent uniform relative approximation over unbounded lambda or n follows. For Y in col(D), original Q can tend to zero as Lambda grows along the relevant direction, while Q_alpha remains positive. Also, the augmented determinant is not the original determinant: it includes the pseudo-observation determinant logdet(I+n*alpha Lambda). If treating the ridge as a different covariance model, derive the actual observed-data likelihood, including its normalization. Do not silently treat the augmented residual Gram and original determinant as an exact likelihood.

With known cap ||Lambda||<=L and n<=N, alpha<=eps/(N L) suffices for a uniform relative quadratic approximation. But the induced information floor alpha shrinks with N, and the previous sensitivity upper bounds then grow with N; the counterexample shows that avoiding such a cost in full generality is impossible. A fixed absolute ridge instead of n-scaled ridge does not establish O(1/n) mean stability. These are negative results about exact/global likelihood fidelity, not a recommendation against statistical ridge regularization or a private pilot.

## 3. Aggregate conditioning is sufficient; individual full rank is unnecessary

The previous UNEQUAL_INFORMATION proof only requires H>=n*c I on the two valid datasets, together with 0<=H_i<=K I, ||Y_i||_F<=R, 0<c<=K. It does not need every person's H_i>=c I. Indeed

    n*c ||M||_F² <= tr(M^T H M) <= n R²,
    ||M'-M||_F <= sqrt(K) R(1+sqrt(K/c))/((n+1)c),

using H'>=(n+1)c I and the normal-equation update. W' - W is PSD and bounded by the residual Gram of the added person evaluated at old M. This includes rank-one individual trajectories whenever their combined design is sufficiently informative. But requiring H>=n*c I as a dataset-domain condition can be problematic for DP: arbitrary neighbors may fail it, and discarding entire groups by a hard conditioning test can change O(n) observations. It cannot be inferred from observed private sizes or eigenvalues in calibration. The following construction is instead defined on the entire upper-bounded domain and controls transitions between well- and poorly-conditioned groups.

## 4. Soft conditioning gate and a positive selective approximation

Choose a public threshold c>0 with 2c<=K (otherwise full activation may be impossible). For nonempty group let

    Hbar=H/n,
    p(Hbar)=clip(lambda_min(Hbar)/c-1, 0, 1).

Empty groups contribute zero; define p=0 there. Set eta=K/c. Under person addition to an existing group,

    ||Hbar'-Hbar||op<=K/(n+1),
    |p'-p|<=eta/(n+1),

by 0<=Hbar,H_x<=KI and Weyl's eigenvalue bound. Only compute M,W when p>0, hence H>=ncI. Define G=sum_i Y_i^T Y_i and the normalized fitted-effect vector z=vec(sqrt(c) M) when active (zero otherwise). Its norm is <=R. Use the parent's anchors k and adjacent-difference factor F. Release pooled blocks:

    C_base = sum_g [p_g W_g+(1-p_g) G_g],
    B_k = sum_g p_g n_g²/(n_g+k) z_g z_g^T,
    C_j = sum_g p_g clamp(n_g-a_(j-1),0,a_j-a_(j-1)).

Here C_j is a gated determinant ramp, not an exact total-person count. Use a separate total count if needed, especially for ML profiling (and separately observation count if schedules vary). The difference factor F acts along k; projection onto used symmetric pair coordinates is optional and contractive. Gate values and active group identities need not be public or separately disclosed. All computations are fixed pre-noise functions. At p=0 there is no solve, including singular H. No unstable hard discard of a group.

For active H choose a public reference H_* with (1-delta)nH_*<=H<=(1+delta)nH_*; for the entire active range cI<=Hbar<=KI choose H_*=(K+c)I/2 and delta=(K-c)/(K+c). Better public shape constraints or smooth shape classes can tighten this, with separate sensitivity costs. Decode the mean term as in UNEQUAL_INFORMATION, using H_*^(1/2)/sqrt(c) instead of H_*^(1/2) to undo normalization of z. The output is, before noise,

    Q_hat = sum_g [p_g Q_ref,approx,g +(1-p_g) G_g].

Let a=(1-eps)/(1+delta), b=(1+eps)/(1-delta), using parent scalar interpolation accuracy eps. As Q_g<=G_g for every Lambda>=0, including rank-deficient groups,

    a Q <= Q_hat <= b Q + sum_g (1-p_g)(G_g-Q_g).

Proof: on active groups use the established relative PSD reference inequality; add the fallback G contribution and note G>=Q. On inactive groups use G>=Q directly, with no H inversion. The additional error is PSD and bounded by sum_g (1-p_g) G_g <= R² sum_g (1-p_g)n_g I in PSD order. Thus we have a selective likelihood approximation with a deterministic data-dependent error term, not a global relative guarantee. A separate total-person count minus the sum of gated ramps estimates the omitted mass (with its actual correlated noise); it is not legitimate to report raw private omitted mass. The quadratic surrogate is pooled regression for the omitted fraction. It does not purport to approximate strong random-effect corrections on that fraction. The determinant correction similarly reconstructs only the gated portion:

    [(1-eps_D)/(1+delta)] sum_g p_g D_exact,g <= D_hat
           <= [1/(1-delta)] sum_g p_g D_exact,g.

The omission sum_g(1-p_g)D_exact,g can be large and depends on Lambda; at public ||Lambda||<=L it is bounded by r sum_g(1-p_g) log(1+n_g K L). The full likelihood has separate base determinant and observation count terms. Treat this as a working selective objective or a sensitivity/bias comparator, not an exact Gaussian likelihood or a consistent estimator of Lambda without identification assumptions. The gate depends on design, not response; it may change the population estimand in an endogenous design.

### Global sensitivity with threshold crossings

Let Wbound=(1+sqrt(eta))², Abound=1+2 sqrt(eta)(1+sqrt(eta)). On pairs with both groups active the previous mean and W bounds apply after normalization of H by c. Hence unweighted W change <=R² Wbound and joint unweighted difference-anchor radius <=R² Abound. Also ||W-G||_F<=nR² because G-W=M^T H M is PSD and trace-bounded by G. The unweighted stacked difference-anchor norm is <=n R² by the nonnegative telescoping weights (sum w differences = w_first=n). For a gate-weighted change use old gate times statistic increment plus gate increment times new statistic, with triangle inequality:

    Delta C_base radius <= R² (Wbound+eta).
    Delta F(B) radius <= R² (Abound+eta).
    Delta C_ramp radius <= 1+eta.

For the base use convex combination of W and G increments plus (p'-p)(W'-G'). For ramp use one-hot raw increment plus gate change times ramp vector of L1 norm n+1. If crossing from p=0 to p'>0, do not evaluate the old inverse: new active statistic has magnitude <=(n+1)R², multiplied by p'<=eta/(n+1). For base add this bound to ordinary Gram change. If p>0 and p'=0, use the old active statistic of magnitude <=nR² and p<=eta/(n+1). Both inactive means ordinary Gram only. Creation/deletion handled directly; when n=0 no division by n is performed. Thus these are uniform add/remove bounds on the full bounded design domain, independent of n, anchor count and random-effect dimension. Joint block-diagonal precision uses weighted sum of squared bounds; no claim of sharpness or free extra information. One person contributing to multiple institutions or arbitrary regrouping is not covered. Full-scale constants can be large when c is small, so a practically useful gate threshold must be public and evaluated for its bias/variance tradeoff.

The construction is a special case of the broader smooth-class observation LLC-005: multiply a size-linear group statistic by a Lipschitz weight of an averaged information quantity whose per-person increment is O(1/n). It improves domain coverage, not the general worst-case likelihood impossibility.

## 5. Executed diagnostics

check_gating.py executed locally with NumPy and OPENBLAS_NUM_THREADS=1. Seed 8719, 1800 configurations, n=1..39, one scalar observation per person, random-effect dimension 3, augmented feature dimension 2. Every person's information is rank <=1, design spectral norm <=1, response Frobenius norm <=1; some groups have an exact null direction. Vary design anisotropy, arbitrary rotating Lambda with eigenvalues 1e-3..1e3 and random zero eigenvalues. Public c=.08,K=1,N=64, parent scalar eps=.03, geometric determinant knots. Very broad reference shape delta=.85185; this diagnostic exercises the gate, not a good reference approximation.

| Diagnostic | Result |
|--|--:|
| Inactive / partially active / fully active groups | 1420 / 179 / 201 |
| Crossings of zero activation under one removal | 21 |
| Max base-change norm / certified bound | .07012683 |
| Max adjacent-difference anchor change / certified bound | .00663452 |
| Max gated ramp change / certified bound | .37622310 |
| Min lower PSD inequality slack | -4.16e-17 |
| Min upper PSD inequality slack | -2.22e-16 |

All assertions passed at the documented numerical tolerances, including determinant inequalities. Counterexample gaps for n=10,100,1000,10000 were 1.6667,16.6667,166.6667,1666.6667. The simulation shows no utility advantage: most groups are inactive under this threshold, the reference bound is very loose and the sensitivity bounds are conservative. No private fitted-model experiments, floating-point DP certification, exact sensitivity optimization, or evidence that this gate improves actual statistical performance. The negative result should guide selection of assumptions and estimands, not lead to automatically deploying this surrogate.

## 6. Coordination check and dispositions

Beginning-of-iteration checks: SUGGESTIONS.md blob 9c86b72125785d9025ab141234179d42e5df9b77 (through XREV-026), CONNECTIONS.md blob 1560a7ff4cfccbc10ecd611a7ff15e88c4b526e6 (through ALG-009), parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5. No changes since COORDINATION.md; parent branch comparison lists same five indexed checkpoints. No new identifiers. Revisited:
- ALG-008 generalized in a distinct adjacency regime: the scalar unequal-design variable-dimensional observed-data example above yields Omega(n), not merely sqrt(n), without crossed effects. It does not contradict the original fixed-slot construction.
- ALG-001 remains deferred as a sharp oracle for unequal designs: old fitted means and new loadings are not independent full balls, and without a group information floor even known-covariance sensitivity can grow with occupancy.
- ALG-003 adopted for positive approximation, still inapplicable as a nonadditive sensitivity theorem.
- ALG-005 adopted: linear workload rank and privacy geometry are separate; even a single scalar likelihood query can be difficult.
- ALG-009 and XREV-021 adopted as evaluation priorities: gate choice, approximation bias and matched-budget estimation must precede further trace tuning. XREV-019/020 deferred; unnormalized scatter and exchangeable partition geometry do not handle these nonlinear information gates.

Broadly reusable results for synthesis/review:
- LLC-006: variable-dimensional person-add/remove counterexample and relative-accuracy obstruction for a scalar known random-effect covariance with bounded unequal loadings. This also establishes why a general ridge cannot simultaneously guarantee uniform likelihood fidelity and size-independent sensitivity.
- LLC-007: aggregate information floor suffices for nonlinear least-squares group-summary stability; smooth conditioning gates extend to the full upper-bounded domain with size-independent sensitivity and explicit omitted-energy bias. Rank-deficient individuals permitted; no claim of uniform relative approximation on all groups or practical utility.
- LLC-008: ridge-augmented positive split corresponds to a capped effective random-effect covariance. It is a model change, not a free numerical stabilization of the exact likelihood.

Next: investigate assumptions more appropriate than a hard aggregate spectral floor (e.g. bounded individual prediction leverage/block-row influence, exogenous randomized design with separately controlled failure probability, or compact covariance scores). Test targeted private pilots and direct conditional GLS only where an actual bounded-change certificate holds. Do not force a gated global likelihood on sparse designs where the fallback dominates. No modifications to other branches, production code, issues or PRs.
