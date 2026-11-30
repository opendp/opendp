# TASK-012 — source codec readiness across additional row domains

2026-11-30. TASK-012 remains active with validation sequentially gated on the varying-coefficients lead. TASK-001–011 completed; TASK-013 remains compression's independent assignment. No new utility benchmark or mathematical lead assignment assumed.

## Coordination

At start read ASSIGNMENTS.md blob 0185d7731e113d1803ca6b68ed6f76824de6d83a (twelfth review, second lead missed cycle; no transfer), CONNECTIONS.md a20c96cc590b68a973ba5f45343d72f5c37894b9, SUGGESTIONS.md a32164d8a0f690de73a9d30beb100263be80dead. Branch comparison and recheck confirm no TASK-012 candidate checkpoint published by lead. ALG-055/056 and ALG-058 adopted as optional fixed-index moment representations and sensitivity geometry, not a new task or universal GLM sufficiency result. ALG-057 acknowledges TASK-013 first checkpoint; preserve its lead's scope, no duplicate IV comparison. XREV-035 noted as reviewer-owned rational precision result: no new numerical prototype, no native claims or attempt to certify floating factors here. No automatic takeover of blocked assignment.

## Additional source-equation comparators

Uses the pinned source blobs in TASK_012_PREFLIGHT.md, especially _moments/gaussian.py 78e6164a7325b7053a8edd3078603d2c4b01c0b8 and _make_private_linear_regression.py 63ed874ba85c42d1b7f8d76ec0d8106ebc4415b4. Extend the earlier unknown-count, no-intercept equations only as readiness for possible lead fixtures. These are three different privacy/domain contracts; do not compare their squared radii as if the protected unit and workload were the same.

Let d be the feature dimension; let t be the unit trace direction of the normalized svec Gram. All weights below are squared precision weights in normalized units. Encode a physical vector v by A v, where A is the diagonal physical normalization/precision followed by the specified trace or trace/mass factor. For the actual row edit bound Delta, ideal encoded noise SD is Delta/sqrt(2 rho), and physical covariance is Delta²/(2 rho) A^-1 A^-T. This is a linear codec check, not a recommendation to implement dense matrices.

1. **Fixed-size unweighted ridge, no intercept.** Gram weight g=1, cross weight b=.5. Source _star and _row_diameter give squared replacement radius 2(g+b+b²/(4g))=3.125, one replacement equals two symmetric edits. Energy factor on trace has squared multiplier H=1+d(g+b)/g=1+1.5d. Full sphere contact with x'x'=.25 in normalized units (inner product of the two unit vectors), opposite unit targets. Physical Gram normalization R², cross RY. Trace factor leaves equal-energy contact unchanged. No extra public mass release.
2. **Fixed-size unweighted adaptive score/curvature, no intercept.** Source descriptor has weighted feature X, separate instrument feature Z, and scalar score y: independent bounded blocks at the calibration layer even if actual working transform couples them. Gram and cross weights both one; _row_diameter generic three-field bound squared 2+4=6; trace multiplier squared H=1+d (cross not incident to selected Gram field). For logistic use weighted-feature bound sqrt(.25)R_x, instrument R_x, score bound 1; Huber weighted-feature R_x, instrument R_x, score epsilon. Relaxed-domain contact orthogonal weighted features, equal maximal instruments and opposite maximal scores. **Not** a claim of tightness on actual logistic/Huber atoms. This distinction matters for a source-faithful baseline: substituting the two-field star radius 4.5 would artificially improve it. Initial local check mistakenly used star geometry and passed on a coupled test domain; corrected to source three-field geometry and independent instrument draws before committing or drawing conclusions.
3. **Unknown-size unweighted ridge with intercept.** With a=R² and k=a+1, weights (g,s,b,j,m)=((a/k)²,2a/k²,a/k,1/k,1/k²) for feature Gram, feature sum, cross, target sum, mass. Their sum is two (safe squared addition radius). On orthonormal trace and mass directions precision H=I+(g+s+b)vv', v=(sqrt(d/g),-1/sqrt(m)); use upper Cholesky factor as source. Hence trace and count noise correlated, and augmented Gram diagonal noise not iid. Recover exact augmented Gram and cross via inverse linear map, unpenalized intercept. Source spectral repair and summed penalty remain as in preflight; no weighted or fixed-size intercept codec validated here.

## Executed checks

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python comparator_codec.py. Executed in container, source blob f22e389d39a6e6370532f527b1210b028f08bb82. Seed 12012026. 27 cases across d=2,5,16 and (R,Y)=(.5,2),(1,1),(2,.7); adaptive test uses independent instrument radius 2R (appropriate ratio for logistic working domains, not actual labels/score coupling). 500 bounded rows per case: 250 disjoint replacements in each fixed case and 500 additions in intercept case, total 9000 adjacent changes. Round-trip inverse checks passed at 1e-10 absolute/relative. For each case 12,000 standard Gaussian draws and five public linear contrasts, whitened empirical covariance agrees with identity to max entry discrepancy below .05. Two analytic relaxed-domain contacts passed to 1e-12. Results:

| Case | Maximum sampled change / safe radius | Maximum whitened covariance entry error |
|---|---:|---:|
| fixed ridge | .99464681 | .03232739 |
| fixed adaptive | .93164902 | .03979825 |
| variable intercept ridge | .99982969 | .03421130 |

Noiseless augmented intercept ridge solve (nine cases, alpha=4) matches sklearn Ridge(fit_intercept=True) to maximum absolute discrepancy 4.72e-15. No noisy estimator utility, sample-risk, pass-count comparison or native calibration executed. All checks use ideal real-algebra source equations evaluated in ordinary floating point; analytic source bounds not established by sampling. No certification of row transforms or actual finite-precision noise. Native package blocker from previous preflight remains, no attempted install in this iteration.

## Status

TASK-012 candidate dependency remains unsatisfied at end of iteration; no new candidate chosen, no competitor experiment run, no duplication of the lead or numerical reviewer. The verified source codecs remove a comparability blocker if lead selects a fixed-count or intercept fixture. Further preparatory codec expansion is not warranted before concrete candidate selection. No other branch, production code, PR or issue modified.
