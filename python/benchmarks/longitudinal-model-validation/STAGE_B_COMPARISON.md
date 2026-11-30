# TASK-010 — Common Stage B mean and covariance comparison

2026-11-29. Research only, ideal Gaussian arithmetic, whole-person addition/removal inside stable institutions. TASK-001 formally completed in the coordinator's third review; TASK-010 accepted and active, validation responsibility. This delivers a common paired empirical comparison of the sibling candidate estimators; the parent owns the integrated mathematical specification and the coordinator determines final assignment status.

## Coordination at iteration start

ASSIGNMENTS.md blob e5838989218eed7e24eaa60b04ef45390926d0a0, CONNECTIONS.md d92a67ae0bcc648cddcd985bb73ac72491acca57, SUGGESTIONS.md e7e498c69838cec6d0bd23796820f227a35aeb5a. Parent README 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 and INTEGRATED_MODELS.md 35dbefd02f0ccabcd66a4b9b5336d85923894f25. Read compression TRAJECTORY_MOMENTS.md 0da4f74848220a4912484553a4cf31125725f749 and TASK_009_IDENTIFICATION.md b1a07768fa823bb8540ef595a0f34b4aa814fd87; random slopes CROSS_CHARACTERISTIC.md 1eb10e3f93503514fd503d1e80a85b3b0d02cb85, TASK_009.md bfec71d199c1070f25364828a37d4df5993ced9f and joint_projection.py 62aa7be9a28fcdf5d9aa43518c8ba2ceede55379. TASK-009 lead and identification responsibilities remain with originating workers.

- ALG-030 adopted: exact pair mean annihilation is not sufficient for full Stage B covariance identification. Do not use it as the baseline.
- ALG-031 deferred: mixed triples could remove pilot error but current oracle diagnostics point to other bottlenecks; no implementation or generic tuple interface proposed. ALG-027 applies to fixed-pilot population scores, not conditional same-data inference.
- ALG-032 adopted: TASK-001 formally closed; normalized pairs are an actual aggregation obligation. XREV-027 adopted as scope restriction (no new modeling framework). XREV-028 adopted for fixed-intercept clipping and raw loading separation; standalone directed-lag codec test deferred since current workload only uses scalar symmetric lag responses. XREV-029 adopted for forward separable pair accumulation below; nonlinear characteristic curvature remains pair-dependent. XREV-030 adopted through common seeds, oracle mean, noise-aware floor and full global comparator. XREV-031 adopted: no numerical or inference certificate from Gaussian simulation.
- Parent Stage A proof is not a Stage B proof. This checkpoint follows sibling bounded-domain covariance proofs and the common fixture; do not transfer literal-two-public-column mean codec to primary clipping.

## Executed design

Run from this directory:
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python stage_b_compare.py --reps 24
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python stage_b_diagnostics.py --reps 24

Both commands executed locally (NumPy 2.3.5/SciPy 1.17.0). First run has eight configurations x24 paired replicates: two ordinary tanh-loading regimes (interior, near boundary), 32/256 institutions, rho .1/1. 96 unique training datasets reused at the two budgets, 192 dataset/budget instances, four joint private alternatives (768 estimator evaluations), plus an all-budget pooled mean baseline and oracle/noiseless diagnostics. Second script reuses precisely these fixtures/noise streams for projected oracle-mean comparisons. Neither is a new independent dataset study. Not full Stage B Cartesian sweep, no rho=10 or smaller augmented radius. All seeds, data and true loadings from stage_bc.generate_b (blob 9e6c77c35494538a0c25b3659faf1eb803e8171a). Train seeds 200000+j, test seeds 300000+j (64 independent institutions); separate PCG64 SeedSequence([400000+j,k]) for mean, global and projected Gaussian streams. Shared private pilot for all joint alternatives; global raw/clipped and oracle share noise; projected compact and hybrid share noise; independent streams between global and projected. Fixed conditional mean prediction on raw test designs, not realized outcomes. Output JSON contains component RMSEs, paired MSE differences and MC SE, prediction and decomposition diagnostics. No inference coverage.

Public T=N=8, variable occupancies uniform 4..8, actual counts/design/loadings private. True residual variance 1, phi=.65; individual variance .5/.03, shared G=[[.5,.1],[.1,.25]] or diag(.5,.01). Mean design six coefficients, varying within/between effects. Preserve only literal intercept; jointly clip remaining expanded design and response to R=4 sqrt(8), unchanged raw D=[1,tanh(raw x)]. Each candidate uses the same primary mean preprocessing, bounds and total rho. For covariance stage, raw pilot residuals are the primary version; a separate variant uses clipped mean design/response. The residual transforms differ by candidate: radial physical radius R versus scalar projection clip B=1.5 (bounded characteristic score uses raw projections). These are explicit public algorithm choices inherited from the originating studies, NOT equal residual clipping sets or a pure comparison of Gaussian encodings. No true mean, realized count, or true covariance used to calibrate any private alternative.

## Candidate mechanisms and proof scope

1. Common mean release: normalized isometric 7x7 augmented Gram, radius R², at rho/2. Floor design eigenspectrum at twice physical SD, cap coefficient norm at 3. All-budget version is mean-only. This is the strong pooled baseline on actual Stage B domain; within/between orthogonal split is not valid after varying basis expansion. 28 coordinates (including unneeded y'y; dropping it leaves coefficient noise law unchanged under isotropic svec). No count supplied.
2. Global 19-coordinate covariance dictionary of TRAJECTORY_MOMENTS: P,w,q,C,a. For each frozen private beta, compute raw residual y-X beta, then radial clip to R (or residual of clipped X,y in separate candidate). Conditional person-local transform, D remains bounded and unchanged. With L=D/sqrt(2T), H=L'L, v=L'z, ||z||<=1, cross blocks normalized by actual group size, release encoded block scales 1,1/3,1/sqrt(3),1/d_N,1/d_N, d_N=3-4/N=2.5. Joint sensitivity <=sqrt(5). Independent isometric Gaussian at rho/2. Proof: each additive count/design/lag block changes by at most its respective unnormalized scale denominator; each ordered normalized distinct-pair sum changes by at most d_N times the atom norm (1), including singleton creation and all old pair reweighting. Cross operator is symmetric 3x3 and released isometrically. Decode shared G by noise-scaled ridge inversion and PSD projection to eigenvalues [0,4], subtract its contributions from three lags using noisy P,w, fit nonnegative residual/individual variance with public phi grid -.9.. .95 step .025 and cap both variances at 4. This enumerates nonnegative least squares candidates then clips, not exact box-constrained GMM. Noiseless diagnostics use the same grid/repair with negligible ridge; their errors include sampling and estimator bias. Before clipping the identities E[a|D]=2 C lambda and marginal lag equations hold at a fixed correct mean. Raw private loadings cannot be treated as public and same-data pilot cannot be conditioned on for statistical unbiasedness.
3. Projected compact alternative from TASK_009: three marginal families (single visits, lag1/lag2 differences), normalized rows w in six linear variance coordinates, two loading projections per person, four projection products for ordered pairs, pair stream scaled by d_N. Each joint score/curvature atom norm<=sqrt(2), marginal averaging and normalized pair averaging yield total conditional radius <=2sqrt(2). Clip projected residuals at B=1.5, release numerator and isometric 6x6 design matrix (27 coordinates), covariance budget rho/2. Implement as average of two rho/4 releases for pairing with hybrid; distribution equivalent to one rho/2 release. Fit with noise-scaled PSD floor; map q to raw parameters with s in [.05,4], phi in [-.5,.95], individual variance in [0,4], shared eigenvalues in [0,4].
4. Bounded hybrid: same first rho/4 compact query, second rho/4 conditional characteristic score and empirical derivative at reconstructed covariance reference, radius <=2sqrt(2) from TASK_009. Marginal score w*(exp(-v_p/2)-cos(z))/2 and cross score w*(sin(z_i)sin(z_j)-tanh(c_p)cos(z_i)cos(z_j)); each conditional bounded even with arbitrarily poor pilot. Step norm cap 2 and noise-aware curvature floor, same projected decoder. No private calibration from observed curvature. Total rho/2 + rho/4 + rho/4=rho. No global convergence theorem. Raw projected characteristic means have valid population roots only at fixed correct mean and conditional Gaussian law. Different decoders and parameter caps for global/projected alternatives are intentional reproductions of sibling candidates; cannot isolate mechanism geometry from estimation/reconstruction. No guarantee that selected grids/thresholds are optimal.

Every alternative retains the mean pilot and does not refit it. No releasing all alternatives at once. Oracle mean comparisons use additional information and same covariance-stage budget only; not equal-information private baselines. Ideal arithmetic privacy proof conditions hold even for raw-residual version, since each stage separately clips or bounds its local contribution; raw inputs would need production numerical safety proof.

## Checks and accumulation

Executed 160 random deletion checks, n=1..8, on global dictionary, maximum sampled normalized change / safe bound .58448418; sampled maximum not a privacy certificate. Forward accumulation per group of prior sum H and v: add 2 sym_op(H_old,H_i) and 2 sym(v_old v_i') before updating sums, divide each group's terms by final n. Operator matches explicit ordered pairs to atol 1e-10. Projection design-row norm checks pass. Initial verification emitted mean-of-empty-slice warning in diagnostic clipping fraction for deleting sole person; guarded empty diagnostic, reran verify successfully (actual query unchanged). Final local and remote script blob hash 7c63220dd7a5bf6b2b9b77a84d110c7600ea16dd. Stage B/C dense-reference checks, including singular loadings, already in STAGE_BC_REFERENCE.md. No claim that sensitivity is sharp for actual domain. The characteristic pair reference is generally nonseparable; explicit ordered-pair loops use public occupancy cap, not a universal pair implementation. Forward separable sums reduce cancellation compared with total-minus-self but do not certify floating point. Public T,N cap intermediate group state; no global public person count bound for accumulation range/roundoff here. Native query stability, clipping and decoder error plus sampler guarantees remain outstanding.

## Results

Equal-weight pooled descriptive RMSE across the eight rows (sqrt(mean of configuration MSE)); covariance columns in physical units except dimensionless phi. Shared G is Frobenius error, including both off-diagonal entries via svec. Do not combine these heterogeneous targets into a scientifically meaningful scalar loss without weights.

| Method | Residual variance | AR phi | Individual variance | Shared G |
|---|---:|---:|---:|---:|
| Global raw-pilot residual | .660 | 1.030 | .487 | 1.950 |
| Global clipped-pilot residual | .664 | 1.047 | .475 | 1.946 |
| Projected compact | 1.364 | .723 | .621 | .936 |
| Bounded hybrid | 1.104 | .861 | 1.407 | .907 |
| Global oracle mean + covariance noise | .669 | 1.048 | .450 | 1.950 |
| Global oracle mean, raw noiseless | .127 | .048 | .146 | .165 |
| Global oracle mean, residual clipped noiseless | .127 | .048 | .146 | .165 |
| Global private mean, raw-residual noiseless | .194 | .094 | .174 | .196 |
| Global private mean, clipped-residual noiseless | .182 | .095 | .166 | .189 |
| Projected compact private mean, noiseless | .269 | .094 | .227 | .201 |

Global raw-pilot beats projected compact in 8/8 residual variance rows, 2/8 phi, 6/8 individual variance and 0/8 shared covariance. Bounded hybrid vs projected compact wins 8/8 residual variance and 7/8 shared G, but 0/8 AR and 0/8 individual variance. Negative evidence against default bounded local refinement, not uniform dominance of global or projected moments. Covariance clipping rate for global raw residuals 0..0.283%; mean design clipping 5.02..6.88%.

Example interior, 256 institutions, rho=1:

| Method | Residual variance RMSE | AR phi RMSE | Individual variance RMSE | Shared G RMSE |
|---|---:|---:|---:|---:|
| Global raw pilot | .322 | .214 | .383 | .444 |
| Global clipped pilot | .317 | .218 | .370 | .436 |
| Projected compact | 1.453 | .331 | .380 | .287 |
| Bounded hybrid | 1.161 | .565 | .832 | .347 |

Projected minus global raw paired MSE difference on G = -.11476 (MC SE .04810), on residual variance = 2.00822 (SE .73805). Same data, different mechanism noise; exploratory. Held-out mean prediction RMSE .0673 for half-budget common pilot, .0643 for full-budget mean, .0599 for clipped noiseless mean. At G=32,rho=.1, interior those prediction errors are .7464,.6375,.1746. Pilot error is large in this regime; covariance-only improvements cannot fix the retained mean estimate.

In the paired oracle-mean projected diagnostic, G=32,rho=.1, near regime, noiseless compact residual variance RMSE .547 (private mean) vs .214 (oracle), shared G .313 vs .140. Yet noisy compact G RMSE 1.404 vs 1.293 and bounded hybrid 1.385 vs 1.285. Interior G=256,rho=1, projected noisy shared G .287 vs .286. The second-stage covariance noise and reconstruction overwhelm much of the pilot effect in these comparisons. For global, paired shift RMS per coordinate (s,phi,vi,G11,sqrt2 G12,G22) from correct-mean raw to residual-clipped noiseless at most (.00091,0,.00468,.00522,.00188,.00135); private-pilot vs oracle clipped noiseless maximum (.35572,.18819,.37777,.15657,.13234,.10436); noisy private vs noiseless private maximum (.83196,1.27071,.76993,1.81740,1.42552,1.71172). Maxima over different rows; shifts not additive variance components. Raw-versus-clipped pilot comparison reuses same private b, not a different mean estimator.

## Weak identification stress diagnostic

On shared fixture seed 200000, G=32, same exogenous occupancy and design, compare exact unnoised information eigenvalues, not estimates of private data for calibration:

| Loading | Smallest eigenvalue C | Largest eigenvalue C | Smallest projected design eigenvalue |
|---|---:|---:|---:|
| tanh | 10.46 | 38.75 | 2.401 |
| nearly collinear | 3.92e-8 | 103.47 | 2.30e-8 |
| zero | 0 | 38.50 | 0 |

Full rank with nearly collinear loadings is not useful identification. A different, identifiable scientific estimand (e.g. common-loading variance) or different design is needed at exact degeneracy; no repair can recover an invisible covariance coordinate. This is a one-fixture conditioning diagnostic, not a DP experiment across these stress cases. Dense observed-covariance reference exists and handles singular shared G; no new continuous fit at collinear loading, external package check or confidence interval coverage.

## Handoff and status

TASK-010 validation deliverable advanced: exact shared fixture and dense reference from previous checkpoint, integrated private mean + conditional 19-coordinate covariance with both raw/clipped pilot versions, common paired comparison with TASK-009 projected compact and bounded local refinement, oracle and weak identification diagnostics. No universal estimator winner: global has much better residual variance, projected better shared G; bounded refinement not a compelling default. Pilot error matters in noiseless small-G cases, but current private covariance utility bottleneck is largely noise/reconstruction. Recommend parent choose a simple targeted covariance strategy according to target and keep alternate valid representations rather than require mixed triples or another kernel optimizer. Await parent mathematical integration and coordinator review; TASK-010 still active, not declared complete. Outstanding: actual local reference comparison with stronger joint constrained reconstruction, smaller radius/other budgets, inference, real datasets, external Stage B references, production numerical proof. No other branch edits, PRs or issues.
