# From population moment ambiguity to empirical-release indistinguishability

2026-11-30. Research-only follow-up to BOUNDED_MOMENT_IDENTIFICATION and NOISY_MOMENT_INFORMATION. No new assignment, longitudinal rerun, private optimizer or native numerical prototype. This note addresses the explicit gap in the previous population theorem: matching expected moments need not match the distribution of empirical moments.

## 1. Coordination

Checked ASSIGNMENTS.md 76966e244a6674d9e0a9461aec4176fe50d3929a, CONNECTIONS.md bcd1e01bac6205e08752353cdded847984b60b5b and SUGGESTIONS.md a63d1495584874ab57e9713bc81387b2d20b97bb, unchanged from NOISY_MOMENT_INFORMATION. TASK-012 remains the sole active assignment, validation owner; TASK-001–011 and TASK-013 accepted complete. No new work assigned here. ALG-054 moment-only scope and ALG-063 target-information distinctions retained. ALG-059/061/062 polynomial/harmonic candidates and XREV-036/037 remain optional inputs to their owners, no duplicate comparison. XREV-032–035 numerical work motivates considering actual finite-valued local feature maps; no claim those particular row kernels are Gaussian residual-only maps or that their quantization creates large target ambiguity. The exact local map and the resulting statistical experiment must be specified separately from its privacy calibration. No sibling edits or new tasks.

## 2. Full finite-feature-law obstruction

Let a latent variance v in a compact interval K=[vmin,V], 0<vmin<V, produce one scalar residual R|v ~ N(0,v), at known correct mean. A fixed person-local map A(R) takes values in a finite alphabet {a_1,...,a_L}. It can be vector-valued (e.g. any bounded integer-lattice feature vector), and may use independent local randomness with a fixed kernel p_j(r)=Pr(A(r)=a_j). The measurable p_j are bounded [0,1], sum to one, and do not depend on unknown v. Define

    f_j(v)=Pr(A(R)=a_j|v)=E[p_j(sqrt(v) Z)].

For an arbitrary latent mixing law pi, the full one-person feature distribution is m_j(pi)=E_pi f_j. The target is t(pi)=E_pi v. Each f_j is bounded on (0,infinity) and real analytic there, by the Gaussian-kernel argument of BOUNDED_MOMENT_IDENTIFICATION. No affine combination equals v on K, by analytic continuation and boundedness. Thus

    e_A = inf_(b0,b) ||v-b0-sum_j b_j f_j(v)||_infinity > 0.

By the previous exact population duality, there are probability laws pi+,pi- with identical entire alphabet law m(pi+)=m(pi-) and target separation 2 e_A. Finite-support witnesses exist by compactness and Caratheodory (represent each joint feature-probability/target mean). This is stronger than matching the expectation of the numerical feature vector A alone. The finite-alphabet condition matters; a finite-dimensional real-valued map can have an infinite alphabet, so this proof does not apply merely because the released dictionary has finite dimension.

Now take n independent protected people with iid latent v_i~pi and conditionally independent Gaussian R_i; independent fixed local randomness if any. The complete mapped dataset (A(R_1),...,A(R_n)) has the same product law under pi+ and pi-. Every statistic of it, including selected empirical sums, Gram or group products with fixed public grouping, count (fixed n here), and any common downstream randomized mechanism, therefore has exactly the same output law at every n. This includes actual empirical finite-quantized moment releases followed by an ideal or native DP sampler, provided the sampler and downstream processing depend only on these features, fixed public inputs and independent randomness. This is statistical indistinguishability, not a neighboring-dataset DP proof. No assumed DP calibration or Gaussian release approximation is needed for the indistinguishability argument.

For any estimator based only on this output, triangle inequality under the common output law gives worst-case expected absolute error >= e_A for the population t; squared loss similarly >= e_A² by averaging the two squared errors. This is now an actual empirical-experiment lower bound, not merely a population expected-moment obstruction. It applies even before adding privacy noise, and even if the full quantized dataset is disclosed, so it cannot establish a separate cost of DP. If target instead is the realized average latent variance t_n=(sum v_i)/n, use E|t_n-t(pi)|<= (V-vmin)/(2 sqrt(n)) in each law and triangle inequality to get worst-case expected absolute error >= max(0,e_A-(V-vmin)/(2 sqrt(n))). For fixed finite map the obstruction persists asymptotically. If the alphabet/refinement changes with n, e_A can shrink; no uniform positive lower bound across all quantizers or quantization precisions is established.

Restrictions: independent mixture people, known mean, one scalar residual per protected person, fixed parameter-independent finite map, and no other observations of latent design or variances. Fixed public independent grouping after mapping does not introduce additional information. An actual correlated longitudinal trajectory, observed informative design, private pilot with raw-data access, or extra statistic that uses the raw residual can invalidate the matched output law. A finite number of fixed conditional design strata could be handled by matching all the corresponding cell probabilities if the same unrestricted latent mixing law is used, but no general mixed-effects extension. An adaptive pilot computed solely from mapped data preserves indistinguishability by postprocessing; a raw-data pilot does not. This theorem is not a general impossibility of accurate DP Gaussian regression, and does not contradict homogeneous-scale identification.

## 3. Finite-support empirical law diagnostic

Run node check_empirical_moment_obstruction.js. Four possible latent variances (.25,.75,1.5,3). Fixed bounded three-level residual map X=0 if R²<.5, X=1 if .5<=R²<2, X=2 otherwise. Values at boundaries irrelevant under centered Gaussian. Compute actual cell probabilities by Simpson quadrature of standard normal density (2048 subintervals); ordinary floating arithmetic, no certified transcendental or LP solution. Enumerate feasible vertices of pair-of-probabilities LP to maximize target separation first with only E[X] matched, then with all cell probabilities matched (two independent constraints).

| Matching condition | Population variance gap | Per-person feature-law TV |
|---|---:|---:|
| E[X] only | .66090955 | .08208635 |
| Entire feature law | .24038524 | 0 at displayed precision |

Mean-matched witness weights p=(.30512380,0,0,.69487620), q=(0,0,1,0) on stated variances. Targets 2.16090955 and 1.5; equal numerical feature means .81191594, feature variances .73122095 and .64913460. Full-law witness p=(0,.62712687,0,.37287313), q=(.12113655,0,.87886345,0), targets 1.58896455 and 1.34857931. Both output probabilities (.48552748,.29576048,.21871205). The exact theorem uses exact Gaussian probabilities and exact feasible weights; decimal witnesses are illustrative, not certified exact real numbers. For this finite four-point model, the exact LP is defined by those real probabilities; the numerical optimum indicates lower bound approximately .12019 absolute population error, .014446 squared error for any estimator based only on this three-level map at every sample size, including nonprivate ones. No lower bound for fine lattice maps inferred.

To illustrate the previous mean-matching gap, calculate exact-form finite discrete sum convolutions by floating recurrence, no noise or Monte Carlo. Total variation between laws of sum X_i:

| n | Mean-matched pair | Full-law-matched pair |
|---:|---:|---:|
|1|.08208635|0|
|8|.03003624|0|
|32|.02921078|0|
|128|.02891560|0|
|512|.02882438|0|

The matched mean alone does not imply the empirical sum law matches; sampling variance contains information. No asymptotic TV claim from these finite n values. The full-law pair has identical law at every n by proof, not by extrapolating the numerical zeros. Adding independent privacy noise or any common postprocessing cannot increase TV and preserves exact equality. This finite-alphabet example is a deterministic information diagnostic, not a matched-privacy fitted regression study.

## 4. Handoff and stopping decision

Population moment ambiguity, empirical release-law ambiguity, and privacy-induced information loss are distinct. For actual finite bounded local maps, the entire local output law itself forms a finite expected-moment dictionary; the earlier approximation duality transfers an obstruction to the full empirical experiment when the feature laws match. The resulting obstruction may be extremely small at practical high precision, and no claim it is the limiting error in native OpenDP. This strengthens the conceptual separation of actual bounded numerical conversion, target fidelity and privacy. It does not justify another lattice precision optimization, general-purpose inference API, or new covariance model. TASK-012 remains with validation; no new assignment, production edits, PRs/issues or modifications outside this research branch.
