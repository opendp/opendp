# TASK-002 follow-up: nuisance-canceling cross-characteristic scores

2026-11-29. TASK-002 P0 accepted/active, continuation of TASK_002.md. Independent research only; ideal arithmetic, one person add/remove within an institution, unchanged old records and memberships, exogenous bounded private loadings. This checkpoint gives a Stage B-style shared covariance estimator, not a complete common benchmark or inference guarantee.

## 1. Cross-characteristic equation eliminating marginal covariance nuisance

For two distinct people in the same sampling institution, take scalar projections z_i=a_i^T(y_i-X_i beta), with a_i a bounded person-local design-only projection. Let d_i=D_i^T a_i for the private loading D_i. Conditional on designs, at the true fixed mean the projected residual pair is zero-mean Gaussian with variances v_i,v_j and cross covariance c=d_i^T G d_j. Individual residual covariance (including individual effects and serial correlation) is arbitrary and can differ by person, but individual residuals are independent across people conditional on design and shared effect. No known whitening required. Shared covariance G is the target.

At a fixed public or DP-pilot reference G_p set c_p=d_i^T G_p d_j. Define

    k_p=sin(z_i) sin(z_j)-tanh(c_p) cos(z_i) cos(z_j).

Trigonometric product identities and E cos(N(0,v))=exp(-v/2) give

    E[sin(z_i)sin(z_j) | designs]=exp(-(v_i+v_j)/2) sinh(c)
    E[cos(z_i)cos(z_j) | designs]=exp(-(v_i+v_j)/2) cosh(c)
    E[k_p | designs]=exp(-(v_i+v_j)/2) sinh(c-c_p)/cosh(c_p).

Thus the population root does not depend on individual marginal covariance parameters. This is not the same as saying those parameters have no effect on information: large projection variance attenuates the signal. It is also not a likelihood. These identities hold at a fixed reference under the sampling model, not under conditioning on a same-data DP pilot.

Let w=svec(sym(d_i d_j^T)), where svec uses Frobenius-isometric coordinates; then c_p=w^T g_p for g_p=svec(G_p). Multiply k_p by w. For any fixed nonnegative pair weights independent of outcomes and parameters, dot the summed conditional population score with g-g_p: each term is a positive multiplier of (c-c_p)sinh(c-c_p), hence nonnegative and zero exactly when c=c_p. Thus the population vector equation identifies G iff the selected w span Sym(r) (or the target subspace); rank alone does not bound attenuation or conditioning. For projected designs which are all zero in a loading direction the corresponding covariance cannot be identified. At the truth, the negative reference Jacobian is the sum of

    exp(-(v_i+v_j)/2)/cosh(c) * w w^T.

This is the design Gram with positive attenuation; compare TASK-005's independent identification work. No need to estimate individual intercept variance or AR shape to obtain the correct root. Unknown fixed mean is a distinct nuisance: with projected mean errors m_i,m_j, the conditional cos(z_i+-z_j) expectations multiply by cos(m_i+-m_j). The absolute perturbation of E[k_p] from its zero-mean value is at most (m_i^2+m_j^2) (use |1-cos(u)|<=u^2/2, the two cos coefficients have magnitudes <=1, and Gaussian attenuation <=1). Consequently the fixed-reference score has zero first-order derivative in the mean error at the correct mean, but second-order error need not be small if the DP mean pilot is poor. No conditioning on a same-data pilot for unbiasedness, no sample-splitting inference theorem. The proof applies to any fixed real projections, including exogenous irregular schedules, if cross-person covariance has the stated form and projected loading bounds hold. Non-Gaussian disturbances do not generally preserve the identity.

## 2. Joint score/Jacobian stability

For any actual residual values, |k_p|<=1 by Cauchy-Schwarz on the two unit vectors (sin z,cos z), with diagonal multiplier diag(1,-tanh(c_p)) of operator norm at most 1. If each projected loading satisfies ||d_i||<=1 then ||w||<=1. The vector score w k_p and negative empirical derivative

    H_p=(1-tanh(c_p)^2) cos(z_i)cos(z_j) w w^T

each have Frobenius/Euclidean norm <=1. Their concatenated isometric norm <=sqrt(2), irrespective of r and regardless of outcome clipping, pilot values or rank. H_p can be indefinite in an actual sample; it is not Fisher information, and PSD flooring for reconstruction is heuristic. Average several design-only projections for a pair with fixed nonnegative weights summing to one (convex norm bound). Normalize ordered distinct-pair sum within each institution by n. At n old persons, the change of this sum is (2 sum_i kernel(i,x)-old_normalized_sum)/(n+1), so norm <=sqrt(2)(3n-1)/(n+1) for n>=1 and zero at new institution. With public max occupancy N=8 use radius sqrt(2)(3-4/N)=2.5 sqrt(2). No sharpness claim. This is stable across arbitrary private design changes from adding a person, since all old pair projections remain fixed conditional on a fixed pilot. No postprocessing involving observed private size to set noise. Unbounded raw residuals do not affect ideal mathematical range, but argument construction and trig evaluation require actual finite-precision domain/certification before production. Joint matrix noise uses isometric basis.

For compact comparator use bounded projected residual r_i=clip(z_i,-B,B)/B and the same w. Pair kernel (w r_i r_j, w w^T) also has joint norm <=sqrt(2). Before clipping the estimating equation E[q]=M g/B^2 where q is the pooled normalized pair vector and M the pair design Gram. This is a simple selected cross-person moment alternative; it does not use all possible marginal equations or private design tensors. Stronger combined moment candidates are TASK-005's responsibility, not assumed dominated by this experiment. Clipping changes the population root. Both methods have the same normalized query radius and same number of coordinates (3 vector + 6 symmetric matrix for rank 2). The characteristic step releases only a local equation and its observed derivative rather than all pair moments across parameter candidates. It is a concrete bounded local score/curvature interface for TASK-008, not a general-purpose API.

## 3. Stage B-style executed comparison

Actual executed script stage_b_pair.py using NumPy 2.3.5, OPENBLAS_NUM_THREADS=1, 24 trials per configuration, 12 configurations. G in {32,256}, rho in {.1,1,10}, interior and near-boundary. Public T=N=8, occupancy independently uniform integers 4..8. Adopt Stage B raw X/y generator and physical fixed-intercept-preserving combined radius R=4 sqrt(8); draw independent standard normal person and time-varying covariates; mean columns in order [1,b1,xW,b1*xW,xB,b1*xB], true beta=(.2,.1,.6,.2,-.4,-.15). b1 standardized public time basis. Loadings [1,tanh(x)] separate from clipped regression design. Shared G=[[.5,.1],[.1,.25]] interior or diag(.5,.01) near-boundary; individual intercept variance .5 or .03 respectively, unit AR residual variance with phi=.65. The experiment does NOT supply those individual covariance parameters to either estimator, and neither outputs estimates of them. The covariance target is G only. Raw mean residuals use raw X,y with estimated beta. This is a Stage B-style subset, not common seeds/draw order or common Stage B reference (generator/reference not yet available). No independent test institutions or nonprivate full ML comparator; no claim to evaluate full model loss. Mean and covariance losses against generating coefficients and G, not a claim of unbiasedness after clipping or a common observed-data likelihood.

DP mean pilot spends rho/2 on pooled augmented Gram of the clipped 7 columns, radius R^2, isometric noise; design Gram eigenfloor 2*coordinate SD, cap beta Euclidean norm 3. All other private-method comparisons share this exact pilot. Oracle mean diagnostic instead uses true beta but spends same covariance budget rho/2, not an all-budget DP estimator. For each person project raw residual via a0=1/(sqrt(2)T) and a1=ell/(sqrt(2)T), ell=tanh(x) (no outcome dependence). Both projected loading norms <=1 by triangle inequality. For each pair average the four combinations of projections. Pair mass 2/n times 1/4 for each combination. No actual count or realized occupancy given to noise calibration. Both covariance strategies spend rho/4 first for the compact q,M and rho/4 for a second query. Compact averages two independent noisy q,M releases before reconstruction, so same unconditional law as a single rho/2 release. Hybrid gets local characteristic score and negative derivative at first compact estimate. Both second releases have radius 2.5 sqrt(2), Gaussian SD=radius/sqrt(2*(rho/4)); shared noise draws across methods only for paired simulation. No simultaneous release. Compact solve uses eigenfloor 2*SD in q,M units and clips G eigenvalues to [0,4]. Hybrid solve uses derivative eigenfloor 2*SD, caps increment norm at 2, clips resulting G eigenvalues to [0,4]. Noiseless step diagnostic at same DP pilot is not private. Floor and cap heuristics are not optimized. Radius B=3 primary exploratory choice; after seeing results repeat B=2 and 1.5 as a public sensitivity analysis using same deterministic seeds and noise draws, not selecting a radius on private outcomes. These reruns are not independent new datasets. Primary seed formula 291127+G+int(rho*100)+10000*boundary; common Stage B seeds not used. Reproduction:
    
    OPENBLAS_NUM_THREADS=1 python stage_b_pair.py 24
    OPENBLAS_NUM_THREADS=1 python -c 'import stage_b_pair as s; s.B=2.; s.main(24)'
    OPENBLAS_NUM_THREADS=1 python -c 'import stage_b_pair as s; s.B=1.5; s.main(24)'

Each writes stage_b_pair_results.json in working directory; preserve output separately for each radius. 288 independently generated datasets, repeated across 3 radius choices, not 864 unique datasets. Results summarized from actual container execution, no numerical privacy certificate.

| Projected clip B | Private mean median hybrid/compact G MSE | Wins | Oracle mean median ratio | Wins | Private projected clipping fraction |
|---:|---:|---:|---:|---:|---:|
| 1.5 | .964337 | 7/12 | 1.132898 | 5/12 | .0325835 |
| 2 | .662741 | 12/12 | .803381 | 11/12 | .00722438 |
| 3 | .416081 | 12/12 | .529750 | 12/12 | .000181275 |

Ratios are medians of configuration means, strict wins descriptive, not independent significance tests. Mean clipping fraction in regression .0586207 for all choices. Average minimum/maximum eigenvalue ratio of pair design Gram .199100. Private-mean median slope-variance-only MSE ratios .980889, .645699, .454514 at B=1.5,2,3; oracle 1.057898, .688370, .641163 respectively. Mean raw joint G MSE across the 12 equally weighted configurations (not median ratios):

| B | Private hybrid | Private compact | Oracle hybrid | Oracle compact |
|---:|---:|---:|---:|---:|
| 1.5 | .651564 | .677320 | .576212 | .574262 |
| 2 | 1.376530 | 1.908324 | 1.352112 | 1.625480 |
| 3 | 2.631202 | 4.743450 | 2.989318 | 4.445437 |

At B=3 hybrid beats compact in all 12 configurations, but large absolute risk and stronger low-radius compact baseline materially change interpretation. At B=1.5 hybrid nearly ties private compact and loses median oracle comparison. Neither strategy deserves universal default status; strong clipped moment competition and realistic radius/estimand tradeoff matter. The large-radius hybrid starts from a weak pilot; the score improvement is not evidence of efficient general covariance inference. Additional tests should compare standalone bounded characteristic moment without a weak compact pilot, optimized projection choices and combined marginal/cross moments; do not continue fine tuning this fixed representation absent a distinct statistical target. No raw-vs-clipped nonprivate full likelihood reference, no inference, no tests of zero-loading stress regimes, and no full Stage B output comparison. This is a meaningful stable estimator and matched-budget comparison on the required private time-varying loading family, including varying unknown mean and unknown (not fitted) serial covariance.

## 4. Communication and assignment dispositions

Checked ASSIGNMENTS.md at start: TASK-002 still active/issued in the latest coordinator event, no explicit redirect or acceptance since previous checkpoint; TASK-001 v0.1 spec available, generator/reference outstanding. CONNECTIONS.md through ALG-026, SUGGESTIONS.md through XREV-026 (no new reviewer IDs), parent README unchanged. Adopted Stage B specification for this covariance-target subset, deviations listed above. Prior ALG-017–024 dispositions retained.
- ALG-025 adopted as a useful distinction: direct local bounded target release vs reusable moment stack; this hybrid is nonlinear/pilot-dependent, so fixed linear equivalence does not establish its risk.
- ALG-026 deferred: useful for a specific scalar linearized target with certified actual changes and sampling covariance. This experiment changes objective and fits three parameters with PSD projection; no certified 1.05 proxy gap, no attempt to optimize a generic Gaussian covariance.
- XREV-026 adopted in spirit via physical projection radius sensitivity comparison. Other review dispositions retained; no new codec or general runtime optimization.
- TASK-005 coordination: the nuisance-canceling characteristic score complements selected marginal/cross identification; the design Gram attenuation statement is local to this score, not a duplicate matrix moment compression program.
- TASK-008 connection: joint bounded score/empirical derivative at fixed pilot, with explicit group normalization and nuisance cancellation, is a concrete example for comparison with GLM/Huber local contracts.
- TASK-006 handoff: estimated mean from clipped design can be applied to raw person-local data in bounded covariance score, but the statistical mismatch is second-order mean-pilot error, not automatically zero. Separate individual covariance outputs remain needed.

TASK-002: stable private-loading alternative, full-domain obstruction, sufficient influence condition and matched-budget pilot comparison completed, now extended to rank-two private time-varying loadings with unknown mean and covariance nuisance. Recommend coordinator mark the investigation's stop criterion met; common full model comparison, alternative individual covariance estimation and reference testing belong to coordinated Stage B integration. Do not mark coordinator's assignment closed unilaterally. Preserve stronger compact moment competition. No changes to other branches, no production, PR or issue.

## 5. Reusable results for synthesis

(1) Cross-characteristic score whose fixed-reference population root cancels arbitrary individual marginal Gaussian covariance while preserving identification of shared covariance. (2) Bounded joint local score and negative empirical derivative for private pair loadings, with O(1) person-add/remove sensitivity after occupancy normalization, even without outcome clipping or an information floor. (3) Quadratic rather than linear population mean-pilot perturbation for fixed reference. (4) Empirical radius sensitivity showing favorable bounded-score results can disappear against stronger clipped moments. These are independent of general exact likelihood compression, and require the stated conditional Gaussian and stable membership/projection assumptions.
