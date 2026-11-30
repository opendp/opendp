# Adaptive spectral weights: pilot vs single release

Research-only, ideal Gaussian zCDP, whole-person add/remove, common public schedule. Follow-up to OPTIMAL_WEIGHTS.md.

## Coordination at iteration start

- SUGGESTIONS.md on statistical-mechanism-review blob 9c86b72125785d9025ab141234179d42e5df9b77 unchanged, no new XREV IDs.
- CONNECTIONS.md on structured-gaussian-model-algebra blob 0d55f2e310fae703a96da44826f79d5f5a250cec: new ALG-010 through ALG-013.
- Parent structured-longitudinal-moments README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged. Inspected longitudinal-likelihood-compression README blob 41ad7ff3de47052b7b543f329ebe09adf353af54 for determinant/ramp and likelihood reconstruction directions.
- ALG-010 adopted/generalized in the present workload: commuting orthogonal mode atoms imply exact addition calibration from the diagonal of copy precision. No transfer of replacement formula to nonadditive group scatter.
- ALG-011 adopted as a diagnostic: no free full-rank commuting-mode release preserving optimal pooled Gram variance (proof below). Not a general impossibility for other workloads.
- ALG-012 corroborates ALG-001; current restricted design still only uses an upper envelope. No new crossed-effects result.
- ALG-013 adopted and already addressed in OPTIMAL_WEIGHTS.md via corrected reruns; do not use historical uncorrected tables.
- XREV-001/021 advanced through explicit public score objectives; XREV-003/009 through the scoped no-free-extension result; XREV-004/006 still pending systematic repair comparisons; XREV-026 incorporated via two physical radii. ALG-009 full likelihood comparison remains pending.

## 1. One-shot adaptation changes the privacy penalty

Let D=T-1 and let q_j be public orthonormal centered temporal directions. For each person form z_j=(q_j' x,q_j' y), and accumulate M_j=sum_i z_ij z_ij'. Combined trajectory bound R implies sum_j ||z_ij||²<=R². A single release of the entire stack in isometric symmetric coordinates has sensitivity <=R² (sum of squared energies <= squared total energy). This is sharp on the unrestricted centered two-column ball; additional clipping constraints can reduce attainable radii. Subsequent choice of w from this release and fitting sum_j w_j M_j are postprocessing. No extra query is needed, but fixed-weight decoding from independently noisy modes has privacy variance proportional to ||w||_2², not ||w||_infinity² as for direct release.

Assume centered independent exogenous covariates have diagonal design covariance c in this public basis. Residual covariance need NOT be diagonal there: independence and E[x_j x_k]=0 for j!=k kill the off-diagonal sampling score covariances. For fixed public w, the first-order scalar slope proxy remains valid with r_j the residual marginal variance in the public basis, even when the residual covariance is noncommuting. This is a generalization of the previous simultaneous-eigenbasis assumption, not a claim for noncommuting design covariance or data-dependent weights. For the isotropic stack the optimal fixed weight is proportional to c_j/(c_j r_j+gamma), where gamma=(1/2+b_ref²)R^4/(2rho m). Derive by Cauchy-Schwarz or minimizing the positive quadratic numerator under c'w=1. The proxy ignores clipping and random denominator/floor effects. It is not the actual risk of weights chosen from the same noise.

## 2. Preserve pooled precision with a correlated mode encoding

Use normalized copy precision P=a P_mean + b P_contrast, where P_mean=11'/D, P_contrast=I-P_mean, a=alpha D, b=(1-alpha)D/(D-1). For 0<alpha<1 every diagonal of P is one. Under whole-unit addition and unrestricted combined ball the exact squared sensitivity is R^4: each mode Gram atom has energy e_j, and ||P^(1/2) applied to the stack||_F <= sum_j sqrt(P_jj)e_j <=R². A single occupied mode attains equality on the unrestricted ball. This is the simple atom-hull case of ALG-010, or follows directly by triangle inequality. With fixed intercept/other column energy the witness need not be attainable; the upper bound still holds.

In physical moment units Gaussian noise covariance on each isometric feature coordinate is R^4/(2rho) P^-1. Encode/decode with the mean and centered contrast projections; no dense optimizer needed. Pooled Gram variance (per svec coordinate, divided by R^4/(2rho)) is 1/alpha rather than D for the independent mode release. Any fixed w has noise variance proportional to

    w'P^-1 w = D mean(w)^2/a + ||w-mean(w)1||²/b.

The corresponding optimal fixed weights are proportional to

    [diag(c_j r_j)+gamma P^-1]^-1 c.

For alpha>=1/D the matrix is positive diagonal plus a nonpositive rank-one update, so the inverse applied to positive c has positive components by Sherman-Morrison; the unconstrained solution is feasible for nonnegative w. The explicit diagonal/rank-one formula is in hybrid_weights.py. alpha->1 suppresses contrasts and approaches direct pooled release; alpha=1/D is independent mode noise. Public alpha=.5 and .8 are deliberately simple candidates, not optimized on evaluation data.

**No free full-rank extension at the exact pooled optimum:** for any SPD copy precision P with P_jj<=1, Cauchy-Schwarz gives 1=(e_j'1)^2 <= P_jj (1'P^-1 1). Thus pooled variance >=1. If equality holds, all P^(1/2)e_j must be parallel to P^-1/2 1, impossible for SPD P and D>1. The direct pooled query reaches the lower bound, but no full-rank mode stack can match it. This is scoped to the actual unrestricted orthogonal atom hull and linear Gaussian copy precision, not restricted domains or arbitrary nonlinear mechanisms. In particular a near-optimal pooled variance with finite contrast noise is possible.

**Reusable findings for synthesis/review:** (i) only the design needs to be diagonal in the weighting basis for the scalar sampling variance formula; (ii) direct and reusable workload releases have different optimal spectral weights (L-infinity vs quadratic penalty); (iii) pooled/contrast mode allocation has exact simple calibration, explicit rank-one inverse weight formula, and a no-free-full-rank-extension certificate. This applies to other additive orthogonal energy-partitioned Gram workloads. It does not establish optimal nonlinear reconstruction, universal alpha, or hierarchy-coupled calibration.

## 3. Executed comparison

Reproduce with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python adaptive_weights.py and python hybrid_weights.py (default 64 trials each). Both scripts actually executed. Public centered basis diagonalizes projected AR covariance at phi=.65, but generating phi=-.5,.2,.85. Covariates independently distributed in fixed public modes (flat or 12:1 high mode emphasis, total expected energy T). T=8, beta=.6, random intercept variances .5, six people per simulated institution, m=192 or 1536 public planning size. Bounds 2.5 or 4 sqrt(T), joint clip nonconstant within, between and response columns preserving intercept. Clip fraction .0058 to .3093. Only within coefficient fitted; between/institution effects present in generator and contribution norm, not fitted. True phi and design spectra are used only for labeled oracle references. Budgets .1,1,10,100 (last very weak privacy diagnostic). 96 configurations, 64 replicates, six estimators first script (36,864 fits), five second (30,720 fits including rerun of OLS). Paired dataset and noise seeds; direct vs stack have independent noise; hybrid candidates share base mode noise. Repeated OLS baseline agrees exactly across scripts. No external datasets, no coverage or held-out prediction for this iteration.

Methods: direct OLS; direct capped weights using deliberately misspecified public AR(.65) and flat design; direct capped oracle actual mode marginal variances and design; independent mode-stack oracle; two-stage private pilot (rho/4 mode release, 3rho/4 fresh direct capped release); one-shot adaptive independent stack. For pilots, fit pooled noisy slope clipped to [-2,2], estimate per-mode design and residual energies using public planning m and clip these estimates to [.05,8]. These thresholds, budget split, b_ref=0 and reconstruction floor of 2 times nominal decoded Gram SD are public heuristic choices. Hybrid script replaces independent stack with alpha=.5 or .8 and uses same pilot from release. For adaptive decodes the nominal SD describes a fixed w, not the conditional distribution after selection: floor is a heuristic, NOT an inference guarantee.

Median configuration RMSE ratios to direct OLS:

|rho|public capped|oracle capped|oracle stack|private pilot|adaptive stack|adaptive hybrid .5|adaptive hybrid .8|
|---:|---:|---:|---:|---:|---:|---:|---:|
|.1|1.000|1.000|1.611|1.126|1.622|1.218|1.107|
|1|1.026|1.000|1.425|1.064|1.467|1.091|.982|
|10|1.069|.959|1.099|.985|1.098|.985|.969|
|100|1.017|.858|.894|.875|.899|.872|.891|

Wins/ties/losses vs OLS across 96 (tolerance 1e-10 in ratio): public capped 19/24/53; oracle capped 51/32/13; oracle stack 29/0/67; private pilot 40/0/56; adaptive stack 30/0/66; adaptive hybrid .5 46/0/50; adaptive hybrid .8 58/0/38. Overall median relative RMSE hybrid .8=.9794; worst ratio 1.258. It beats ordinary adaptive stack in 80/96 (median ratio .7896) and private pilot in 70/96 (median ratio .9796); not uniform improvement. It does NOT beat the direct oracle capped baseline overall (median ratio 1.0148). At phi=-.5 misspecified public capped has median ratio 1.244 and hybrid .8 .927; public .65 is particularly bad for sign misspecification. Strong privacy still favors targeted OLS. Comparisons at rho=100 are not evidence of usefulness at realistic privacy.

Example high-alignment phi=.85, m=1536, radius=4 sqrt(T), rho=1: OLS .01032, public capped .01239, oracle capped .01046, oracle stack .01326, private pilot .01104, adaptive independent .01329, adaptive hybrid .8 .00993. The hybrid-vs-OLS paired MSE difference is -8.0e-6 (SE 2.21e-5): too uncertain for a strong improvement claim. Paired MSE differences and standard errors for all rows are emitted in JSON by scripts. No multiple comparison adjustment. Dependence across configurations from reused seeds is deliberate.

200 random-spectrum comparisons of hybrid closed form against dense solve, fixed-weight variance checks and whitened empirical covariance checks (30,000 draws per alpha) passed. Initial unwhitened empirical covariance check used a fixed .03 absolute tolerance despite different variances, and failed (max deviation .0668); changed diagnostic to whitened coordinates at same tolerance, passed. Exact covariance identity is analytical. Neither floating-point check is a certified privacy bound.

## 4. Next

The negative result for naive adaptive stacks is a useful warning: free postprocessing is not free information. Simple pooled/contrast encoding reduces that penalty, but direct OLS remains hard to beat at tight budgets. A public alpha chosen from risk and public training scenarios, or a direct targeted mechanism, should remain baselines. Test independent public misspecification/size/radius references and strong clipping; avoid empirical choice of alpha on the evaluated private data. Next major benchmark remains joint anchor+ramp likelihood vs compact covariance and strengthened regression baselines, not further optimization of this scalar within estimator alone. External software, real data and coverage remain outstanding. No OpenDP execution, finite-precision certification, production changes, edits to other branches, PRs or issues.
