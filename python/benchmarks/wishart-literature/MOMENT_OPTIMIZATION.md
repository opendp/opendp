# Optimizing the moment query strategy

Research follow-up to the Wishart spectral-floor and literature comparisons.
All experiments use paired synthetic datasets and idealized NumPy noise;
none is a compiled OpenDP run or a privacy-certified implementation.

## Reproduce

From this directory, with NumPy and threadpoolctl installed:

    python optimize.py
    python validate_regression.py
    python count_allocation.py

The first program searches Gaussian PCA information weights, Wishart PCA
augmentation/count allocations, and Gaussian regression cross-product weights.
The independent second program expands signal strengths, clipping radii, and
sample sizes and evaluates excess prediction MSE on a held-out synthetic design.
The third compares the current count reconstruction, linear fusion at a fixed
5% reservation, and omission of the separate draw when justified analytically.
Together they performed 157,824 estimator evaluations, counting each distinct
strategy evaluation once (the automatic strategy reuses one of two fused
results). All reported ratios are medians of per-configuration ratios of trial
means. The JSON files contain additional per-dimension and subgroup summaries.
Four trials per grid configuration make some individual ratios noisy.

## Gaussian PCA

For unknown size, normalize rows to unit radius. Put u=||x||².
Use precision t for traceless Gram and optional first moment, and scalar
information H=[[a,c],[c,b]] for energy and deficit. The total unit-row squared
query norm is

    t(1-1/d)u² + mean*t*u + a*u² + 2*c*u*(1-u) + b*(1-u)².

The scalar part is convex since a+b-2c >= 0 for PSD H. Thus it suffices to
check u=0 and u=1. With sensitivity normalized to one, set b=1 and

    t = (1-a)/(1-1/d+mean).

The current allocation corresponds to a=.05+.95/((1+mean)*d), c=0.
The reconstructed scalar covariance is H^-1/(2*rho). Minimizing
Var(E)+w Var(N) for fixed a,b has the closed-form solution

    A = b+w*(a+b)
    c = 2*w*a*b/(A+sqrt(A²-4*w²*a*b)).

For a more general scalar quadratic loss L, replace A by b*L11+a*L22
and w by L12 in the numerator and discriminant. In particular, the
gradient of E/N in (E,D) coordinates is proportional to (1-u_bar,-u_bar);
optimizing normalized energy alone favors negative rather than positive
information correlation. Thus count and normalized variance objectives can
favor opposite signs of c. This is why raw moment MSE is not sufficient.

At current diagonal weights positive correlation (w=4) changes median
covariance error by approximately zero, worsens median normalized total
variance error by 7–10%, and improves median count MSE by at most 8%
depending on centering. Increasing a to .2 or .35 improves scalar accuracy
but reduces precision of the traceless and mean blocks. Do not change
Gaussian PCA defaults on this evidence. This grid tested positive
correlation; normalized-loss negative correlation was derived, not tested.

## Wishart PCA: fuse redundant observations

In privacy scale b=2q units, each orthonormal symmetric noise coordinate
has variance m*b², where m=d+1+mean is the degrees of freedom. Trace T,
deficit D and optional augmented count observation C_m have variances

    V_T = d*m*b²
    V_D = 2*b²
    V_m = m*b²/gamma⁴.

The scalar observations are uncorrelated; the matrix noise entries need
not be mutually independent. First combine C_m and the separate count
C_s by inverse-variance weighting if both exist. Let C and V_C denote
the resulting count estimate and variance. Enforce E+D=N via

    r = (C-T-D)/(V_T+V_D+V_C)
    E_hat = T+V_T*r
    N_hat = C-V_C*r.

If neither direct count observation is present, E_hat=T and N_hat=T+D.
With fixed public size, apply the same formula with C=N and V_C=0 to
the equivalent deficit observation, or directly fuse trace and energy.

This is BLUE (best linear unbiased estimation) before rounding and clipping.

## When is the separate count worth including?

Let f be the reserved fraction (.05), epsilon the budget per protected
row addition, and K=1+mean*gamma². With no reservation, the BLUE variance
of N is

    V0 = (K/epsilon)² / (1/(d*m+2) + mean*gamma⁴/m).

The separate integer Laplace observation at scale 1/(f*epsilon) has

    Vsep = 2*exp(-f*epsilon)/(1-exp(-f*epsilon))².

In coordinates (E,N), let J0 be the information matrix (inverse BLUE
covariance) when no separate count is sampled. Reserving f rescales
all matrix/deficit information and adds a rank-one count term:

    Jf = (1-f)² J0 + e*e.T/Vsep,   e=(0,1).

The condition J0 >= Jf in PSD order is exactly

    V0 <= f*(2-f)*Vsep.

This follows by conjugating the rank-one inequality by J0^(-1/2).
When it holds, omitting the separate count improves every linear
quadratic loss on E,N. Because the remaining traceless and first-moment
noise is uncorrelated with this scalar block and its scale decreases,
the full reconstructed moment covariance is also no worse. This is a
covariance result, not a distributional or nonlinear risk dominance theorem.

At small epsilon, the criterion approaches

    K² / (1/(d*m+2) + mean*gamma⁴/m) <= 4/f-2.

With f=.05 and gamma=.5, the threshold is 78 on the left, selecting
d<=8 without private mean and d<=7 with private mean. At high epsilon
the exact discrete variance matters. The choice uses only public
dimension, radius-normalized augmentation and privacy allowance.
In production, use the budget per symmetric edit and actual rounded
noise scales when comparing information matrices; the displayed
criterion assumes exact proportional scales. No private adaptation
or extra privacy allocation is required.

## Independent count-allocation validation

Dimensions 1,2,4,8,16,32,64; n=128 or 1024; epsilon=.05,.25,1,4,16,64;
flat/decaying spectra; row energy .2/.9 before clipping; both centering
modes. 672 configurations, 12 trials each, 24,192 evaluations.
The baseline uses current trace replacement and count reservation. The
experiment rounds/floors count in its reconstruction (minimum three even
at d=1,2; this is a minor deviation from the estimator's component-specific
floor). PCA uses up to three components.

| Error | Fusion + criterion / current | Configurations improved |
|---|---:|---:|
| Covariance Frobenius | .9323 | 496/672 |
| Total variance absolute | .5682 | 508/672 |
| Mean squared | .9237 | 227/336 |
| Count squared | .1156 | 574/633 |
| Energy squared | .1569 | 599/672 |

Zero-baseline losses are omitted. Median affine reconstruction ratio is
1.000. At dimensions 1,2,4 the allocation criterion alone reduces
covariance error by approximately 5% compared with always reserving 5%
and fusing; at larger dimensions it usually selects the existing
allocation. Raw covariance dominance does not imply trial-by-trial or
post-clipping error dominance.

The broader grid also tested gamma=.35,.5,1/sqrt(2),1 and reserved
fractions 0,.025,.05,.1,.2,.4. Larger gamma improves private mean at
the expense of Gram accuracy; large count reservations hurt
reconstruction. Keep the existing gamma and 5% reference rather than
fit new defaults. The covariance criterion is preferable to a
dimension-only cutoff because it accounts for the discrete Laplace law.

## Gaussian regression

For unregularized, well-conditioned regression without intercept, let
lambda be cross-product precision weight divided by Gram precision weight
in unit feature/response coordinates. The first-order prediction loss
(up to an overall public or workload-dependent factor) is

    sensitivity² * (1/lambda² + C/2),
    C = ||theta||² + theta.T G^-1 theta / tr(G^-1).

Here the Gram weight is normalized to one. Under addition the squared
sensitivity is 1+lambda², giving lambda_opt=(2/C)^(1/4).
Under replacement and d>=2 it is (lambda²+2)²/2 for lambda²<=2
and 4*lambda² otherwise. The optimum is
lambda_opt²=4/(1+sqrt(1+8*C)), at most 2. These are local
risk calculations, not recommended data-dependent calibration.
The intercept and spectral flooring change the objective.

The initial grid gave median MSE ratios .839 at multiplier sqrt(2)
and .827 at multiplier 2, versus current cross-product weight.
However the independent validation (2304 configurations, four trials,
55,296 evaluations) includes signal norms .2,.8,2,5; clipping radii
.1,1,4; n=256,4096; held-out designs. It reverses the conclusion.

| Cross weight multiplier | Overall median MSE ratio | 90th percentile |
|---|---:|---:|
| 1.15 | .995 | 1.090 |
| 1.25 | .998 | 1.160 |
| sqrt(2) | 1.002 | 1.293 |
| 1.6 | 1.012 | 1.475 |
| 2 | 1.065 | 1.961 |

For sqrt(2), the median ratios by signal norm .2,.8,2,5 are
.762,.928,1.052,1.126. The preferred weight depends on the
underlying signal and conditioning, which are private in general.
Do not change the default or introduce adaptive weights on this evidence.
Earlier Wishart regression weight sweeps likewise did not establish
robust improvements.

## Recommendation

Implement Wishart PCA linear fusion first, including the fixed-size trace
case. The public covariance-dominance count-omission rule is a justified
follow-up if its numerical implementation remains small. Leave Gaussian
PCA and regression weights unchanged. No production code has been
modified. Native execution, floating-point edge cases, real datasets,
and additional replication of the nonlinear reconstruction results
remain outstanding.
