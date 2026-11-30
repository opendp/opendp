# Orthogonal covariance modes: exact composition and pooled Gaussian precision

2026-11-30. Direct natural moment research, following ALG-074/075. Unknown nested variance components, fixed public finite set of balanced-within-institution shapes, whole-institution add/remove. Other agents paused. Exact bounded working likelihood; no nonlinear surrogate, production implementation or native privacy claim.

## 1. Nested Gaussian likelihood with unknown components

An institution contains k subgroups each with m observations, n=km. The publicly admitted shapes (m,k) can differ across institutions. Working Gaussian residual covariance is

    V = sigma² [I + a (I_k tensor 11'_m) + b 11'_n],
    a=tau²/sigma², b=gamma²/sigma².

Let P be the orthogonal projection onto subgroup-constant vectors, H the projection onto the institution-constant vector. H<=P and the three orthogonal projectors I-P, P-H, H sum to I. Their covariance eigenvalues in units sigma² are 1, 1+m a, 1+m a+n b; multiplicities n-k,k-1,1. For normalized augmented bounded rows Z=[X,y], let A_j=Z'P_j Z/n. Then

    G(a,b) = Z' (V/sigma²)^-1 Z
           = n [A_0 + A_1/(1+m a) + A_2/(1+m a+n b)].

The log determinant is n log sigma² + (k-1)log(1+m a)+log(1+m a+n b). This identity is exact for all coefficients and variance parameters in the domain. Clipping changes the working observations, not the identity; no assertion that the clipped observations have the raw Gaussian sampling law. The A_j are ordinary weighted Grams of subgroup-centered observations, centered subgroup means, and institution mean; no higher-order tensors. Independent institutions, exogenous design and shape assumed for the conditional working likelihood.

On the finite public set of shapes, pool residual scatter across all shapes, subgroup contrast scatter across shapes sharing m, and top-level scatter across shapes sharing (m,n). Retain private shape counts for logdet and total rows. Take M=max n, w_s=n_s/M. For a coefficient-function class l, pool C_l=sum_s w_s A_{s,j(l,s)}. Each class contains at most one mode per shape (merge projectors with equal eigenvalue functions within the shape first). Exact quadratic is M sum_l C_l/f_l(a,b). Retain distinct functions; neither number of covariance parameters nor common mean subspace alone guarantees compression. This generalizes size-pooled one-level regression.

## 2. A source-preserving calibration for any number of orthogonal modes

The useful generalization is not tied to this hierarchy. For any fixed public orthogonal projectors P_1,...,P_h summing to I on the actual independent unit's observation space, define normalized modal Grams A_j=Z'P_j Z/n. On separate normalized feature/response unit balls the block trace energies u_j=tr(A_j,xx), v_j=tr(A_j,yy) satisfy u,v>=0, sum u<=1, sum v<=1. Every A_j is PSD. Let D=d(d+1)/2 be augmented svec dimension, J the two orthonormal block-trace directions, Q an orthonormal complement. Encode the h complement blocks Q' svec A_j unchanged, and count plus 2h scalar trace axes by a Cholesky precision factor for I+R'R, where R applies the contrasts

    2c - sum_j(u_j+v_j),
    u_j-v_j for every j,
    sum_j(u_j-v_j).

Here c=1 for a single independent unit, and multiplication by sqrt(feature width) or sqrt(response width) converts normalized trace axes to raw traces. For h=2 this is exactly the trace/count precision in source _moments/_grouped.py (blob f31260c72a3bc2dd452e9a2356ceefe369e659e1). The joint encoded squared norm is bounded by

    1 + sum_j (u_j+v_j)^2
      + (2-sum_j(u_j+v_j))^2
      + sum_j (u_j-v_j)^2 + (sum_j(u_j-v_j))^2 <=5.

Proof: the expression is convex on the product of two unit simplices with zero as a vertex. At a vertex each field either has zero energy or all unit energy in a single mode. Both zero gives 1+4=5; one nonzero gives 1+1+1+1+1=5; both in the same mode gives 1+4=5; both in different modes gives 1+2+2=5. Thus <=5 independent of h, dimensions or public shape. This extends the *safe* balanced-source radius sqrt(5) to arbitrary orthogonal covariance modes. Not necessarily sharp on literal-intercept or constrained designs; no arbitrary correlated or nonorthogonal mode theorem. Whole independent unit add/remove, not one observation or one subgroup inside an institution. Releasing a different statistic, dropping a mode, or choosing it from private data requires an actual contract.

For a model known publicly to have only one random intercept, form the two distinct projectors before the encoding; the factor is the original source factor, and with one public size and original source decoder the ideal private experiment is unchanged. If an unknown variance happens to be zero in the generating law, the general three-mode release is not automatically the source two-mode experiment. Likewise ordinary regression should use its actual stronger selected workload, not inherit this bound just because the general model admits that limit.

## 3. Exact pooled complement geometry for general classes

Let one public shape s have positive modal eigenvalue functions f_{s,j}(theta). Assume after merging equal functions within shape, each key l appears at most once per shape. Let public positive weights a_{s,l} specify the exact pooled scatter for this key (n_s/M in section 1). More generally proportional eigenvalue functions can be made equal by a known positive coefficient adjustment. Keep all per-shape scalar factors and shape counts unchanged. For each key define b_l=max_s a_{s,l}>0 and directly encode the pooled complement divided by b_l. A single unit of shape s affects only its own scalar factor and the different keys for its modes. Each original complement is scaled by a_{s,l}/b_l<=1, so the same radius sqrt(5) holds. No mode count or shape-count inflation of the bound.

In ideal Gaussian coordinates at variance sd²=5/(2rho), the decoded pooled complement for key l has covariance sd² b_l² I. Full stratification followed by pooling yields sd² sum_s a_{s,l}² I. Both independent of the scalar factors and other complement keys. Independent Gaussian noise of the difference variance converts direct pooled experiment into the projected full-stratified experiment. This is exact dominance for retained linear statistics, not for all original statistics or arbitrary nonlinear fitters. There is no forced loss of source calibration in a one-shape specialization. The construction needs only fixed orthogonal coordinate split, diagonal weights, pooling, and small trace/count factors; it does not motivate a new general tensor or optimizer API.

For the four shapes (m,k)=(2,2),(2,4),(4,2),(4,4) with n=(4,8,8,16), M=16, there are 12 original modes and 7 distinct coefficient-function keys (1 residual, 2 subgroup, 4 top). For augmented width four, D=10, the full stratified workload has 124 coordinates and pooled 84. In units sd², residual complement variance full/pool 1.5625/1, subgroup m=2 .3125/.25, subgroup m=4 1.25/1, four top modes unchanged .0625,.25,.25,1. The pooled likelihood is identical before noise; scalar trace coordinates are retained to preserve calibration rather than claim minimal dimension.

## 4. Actual executed diagnostic

OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -u check_nested_modes.py; NumPy 2.3.5, SciPy 1.17.0, seed 291154. Exact executed script hash 22ce7983510a82076c1acbf19890820c0dc14cb3 matches committed blob. 300 randomly generated institution shapes m,k in 2..5 and positive variance ratios, compare dense inverse and logdet to modal formulas. Max Gram discrepancy 2.3092638912203256e-14, logdet 6.039613253960852e-14, max observed encoded norm squared 3.5472139938709244. All assertions passed. Independently check all 186 product-simplex vertices across h=1,2,3,5,10, and exact two-mode factor identity. No native proof from floating checks.

Fit experiment: 8 settings x40 paired synthetic datasets (320 datasets, 640 ideal private fits plus nonprivate references). Uniform four public shapes above; 64 or 512 independent institutions, rho=.25 or 2, sigma=.2 and (tau,gamma)=(0,0) or (.15,.2), both unknown to decoder. Two Gaussian features clipped radially to unit ball, literal intercept appended (feature bound sqrt(2)), y clipped to [-1,1] after simulation, true coefficients (.35,-.2,.1). Same bounded observations and whole-institution privacy for both alternatives. Empirical oracle profiles a common 17x17 public grid of nonnegative ratios (0 plus 16 geomspace .015625..16), solves exact Gram equations with tiny floor 1e-12; this is a grid reference, not unrestricted ML. Private decoder repairs each *pooled* modal Gram PSD, clips counts nonnegative and floors total normalized row count at one, uses common public spectral floor based on largest full complement variance and source single-scatter formula (heuristic, not postrepair confidence bound). Both alternatives share scalar noise and standardized complement noise with actual per-key variances. Compare full stratified then pooled vs direct pooled, not arbitrary per-shape repair, not existing balanced estimator (which cannot fit this two-level model). Test prediction against true fixed mean on 256 fresh bounded feature rows. Unknown variance errors relative to raw generating sigma²,tau²,gamma², so clipping bias remains. No actual native measurement, public data or timing claim.

Mean squared coefficient displacement from empirical grid fit, and scientific variance MSE:

| Institutions | rho | tau,gamma | beta full | beta pooled | sigma² full/pool | tau² full/pool | gamma² full/pool |
|---:|---:|---|---:|---:|---|---|---|
|64|.25|0,0|.124624|.112725|.006400/.007128|.016487/.014503|.016415/.014802|
|64|.25|.15,.2|.138215|.125221|.008534/.009351|.013172/.010286|.010941/.008836|
|64|2|0,0|.046713|.035473|.001999/.001898|.002505/.002391|.002169/.001992|
|64|2|.15,.2|.055204|.042545|.001265/.001265|.001824/.002044|.003260/.002900|
|512|.25|0,0|.017457|.012135|.000438/.000391|.000669/.000447|.001153/.000786|
|512|.25|.15,.2|.019456|.014307|.000408/.000357|.000274/.000268|.000879/.000726|
|512|2|0,0|.001195|.000898|.00006585/.00005421|.00003469/.00003150|.00002460/.00002485|
|512|2|.15,.2|.005150|.003123|.00007451/.00006007|.00010899/.00009981|.00014387/.00008455|

Mean beta and prediction MSE improve in 8/8; residual variance 6/8, subgroup variance 7/8, institution variance 7/8. Several variance differences are negligible relative to Monte Carlo SE. At 512,rho=2,nonzero effects paired beta difference -.00202635 (SE .00056066), prediction -.00179906 (SE .00054537), residual variance -.00001444 (SE .00000547), subgroup variance -.00000918 (SE .00001080), institution variance -.00005931 (SE .00004618). At 64,rho=.25,nonzero effects residual variance worsens by .00081631 (SE .00054853). All paired results printed by script. This confirms practical utility in this narrow family, but not universal variance risk improvement or competitiveness under person adjacency.

## 5. Boundary and next direction

The source-preserving mode algebra applies to any common orthogonal eigenspace family, including regular balanced hierarchies of arbitrary depth: each level contributes a projection onto its group-constant space, the differences of nested projections are orthogonal, and a modal eigenvalue is the sum of the variance contributions from the levels acting on it. Actual group sizes within an institution must be uniform at the respective levels for covariance components to be scalar multiples of the corresponding nested projections. With unequal subgroup sizes, blockdiag(J_m) and J_n in general do not commute (their products have entries m_i and m_j respectively). Then mere nesting of group-constant subspaces is insufficient, and the exact three-mode formula fails. The earlier inverse-span theorem applies; do not impose a large exact likelihood dictionary if useful exact population moment equations suffice instead. Person-level row edits within an institution also have different stability; the current whole-institution bounds cannot be transported by fiat. The next useful contrast is exact population moment equations for arbitrary unequal occupancies, with matched source special cases and actual unit sensitivity, or temporal precision families with natural small kernel spans. No assignments, branch polls, production or sibling edits.
