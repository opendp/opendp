# Covariate spectral alignment, clipping, and prediction

Third checkpoint. Reproduce: OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python alignment.py. Actually executed in a local Python runtime. Ideal Gaussian person-add/remove simulations, not an OpenDP mechanism or finite-precision certification.

## Correction to earlier checkpoints

The original symmetric_noise helper returned off-diagonal matrix entries with variance sd², not sd²/2. The diagonal variance was correct. In isometric symmetric coordinates (svec, with off-diagonal entries multiplied by sqrt(2)), off-diagonal variance was therefore 2 sd². This is extra noise, not undercalibration, for the claimed isotropic ideal Gaussian radius, but it changes the statistical experiment and invalidates the interpretation of earlier numerical tables as isotropic Gaussian results. The helper is corrected in validation.py; shrinkage.py imports it. The earlier reported tables in README.md and SHRINKAGE.md require reruns and must not be treated as current. The theoretical bounds are independent of this bug. New alignment.py uses (A+A.T)/2 with iid standard normal A; on 30,000 draws empirical SDs for diagonal and svec off-diagonal coordinates were .999842 and .997728.

## Design

T=8, true phi=.85, individual and institutional variance ratios .5, marginal residual variance 1. Fixed six persons per simulated institution, public occupancy cap six; adjacency is still person addition/removal (implementation of the simulation uses equal sizes only, not a public-size replacement privacy claim). 32 or 256 institutions; 64 replicates; two public radii 2.5 sqrt(T) and 4 sqrt(T). Centered covariate has fixed expected squared energy T, with variation across eigenvectors of centered AR covariance: flat, low residual variance direction emphasized (12:1 variance weight), or high variance direction emphasized. Between covariate is independent standard normal constant in time. Fixed coefficients (.2,.6,-.4). Seeds 41000+j for train, 51000+j noise, 61000+j for independently generated test institutions. Common draws across bounds, covariance weighting and privacy budgets; within/between releases share independent block draws. No private hyperparameter selection. 36 configuration rows, 64 replicates, five methods (11,520 private fits); not independent across configurations.

Compared full OLS, full known-shape GLS (parent triangle sensitivity radius 12.21156 R²), split OLS, split within covariance weighting with 25% shrinkage from identity, and split within GLS. Last three share a marginal between-person OLS estimate. The split uses contraction-normalized W, orthogonal temporal energy and the joint R² sensitivity from SHRINKAGE.md; full known-shape GLS uses actual true covariance, not the tighter conditional bound in this experiment. Noiseless raw and clipped versions of each fit are also run. All releases use the same ideal total rho and public eigenvalue floor 2 times entry-coordinate Gaussian SD. The target is generating fixed slopes. Test loss is the fixed-effect conditional mean prediction on raw covariates from independent new institutions (including intercept error), not realized noisy outcome prediction nor BLUP. Sampling RMSE is raw nonprivate error, clipping shift is paired clipped minus raw, privacy/reconstruction shift is paired noisy minus clipped; these are norms of differences, not additive risk components, since cross terms need not vanish. No anchor approximation evaluated here.

## Results

Slope RMSE (two slopes) at 256 institutions, rho=.1, radius 4 sqrt(T):

| Design spectrum | OLS | Full GLS | Split OLS | Split 25% GLS | Split GLS |
|---|---:|---:|---:|---:|---:|
| Flat | .0527 | .5617 | .0451 | .0456 | .0543 |
| Low residual variance | .0523 | .5623 | .0450 | .0452 | .0470 |
| High residual variance | .0540 | .5632 | .0462 | .0483 | .0888 |

Held-out fixed mean prediction RMSE, same settings:

| Design spectrum | OLS | Full GLS | Split OLS | Split 25% GLS | Split GLS |
|---|---:|---:|---:|---:|---:|
| Flat | .0717 | .6909 | .0671 | .0675 | .0737 |
| Low | .0714 | .6923 | .0670 | .0672 | .0684 |
| High | .0727 | .6897 | .0679 | .0694 | .1018 |

The full known-shape GLS loses all 36 configurations under the conservative calibration and floor. Split GLS is much more competitive but loses to split OLS most conspicuously when covariates concentrate in the high residual variance directions: normalizing the precision to norm one downweights the signal Gram relative to a fixed noise scale. At 32 institutions, radius 4 sqrt(T), high alignment, rho=1, split GLS vs split OLS slope RMSE .2474 vs .1301, even though their raw nonprivate RMSEs .0958 vs .0971 are similar. The nonprivate overall slope risk is dominated by between-person uncertainty in this design, so this experiment is not a strong test of efficiency improvements to the within slope alone. Report component-specific losses in the next study. For flat alignment at 256 institutions and rho=.1, radius 4 sqrt(T), split OLS minus pooled OLS paired MSE difference -.00075 (SE .00034); exploratory, no multiple testing correction.

Clipping can dominate privacy. Flat alignment, 256 institutions, OLS:

| Radius / sqrt(T) | Clip fraction | Raw slope RMSE | Clipped slope RMSE | Clipping shift RMS | Private slope RMSE rho=1 | Privacy+repair shift RMS |
|---|---:|---:|---:|---:|---:|---:|
| 2.5 | .289 | .0355 | .0970 | .0909 | .0976 | .0048 |
| 4 | .015 | .0355 | .0373 | .0108 | .0399 | .0107 |

Larger radius has higher Gaussian perturbation but substantially better total error in this setting. At 32 institutions, rho=.1, the smaller radius is better (OLS .1828 vs .3280). A universal contribution radius chosen solely from noise scale is inappropriate; selection must be public or privately accounted. No claim about optimal radius.

## A workload-specific direction

For a scalar centered regression with independent exogenous design covariance C and residual covariance R, public weighting W commuting with both in a shared eigenbasis, a large-sample ratio approximation yields slope sampling variance sum_j w_j² C_j R_j / [m (sum_j w_j C_j)²]. First-order isometric Gram noise adds a term proportional to (1/2 + beta²) R_bound^4 / [2 rho m² (sum_j w_j C_j)²] when a full 2x2 Gram is released, with max_j w_j=1 and no active floor. This explains why downweighting high-variance covariate directions can be expensive even when statistically optimal without privacy. This approximation assumes unclipped independent trajectories in the centered subspace and fixed public weights; it is not a privacy or utility theorem for clipped data, a data-dependent optimizer, or the full model. Derive and test component-specific optimal weights on public training scenarios next; avoid selecting by the private evaluation outcomes.

Remaining: rerun original checkpoint scripts with corrected helper and publish replacement tables; external software ML/REML cross-check, anchor+ramp comparison, coverage, real datasets, misspecification. No changes outside branch and no PRs/issues.
