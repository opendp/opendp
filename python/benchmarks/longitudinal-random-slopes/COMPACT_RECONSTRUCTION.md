# TASK-009 follow-up: stronger compact baseline for Stage B

2026-11-29. TASK-009 P0 remains active in the third coordinator review; TASK-002 completed. This is a targeted integration comparison, not a duplicate common Stage B execution (TASK-010 belongs to parent/validation). All results ideal arithmetic, whole-person add/remove within stable institutions, independent sampling institutions, unchanged other designs/records, no production or inference claim.

## 1. Adopt the 19-coordinate sibling dictionary

Read longitudinal-likelihood-compression/TRAJECTORY_MOMENTS.md and algebra/MEAN_NULL_COVARIANCE.md. The sibling 19-coordinate global dictionary is a stronger comparator than our 27-coordinate projection system in TASK_009.md. With T=8, raw private D=[1,tanh(x)], residual r=y-X beta_p, a public radial residual cap B_r, z=r/max(B_r,||r||), L=D/sqrt(2T), H=L^T L and v=L^T z, retain:

- person count P;
- six lag design coefficients W for lags 0,1,2 (off-diagonal and slope covariance directions);
- three lag response products q;
- symmetric three-by-three pair information operator C (six coordinates);
- three pair response coordinates a.

Use isometric svec. Conditional on correct mean, exogenous designs and before clipping, the exact equations from TRAJECTORY_MOMENTS are q=P b+W lambda[1:], a=2 C lambda, with normalized parameters s=T*s_phys/B_r², vi=T*vi_phys/B_r², lambda=T*svec(G_phys)/B_r² and b_l=(T-l)/T*(s phi^l+vi+lambda_00). This is not an exact likelihood. Joint identification requires the cross operator to be nonsingular and serial inverse to be well conditioned; a private conditioning test cannot determine noise.

Public cap N=8, d_N=2.5. Adopt the sibling safe block bounds (1,3,sqrt(3),d_N,d_N). Divide by these five bounds, joint radius sqrt(5). Cross pair normalizations include empty and singleton cases and rescale old pairs on addition. No new proof of sharpness. Compact pair states use sums of H and v and self-products; C_ab=sum_g [tr(S_a sum H S_b sum H)-sum_i tr(S_a H_i S_b H_i)]/n_g, a uses outer sum minus self. This is equivalent to ordered distinct pairs, with O(n_g) updates for fixed rank; subtraction cancellation remains a numerical concern. For N=8 direct distinct-pair addition is feasible and avoids subtracting large nearly equal numbers. Global accumulator range grows with person count; no certified floating-point clipping, sums, noise covariance or adjacent error. Do not infer production DP from isometric ideal Gaussian noise.

## 2. Joint reconstruction from one noisy dictionary

Let theta denote physical parameters (s,phi,vi,svec(G)). At candidate theta construct six contrasts e_m=q-P b-W lambda[1:], e_c=a-2 C lambda, using normalized parameters above. For each fixed theta, assuming independent isotropic Gaussian noise of common encoded variance sigma_e², the conditional noise covariance of the contrast vector is sigma_e² blockdiag(V_m(theta),V_c(theta)), where

    V_m=3 I+9 ||lambda[1:]||² I+b b^T
    V_c=d_N² [I+2(||lambda||² I+lambda lambda^T)].

The symmetric C noise is Frobenius-isometric, and its action on lambda has covariance (||lambda||² I+lambda lambda^T)/2 before the factor 2 in the contrast. These are privacy-noise covariances, not cluster sampling covariance estimates. All reconstruction uses the same release; no new query or privacy expenditure.

Compare three decoders:
1. Sequential: regularized inverse of noisy 2C via ((2C)^T(2C)+ridge I)^-1 (2C)^T a, ridge=4(d_N sigma_e)²+1e-8, physical G eigenvalues clipped [0,4]. Remove estimated shared contribution from lags, divide by noisy count floored at 1 and lag factors, fit s,vi within [.05,4] and [0,4] on public phi grid [-.5,.95], spacing .025. At each phi the box-constrained 2D LS is exact by enumeration of interior and edge optima.
2. Fixed-weight joint: start from sequential fit, freeze V_m,V_c there, fit all six parameters simultaneously by bounded nonlinear least squares minimizing e_m^T V_m^-1 e_m+e_c^T V_c^-1 e_c. Other public start (1,.4,.25,.3,0,.15). Parameterize G by two standard deviations in [0,2] and correlation [-1,1]; final eigenvalues clipped [0,4]. This is a heuristic generalized estimating-equation fit; weights derived from noisy release, no fixed-reference unbiasedness claim.
3. Profile-noise joint: same solver but V_m,V_c vary with candidate. For a fixed candidate theta and Gaussian noise-only experiment with unrestricted unknown true raw summaries satisfying the linear moment constraints L_theta m=0, minimization of the encoded squared residual over m is exactly e^T (L_theta Sigma L_theta^T)^-1 e, by Lagrange multipliers. No logdet term for profiling a nuisance mean (not marginalizing it). Here the true empirical summary need not satisfy the population equations, and actual summaries have additional PSD/design/count constraints; the relaxed objective is therefore only a reconstruction heuristic. Parameter-dependent variance can reward large covariance parameters through large denominators, and optimization/repair can amplify the effect. Not a model likelihood, statistical efficiency theorem or globally certified constrained optimum.

Two starts, SciPy least_squares, max_nfev=100; both decoders optimize over the standard-deviation/correlation box, which ensures PSD but permits eigenvalue up to 8 prior to final eigenvalue clipping. Final clipping can alter objective. All selected optimizers reported success in this run; no global optimum or exact KKT certificate asserted. No generic runtime optimizer requested: sequential baseline already useful.

## 3. Executed paired diagnostic

Run OPENBLAS_NUM_THREADS=1 python compact_reconstruction.py 16 (NumPy/SciPy, existing stage_b_pair.py and joint_projection.py imports). 8 configurations x16 replicates=128 distinct synthetic datasets; G=32,256, rho=.1,10, interior and near-boundary. Same Stage B-style generator as TASK_009.md, new seeds 291131+G+int(rho*100)+10000*boundary. Common T,N, size law, true mean and covariance as Stage B specification; independent generator/seeds, not shared TASK-010 generator/reference. Mean pilot: rho/2 on clipped augmented Gram preserving fixed intercept, R=4 sqrt(T), public noise-scaled floor and coefficient norm cap. Covariance: rho/2 for either 19-coordinate dictionary (radial residual cap B_r=2.5 sqrt(T)) or 27-coordinate projection dictionary (projected scalar clipping B=1.5 from preceding study). The transformed residual domains differ, and this is a comparison of complete statistical strategies at common raw data, mean cap, privacy and target, not an isolated encoding comparison. Residual cap and reconstruction choices selected by researcher, not optimized or privately selected. Isometric Gaussian draws, separate alternatives; no joint disclosure. Same noisy 19-coordinate release for all three reconstructions, identical underlying Gaussian noise across oracle/private mean variants within each dictionary. Oracle mean diagnostic spends same covariance budget, not a matched total unknown-mean mechanism. No exact likelihood, held-out prediction, shared generator, or external model reference here. No local score rerun because preceding TASK_009 found no benefit and TASK-010 is the common execution owner. Projection comparator is the full-budget 27-coordinate compact fit, not hybrid.

Mean residual clipping: private .0399924, oracle .0346468. Component MSE averaged equally across configurations (shared covariance columns summed for Frobenius MSE):

| Mean / reconstruction | s | phi | vi | G | summed |
|---|---:|---:|---:|---:|---:|
| Private 19 sequential | .197072 | .144727 | .153180 | .542163 | 1.037142 |
| Private 19 fixed joint | .189101 | .129285 | .129685 | .440873 | .888944 |
| Private 19 profile joint | .192094 | .143536 | .128750 | .805224 | 1.269605 |
| Private 27 projection | 1.880443 | .263059 | .267485 | .652882 | 3.063868 |
| Oracle 19 sequential | .186585 | .152754 | .111125 | .539228 | .989693 |
| Oracle 19 fixed joint | .176415 | .132622 | .107955 | .415384 | .832376 |
| Oracle 19 profile joint | .182944 | .140956 | .109237 | .694979 | 1.128116 |
| Oracle 27 projection | 1.785521 | .277412 | .262246 | .605247 | 2.930425 |

All eight configurations favor 19 sequential over 27 for both mean variants. Median 27/19 summed MSE ratios 5.30165 private and 5.31043 oracle. Fixed joint beats sequential in 4/8 for each mean variant; median ratios .99921/.98820, mean summed loss improvement 14.29%/15.90%. Profile joint wins 2/8 and 3/8, median ratios 1.07799/1.07244 and worsens average summed MSE. This is a reason not to default to a more complicated candidate-dependent noise-weight objective. No uniform superiority of fixed joint. Loss sum combines physical covariance errors and dimensionless phi error, equal weights descriptive only; component losses are more informative. Small replicate count, paired SE per row written to compact_reconstruction_results.json by script; no significance or dominance claim. For example fixed-joint improvement is concentrated in small-G/boundary configurations, not all regimes.

Noiseless sequential control summed loss private .125941, oracle .063596; noiseless fixed-joint .128659/.064455. These use the clipped summaries, no privacy claim. Paired oracle/private noise makes mean input differences better controlled than prior run, but sampling, clipping and mean pilot interact. Noiseless private/true mean contrast shows a material downstream cost from mean estimation; does not isolate bias without a raw no-clipping oracle. Most actual private risk in this run remains much larger than noiseless risk. That argues against an expensive mixed-triple estimator by default.

Executed 100 checks (seed 291132) via the same code as check(): compare the 19-coordinate population equations to direct contractions of dense individual and cross-person covariance; maximum absolute residual 1.499e-15; delete one person from first group and check encoded change divided by sqrt(5), maximum sampled ratio .68210. All assertions passed. Direct contractions use unclipped population expectations, not pretending clipped empirical moments unbiased. Random checks do not prove sharp sensitivity or finite-precision privacy. Reproduce with python compact_reconstruction.py check.

## 4. Mean-pilot issue and disposition of triples

ALG-030's mean-null pair obstruction is valid on raw Stage B: distinct person means enforce each person's intercept contrast zero, thereby losing individual and shared intercept and intercept/slope covariance. Do not use a mean-null pair as a complete substitute for the 19-coordinate estimator. ALG-031's mixed triples recover local rank under its additional assumptions, but require global outside-group tuple weighting and costly evaluation, and do not establish utility. Defer mixed-triple experiment unless common TASK-010 evidence shows mean-pilot error dominates rather than privacy and reconstruction, consistent with coordinator instruction. The previous TASK_009 mean-shift obstruction remains in force. A bounded residual query is privacy-safe at each DP pilot output, but exogeneity of design does not make a same-data estimated residual centered. The 19-coordinate pipeline is a useful admissible narrower strategy, with explicit statistical caveat.

## 5. Coordination and handoff

Inspected ASSIGNMENTS (third progress review; TASK-009 still active, TASK-010 new, TASK-001–006 scoped complete), CONNECTIONS through ALG-032, SUGGESTIONS through XREV-031, parent README and sibling COORDINATION, TRAJECTORY_MOMENTS and MEAN_NULL_COVARIANCE. Prior TASK_009 lead deliverable may not have been included in coordinator's last review; no assumption of acceptance. Acknowledge TASK-009 active; scoped lead stopping criterion now further supported by stronger compact baseline on same Stage B-style data. Independent broader identification result in TRAJECTORY_MOMENTS supports the multirow cross null test. Do not claim that independent worker formally closed TASK-009. Request coordinator review of TASK_009 and this checkpoint, then transfer integrated comparison to TASK-010 parent/validation. No duplicate benchmark or further fine local score tuning.

- ALG-030 adopted as explicit no-go for full mean-null pair covariance.
- ALG-031 deferred as a speculative alternative; insufficient demonstrated benefit against compact residual moments.
- ALG-032 adopted; normalized pair sums are concrete, separable aggregation gap. No arbitrary tuple runtime requirement.
- ALG-023/025/026 retained scope: nonlinear reconstruction is not covered by linearized information optimality; no 1.05 proxy certificate.
- XREV-029 adopted: actual 19-coordinate pair computation is separable; no new nonseparable primitive.
- XREV-030 adopted: same noisy summary reconstruction comparison, tighter physical residual cap, component losses and paired SE; 27 projected residual transformation differs, not isolated codec comparison.
- XREV-031 retained as explicit numerical gate: exact arithmetic only, no adjacent floating-point error bound or certified Gaussian sampler.

Reusable for TASK-010: 19-coordinate global dictionary with private design/count, conditional mean pilot contract, three decoders using one release, strong paired baseline showing that more elaborate noise-profile reconstruction can be worse. Recommend sequential decoder as robust simple starting point, with fixed-weight joint as optional research comparator; not a production/API recommendation. No production changes, PRs/issues or modifications to other branches.
