# Bounded moment dictionaries: exact identification obstruction and approximation tradeoff

2026-11-30. Mathematical moment-algebra follow-up to TARGETED_MARGINAL_VARIANCE. No new assignment or longitudinal benchmark. TASK-004/007/011 completed; TASK-012/013 remain with their designated owners. This is a narrow target-information result, not a new regression optimizer or claim that all moment estimators suffer the same obstruction.

## 1. Coordination

At start inspected ASSIGNMENTS.md 0185d7731e113d1803ca6b68ed6f76824de6d83a (twelfth review: TASK-012 and TASK-013 active, no new ownership transfer), CONNECTIONS.md a20c96cc590b68a973ba5f45343d72f5c37894b9, SUGGESTIONS.md through XREV-035 (last checked from live reviewer file; no new assignment). Parent TASK_011_CLOSURE.md blob 6ba727810ee438d2659cf6bcf44914c8d66051c6 indexed; common combined report unchanged. Adopt ALG-054 moment scope and ALG-057 distinction of scientific target from moment representation. ALG-055/056/058 optional index-weighted geometry and ray-score representation not needed for this scalar direct target, no transfer to IV/GLM. ALG-051/052 remain external comparator material, not research directions. XREV-030 target-specific loss and XREV-035 actual factor/decoder boundaries retained; no duplicate integer kernel or native prototype. No independent assignment here; do not anticipate the three-cycle transfer rule or duplicate TASK-012/013. Prior targeted marginal variance result acknowledged by coordinator. Only this branch modified.

## 2. Exact finite-moment identification criterion for mixture targets

Let K be a compact parameter domain, f_1,...,f_d continuous real functions on K, and T continuous. A population distribution pi on K (an arbitrary probability measure) yields dictionary m(pi)=integral f d pi and target t(pi)=integral T d pi. Then the following are equivalent:

(i) all probability measures with identical m have identical t;
(ii) T is in the real linear span S=span{1,f_1,...,f_d}.

Sufficiency is immediate. Necessity has a useful quantitative form. Write e=inf_{s in S} ||T-s||_infinity, uniform approximation error. The supremum of |t(pi)-t(pi')| over identical-moment pairs is exactly 2e. Upper bound: for any s in S the integrals of s cancel, so the difference is <=2||T-s||_infinity. Lower bound: if e>0, the Hahn-Banach distance theorem supplies a real continuous linear functional of norm one annihilating S and attaining value e at T (apply it first on S+span{T}); by Riesz representation it is a signed measure nu with total variation one, integral 1 d nu=0 and integral f_j d nu=0. Its positive and negative parts each have mass one half. pi=2 nu_plus, pi'=2 nu_minus have identical moments and target difference 2e. If e=0, finite-dimensional S is closed so T belongs to S. This is an exact population statement, allowing arbitrary distributions and noiseless expected moments, not equal empirical datasets or DP indistinguishability of released random sums. It does not bound a finite-sample estimator that exploits other information, including the sampling distribution of a released statistic, or a restricted parametric mixing family. Finite-support mixtures suffice for the qualitative obstruction by finite-dimensional linear dependence (or Caratheodory on the compact joint moment/target image); no specific finite-person equal-weight witness required here.

Consequently the minimax population absolute error from exact m over arbitrary mixing laws is e: a best uniform affine approximant achieves at most e, and a pair of identical-moment laws separated by 2e forces at least e for any reconstruction. Nonlinear reconstruction can improve conditional identified width at some m, but not this worst-case noiseless error. This theorem is general approximation duality, not a novelty claim or a statement that noisy optimal reconstruction is affine.

### Gaussian variance-mixture obstruction

K=[vmin,V] with 0<vmin<V<infinity, target T(v)=v. For any finite set of bounded measurable parameter-independent local scalar functions phi_j of one centered Gaussian residual, f_j(v)=E phi_j(sqrt(v) Z), Z standard normal. f_j is bounded on (0,infinity) and real analytic there. To see analyticity use the complex Gaussian kernel (2 pi z)^(-1/2) exp(-x²/(2z)) with branch analytic in Re z>0; on any compact subset Re(1/z)>0 uniformly and the bounded phi_j permits dominated holomorphic integration. Thus f_j extends holomorphically on that connected half-plane. If an affine combination equaled v on K (with nonempty interior), the identity theorem would extend it to all positive v. But the affine combination is bounded there, v is not. Contradiction. By the span criterion, every finite dictionary of this form has strictly positive worst-case exact population ambiguity for average raw variance over arbitrary mixing laws, even with a compact strictly positive variance interval and exact dictionary means.

This applies to clipped squares, sine/cosine, exponential-square scores, quantized bounded residual maps and arbitrary other bounded measurable fixed scalar features. It does NOT assert that a finite bounded dictionary fails to identify a single homogeneous Gaussian scale, a finite-dimensional constrained conditional variance model with observed design summaries, or arbitrary vector covariance models. In the longitudinal setup consider a marginal mixture and the person/visit-weighted expectation only; institutional dependence matters for statistical risk but not this marginal identity. Additional unbounded features, a growing dictionary, known restricted design law, a different target or a bound on approximation error can change the conclusion. A raw-data-private pilot produces a conditional frozen dictionary; its separate outputs are extra information, so the theorem on the conditional dictionary alone is not a lower bound for that adaptive mechanism.

## 3. Direct higher-order bounded characteristic moment

Let a>0, integer m>=1 and R be a centered Gaussian residual of variance v. Define

    b_j=(-1)^(j+1) choose(m,j)/j,  j=1..m,
    L_m=sum_j |b_j|, H_m=sum_j b_j=sum_(k=1)^m 1/k,
    F_m(R)=(1/a) sum_j b_j [1-cos(sqrt(2 a j) R)].

The Gaussian characteristic identity gives E cos(sqrt(2 a j)R)=exp(-a j v). Binomial expansion with sum_(k=j)^m choose(k,j)/k=choose(m,j)/j yields

    h_m(v)=E F_m(R)=(1/a) sum_(k=1)^m (1-exp(-a v))^k/k.

This is a truncated series for -log(1-p)/a, p=1-exp(-a v). Exact derivative h'_m(v)=1-(1-exp(-a v))^m. Hence 0<=v-h_m(v)<=a^m v^(m+1)/(m+1) by integration of (1-exp(-a t))^m<= (a t)^m; the bias increases with v, so the exact worst bias on [0,V] is V-h_m(V). Every mixture inherits this uniform bias bound without assuming homoskedasticity. Order 2 is Richardson cancellation 2 h_1(a,v)-h_1(2a,v). Unlike higher-order polynomial raw residual moments, the actual observation-level F_m is bounded. It need not be nonnegative.

Center at public H_m/a; then |F_m(R)-H_m/a|<=L_m/a. Directly evaluate this single signed combination at each observed visit and average per person before accumulation. Releasing each cosine separately and later taking the same combination is not necessary when only this one target is requested. It is a different privacy experiment, not lossless for other frequencies or adaptive target selection. This is a concrete instance of target-aware moment contraction (related to ALG-025): approximation and actual feature range must enter the utility comparison together.

For private person count release (N, sum_i average_j [F_m(r_ij)-H_m/a]/(L_m/a)), addition radius <=sqrt(2); normalized independent Gaussian SD 1/sqrt(rho), same as centered clipped-square (center C/2, radius C/2). Actual count-noise effect depends on the centered moment, no grant of public N for a deployed estimator. If count were truly fixed public and addition/removal not the adjacency, a distinct sensitivity calculation would be needed. For diagnostic below grant exact count in decoding while retaining count-inclusive noise calibration; not an implementable private-count reconstruction as written. No assumption that a public reference phase bound removes raw residual pilot error. Mean and covariance sampling caveats from TARGETED_MARGINAL_VARIANCE remain.

## 4. Executed deterministic bound comparison

Run node bounded_moment_approximation.js. Normalize V=1 (physical scales recover by scaling outputs and C by V and frequency parameter a by 1/V). For each of N=128,1536,1000000 and rho=.1,1, use public count-inclusive score calibration and grant exact N only to evaluate the privacy SD proxy. Compare clipped square, phase orders 1..4. For clipped square exact worst population bias b=E[(Z²-C)_+], center radius C/2. Approximate b by Simpson quadrature on sqrt(C)..sqrt(C)+12 (512 subintervals, not certified). For phase exact formula b=1-h_m(1), radius L_m/a, evaluated ordinary double. For each family minimize sqrt(b²+(radius/(N sqrt(rho)))²) on declared 1001-point public logarithmic scale grid (.02..50 for C; .0001..10 for a). This is a deterministic worst-bias plus score-only Gaussian SD proxy, not true finite-sample risk, confidence width, exact continuous optimum, or minimax lower bound on general mechanisms. Omits sampling variance, pilot error, count error, nonlinearly corrected mixture inversion and any additional public variance information. No actual private data or regression fit. Public design choices before any observed moments. Full script prints all scale/bias/radius/SD/proxy details.

| N | rho | clipped square | phase 1 | phase 2 | phase 3 | phase 4 |
|---:|---:|---:|---:|---:|---:|---:|
|128|.1|.07574|.15130|.12933|.14594|.18137|
|128|1|.03109|.08654|.06301|.06649|.08013|
|1536|.1|.01047|.04489|.02682|.02595|.02990|
|1536|1|.003954|.02536|.01269|.01133|.01250|
|1000000|.1|3.432e-5|.001778|.000376|.000224|.000197|
|1000000|1|1.191e-5|.001000|.000175|.000095|.000079|

Clipped square wins every tested proxy row. At N=1536,rho=1, clipped C/V=11.2192, worst bias/V=.0015152, noise SD/V=.0036521; best tested phase is order 3, aV=.32734, bias/V=.0059916, SD/V=.0096129. The higher-order cancellation does help relative to first-order phase, but the absolute coefficients enlarge the actual range. For fixed phase order m at large effective K=N sqrt(rho), small-a worst bias is asymptotic to a^m V^(m+1)/(m+1); balancing with L_m/(a K) gives scaled proxy order K^(-m/(m+1)). By comparison a Gaussian-tail cap C/V proportional to log K can give O(log K/K) proxy (Gaussian exceedance tail decays exponentially), explaining the negative fixed-order result at large K. This is not an impossibility result for growing order, alternate trigonometric approximations or more targeted structured model constraints.

Executed 4000 random algebra checks (seed 8901) of pointwise centered range and uniform bias bound for m=1..4 and random positive a,v,r. Max sampled range/bound .99999943, max sampled bias/bound .99999808 for bound>1e-10; all checks passed at stated floating tolerance. Not exact transcendental verification or empirical coverage. No sampling simulation in this iteration.

## 5. Handoff and stop

The strongest reusable result is not a new phase estimator: exact identifiability of mixture-average targets from finite expected moments is equivalent to affine representability, and the worst exact-moment ambiguity equals twice the best uniform approximation error. Bounded parameter-independent Gaussian scalar moments cannot exactly recover average raw variance across unrestricted heterogeneous scales. It is legitimate to seek approximation, restricted models, or target changes, but privacy-noise tuning alone cannot remove this information loss. In the direct approximate comparison the ordinary clipped square remains stronger than the tested higher-order characteristic contractions. This complements TASK-012/013 information-aware moment research without prescribing their estimator structures or duplicating their comparisons. No further phase-order/cap search justified by this diagnostic. No new assignment, production edits, PRs/issues or other branch modifications. TASK-004/007/011 remain accepted complete.
