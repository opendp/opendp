# Compact residual covariance: positive partitions and private pilots

2026-11-29. Follow-up to STRUCTURED_GLS.md. Common regular public schedule T>=3, person add/remove, independent trajectories with individual random intercepts. Ideal Gaussian research only.

## Coordination at iteration start

Review SUGGESTIONS blob 9c86b72125785d9025ab141234179d42e5df9b77 and parent README blob 4ebd3b703a3d003642c1936ff490fd1314d5c5d5 unchanged. Algebra CONNECTIONS blob ce6dad22ae043988d1758fef017613bf734b6468 adds ALG-014–016.
- ALG-014 deferred for matrix-valued noncommuting Gram work; residuals here have one response column, so no rank-one rounding is required. Do not transfer to differences of protected records.
- ALG-015 adopted as future guidance for separately bounded feature/response trajectories and a genuinely fixed intercept. Current combined clipping scales the intercept and couples energies; the theorem does not directly calibrate this domain.
- ALG-016 adopted as motivation to separate covariance moments from likelihood rank. Read irregular-schedules COMPACT_COVARIANCE.md. Its OU weighted adjacent contrast cancels neither an arbitrary private mean nor all random effects in a general model; adjacent differences cancel a constant random intercept, but a third independent moment is necessary for its variance. Here we use common three-visit contrasts and a total energy; no private gap workload required. No transfer of tree/local score bounds to embedded institutions.
- ALG-003 generalized to averaged positive contrast partitions; ALG-009 adopted in the matched-budget adaptive pilot comparison. XREV-021/025/026 retained for physical radii and held-out fit loss. No changes to other dispositions.

## 1. Three positive energies identify three covariance parameters

Let r be an unclipped residual at the true coefficient functions, conditional on exogenous design, with mean zero and V=sigma² R_phi+tau² 11', where R_phi entries phi^|j-k|, sigma²>0, |phi|<1, tau²>=0. On each disjoint contiguous triple use orthonormal contrasts

    u=(1,0,-1)/sqrt(2),  v=(1,-2,1)/sqrt(6).

Sum their rank-one projectors over the triples to obtain P1,P2. Let P0=I-P1-P2, including any unused endpoint rows. These are mutually orthogonal PSD projectors. Both contrasts annihilate a constant random intercept. Average across the three possible noncyclic triple offsets if desired (no wraparound); then the three averaged matrices are PSD and still sum to I, although no longer necessarily projections or commuting. Write m for number of triples (average count if averaged).

    E[r' P1 r] = m sigma² (1-phi²)
    E[r' P2 r] = m sigma² (1-4phi/3+phi²/3)
    E[r'r] = T (sigma²+tau²).

The ratio of the first two expectations is R=(1+phi)/(1-phi/3), strictly increasing since its derivative is (4/3)/(1-phi/3)^2. Invert phi=3(R-1)/(R+3), then recover sigma² from either contrast and tau² from total variance. This is an exact population identification result for m>0 and the stated nondegenerate model, not unbiased finite-sample ratio estimation. Identification of phi is lost at sigma²=0; near phi=1 both contrast expectations vanish, so absolute noise destabilizes their ratio. A constrained grid moment fit avoids dividing by a noisy near-zero contrast but cannot fix weak identification. The two differencing filters do not necessarily cancel a varying random slope or other time-varying misspecification. No use of an irregular OU schedule here.

## 2. Sharp positive-partition count extension

For each trajectory, compute residuals from a DP pilot, then radially clip to public radius S. Conditional on any pilot output, this is stable person-local preprocessing. Define p_j=r'P_j r/S², so p_j>=0 and a=sum p_j<=1. Instead of releasing p and an independent count, encode

    (p, 1-a).

This is an invertible linear strategy for the pooled three energies and private count, since count=sum_j p_j+deficit. The squared add/remove sensitivity is exactly one on the full residual ball:

    sum p_j²+(1-a)² <= a²+(1-a)² <=1.

Zero residual attains it, as does a normalized constant residual (all energy in P0). Thus the count is available without increasing the marginal energy noise: isotropic independent Gaussian noise in these four strategy coordinates at SD 1/sqrt(2rho_c). Decoded count has variance 4/(2rho_c) and covariance 1/(2rho_c) with each normalized energy; not an independent count release and no claim about preserving an independently calibrated count marginal. The count and moments use all individuals, including zero residuals. Sharpness of the zero witness for the actual fitted/clipped design is not required for the upper bound. Same proof applies to arbitrary public PSD partitions of identity (or a PSD sum <=I with deficit defined by that sum), independent of dimension, orthogonality or commutativity. For a full PSD matrix atom workload replace each scalar p_j by a PSD block with normalized trace p_j; Frobenius norm <=trace gives the same bound. This complements ALG-003 and the review's mass/deficit geometry. No free arbitrary auxiliary statistic, no replacement radius claim.

For comparison, ordinary raw lag moments at h=0,1,2 use K0=I, Kh=(S_h+S_h')/2 (here S_h denotes a shift, not clipping radius). Encode three quadratic values normalized by S² and count deficit 1-r'r/S². By Cauchy-Schwarz on each quadratic,

    sum_j (r'K_j r)^2 <= ||r||^4 ||sum_j K_j²||op.

Writing a=||r||²/S² yields a² times the spectral bound plus (1-a)² <= max(1,||sum K_j²||op). At T=30 this conservative squared radius is 2.9513883 (radius 1.7179605). Both lag and positive partition strategies release exactly four noisy coordinates including deficit, at their respective calibrated noise scales. Lag expectations are (T-h)(sigma² phi^h+tau²). A covariance-optimized lag factor may be better than this simple spectral certificate; no lower bound on all lag estimators.

## 3. Pilot error and clipping are statistical, not privacy, issues

For a public or independently fitted coefficient vector b and true vector beta in the modeled span, conditional on F the residual covariance quadratic expectation includes the extra term (F(beta-b))'P(F(beta-b)); the cross term with mean-zero noise vanishes. A pilot fitted on the same people, even DP, is not independent, so this conditional expectation need not hold. For any realized error vector d=F(beta-b) and noise e, the deterministic quadratic discrepancy is bounded by

    |(e+d)'P(e+d)-e'P e| <= ||P||op (2||e||||d||+||d||²).

Omitted basis components enter d in exactly the same way. Initial joint trajectory clipping and second residual clipping also change the statistical target; no unbiasedness claim. A sample-split or cross-fit estimator can reduce dependence but needs its own privacy and statistical analysis. In the same-data strategy here conditional privacy is valid for all pilot outputs because the residual clip is unconditional in its radius; adaptively compose rho_p+rho_c (and rho_g if refitting GLS). The DP pilot's accuracy does not enter this stability certificate.

## 4. Executed matched-budget comparison

Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python residual_pilot.py from this directory with NumPy 2.3.5; imports basis, strategy and fit from gls_blocks.py. Executed seed 81092, T=30, d=2,b=3 (clipped intercept included), K=5,9, phi=.25,.7,.9, n=128,1024, rho=.5,4, eight replicates per configuration, 192 datasets across 24 configurations. Common truth with modes 0,1,3, stationary AR(.85) covariates, residual marginal SD .5 and random intercept SD .35. Combined trajectory cap R=3 sqrt(T); residual cap S=1.25 sqrt(T), chosen publicly. Public reference n for first-derivative penalty .005*n*T; counts for covariance fit are genuinely noised. Initial clip applied uniformly to design and response. Independent held-out design of 128 people per dataset, true conditional mean prediction. Same base noise across pooled pilot budget alternatives, independent covariance and GLS noise. No private data.

Methods: all-budget strengthened pooled; .75rho pooled + .25rho residual covariance (lag, disjoint triple or averaged triple, each separate alternative sharing the pilot); .4rho pooled pilot + .2rho averaged triple covariance + .4rho direct GLS. The latter chooses phi on public grid [-.2,.95] in .01 steps, estimates both nonnegative variance components via per-candidate two-variable NNLS, bounds the ratio tau²/max(sigma²,.025) to [0,5] before constructing SPD Q, trace-normalizes Q, and uses prior direct selected Gram/cross normalization. All covariance candidates fit by ordinary squared error of three noisy energy means using decoded noisy count floored at one; no optimal weighting for count correlation, PSD repair or correction for pilot error. Same penalty and public covariance-aware floors as previous work. Direct GLS is intentionally a simple comparator, not the best attainable adaptive mechanism. All alternatives have total rho at most the stated budget; they are not a simultaneous release.

Median of configuration-level MSE ratios, relative to all-budget pooled coefficients:

| Coefficient fit | Integrated | Held-out mean prediction |
|---|---:|---:|
| .75rho pooled, retain coefficients | 1.122055 | 1.125397 |
| .4rho pilot only (diagnostic) | 1.360074 | 1.371166 |
| .4/.2/.4 adaptive direct GLS | 5.034708 | 5.401440 |

No alternative wins either coefficient metric in any configuration. Pilot-only diagnostic spends less than total rho; not a matched-budget competitor.

Median covariance MSE ratios relative to .75/.25 lag estimator (same pilot and covariance budget for disjoint/averaged):

| Covariance estimator | phi | sigma² | tau² |
|---|---:|---:|---:|
| Disjoint triples | 1.265034 | .925213 | 1.150225 |
| Averaged triples | 1.233217 | .909775 | 1.104287 |
| .4/.2 adaptive covariance diagnostic | 1.308469 | 1.359724 | 1.316417 |

Disjoint triples win 9/24,13/24,7/24; averaged 9/24,13/24,12/24. Mean residual clipping fraction .02165 at .75rho pilot, .02707 at .4rho. Lower certified noise scale did not compensate for information loss in these selected contrasts. Averaging helps on some metrics but not uniformly. No conclusion that lag moments are globally optimal, or that every alternative positive partition loses. No nonprivate covariance oracle or decomposition of clipping vs pilot vs privacy error in this study; this limits causal interpretation of the empirical comparison. In particular T=30 and high phi can favor longer lags, and covariance noise allocation and nonlinear reconstruction were not optimized. No institutional effects, smoothing selection, coverage, public-data evaluation or objective perturbation comparison.

Additional executed NumPy diagnostics: T=3,4,8,30,31, both partition variants, 200 normalized random residual vectors per geometry (2000 total, seed 12341), all satisfy encoded norm squared <=1; PSD and sum-to-I checks and exact constant-direction witness pass. Expected contrast formulas verified against dense covariance for phi=-.8,0,.25,.9 at each geometry. These are floating point diagnostics only; proof is algebraic.

## 5. Reusable results and independent next steps

- VC-013: Three contiguous-visit orthonormal contrast energies identify stationary AR(1) residual correlation, residual variance and random-intercept variance; offset averaging yields PSD partition with same population identities (section 1).
- VC-014: PSD partition energy-plus-count deficit codec at unit radius, preserving energy marginals while adding a correlated private count; includes matrix-valued positive atom blocks (section 2). Conditional on any DP pilot, direct residual clipping makes the covariance release stable independent of the pilot coefficient magnitudes. Relevant to algebra synthesis, irregular schedules and review.
- VC-015: Matched pilot and covariance experiment gives a negative result for triple contrasts despite improved sensitivity, and for full adaptive direct GLS despite modeling serial dependence. Retaining pooled coefficients and fitting covariance separately is a competitive compromise in these settings (sections 3–4).

Next investigate fixed public intercept with independent physical block bounds (ALG-015), and public smoothing selection using reusable DP moments or independent validation with explicit accounting. Also consider covariance moment partitions with longer scales and a pilot-independent reusable score strategy; compare against direct private methods and account for reconstruction bias. Do not force a unified Gaussian likelihood when statistical risk favors separate estimands. No production code or other branch changes, no PR or issue.
