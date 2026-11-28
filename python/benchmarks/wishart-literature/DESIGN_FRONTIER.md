# Private statistical mechanism design frontier

**Checkpoint: 2026-11-28.** This is the consolidated research record for
PCA, regression, Gaussian information design and private moment-condition
inference. The branch is research infrastructure, not a production API.

## Resume here

The general-purpose scalar regression and PCA implementations should remain
simple. The latest implementation-oriented checkpoint is the compact multivariate
Gaussian encoder, with a native adapter that passed integration checks and
both synthetic and observational validation. The general k-block addition
saturation certificate strengthens the earlier group-level mixed-effects
result. Group replacement has a covariance-dominating calibration, and unequal
sizes admit soft size classes with uniform likelihood interpolation bounds.
Fixed-membership row replacement now has exact joint sensitivity and
free raw-Gram information, with structured L0/L1/Linf class bounds.
Next derive multi-row and variable-size adjacency, pool the exact within
aggregate, and improve reconstruction. Identification-aware
inference remains a separate research track. Avoid repeating unconstrained weight sweeps unless the
workload, model family or sensitivity region has materially changed.

### Status and decisions

| Study | Conclusion | Status |
|---|---|---|
| Wishart literature, spectral floors, count fusion | Wishart difference competitive; sharper regression floor; fuse redundant scalar observations and omit dominated count allocations | Floor implemented; PCA fusion/count rule research candidates |
| Gaussian Pareto study | Fixed-size trace amplification and private-count deficit information exploit sensitivity slack; independent PCA scalar encoding is a good default | Trace/deficit and regression normalization implemented |
| Model-derived workloads | Balanced fixed-size regression weights can improve prediction but trade intercept accuracy; solver rescaling changes regularization | Candidate, not adopted |
| Correlated scalar inference | Complete quadratic moments and a three-dimensional information block; exact addition corner constraints | Prototype; no inference API |
| Intercept protection | Protecting intercept risk returns nearly to the strengthened baseline; count-preserving correlation trades a small amount of feature-energy accuracy for response-energy precision | Retain baseline; candidate for inference |
| Multivariate regression | Separate feature/response bounds permit complementary deficits and an energy contrast; saturated covariance-maximal baseline; rounded workload design improves on it in synthetic and small observational experiments | [Compact encoder and native adapter](frontier/multivariate-encoding/README.md); native integration passed ([audit CI](https://github.com/opendp/opendp-audit/actions/runs/46186947925)) |
| Fixed-size multivariate and score inference | Energy amplification without increased replacement bound; scalar OLS/IV score inversion yields finite-sample conservative confidence sets under stated assumptions | Analytical and simulated; numerical certification pending |
| Variance-adaptive IV | Free quadratic score moments under replacement, Gaussian-corrected self-normalized tests; useful but conservative | Completed research checkpoint; see [study](frontier/iv-adaptive/README.md) |
| Overidentified IV/GMM | Exact shared-instrument sensitivity; score variance alone fails to preserve identification; public nuisance bounds can improve projected sets | Prototype; see variance-adaptive successor |
| Balanced mixed effects | All nine energy corners saturated by a five-coordinate scalar information block, preserving joint Gram sensitivity; variance-component utility improved | [Group-level study](frontier/gaussian-mixed-effects/README.md); group addition/removal Pareto-maximal; [fixed-count replacement](frontier/gaussian-mixed-effects/REPLACEMENT.md) covariance-dominating |

## Reproduce

The original scripts and recorded JSON are retained verbatim, apart from
the layout deduplication described below. Python 3.13.5, NumPy 2.3.5,
SciPy 1.17.0, threadpoolctl 3.6.0 were available in the research environment.
Most studies use a single BLAS thread. Install these dependencies in a
separate environment. No private data or OpenDP native bindings are required for the simulations;
the native adapter requires compiled OpenDP. Experiments use idealized
numerical mechanisms, public workloads and fixed random seeds. The latest
observational check uses the public Palmer Penguins dataset (plotnine 0.15.3). Do not interpret the results as a
certified privacy mechanism, valid general-purpose inference API, or
uniform downstream risk guarantee.

Run commands from this directory (the original wishart-literature
benchmark directory), unless another working directory is specified.
The JSON files are saved experimental outputs, not tests that need to be
rerun on every change. Some contain Python JSON's NaN sentinel for
undefined metrics. Regeneration overwrites the corresponding local JSON;
do not silently replace archived results without updating the study record.

| Study | Scripts (run with Python) | Derivations / results |
|---|---|---|
| Wishart comparisons | `benchmark.py`, `summarize.py` | [README](README.md), [summary.json](summary.json); full raw trial output regenerable, not checked in |
| Wishart floor and weights | `wishart_floor.py`, `explore_weights.py` | [floor report](WISHART_FLOOR.md), [floor results](floor-results.json), [weights](weight-results.json) |
| PCA fusion and shared refinements | `shared_refinements.py`, `pca_fusion.py` | [shared results](shared-refinements-results.json), [fusion results](pca-fusion-results.json) |
| Moment strategy optimization | `optimize.py`, `validate_regression.py`, `count_allocation.py` | [report](MOMENT_OPTIMIZATION.md), [grid](optimization-results.json), [regression](regression-validation.json), [count](count-allocation-results.json) |
| Gaussian Pareto | in [frontier/gaussian-pareto](frontier/gaussian-pareto): `dominance.py`, `correlation.py`, `regression_coordinates.py` | [dominance](frontier/gaussian-pareto/dominance-results.json), [correlation](frontier/gaussian-pareto/correlation-results.json), [coordinates](frontier/gaussian-pareto/regression-coordinates-results.json) |
| Model-derived workloads | in [frontier/gaussian-model-workloads](frontier/gaussian-model-workloads): `study.py`, `validate.py`, `intercept.py` | [report](frontier/gaussian-model-workloads/README.md), [results](frontier/gaussian-model-workloads/results.json), [validation](frontier/gaussian-model-workloads/validation-results.json), [intercept](frontier/gaussian-model-workloads/intercept-results.json) |
| Consolidated Gaussian design | `correlated_regression.py`, `validate_correlated.py`; in [frontier/gaussian-moment-design](frontier/gaussian-moment-design): `check_encoding.py` | [report](GAUSSIAN_DESIGN.md), [optimized](correlated-results.json), [rounded](simple-results.json) |
| Intercept study | in [frontier/gaussian-moment-design](frontier/gaussian-moment-design): `intercept_study.py`, `count_preserving.py` with `PYTHONPATH=../..` | [report](frontier/gaussian-moment-design/INTERCEPT_STUDY.md), [results](frontier/gaussian-moment-design/intercept-study-results.json), [count-preserving](frontier/gaussian-moment-design/count-preserving-results.json) |
| Multivariate and inference | in [frontier/gaussian-regression-next](frontier/gaussian-regression-next): `inference.py`, `multivariate.py`, `validate_multivariate.py` with `PYTHONPATH=../..:../gaussian-moment-design` | [report](frontier/gaussian-regression-next/README.md), [inference](frontier/gaussian-regression-next/inference-results.json), [multivariate](frontier/gaussian-regression-next/multivariate-results.json), [validation](frontier/gaussian-regression-next/multivariate-validation.json) |
| Replacement and score tests | in [frontier/gaussian-replacement-inference](frontier/gaussian-replacement-inference): `replacement.py`, `score_inference.py`, `iv_score.py` with `PYTHONPATH=../..:../gaussian-regression-next` | [report](frontier/gaussian-replacement-inference/README.md), [replacement](frontier/gaussian-replacement-inference/replacement-results.json), [OLS score](frontier/gaussian-replacement-inference/score-results.json), [IV score](frontier/gaussian-replacement-inference/iv-results.json) |
| Overidentified IV/GMM | in [frontier/gaussian-iv-gmm](frontier/gaussian-iv-gmm): `iv.py`, `nuisance.py` | [report](frontier/gaussian-iv-gmm/README.md), [IV results](frontier/gaussian-iv-gmm/results.json), [nuisance results](frontier/gaussian-iv-gmm/nuisance-results.json) |
| Variance-adaptive IV | in [frontier/iv-adaptive](frontier/iv-adaptive): `adaptive.py --reps 250`, `pooled.py` | [report](frontier/iv-adaptive/README.md), [adaptive](frontier/iv-adaptive/adaptive-results.json), [pooled](frontier/iv-adaptive/pooled-results.json) |
| Balanced mixed effects | in [frontier/gaussian-mixed-effects](frontier/gaussian-mixed-effects): `study.py` | [report](frontier/gaussian-mixed-effects/README.md), [results](frontier/gaussian-mixed-effects/results.json) |
| Fixed-count mixed effects | in [frontier/gaussian-mixed-effects](frontier/gaussian-mixed-effects): `replacement.py` | [derivation](frontier/gaussian-mixed-effects/REPLACEMENT.md), [results](frontier/gaussian-mixed-effects/replacement-results.json) |
| Unequal-size mixed effects | in [frontier/gaussian-mixed-effects](frontier/gaussian-mixed-effects): `unequal.py` | [derivation](frontier/gaussian-mixed-effects/UNEQUAL.md), [results](frontier/gaussian-mixed-effects/unequal-results.json) |
| Fixed-membership row replacement | in [frontier/gaussian-mixed-effects](frontier/gaussian-mixed-effects): `row_replacement.py` | [exact sensitivity and contribution bounds](frontier/gaussian-mixed-effects/ROW_REPLACEMENT.md), [results](frontier/gaussian-mixed-effects/row-replacement-results.json) |
| Compact multivariate encoder | in [frontier/multivariate-encoding](frontier/multivariate-encoding): `study.py`, `public_data.py` with `PYTHONPATH=../gaussian-regression-next:../..`; `native.py` with compiled OpenDP | [report](frontier/multivariate-encoding/README.md), [synthetic](frontier/multivariate-encoding/results.json), [observational](frontier/multivariate-encoding/public-results.json) |

The local study archives duplicated some imported scripts. The Git tree
retains one canonical copy of identical blobs; use the PYTHONPATH above
instead of copying dependencies. [Archive manifest](frontier/archive-manifest.json)
maps every original file to its checked-in location and original Git blob SHA.
The previously generated full Wishart trial output (~6.6 MB) is intentionally
not retained; its summary and reproducible generator are retained.

## Mathematical foundation

- Separate moment representation from privacy noise geometry and final model loss.
- For Gaussian release of additive statistics, optimize the information
  matrix H subject to v^T H v <= 2 rho for every allowed change v.
  Preserve exact public statistics and remove algebraic redundancy.
- For independently bounded vector blocks and invariant quadratic moment
  queries, the addition sensitivity constraints reduce to corners of
  the squared block norms. Replacement requires a distinct argument;
  use exact low-dimensional geometry where available, otherwise certified
  bounds, not a sampled maximum.
- For a complete augmented Gram with k separately unit-bounded blocks,
  augment energy information by deficits at precision k+2 and all pairwise
  energy contrasts at precision one. All 2^k addition corners saturate
  squared sensitivity (k+1)^2 and span the query space, certifying covariance
  Pareto maximality. This is not a replacement sensitivity proof.
- Use the entire L0/L1/Linf sensitivity triple via weak majorization of
  the packed allocation, not loose products. Distinguish orthogonal,
  aligned, and overlapping release coordinates; nonlinear capped per-group
  sensitivity may invalidate packing. See [majorization note](frontier/gaussian-mixed-effects/MAJORIZATION.md).
- Maximize information in PSD order before optimizing workload risk.
  Covariance dominance is an experiment-level property, not a promise that
  an unchanged nonlinear reconstruction improves every loss.
- Model-derived local quadratic risk is tr(W H^-1). Minimax regret and
  non-degradation constraints can guide offline design. Local loss bounds
  do not ensure finite-sample performance. Preserve intercept/identification
  accuracy where it is essential. Favor simple analytical calibrations over
  a production optimizer.
- Point estimation, score-test coverage, interval width and identification
  are separate objectives. Under justified deterministic sampling
  covariance proxies, score inversion accounts for Gaussian privacy noise
  without requiring a private inverse. Weak identification can give
  unbounded or disconnected sets. No inference guarantee under arbitrary
  clipping, heteroskedasticity or clustering has been established.

## Outstanding work (ordered)

1. **Multivariate Gaussian regression:** compact encoder, fixed/unknown-size
   covariance-dominating calibrations and actual Gram covariance floors
   are implemented in research; the rounded private-count candidate was
   compared against the strengthened baseline on synthetic and Palmer
   Penguins data. Native adapter passed compiled OpenDP CI (run 46186947925); settle
   multioutput domain/API, validate larger independent datasets, and derive
   fixed-count workload-optimized sensitivity separately. Keep the existing
   scalar regression PR independently reviewable.
2. **Balanced mixed effects:** the group-addition Pareto-maximal calibration
   is established and simulated. Fixed-count group replacement now has a
   covariance-dominating four-scalar information block at exact squared
   sensitivity 18 for d>=2. Unequal group sizes now have a five-knot soft
   class approximation preserving the exact weighted within aggregate and
   uniform bounds on between weights/log determinants, with 48-configuration
   validation. Next encode the pooled within matrix directly, improve
   profile likelihood/REML reconstruction. Fixed-membership row replacement
   now has exact joint sensitivity and a covariance-dominating raw-Gram
   enhancement; L0/L1/Linf aggregation bounds distinguish aligned changes
   within a class from orthogonal class coordinates. [Full-triple majorization](frontier/gaussian-mixed-effects/MAJORIZATION.md) gives exact linear
   count envelopes, weighted variants, and a vertex reduction for soft classes.
   Derive multi-row and
   variable-size adjacency separately. Random slopes remain future work.
3. **IV/GMM sampling calibration:** variance-adaptive e-tests remove the
   known-proxy assumption for the public fixed-membership experiment, but
   remain conservative. Check arbitrary instrument orientations, realistic
   robust sampling assumptions and exact or conservative continuous nuisance
   projections. Compare identification-aware precision constraints.
4. **Inference API:** determine estimand under clipping, sampling assumptions,
   and numerical safeguards. Verify delta and score-set calibration under
   regularization/weak identification. Model-based inference is distinct
   from robust and cluster-robust inference.
5. **Generalization:** exploit saturated contribution geometry before
   adding workload optimization. Only factor reusable optimizer/separation
   oracle abstractions when they demonstrably reduce duplication. Exact
   sensitivity certification and production numerical review are required.

## Production reference

At this checkpoint the shared moment / PCA / regression / certified-Wishart
branches are respectively b5ca3eb, 54b8f83, bba9961, 20c4aa0 (check their
current heads before making further changes). The research branch is based
on certified-Wishart. The fixed-size trace and private-count deficit
refinements and dimensionless regression are already in the production
PR stack. No new inference or multivariate constructor is present there.
For future work keep PRs independently reviewable, one continually amended
development commit before human review and one new amended commit after
each human review. Do not open/undraft or edit PRs, open issues or reply
to comments in opendp/opendp. In opendp-audit work directly on main;
only report unreported/unfixed substantive issues. No slash in branch
names, issue-number prefix where relevant. Tests must be substantive,
nonduplicative and must not use subprocess.run. Prefer non-deprecated
APIs and minimal implementation complexity.

## Event-private time-series moments (2026-11-28)

[Toeplitz lag moments](frontier/time-series-moments/README.md) derive sharp event-level Frobenius sensitivity and free energy amplification. [AR(1) adaptive inference](frontier/time-series-moments/adaptive/README.md), [higher-order coordinate scores](frontier/time-series-moments/coordinate-scores/README.md) and [compact score corrections](frontier/time-series-moments/compact-scores/README.md) derive analytical squared-score encodings without degrading complete-window Gram covariance. [Sharper inference](frontier/time-series-moments/sharper-inference/README.md) adds predictable Gram-only directional tests. [VAR and trajectory privacy](frontier/time-series-moments/var-trajectory/README.md) gives covariance-dominating vector-event and fixed-length trajectory-replacement calibrations with substantial block-energy MSE improvements but negligible prediction gains at a common floor. Predictable Gram-only e-tests extend to independent trajectories and substantially improve on public-range bounds in the scalar B=beta I submodel. Next: unequal trajectory lengths and correctly weighted proxies, variable group count, nuisance-parameter inference, general HAC, and numerical certification.

[Unequal-length trajectory inference](frontier/time-series-moments/unequal-trajectory/README.md) derives exact group-addition sensitivity for a normalized Gram, private count/trace-deficit information and a reciprocal-length contrast. The contrast reconstructs the correctly weighted predictable range proxy; it costs some Gram precision. In a synthetic VAR(1) submodel, it improves median hull widths when long trajectories dominate but can hurt short-series utility. The Gram-only upper proxy remains the default baseline; length must be known before score increments for the martingale argument. Next: general HAC and nuisance-parameter inference.

[HAC and cluster score covariance](frontier/time-series-moments/hac-cluster/README.md) derives a sharp PSD trace bound for Bartlett lag covariance, covariance-dominating trace precision under trajectory replacement, and a joint cluster mean/second-moment release with enhanced trace precision at the mean-only sensitivity. Simulations distinguish smoothing noise gains from truncation bias and show why cluster covariance is a useful bandwidth-free reference with independent trajectories. Approximate normal intervals can undercover; fitted regression, DP coefficient-noise propagation, single-series HAC and finite-sample inference remain open.

[Fitted cluster regression](frontier/time-series-moments/cluster-regression/README.md) exploits the exact disk of scalar regression Gram contributions and releases their second moments with no loss of mean accuracy. Joint one-shot inference reconstructs candidate-dependent cluster score moments, accounts for coefficient privacy noise in a diagnostic sandwich, and supports ideal finite-sample e-test inversion under independent mean-zero cluster scores. Simulations show near-nominal aggregate corrected Wald coverage (but some undercoverage) and conservative exact score sets; the joint fit improves on an equal-budget two-stage comparator. Multiple regressors, nuisance projection and single-series HAC remain open.

[Multivariate cluster score moments](frontier/time-series-moments/multivariate-cluster/README.md) establishes an orthogonal-projector obstruction to appending arbitrary free variance moments at the full Frobenius Gram sensitivity. An exact workload projection retains only O(d^3) second-moment coordinates and the trace, preserving the complete noisy coordinate-score law of the O(d^4) reference; direct row-block release is less accurate. A PSD Cauchy-Schwarz Gram-only proxy supplies a stronger finite-sample comparator. Joint d=2 grid experiments and fixed-alternative power tests through d=8 favor actual score-square releases in this synthetic family. General dense score directions, continuous nuisance projection and production certification remain open.

[Continuous cluster confidence projection](frontier/time-series-moments/cluster-projection/README.md) derives an iterated outer-box relaxation of a fixed Gaussian-corrected score e-mixture, using uniform quadratic penalty bounds, linear score strips and dual box-support certificates. It preserves simultaneous coverage in ideal arithmetic without a nuisance grid or extra privacy cost. A small 36-configuration pilot shows useful tightening at larger cluster counts through eight regressors; a larger sweep timed out. Further utility validation, numerical outward bounds and stronger relaxations remain open.
