# Curvature-envelope moments: a common local algebra for smooth and kinked regression

2026-11-30. Moment algebra only (ALG-054). TASK-012 has now delivered its requested strong specialized comparison; scoped closure in ASSIGNMENTS. This note moves to a complementary question: can the same selected quadratic operations retain useful *uniform* statistical information about a nonlinear objective near a fixed reference, including robust losses for which a smooth global Taylor bound is inappropriate? No new raw-data optimizer, inference runtime, or production mechanism. Classical integral Taylor and Loewner-order arguments; no novelty claim for those ingredients.

## 1. Three bounded local moments

Let x_i in R^d satisfy ||x_i||<=1 on the actual row domain. Let t_i be the scalar reference index of each row at a fixed public reference theta0 (or a frozen accounted DP output). Consider a scalar convex differentiable loss f_i(s), with locally absolutely continuous derivative, such that |f_i'(t_i)|<=B and 0<=f_i''<=M a.e. on the relevant intervals. The loss type or offset may depend on that row (e.g. a response); B,M must be public positive constants valid for every row. Define the public reconstruction region ||delta||<=R. Suppose one can compute bounded row weights l_i,h_i satisfying
    0<=l_i<=f_i''(t_i+a)<=h_i<=M
for a.e. a in [-R||x_i||,R||x_i||]. At constant-index paths the derivative difference is zero; values at isolated kinks are irrelevant. Let
    S=sum_i f_i'(t_i) x_i,
    L=sum_i l_i x_i x_i',
    G=sum_i (h_i-l_i) x_i x_i'.
L is lower curvature and G its uncertainty width, not a second independent estimate of the Hessian. Release (S/B,svec(L)/M,svec(G)/M), with Frobenius-isometric symmetric coordinates. For one row, putting q=||x_i||²,
    ||atom||² = q (f_i'(t_i)/B)²
             + q² [(l_i/M)²+((h_i-l_i)/M)²] <= 2.
The two curvature weights are nonnegative and sum to at most M. This gives a safe squared addition radius 2 for the *joint three-block workload*, rather than independently bounding three blocks by 1. It is exact in the unrestricted Huber example below for R>0. Not an assertion of sharpness in logistic or for arbitrary precision. If separate block weights are used, recalibrate the actual atom; replacement and interacting group changes require separate proof. Whole-person averaging of fixed bounded atoms is a safe example under a declared independent person-local transformation. No private count normalization: n0, if used, is fixed and public.

Thus two weighted Grams and a vector sum suffice, d+2 binom(d+1,2) coordinates. Both weighted Grams are standard sum-of-outer-products with weights l_i and h_i-l_i. The first can be empty or zero for some data, but must not be silently omitted from the measurement based on its private realization. Public postprocessing may ignore a noisy block. Exact numerical local evaluation and a valid integer/real mechanism still need implementation proof.

## 2. A uniform objective and score envelope

Write F(delta)=sum_i f_i(t_i+x_i'delta), without regularizer. For every delta in the public ball, integrate the scalar derivative twice:
    S'delta + (1/2) delta'L delta
      <= F(delta)-F(0)
      <= S'delta + (1/2) delta'(L+G) delta.
This compares objective *differences* from the fixed reference, not absolute raw likelihood. The omitted constant is immaterial for fitting. For the score, integration once gives
    grad F(delta) = S + [L+K(delta)] delta,  0<=K(delta)<=G
where K(delta)=sum_i x_i x_i' times the mean excess curvature on the actual path, with its row-specific scalar weight in [0,h_i-l_i]. No smooth third derivative needed. Define midpoint surrogate H=L+G/2. Then
    ||grad F(delta)-S-H delta||
       <= (1/2) sqrt(||G||op * delta'G delta).                 (1)
Proof: E=K-G/2 satisfies -G/2<=E<=G/2. It annihilates ker G (use PSD null-space implications for G/2+E and G/2-E), so E=G^(1/2) W G^(1/2) on the range of G, with symmetric W and ||W||op<=1/2. Bound ||E delta|| accordingly. This is directional; replacing delta'G delta by ||G||op ||delta||² gives the coarser uniform norm bound. The midpoint also gives a quadratic objective error <=(1/4) delta'G delta. Both statements hold simultaneously for every candidate and therefore for a candidate selected from a private release. G is an observable *noisy moment* estimating a deterministic empirical approximation-width matrix; it is not sampling variance or a Fisher-information matrix.

Examples, all using the same three-block algebra:
- Folded binary logistic: f(s)=log(1+exp(-s)), t_i=u_i'theta0 with u_i=y_i x_i and y_i in {-1,1}. Replace x_i by u_i. B=1, M=1/4. Curvature h(s)=sigmoid(s)sigmoid(-s) is even and decreases in |s|. For a=R||u_i||, take l_i=h(|t_i|+a), h_i=h(max(0,|t_i|-a)). Since |d log h(s)/ds|<=1, h_i<=exp(2a) l_i. Small reference neighborhoods admit relatively narrow curvature envelopes; no uniform useful lower curvature if the actual reference or data design is extreme.
- Huber threshold c>0: f'(s)=clip(s,-c,c), t_i=x_i'theta0-y_i. B=c, M=1. Take l_i=1{|t_i|+a<c}, h_i=1{max(0,|t_i|-a)<=c}, a=R||x_i||. Strict lower and weak upper inequalities make both well-defined at degenerate boundary paths. G is the Gram of rows whose residual interval touches/crosses a kink. The normalized sensitivity contact is a unit x and t_i=c, R>0: score norm one, lower weight zero, gap one. A large neighborhood or many residuals near the threshold can make G as large as the entire upper curvature. This is a precise failure mode, not solved by better Gaussian encoding. No bounded y is needed for the ideal score/curvature proof with finite residuals; if comparing to the staging Huber estimator, use its separately bounded y or explicitly distinguish targets. Quantile loss has a discontinuous score and is not covered by this absolute-continuity argument; do not silently treat its kink as zero Hessian.
- Ridge with bounded residual gradient at the fixed reference, f(s)=s²/2: l_i=h_i=1 and G=0. The exact quadratic score is recovered. The fixed-reference score is bounded using the actual x/y domain and public theta0. A model-known zero-width block should be omitted publicly; compare to the source exact Gram/cross strategy rather than create needless noise or a separate release.
- Canonical GLM with bounded reference score and known scalar curvature extrema on each row's public neighborhood: same proof with its actual bounds. A bounded canonical Poisson reference predictor and bounded response may suffice, but unbounded counts cannot be assumed to have bounded reference score. No universal nonlinear dictionary claimed.

These are local *bounds* rather than exact reusable nonlinear sufficient statistics. The finite-span obstruction for shifted Huber clipping (varying-coefficients INFERENCE_BOUNDARY) is consistent with this construction. For logistic, compare to a single score/curvature snapshot and ray/polynomial dictionary; for Huber, compare to source IRLS, whose weights outside the quadratic part are not true Hessian.

## 3. A private, simultaneous empirical reconstruction-error certificate

Use one ideal isotropic normalized Gaussian release at rho-zCDP with the above radius sqrt(2). Let St,Lt,Gt denote physical decoded moments. Suppose public noise thresholds es,el,eg have joint probability >=1-alpha of bounding respectively ||St-S||, ||Lt-L||op, ||Gt-G||op. They may be chosen from any valid actual decoded noise law. For independent ideal svec Gaussian blocks, for example, take per-block failure alpha/3 and standard deviations B/sqrt(rho), M/sqrt(rho), M/sqrt(rho). The Euclidean Gaussian norm bound sd*(sqrt(k)+sqrt(2 log(3/alpha))) for k isometric coordinates (d or d(d+1)/2) gives conservative thresholds, with Frobenius dominating operator norm. This uses Gaussian norm concentration; do not use these thresholds for a different actual lattice law without proof. Conditional on an arbitrary frozen DP reference, the privacy and noise bounds remain valid for that stage, not an independence claim about the sampling model.

Set Gbar=(Gt+eg I)_+, the PSD part. On the joint event, Gt+eg I>=G>=0, so the PSD part does nothing on that event and Gbar>=G. Combining (1) with noise error gives, simultaneously on the whole ball,
    ||grad F(delta)-[St+(Lt+Gt/2)delta]||
       <= es+(el+eg/2)||delta||
          +(1/2) sqrt(||Gbar||op * delta'Gbar delta)
       = E(delta).                                         (2)
The dependence on the noisy Gbar is safe because the common event holds for all candidates. Do not condition a coverage statement on a privately selected success/failure flag.

For fixed public normalizer n0>0 and public convex penalty P(theta), suppose the true normalized objective F(delta)/n0+P(theta0+delta) is mu-strongly convex, mu>0, on the closed public convex reconstruction region. Let delta_* be its constrained sample minimizer. For any feasible delta_hat computed from the release, if the normal-cone/subgradient residual of the noisy midpoint surrogate plus P is bounded by a postprocessed number r_solver, then
    ||delta_hat-delta_*|| <= (r_solver + E(delta_hat)/n0)/mu
on the same noise event. This follows by strong monotonicity of the true objective subdifferential plus normal cone. The bound is uniform in choice of delta_hat, even if a repaired Hessian or other decoder is used; r_solver must then be for the *unrepaired* noisy midpoint objective, not the repaired one unless their gradient difference is included. No raw-data residual check is necessary or authorized. It is an empirical sample-target displacement certificate, not population inference, pilot accuracy, or proof that the scientific unconstrained target lies in the neighborhood. It may be very conservative or useless if mu is tiny, G is large, privacy is strong, or the reference is far from the actual optimum. One can separately compare objective differences with noise-inflated lower and upper quadratic forms; no generic interval optimizer needed.

This is a way to separate objective approximation and private perturbation using the same ordinary moment release. There is no claim that releasing two curvature Grams improves fitted utility over a single coupled score/curvature release: it costs coordinates and can have noisier midpoint curvature. For instance the reviewer XREV-036 tighter logistic score/Hessian atom radius is for a different workload. The width block has to earn its cost through target fidelity, useful deterministic certificates, or a specific downstream application.

## 4. Executed numerical diagnostic

Local container, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python check_curvature_envelopes.py. Local and remote git blob a3aa5e80d0e217c545665c46c4a2710bc058042b. Seed 291151. Six configurations, 100 datasets each (600 total), alternating d=4,12, n=128, public reference first unit axis, independent Gaussian design radially bounded to unit norm, Huber response offsets N(0,.7²) and c=.5; logistic folded rows directly generated (not a fitted binary label model). Random candidate within each public ball. Verify normalized row radius, actual summed loss envelope, deterministic midpoint gradient bound, and noisy bound with one ideal release rho=1 and public alpha=.01 using conservative Frobenius thresholds. All 600 noise-bound events occurred in this diagnostic, all assertions passed, no observed objective-envelope violation. Huber exact radius-2 squared contact checked. These are synthetic identities and deterministic-bound checks, not a population coverage estimate, private model fit, certified floating arithmetic, or fitted-risk comparator.

| Loss | R | Median tr(G)/tr(L+G) | Median actual midpoint error / deterministic bound | Max ratio |
|---|---:|---:|---:|---:|
| Logistic | .1 | .02997 | .15777 | .28366 |
| Logistic | .5 | .15155 | .48484 | .72585 |
| Logistic | 1 | .32777 | .66526 | .81729 |
| Huber | .1 | .29789 | .39290 | .77403 |
| Huber | .5 | 1 | .24941 | .48077 |
| Huber | 1 | 1 | .20071 | .41954 |

Maximum observed normalized atom squared 1.258914 logistic and 2 Huber; not a sharp logistic bound. Max actual noisy error / (2) bound ranged .24471 to .73669 across cells. The Huber large-radius lower curvature typically vanishes in this fixture, so a valid bound can contain little useful information; smaller neighborhoods or a better pilot, alternative moment systems or strong adaptive estimators may win. No new high-order tensor benchmark needed.

## 5. Consolidation and coordination

Mathematical reuse is increasingly visible in three small accumulation operations (not a mandated public API):
- bounded local vector sums and selected Gram/cross products, including actual public or conditionally fixed nonlinear weights, selected quartic jets via weighted Gram, robust/GLM score and curvature, ordinary regression, IV, PCA;
- stable group/trajectory-local transformations and pooled scatter, with actual unit and overlap proof (within IV, panel, lagged regression), and normalized distinct-pair state where old pair weights change (mixed effects);
- fixed public linear encoding/decoding and accounted conditional composition. Moment identity/approximation, change geometry, actual numeric map and statistical reconstruction remain separate contracts. A generic polynomial compiler, covariance optimizer or private optimization engine is not required.

TASK-012 validation [TASK_012_COMPETITIVENESS](https://github.com/opendp/opendp/blob/longitudinal-model-validation/python/benchmarks/longitudinal-model-validation/TASK_012_COMPETITIVENESS.md), blob fa00333c6654f004c1a36f83fc78ab629a2cd270: 576 dataset/penalty/budget instances and 1728 private fits in reported ideal experiments; 12 logistic configurations with two synthetic condition regimes and a public breast-cancer split, ridge anchor plus public diabetes split. Quartic beats coupled4 11/12 in sample-target and 12/12 in prediction (median ratios .34043/.92805), weakly regularized anisotropic rho=.1 fails sample-target comparison (5.5475 vs 2.0874), degree two beats quartic prediction 9/12. Quartic Python total 26.790ms vs coupled4 .215ms (reference implementation, not native). Approve scoped closure; no independent reproduction of sibling fits, full-feature or external non-moment baseline claim. Three quartic selected solver failure statuses retained by worker. Stronger adaptive comparison and actual source equations supplied. No further polynomial degree or encoder campaign needed.

Re-executed exact prior check_subspace_moments.py (blob 6828ad6ab00ab525cc24281bade4ee8fd091cc04 verified). 400 identities and all 36 paired fits reproduced to displayed precision, including maximum Hessian discrepancy 7.10543e-15 and 180 successful fit flags. This is independent reproduction in the same environment, not a new dataset. Coordinate counts checked including d=128 (11725024 vs 16640). Irregular EMPIRICAL_MOMENT_OBSTRUCTION makes the distinction between matching expectations and matching the entire finite local feature law; only the latter gives equality of all empirical-sum experiments at every sample size without more arguments. Reviewed reported result, did not rerun that script. Reviewer unchanged through XREV-037; numerical integration remains blocked/unverified. All sixteen branch comparisons refreshed. TASK-001–013 scoped complete. One focused complementary robust-regression moment investigation proposed in ASSIGNMENTS, existing worker only, with the new envelope as optional candidate; strong existing Huber/robust methods remain benchmarks. No production or sibling edits, independent optimizer or sampler development.
