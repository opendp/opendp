# Identification and honest confidence-set informativeness

2026-11-28. Independent review of the inference frontier, motivated by the IV/GMM and adaptive IV studies at f8f11a21cf879499f1197b40c73f939349f72bdb, and newer GLM and survival inference. This is about statistical experiments and their honest tests, not production privacy calibration. No recommendation to replace score or likelihood e-values.

## 1. A lower bound that separates identification from testing conservatism

Let P_theta denote the distribution of the released experiment (including all sampling and privacy noise). A measurable confidence set C has coverage >=1-alpha for every theta in Theta. For a reference theta0, let

    B(theta,theta0) = inf_{A: P_theta(A)>=1-alpha} P_theta0(A),

allowing randomized tests (include their independent random seed in the experiment). Then

    E_theta0 measure(C) = integral_Theta P_theta0(theta in C) dtheta
                        >= integral_Theta B(theta,theta0) dtheta.

This is the classical Pratt expected-length identity combined with Neyman-Pearson testing. It applies to disconnected sets and to volume as well as scalar length. It is a pointwise lower bound at a *public* reference, not minimax length or a prescription to tune an interval at a private estimate. Measurable pointwise optimal tests can attain it at a specified reference; they need not be good at other references. See Pratt (1961), Length of Confidence Intervals, https://doi.org/10.1080/01621459.1961.10480644.

Since postprocessing cannot increase testing power, B for the privatized experiment is at least B for the corresponding nonprivate experiment. A benchmark can distinguish (i) a nonprivate lower bound due to identification and sampling, (ii) the optimal-testing bound for the actual private release, and (iii) observed mean length of an implemented honest procedure. These are additive gaps in expected length at that reference, not a decomposition of individual interval widths. The difference between (i) and (ii) also includes any information loss from representation, not just noise unless the noiseless statistic is sufficient.

For a composite nuisance family with target theta and true reference (theta0,nu0), coverage requires every fixed (theta,nu) test to accept with probability >=1-alpha. Thus one may take the supremum of the pairwise lower bounds over feasible nu at each theta. This is a lower bound, not generally an achievable composite test. It avoids invalid claims based only on a nuisance value fitted to the same data. It also applies to nonlinear targets by integrating over target values with the nuisance supremum including all parameters mapping to that value.

A simpler bound is max(0,1-alpha-TV(P_theta,P_theta0)). Under exact nonidentification on a set S, expected included measure is >=(1-alpha)measure(S) at every observationally equivalent reference. For an unbounded identified-equivalence sequence |theta_j|->infinity, the events theta_j in C each have probability >=1-alpha; continuity from above of the tail unions shows probability of an unbounded C is >=1-alpha. The same conclusion holds if the corresponding laws converge in TV to the reference. This is a special-case illustration of classical weak-identification impossibility results (Dufour 1997, https://ideas.repec.org/a/ecm/emetrp/v65y1997i6p1365-1388.html), not a new general theorem.

## 2. Gaussian and nuisance geometry

For two normal laws of common positive definite covariance V and means mu_theta and mu_0, the exact Neyman-Pearson inclusion bound is

    B(theta,theta0) = Phi(z_(1-alpha) - ||mu_theta-mu_0||_(V^-1)).

Proof: whiten and project onto their mean difference; the remaining coordinates have identical independent laws. A one-sided level-alpha test for the candidate null gives the formula. For zero separation the expression gives 1-alpha, attained by randomization. For Gaussian affine moments mu(theta,nu)=a*theta+D*nu and unrestricted nuisance, minimizing the distance over nu yields

    B >= Phi(z_(1-alpha) - |theta-theta0| sqrt(I_eff)),
    I_eff = ||(I-P_{V^-1/2 D}) V^-1/2 a||².

The bound is tight for the nuisance-projected experiment; the corresponding scalar Gaussian pivot gives ordinary exact central intervals when I_eff>0. If I_eff=0, no precision allocation can identify theta through these affine mean directions. A bounded nuisance requires minimization over the actual translated nuisance set and can yield informative sets even when unrestricted nuisance cannot.

For a Gaussian location experiment with sampling covariance V_s and independent privacy covariance V_p, V=V_s+V_p. If V_s is PD and V_p<=eta*V_s, then

    I_eff(V_s)/(1+eta) <= I_eff(V_s+V_p) <= I_eff(V_s).

This follows by Loewner inversion and minimizing the corresponding quadratic forms over nuisance. In the scalar pivot, even deleting all privacy noise can reduce the untruncated central interval length by at most 1-1/sqrt(1+eta). In the rank-one no-nuisance case this is the usual sampling-plus-noise variance ratio. It is a scoped oracle comparison, not a general DP minimax bound. If the sampling experiment is non-Gaussian, these normal formulas need an actual approximation error argument before being interpreted as valid confidence bounds.

## 3. A privacy-specific testing bound without Gaussian sampling

For fixed ideal Gaussian release M(D)+N(0,Sigma), couple datasets D0,D1 drawn under two population models in any joint law. By convexity of TV under mixtures and the exact common-covariance Gaussian TV,

    TV(P0_release,P1_release)
       <= E[2 Phi(||M(D0)-M(D1)||_(Sigma^-1)/2)-1].

Also TV of releases <= TV of raw data by data processing. Either yields a valid confidence-size lower bound via section 1, and the smaller TV bound is stronger. If a single allowed edit has whitened sensitivity sqrt(2rho), a path of k such edits has distance <=k sqrt(2rho), provided the intermediate datasets are in the mechanism domain. For iid fixed-size replacement with maximal independent record couplings, k is Binomial(n, record-TV). Under add/remove the generic replacement path has two edits per mismatch and requires the deletion intermediate to be admissible. Direct analysis of M can be much sharper. This is a bound for the fixed Gaussian release, not for arbitrary adaptive compositions or all DP mechanisms.

## 4. Exact finite-sample bounded benchmark

To make the distinction executable without invoking an approximate Gaussian sampling law, take n independent Bernoulli observations with

    P_theta(Y=1)=(1+kappa*theta)/2, theta in [-1,1],
    0<kappa<=1.

Kappa is public and controls identification strength. Sample size n is public in the *sampling* model. The sum mechanism is valid for arbitrary sizes under add/remove: K=sum Y, Z=K+N(0,1/(2rho)), because the sum has sensitivity one. The public n used in test inversion is a fixed sampling assumption, not an extra private count output. No inference guarantee for outcome-dependent sample sizes. This is an artificial bounded scalar submodel, not a generic IV model.

The private density is a binomial mixture of Gaussian densities; its CDF is

    F_theta(z) = sum_{k=0}^n BinomPMF(k;n,p_theta) Phi((z-k)/sd).

For theta>theta0=0 the likelihood ratio f_theta(z)/f_0(z) increases in z: it equals the expectation of the increasing binomial mass ratio conditional on Z=z under theta0. The posterior count distribution under theta0 is exponentially tilted by z*k/sd², so expectations of increasing functions increase. For theta<0 reverse the order. Thus one-sided exact quantile tests give the pointwise optimal inclusion bound at zero, while equal-tailed inversion is a simple honest reference procedure. For the nonprivate count, use randomized boundary tests to achieve exact alpha despite discreteness. K is sufficient, so the difference between nonprivate and private optimal bounds isolates privacy noise for this mechanism and reference.

The coupled-data TV bound here uses K1-K0 with magnitude Binomial(n,|kappa*theta|/2), since common-uniform coupling makes changes monotone; no generic two-edit factor needed.

Executed SciPy quadrature of the CDF on 401 uniformly spaced candidate parameters (Simpson integration), and nonprivate randomized count tests on 201 nonnegative candidates using symmetry. Alpha=.05. Entries are expected accepted measure divided by the full domain width (2), at reference theta0=0; not probabilities of full-set acceptance. Values rounded; quadrature/root finding not interval-certified.

| n | kappa | rho | Raw TV bound | Combined TV bound | Nonprivate NP | Private NP | Private equal-tailed |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | .03 | .1 | .8824 | .8824 | .9290 | .9307 | .9462 |
| 128 | .15 | .1 | .6297 | .6297 | .7608 | .7800 | .8491 |
| 128 | .4 | .1 | .2984 | .2984 | .3649 | .3915 | .4591 |
| 1024 | .03 | .1 | .7621 | .7621 | .8691 | .8702 | .9144 |
| 1024 | .15 | .1 | .2835 | .2835 | .3466 | .3499 | .4115 |
| 1024 | .4 | .1 | .1063 | .1063 | .1300 | .1312 | .1544 |
| 128 | .15 | .001 | .6297 | .8648 | .7608 | .9231 | .9433 |
| 128 | .15 | 1 | .6297 | .6297 | .7608 | .7626 | .8351 |

At n=128, kappa=.03, rho=.1, the honest nonprivate point-optimal expected measure is already 92.9% of the public range. There is little room for any inference method to shrink sets at this reference. At kappa=.15 and rho=.001 the private experiment imposes a substantial additional restriction, whereas at rho=.1 the gap from the simple equal-tailed test to the private NP bound exceeds the gap attributable to noise. The NP bound uses tests optimized at the preselected reference zero; a general-purpose procedure need not attain it everywhere. Do not infer that all e-value procedures can achieve the NP bound or that the particular Gaussian mechanism is optimal across DP mechanisms.

Reproduce: python identification_benchmark.py (NumPy, SciPy). The arithmetic checks only this ideal model, no Monte Carlo, native bindings or certified inference implementation.

## 5. Implications for other branches

The GLM agent's Gram-based sampling correction already improves over count bounds (glm/INFERENCE.md at 1891cc8aba4d308c78474e973e93ba714f31a590), but its remaining width could be weak design, polynomial approximation, privacy or test conservatism. The survival agent's exact affine likelihood-ratio e-value (survival/INFERENCE.md at a5b1efe7e6599e054ac6e6ded089bef04993dbc3) has a stronger sampling model, and permits comparisons against actual likelihood-ratio tests of the noisy sufficient statistic when tractable. Gaussian correction of a latent likelihood ratio is not generally the same as the likelihood ratio of the observed noisy statistic. The latter is E_null[LR(D)|Z] under the induced experiment. Exact conditional score/likelihood assumptions are needed; a private covariate distribution may complicate calculation. This is an optional benchmark, not a recommendation that all inference use likelihood models.

Use expected measure or explicit unconditional error/coverage-power metrics rather than median width conditional on finite nonempty sets alone. A public parameter bound is valuable but does not imply identification; honest full-domain sets can be appropriate. These results complement rather than redirect existing work.
