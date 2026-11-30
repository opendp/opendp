# Fourier and product-moment algebra: initial checkpoint

2026-11-30. Research only, ideal Gaussian arithmetic. Branch from structured-gaussian-model-algebra. No production API or privacy certification.

## Coordination and prior work

Inspected ASSIGNMENTS (twelfth substantive review, TASK-012/013 active, neither assigned here), CONNECTIONS through ALG-058, SUGGESTIONS through XREV-035, PILOT_GEOMETRY and TARGETED_INFORMATION; reviewed DESiGN_FRONTIER, gaussian-information-extensions README, structured-sparse CONTRASTS, GLM EXTENSION_FIT and the three longitudinal READMEs. The categorical contrast branch already establishes permutation/sign symmetry and sharp replacement calibration for categorical main effects with bounded response. Do not duplicate or claim novelty for this. ALG-058 handles repeated scalar/vector/traceless copies in index-weighted moments. The phase pilot result establishes common-shift immunity but not heterogeneous residual immunity. The targeted-information scalar contact certificate gives an appropriate comparator for selected linear contrasts.

Literature starting points (theorem-level verification remains outstanding):
- Barak et al. 2007, https://www.boazbarak.org/Papers/privacy.pdf : Fourier coefficients for consistent marginal release.
- Lebeda, Nikolov, Tang, https://arxiv.org/abs/2512.21499 : weighted Fourier factorization for marginals/product workloads; do not assume their objective is regression risk.
- Ferrando and Sheldon, https://arxiv.org/abs/2405.15002 : data-dependent sufficient-statistic perturbation via private marginals, a competing pipeline.
- Nikolov and Tang, https://arxiv.org/abs/2301.13850 : general Gaussian mean-estimation mechanisms; not a new general optimality theorem.
Reviewed staging opendp-models README and latest commit file list (5aece5a); source-level comparison still outstanding.

## 1. Exact binary quotient

Let chi_A(z)=product_{j in A} z_j for z in {-1,1}^d. For feature dictionary F of subsets and binary response coordinate r not in features, G_AB=m_(A symmetric difference B), h_A=m_(A symmetric difference {r}), where m_S=sum_i chi_S(z_i). Count and response square coincide. Deduplicate requested subsets, retain count if private. The selected Walsh statistics are linearly independent as functions on the full cube by orthogonality; this is a minimal linear workload on that domain, not a lower bound on nonlinear statistics. The Gram decoder is linear, but fitting is nonlinear. Arbitrary categorical levels use tensor contrast functions, not necessarily real scalar characters; see structured-sparse CONTRASTS.

For any SPD precision P, ideal Gaussian rho-zCDP requires delta'P delta<=2rho on the actual change set. Let a compact orthogonal group preserve that set and PSD quadratic loss W. Average P under conjugation. Constraints remain feasible and tr(W P^-1) cannot increase by convexity and invariance. Result lies in commutant, NOT necessarily diagonal: repeated irreducibles admit coupled multiplicity blocks; complex/quaternionic types require their appropriate real commutants. No symmetry reduction for a fixed loss not invariant under the group. Population invariance alone is insufficient. This argument also applies to covariance loss of a fixed decoder by W=D' L D.

For selected Walsh moments on full cube, every distinct character is a different real 1D representation under coordinatewise sign flips. Thus for diagonal W>0 an optimal precision is diagonal. Add/remove gives sum p_S<=2rho since all coordinates have square 1. Cauchy-Schwarz gives min sum w_S/p_S=(sum sqrt(w_S))^2/(2rho), attained by p_S proportional to sqrt(w_S). Zero weights require quotient or limiting infimum. Under replacement, sign changes indexed by h in cube give exact constraints 4 sum_{S:chi_S(h)=-1} p_S<=2rho for all h; count is public and removed. Do not use addition formula for replacement. This is a selected workload instance of standard symmetry/factorization arguments, not a novelty claim.

Local OLS derivative at population G=n I, h=n beta: d beta=(d h-d G beta)/n. Under sign-invariant public reference beta_j independent +/- b, expected squared coefficient loss is diagonal in selected no-intercept Walsh coordinates: count weight p*b^2, each predictor pair weight 2*b^2, response pair weight 1 (common 1/n^2 omitted). Conditional fixed beta may give off-diagonal loss. The averaged reference is explicit public modeling information, not a private fit. For uniform independent signs as test predictors, squared coefficient error equals exact integrated excess prediction error. This is a linearized optimality result, not a fitted risk guarantee.

## 2. Continuous and mixed-domain obstruction

On a full coordinate box [-1,1]^d, T_2(x)=2x^2-1 gives exact reconstruction and T_j T_k=(T_(j+k)+T_|j-k|)/2. Tensor products with Walsh characters preserve this finite multiplication algebra. For a selected dictionary with nonnegative diagonal precision p, squared add/remove radius <= sum p (attained at the all-ones corner if all selected factors are Chebyshev/Walsh). On a shared L2 ball this bound can be much worse than the actual one, and simultaneous attainment fails. Example: on unit ball, q=(x_i^2)_i has squared radius 1; t=(T_2(x_i))_i has squared radius d, attained at x=0. Releasing count and applying an equivalent invertible joint coordinate transform preserves achievable Gaussian risks exactly if covariance is pushed forward. Isotropic independent noise in the new basis can be much worse: no basis-only gain. If count is public, use centered differences for replacement, not this addition bound. With count private the joint map (1,x_i^2)->(1,T_2(x_i)) is invertible and correlated precision is essential. A symmetric group average under signs does not separate count and even Chebyshev coordinates, since all are trivial copies. This is the same scalar multiplicity phenomenon as trace/energy geometry.

Mixed binary z and numerical x in a shared unit ball: moments (chi_S(z) x) for S in F have exact weighted squared radius sum_S p_S when weights are scalar per vector block, assuming full product of cube and ball. Sign flips separate S; common rotations enforce scalar on each vector block if loss shares both symmetries. If include quadratic moments, vector/traceless/scalar split and repeated copies must be retained. Do not claim a product domain when z and x share a contribution budget. Exact product identity yields a useful dictionary, but the existing Gram geometry remains the benchmark. Continuous alternative moment representations need a different statistic or a restricted measurement family to improve an unrestricted linear Gaussian optimum.

## 3. Executed first experiment

Run node check_walsh.js. Executed the same JS function in a V8 isolate. Six independent uniform binary predictors, random public-reference signs of coefficients magnitude .1, binary outcome E[y|x]=x'beta. No intercept, private count under add/remove, one record per privacy unit, no clipping. Fixed n in generator but not public to mechanism; spectral floor .2*max(noisy count,1) shared across all estimators. 240 paired replicates per n,rho, seed 291134, coupled normal draws. Clean baseline uses the same spectral floor, not an oracle. No real-data experiment yet.

Mechanisms:
- Uniform selected: 22 coordinates (count and 21 pair products), var 22/(2rho).
- Marginal: full 29 coordinates (including seven singletons); sum squared error of all 21 pair tables gives weights (21/4,6/4 per singleton,1/4 per pair). Exact inversion uses each table cell=(m_empty+a m_i+b m_j+ab m_ij)/4. Optimize the diagonal precision, then discard singleton statistics for fit.
- Gram: joint seven-dimensional sign row has ||zz'||_F=7, svec Gaussian variance 49/(2rho); average seven diagonal copies to count variance 7/(2rho), off-diagonal variance 49/(4rho). Diagonal count fusion is equivalent to quotient. Feasible at matched rho.
- Target: exact selected weights above; no private reference estimation.
- All use Gaussian noise in ideal arithmetic, no production claims.

| n | rho | clean | selected | marginal | Gram | target | paired target-selected MSE SE |
|---:|---:|---:|---:|---:|---:|---:|---:|
|100|.1|.056073|.215976|.444460|.223510|.302964|.019851|
|100|1|.062360|.075332|.085515|.076121|.073398|.000625|
|100|10|.059074|.060009|.060757|.060031|.059844|.000195|
|500|.1|.011555|.014673|.017470|.014971|.013409|.000138|
|500|1|.011691|.011909|.012127|.011923|.011826|.000037|
|500|10|.011439|.011519|.011567|.011525|.011484|.000013|
|2000|.1|.002783|.002937|.003088|.002953|.002861|.000015|
|2000|1|.002805|.002830|.002850|.002833|.002817|.000005|
|2000|10|.002749|.002756|.002761|.002757|.002755|.000002|

Local privacy-only risk n=500 rho=.1: uniform .0027984, marginal .00539504, Gram .0030954, target .00139989. The exact 2x local improvement does not imply a 2x fitted improvement. At n=100 rho=.1 target actually loses substantially: the count and Gram coordinates become too noisy for reliable inversion. This is not a tuned staging comparison. The public design covariance I is part of the simulation model, but all four releases estimate the sample Gram; a strong additional comparator directly estimates cross-products using known population Gram if genuinely public. Do not infer universal superiority over specialized estimators.

## 4. Next research priorities

1. Read full cited papers and establish precise overlap, including whether selected weighted product workloads are already covered. No novelty claim yet.
2. Evaluate a robust public precision design including Gram conditioning or a public ridge/reference and a genuinely competitive staging-source baseline. Do not tune on private data. Compare direct known-design cross moments where appropriate; separate sample-conditional OLS from population regression.
3. Test mixed categorical/numerical and higher-order interaction dictionaries; exploit exact tensor identities and actual shared-ball geometry, not blanket coordinate bounds.
4. Compare bounded nonlinear moment regression only with explicit identification: e.g. Gaussian conditional y|x, E[sin(t(y-x'beta))|x]=0, with bounded x instruments. For arbitrary beta residual evaluation is not a finite fixed moment workload unless approximation or finite reference is specified. Investigate finite public frequency dictionary, attenuation and phase ambiguity; pilot accounting and heterogeneous mean errors essential.
5. Stop optimizing fixed representations at certified 1.05 gap for linear loss; nonlinear fit remains distinct. Do not duplicate TASK-012/013 or sibling categorical/longitudinal work.

No changes outside this branch, no PRs/issues, no production code.
