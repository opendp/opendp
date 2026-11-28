# Survival and event-history moments

Checkpoint: 2026-11-28. Research only; no public API or certified numerical mechanism. Parent: wishart-literature-benchmarks at f8f11a21. Related sibling: time-series-moment-benchmarks, especially its distinction between event and trajectory privacy. Unlike replacing a time-series point (which can modify cross-products with neighbors), a subject's risk history is additive if the calendar and per-subject preprocessing are fixed.

## Resume here

**Checkpoint 11:** [DIRECTIONAL_COX.md](DIRECTIONAL_COX.md) derives an
exact directional transition DP and deterministic norm bracket, polynomial
in block capacity at fixed rank. A 384-cohort study extends calibration
to larger blocks; fixed polynomial features lose to the public SVD basis.
The calibration oracle, rather than that analytic basis, is the main result.

**Checkpoint 10:** [COMPRESSED_COX.md](COMPRESSED_COX.md) gives exact
functional compression, a public low-rank one-sided likelihood envelope,
and exhaustive attainable-change calibration. Five coordinates replace
56 at k=8 and reduce mean private confidence width by 27.4% in a
768-cohort screening experiment. A fixed Lipschitz-feature harmonic bound
suggests a scalable alternative to offline enumeration.

**Checkpoint 9:** [BLOCKS.md](BLOCKS.md) establishes baseline-independent
structural Cox e-tests using stable public subject blocks, exact squared
addition sensitivity 2k-3, and an honest conditional-binomial pair
comparator. In 1,536 cohorts, larger blocks retain more informative events
but usually widen private intervals under iid risk-state noise. The
stable-slot assumption and binary covariates are substantive restrictions.

**Checkpoint 8:** [ROBUST_INFERENCE.md](ROBUST_INFERENCE.md) proves the
exact count-free affine exponential bet frontier for bounded nonnegative
mean ratios and uses the existing exposure release for finite-sample
working-target inference without a specified likelihood. A 6,144-cohort
comparison separates working and structural hazard-ratio coverage; robust
hulls are wide, and misspecification still prevents structural inference.

**Checkpoint 7:** [INFERENCE.md](INFERENCE.md) establishes Gaussian-corrected
likelihood-ratio e-tests, exact continuous-cell nuisance projection for binary
exponential PH, a separate finite-cohort score inversion, and a conservative
polynomial likelihood-difference extension. Population coverage is rigorous
under correct specification but intervals are wide; misspecification can
collapse coverage. 6,144 synthetic cohorts.

**Checkpoint 6:** [PIECEWISE.md](PIECEWISE.md) derives exact fractional
endpoint exposure encoding and nested-grid coarsening, with a synthetic
and first public heart-transplant cohort comparison. Coarse piecewise
exposure bridges rigid exponential and fine Cox fits, but small-cohort
errors remain large. Includes a counterexample to mesh-only convergence
of the profiled exposure score to Cox. Next investigate inference.

**Checkpoint 5:** [OPTIMIZATION.md](OPTIMIZATION.md) compares multivariate
Cox global quadratic/cubic moments, private pilot localization and direct
score perturbation. Global low-degree moments remain the strongest simple
reference in this screening study. A sharper conditional harmonic bound
supports the direct comparator; localization loses under the tested pilot.

**Checkpoint 4:** [EXPOSURE.md](EXPOSURE.md) develops factorial-weighted
continuous-covariate risk moments and compares grid-free exposure
likelihoods against binned Cox. [REVIEW.md](REVIEW.md) records dispositions
of cross-cutting suggestions and identifies results for independent review.
The research direction remains survival-specific.

**Checkpoint 3:** [INTERVAL.md](INTERVAL.md) extends the analysis to private
entry and recurrent disjoint episodes. A finite-state dynamic program gives
exact dyadic tree sensitivity, and signed difference-tree GLS improves
binned Cox score-root error under both tested subject-level episode caps.
This is a restricted recurrence model, not a general recurrent-event API.

**Checkpoint 2:** [WORKLOAD.md](WORKLOAD.md) establishes a new empirical
baseline: equal-depth marked tree with covariance-aware nonnegative GLS.
The initial clipping-only comparison below is retained as a historical
checkpoint, not the current mechanism ranking. The dense public linear
workload optimizer has a numerical dual certificate but loses downstream.

Start with the marked exit histogram, not the expanded person-period table. For fixed entry and constant covariates this is an exact representation of the *binned* risk-set experiment. A covariance-dominating joint encoding and a saturation certificate are available below, but the simpler marked histogram is already a strong baseline. Next optimize the time workload against that baseline with a reconstruction that accounts for covariance, compare direct private Cox optimization and continuous exposure likelihoods, and validate on public cohorts.

## Literature map

* [Gondara & Wang (2020), Differentially Private Survival Function Estimation](https://proceedings.mlr.press/v126/gondara20a.html): Kaplan–Meier, Nelson–Aalen, competing-risk incidence and private confidence intervals/test statistics.
* [Protecting patient privacy in survival analyses (2019/2020)](https://doi.org/10.1093/jamia/ocz195): private partitioning and Kaplan–Meier, reconstruction attacks; compare fixed-grid alternatives.
* [Hung & Yu, Optimal Cox regression under federated differential privacy](https://arxiv.org/abs/2508.19640): dependent estimating equations, tree-based hazard estimation, minimax bounds, FDPCox. Central one-server case is an essential comparison.
* [Hung & Yu, Differentially private hypothesis testing in survival analysis](https://arxiv.org/abs/2605.16906): Cox partial-likelihood and score tests, calibration, finite-sample rates and lower bounds.
* [RiskSetDP (2026)](https://doi.org/10.1038/s41598-026-60269-4): session-level composition, thresholded curves, DP-SGD horizon models; compare at identical privacy units and budgets.
* [Mitigating Membership Inference in Deep Survival Analyses with Differential Privacy](https://pmc.ncbi.nlm.nih.gov/articles/PMC10751041/): DP training for neural survival models.
* [Li et al. (2015), The matrix mechanism](https://doi.org/10.1007/s00778-015-0398-x): linear workload strategies and correlated Gaussian reconstruction.

This is a scoped literature map from abstracts and accessible summaries, not a systematic review or novelty claim. Specific parametric and discrete hazard DP literature, and theorem-level comparisons to Hung & Yu, remain to be reviewed. Federated or encrypted computation alone is not DP.

## Evaluation checkpoint

Reproduce from this directory with Python, NumPy 2.3.5 and SciPy 1.17.0:

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python benchmark.py --repetitions 48

The generator writes results.json (full output regenerable; summary retained here). The script checks all histogram atom Mahalanobis constraints and the covariance dominance certificate numerically. Each of 24 configurations uses 48 independent synthetic datasets, 5 mechanisms plus nonprivate baseline. Fixed public grid on [0,2], T=16/64/128, n=256/2048, rho=.05/.5, independent exponential censor rate .25/2 and administrative censoring at 2. Binary covariate with equal population probabilities, exponential event rate 1 or 2, true log hazard ratio log(2). The *whole subject* is the protected unit under addition/removal, including the binary covariate; each subject occupies exactly one stratum and marked exit cell. The simulation n is not released or used in calibration.

All methods have the same ideal rho-zCDP guarantee. They release the same histogram experiment (invertible linear transforms) and apply the same nonnegative-cell clipping, then compute Kaplan–Meier, Nelson–Aalen and bounded [-4,4] binary Breslow Cox fit. Clipping is biased, especially with sparse grids, and is not an optimal covariance-aware reconstruction. Administrative censoring and events in the same bin are treated as at risk at its start. Binning causes ties and can bias the Cox fit. Naive nonprivate standard errors after clipping are not valid private intervals.

Median across configurations of ratios of 48-trial mean losses to risk-iid:

| Strategy | KM disagreement MSE | KM population MSE | NA disagreement MSE | log-HR disagreement MSE | log-HR population MSE |
|---|---:|---:|---:|---:|---:|
| Exit/event iid | .191 | .276 | .350 | .235 | .338 |
| Exit/event amplified | .098 | .184 | .212 | .159 | .261 |
| Marked histogram | .079 | .157 | .169 | .134 | .216 |
| Marked tree | .190 | .274 | .330 | .243 | .298 |

Amplified versus exit/event iid: median ratios .527, .586, .623, .607, .745 respectively; wins 24/24 on each metric in this run. This is not a universal downstream dominance guarantee. The equal-depth tree sacrifices leaf accuracy for cumulative counts, and clipping each noisy leaf can destroy the advantages of that covariance. Do not conclude that optimized hierarchical strategies cannot win. The marked histogram is the current simple baseline.

The full output records signed bias and actual observed event fractions as well. Privacy disagreement measures deviation from the nonprivate *binned* estimate; population loss includes sampling, binning and privacy. These are not an additive error decomposition. Continuous-time nonprivate Cox and coverage studies are still missing.

## Next experiments

1. Covariance-aware constrained estimation rather than clipping leaves. Optimize a public time strategy against the marked histogram for hazard/curve/score workloads; vary grid and censoring. Compare direct ratio/score mechanisms and Hung & Yu's tree strategy.
2. Public veteran, lung and SUPPORT2 cohorts (freeze public time horizon, covariate bounds and missing-data rule before fitting); include repeated-event synthetic trajectories, delayed entry and multiple causes. Separate event-level and user-level guarantees.
3. Compare direct Cox gradient perturbation, polynomial risk moments, piecewise exponential / discrete hazard regression with per-subject clipping. Vary covariate dimension, baseline shape, effect size, event incidence independent of censoring, observation durations. Compare continuous-time and binned estimands and distinguish approximation from noise.
4. Inference: evaluate simultaneous curve bands, hazard ratio intervals, coverage and width under independent/informative censoring and clustering. Account for privacy covariance and denominator/identification failure; no nominal coverage claimed here.

No private data or OpenDP bindings used. NumPy noise is not safe for deployment. All covariance claims are ideal real-arithmetic statements. No PR or public API changes.
