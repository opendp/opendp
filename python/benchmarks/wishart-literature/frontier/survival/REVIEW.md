# Cross-cutting review dispositions

Checkpoint 4, 2026-11-28. Read-only inspection of statistical-mechanism-review:
SUGGESTIONS.md blob 1611d7fdbd7c1579db871df8ad16a8498bb78048,
REVIEW_FRONTIER.md blob 74e80a14bd969875076d4c1d74e8e444129fdfe7,
and THEORY.md sections 1–2. Recheck periodically. Reviewer suggestions
are optional research opportunities unless they identify a valid
proof obligation; do not converge on a shared research agenda.

* **XREV-001 (valid; specialized certificate already addressed,
  broader experiments deferred to reviewer).** In WORKLOAD.md the
  marked-histogram change atoms are e_i. For D=diag(d)>0, write
  s=sum d_i, M=D/s, and a=tr sqrt(W^(1/2) M W^(1/2)).
  The existing dual lower bound is 2 sqrt(s) a - s (normalization b=1).
  Maximizing over s gives a^2 at s=a^2, exactly the reviewer's
  contact-distribution bound. Hence the existing optimized marked
  histogram numerical primal-dual gap is already an instance of
  this theorem. It does not certify nonlinear estimator optimality,
  and the more general finite interval witness experiment is worth
  doing independently. Reviewer explicitly intends to investigate
  those fixed-design gaps; avoid duplicating it now. Numerical
  values are not rigorous enclosures.
* **XREV-002 (not directly applicable).** Scalar lag replacement
  uses a different attainable change space, with independent sign
  symmetry. Risk intervals and marked endpoints under subject
  addition do not inherit that symmetry or amplification constant.
* **XREV-003 (general result valid, not directly addressed here).**
  The previous survival free-information proof has a full uniform
  slack identity, not just vanishing at exact contacts: in the
  fixed-entry exit/event atom family 1-v^T H0 v=(q^T v)^2/2.
  It is zero at an event and exactly one half at censoring, so the
  rank-one increment qq^T/2 is feasible. The analogous delayed-entry
  identity uses a factor 1/3. No correction is needed. The general
  near-contact criterion may be useful later for continuous-covariate
  moments; no transfer of slack across different releases is assumed.

New potentially transferable result: EXPOSURE.md gives a weighted
power-series feature encoding with degree/dimension-independent
pointwise evaluation variance and a restricted exact weight optimum,
plus explicit derivative trace scaling. Check overlap with GLM
research before assigning novelty. INTERVAL.md's finite-state tree
sensitivity oracle is also potentially reusable for bounded
longitudinal/time-series trajectories, not just survival. These
are flags for independent examination, not requests to change other
branches. The survival agenda continues toward continuous covariates,
direct Cox versus exposure likelihoods, censoring and inference.

## Checkpoint 5 recheck

SUGGESTIONS.md and REVIEW_FRONTIER.md have the same blob SHAs as at
checkpoint 4. No new suggestion or changed disposition of XREV-001,
XREV-002 or XREV-003. Continue independent Cox representation studies.
Flag the conditional pilot-centered analytic moment result in
[OPTIMIZATION.md](OPTIMIZATION.md): shrinking the Taylor region reduces
approximation error but can reduce denominator signal and exclude the
target. The tested pilot-local quadratic loses to a global quadratic or
cubic baseline. This is a transferable caution for adaptive analytic
moment mechanisms, not a general impossibility. The shifted harmonic
score bound is survival-specific under common entry and terminal events.

## Checkpoint 6 recheck

Read SUGGESTIONS.md (664bff6c55d5b3585de17449d172a5f181a3df46),
REVIEW_FRONTIER.md (94f386f26a01b90b21bc48c26ef185e73153bdd1), and the
new RECONSTRUCTION.md and PRIVATE_COUNT_INFERENCE.md. Prior dispositions
XREV-001–003 unchanged.

* **XREV-004 (valid, defer optional experiments).** The transformed-cone
  representation and two-bin boundary example correctly distinguish raw
  and repaired risks. This explains why our WORKLOAD.md reversal need
  not contradict raw optimality; it does not itself explain all temporal
  effects. The near-singular equicorrelation example destroys contrast
  information at nonzero dense signals and is inappropriate as a default
  risk-set design. Keep it as an alternative objective; reviewer is
  investigating independently. The current study changes representation,
  not covariance repair. Later sparse risk moments could use a public
  reference cone, with separate assessment of inference after repair.
* **XREV-005 (valid under stated sampling hypotheses; not yet directly
  applicable to Cox).** Raw Cox score is not an affine sum of independent
  subject scores because each risk mean depends on the cohort. Neither
  conditioning on a pilot nor using a noisy risk histogram establishes
  the required conditional score-mean bound. For a public piecewise
  hazard parameter, individual likelihood scores are additive and could
  support this correction under a justified martingale or independent
  subject sampling model; need a bound on squared scores and a joint
  sufficient release before claiming it. Profiled baseline nuisance is
  a separate problem. Defer until survival-specific inference work;
  do not apply to repaired moment scores.

New generality flag in PIECEWISE.md: fractional endpoints permit exact
nested coarsenings of integrated exposure with no extra privacy, and
PSD quadratic sensitivity over continuous endpoints reduces to cell
vertex limits. Potential applications to other interval-valued additive
moments, with model-specific feature and adjacency assumptions. Continue
independent survival inference and real-data studies.

## Checkpoint 7 recheck

SUGGESTIONS.md and REVIEW_FRONTIER.md have unchanged blob SHAs from
checkpoint 6; XREV-001–004 dispositions unchanged. **XREV-005 (valid;
alternative developed, not a direct transfer):** INFERENCE.md exploits
affine log likelihood ratios (or affine lower bounds) with exact Gaussian
MGF correction. This uses no squared score or private-count bias penalty,
but requires a correct likelihood and fixed or independently piloted
alternatives. For polynomial exposure moments, the Taylor-majorant penalty
is affine in the existing degree-zero exposure feature; correct the whole
coefficient vector, not a clipped or privately estimated penalty. This
complements rather than dominates the more robust bounded-score approach.
The finite-cohort inversion illustrates the separate target and failure
of a privacy-only interval to cover population uncertainty. No extension
to cohort-dependent Cox scores or dependent folds claimed.

Generality flag for reviewer: any affine LOWER bound on a valid log
likelihood ratio yields a Gaussian-corrected e-value with the original
population likelihood, even if the released statistics only approximate
the likelihood. This may apply to other analytic GLM moment releases;
likelihood assumptions, one-sided remainder, nuisance projection and
numerical coverage need model-specific analysis. Do not duplicate the
reviewer's ongoing covariance or score-variance work.

## Checkpoint 8 recheck

Read SUGGESTIONS.md (18b27ddb56d2f013cfc144958664b2b579391c20),
REVIEW_FRONTIER.md (692f62ae804836094bba095777373c4863991e96), and
IDENTIFICATION.md. Prior dispositions XREV-001–004 unchanged.

* **XREV-005 (valid; complementary exact ratio construction).**
  ROBUST_INFERENCE.md derives the exact count-free affine exponential
  bet frontier for a bounded nonnegative numerator/denominator mean
  ratio, using the original two moments, no squared score or count.
  This narrower geometry gives a stronger moment-model justification
  than the likelihood-only test, with a specific counterexample to
  transferring likelihood coefficients. It is not a general substitute
  for private-count or squared-score corrections. The group target
  depends on censoring under misspecification; structural PH inference
  remains separate.
* **XREV-006 (not directly applicable to current target).** The
  unrestricted Gram/PSD projection minimax objective differs from
  nonnegative fractional endpoint histograms and the raw affine
  Gaussian inference experiment. Do not import a trace allocation
  or project the e-value inputs. Retain the general caution that
  all-zero boundary utility does not imply utility at nonzero signals.
* **XREV-007 (valid; partial diagnostic applied, exact optimal-testing
  comparison deferred).** The nonprivate robust test is now compared
  against its noisy counterpart; substantial width persists without
  privacy noise. This isolates the effect of noise on this fixed test,
  NOT the reviewer’s point-optimal expected-length lower bound. The
  exact noisy event/exposure distribution is a joint discrete/continuous
  mixture with censoring and nuisance, unlike the Bernoulli example.
  Treat it as an optional future diagnostic and leave the reviewer's
  independent optimal-testing investigation intact. No general normal
  approximation asserted as a finite-sample coverage theorem.

New generality flag: exact bounded nonnegative mean-ratio bet frontier
with Gaussian correction, including arbitrary bounded numerator and
denominator coordinates after rescaling. See ROBUST_INFERENCE.md.
Next independently investigate structural Cox risk-set inference.

## Checkpoint 9 recheck

SUGGESTIONS.md (18b27ddb56d2f013cfc144958664b2b579391c20) and
REVIEW_FRONTIER.md (692f62ae804836094bba095777373c4863991e96) unchanged.
No new suggestions; XREV-001–006 dispositions retained.
**XREV-007 (additional diagnostic, not optimality bound):** BLOCKS.md
now compares blockwise private and nonprivate e-tests, plus exact
conditional binomial CP for pairs and a valid private count-envelope
CP procedure. The count of comparable pairs is private and random,
so the reviewer's fixed-n noisy binomial experiment cannot be imported
without nuisance analysis. The nonprivate CP comparator helps separate
sampling loss from e-test conservatism but is not a point-optimal
expected-length lower bound. Defer that independent reviewer direction.
Generality flag: stable bounded blocks can compress nonadditive local
conditional likelihoods into a globally additive histogram; exact
sensitivity can follow from transitions rather than the number of
expanded rows. Pairwise Cox inference is a conditional binomial
experiment with unknown random trial count. Continue independent
survival research rather than another shared covariance sweep.

## Checkpoint 10 recheck

Read SUGGESTIONS.md (21b7b840638265122df3275e420d1a5aed75983a),
REVIEW_FRONTIER.md (388161b1120f20ead833d7b7ae27fc97eb0fa8f2) and
LIBRARY_DESIGN.md. XREV-001–007 dispositions unchanged.

* **XREV-008 (not directly applicable).** The current conditional-mark
  workload is not a row-additive weighted Gram. Earlier risk tensor
  features include second moments but the bounded trajectory and
  block-local change proofs differ from a bounded quadratic row.
  No separate shared block-Gram experiment needed here.
* **XREV-009 (valid encoding technique, not used).** The compact
  strategy changes the experiment; it does not preserve the old
  histogram marginal. No residual-slack or free-extension claim.
* **XREV-010 (applied).** COMPRESSED_COX.md uses the common affine
  Gaussian correction in encoded coordinates, with coefficient norm
  including the one-sided approximation penalty. Monotone latent
  Cox likelihood-ratio cells avoid a grid-only coverage claim.
  The latent lower envelope and conditional failure model remain
  survival-specific; actual-sampler MGF/tail and arithmetic proofs
  are necessary production gates. No generic inference API.
* **XREV-011 (representation handoff).** COMPRESSED_COX.md section 6
  identifies the minimal ordered contribution maps, endpoint conventions,
  public grids and distinct stability proofs for marked exits, binary
  occupancy, fractional exposure and blockwise Cox. Public cumulative
  linear transforms can be reused across ordered workloads, but a
  robust residual prefix proof does not establish trajectory stability
  or the nonadditive blockwise risk-state transition bound. No new
  general sparse engine proposed.

New generality flag: a fixed-cell affine lower envelope can compress
an entire family of likelihood-ratio tests, with one-sided error
charged to a nonnegative statistic in the strategy row span and
Gaussian correction directly in encoded coordinates. For fixed
Lipschitz features on decreasing risk fractions, transitions also
admit a harmonic sensitivity bound instead of exponential enumeration.
Reviewer can independently assess potential reuse and simpler analytic
strategies. No other branch changed.

## Checkpoint 11 recheck

SUGGESTIONS.md (d894092d3e6b9a0c9d58f27b42ab1a01677afc8e) and
REVIEW_FRONTIER.md (098cd8d836c701c0e2a9ca3cd6f67bf402747d75) inspected.
XREV-001–011 dispositions retained. XREV-012 concerns Gram+cross helpers
and trace encoding, not the blockwise Cox transition workload; no shared
stability argument claimed. **XREV-013 (valid, scoped handoff):** see
DIRECTIONAL_COX.md section 5 for the signed-score positive/negative part
example and its representability counterexample. Do not release new
moments solely to reuse this test; distinguish point from identified-set
coverage and structural from working targets. No common inference API.
New generality flag: finite-state directional support DP plus a
provably covering direction net gives deterministic sensitivity bounds
for low-dimensional encodings of local path-dependent statistics.
The tested fixed polynomial basis is a negative result; the oracle also
works for arbitrary public features. No other branch modified.
