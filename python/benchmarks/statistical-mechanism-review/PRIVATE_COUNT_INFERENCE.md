# Gaussian-corrected score tests with private count and reusable fold releases

2026-11-28. Independent small extension of semiparametric-causal-benchmarks, 9bc3de85bd819d36f06ed428e8d27f8d42e3016c, frontier/semiparametric-causal/README.md sections 3 and 5 and SCORE_VARIANCE.md section 1. Related to time-series martingale and Wishart score studies. No new privacy mechanism or inference claim under arbitrary data-dependent sampling.

## 1. Include the count penalty in the same Gaussian correction

Conditional on an independent pilot, suppose the null satisfies |E[s_i | past,pilot]|<=b0 and |s_i|<=R, for a fixed/public or pilot-determined b0,R. Take 0<lambda<1/R, sign q in {-1,1}, c=(-log(1-lambda R)-lambda R)/R², k=log(1+lambda*b0). The deterministic inequality exp(q lambda s-c s²)<=1+q lambda s implies that exp(q lambda S_n-c Q_n-k n) is a nonnegative supermartingale in n, starting at one. For a fixed horizon or one finite stopping time with respect to the score filtration, its expectation is <=1 (optional stopping for nonnegative supermartingales via truncation and Fatou).

If (N,S,Q) can be reconstructed affinely from one Gaussian release, write their noisy counterparts as (Nt,St,Qt)=(N,S,Q)+eta, with known covariance Sigma conditional on pilot and realized data, and centered Gaussian noise generated after the evaluation data/stop are fixed. Let l=(-k,q lambda,-c). Then

    E = exp(l^T (Nt,St,Qt) - l^T Sigma l/2)

has null expectation <=1, by conditioning first on realized evaluation data and pilot, then applying the supermartingale bound. This removes the need for a public upper bound on N in the bias penalty. For iid data with independent random count it also follows simply by conditioning on N. For arbitrary selection of the evaluation sample, optional stopping does not justify the conditional score assumption; it must hold in the actual sampling model.

The whole exponent is one affine functional of the released statistic, so use its actual full covariance, including count-score and count-squared-score correlations. In the causal six-coordinate release the coefficient is q*lambda*vS-c*vT-k*vN, with vS,vT,vN as in SCORE_VARIANCE.md. No further privacy cost and no noisy-count clipping. If b0=0 the count term vanishes. Independent Gaussian noise is not required between the three reconstructed quantities. If the covariance/coefficients are selected using the same noisy evaluation data, the stated correction is not automatically valid. This is a fixed-output test, not an anytime guarantee for repeatedly released noisy scores.

## 2. Reusable folds without an extra score mechanism

Suppose public/data-independent disjoint user folds contain independent evaluation units, and each fold has an independently randomized Gaussian release of sufficient statistics. For fold j, fit its nuisance pilot using only the other folds' releases. If its score, squared score, and count are affine functionals of its own released sufficient statistics with coefficients determined by that complement pilot, the preceding corrected e-value is valid conditional on that pilot and the applicable sampling assumptions. This uses independence of the fold's raw data/noise from the complement, not joint independence of all fitted pilots. Each fold uses its own conditional covariance; do not use a pooled correction conditional on all pilots.

A fixed weighted average of these fold e-values remains an e-value despite dependence; thus a single parallel release of fold sufficient statistics can support finite-sample score inversion without a separate evaluation release, when the necessary score polynomials are represented and a valid nuisance-bias bound exists. For public mixtures of directions/bets, the same averaging argument applies. Pilot high-probability certificates require the extra failure allowance from the causal branch. There is no claim that sufficient-statistics reuse is more accurate than direct adaptive score evaluation, nor that the resulting confidence sets are informative. The reuse approach should remain an optional comparator.

For example, a bounded finite categorical AIPW histogram with per-category/arm count, sum Y and sum Y² permits exact affine reconstruction of both score moments because w-theta is affine in Y once the pilot and category/arm are fixed. For PLR scores w=(D-mhat)(Y-lhat-theta*(D-mhat)), squared scores similarly need conditional degree two in Y for binary D. A histogram for binary outcomes already has Y²=Y. For general continuous nuisance bases the required product basis may be large. Count- or score-dependent nonlinear repair of the evaluation release before applying the correction invalidates the simple Gaussian argument.

This is an optional analytical extension of an existing test, not a proposed unified inference API. No empirical coverage or numerical certification performed.
