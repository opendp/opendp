# AR(1) inference: free fourth-order score moments

Research only; ideal real arithmetic and independent ideal Gaussian noise.
Public length n, one replaced scalar event, all observations bounded by one.
This is a conditional-mean AR(1) model, not a general HAC estimator. No
production OpenDP changes. Unlike the preceding zero-extended Toeplitz
study, the first and last incomplete rows are omitted, because a valid
predictable score is required for sampling inference.

## Exact event-replacement calibration

For consecutive pairs (a,b), release sums of

    C = ab
    G = a^2
    U = a^2 b^2
    D = (a^3-a)b
    E = a^4-a^2

with precisions (1,8,1/8,1/8,1/4). The squared weighted replacement
sensitivity is exactly 16 for n>=3; it is at most 16 for shorter series.
The (C,G) marginal is identical to a release using the earlier p=1
amplified calibration, although the endpoint convention for G differs.
The three extra coordinates do not increase sensitivity or the original
noise variances. This is not a claim of Pareto maximality.

Proof: let the replaced value change from x to x', put z=|x-x'|,
k=2-z, let a,b denote the preceding and following observations (missing
neighbors taken as zero), m=|a+b| and l=2-m. We have |x+x'|<=k and

    |delta C| = z*m
    |delta G| <= z*k
    |delta U| <= 2*z*k
    |delta E| <= z*k
    |delta D| <= z*(k+2*l).

For the last inequality, the first affected term contributes at most
z*|a^3-a| <= 2*z*(1-|a|) <= 2*z*l. The other contributes at most
z*|b|*|x^2+x*x'+x'^2-1| <= z*k, since
x^2+x*x'+x'^2 = (z^2+3*(x+x')^2)/4. The same bounds hold at the
endpoints, where nonexistent pair contributions are omitted.

Using (k+2*l)^2 <= 2*k^2+8*l^2, the weighted squared change is bounded
by z^2*m^2 + 9*z^2*k^2 + z^2*l^2. This is at most 16 because

    16-z^2*m^2 = 4*(4-z^2)+z^2*(4-m^2)
    4*(4-z^2) >= 9*z^2*(2-z)^2
    4-m^2 >= (2-m)^2.

For the middle inequality, z^2*(2-z)/(2+z)<=4/9:
when z<=4/3 use z/(2+z)<=2/5 and z*(2-z)<=1;
otherwise use z/(2+z)<=1/2 and z*(2-z)<=8/9.
An interior sign flip from 1 to -1 with both neighbors equal to 1
attains 16 via C alone.

Release the five coordinates with independent Gaussian variances
8/(rho*precision), giving rho-zCDP in ideal arithmetic.

## Martingale-adaptive inference

Suppose E[X_t | past]=beta*X_(t-1) and |X_t|<=1, with beta in a
public parameter interval [-.99,.99]. At the true coefficient, the
score r_t=X_(t-1)*(X_t-beta*X_(t-1)) is a martingale difference and
|r_t|<=R=1+|beta|. The released moments reconstruct

    S = C-beta*G
    Q = U-2*beta*(C+D)+beta^2*(G+E).

For a deterministic signed bet lambda with |lambda|<1/R and
c=(-log(1-|lambda|*R)-|lambda|*R)/R^2, the scalar inequality
exp(lambda*r-c*r^2)<=1+lambda*r from the variance-adaptive IV study
applies conditionally. Iterating conditional expectations proves
E exp(lambda*S-c*Q)<=1. Independence of scores is unnecessary.

Let (St,Qt) denote the noisy statistics. Independence of the Gaussian
mechanism noise from the data gives an exact log-MGF correction:

    e = exp(lambda*St-c*Qt - Var(lambda*(St-S)-c*(Qt-Q))/2).

In (C,G,U,D,E) coordinates, the coefficients in the exponent are

    (lambda+2*c*beta, -lambda*beta-c*beta^2, -c, 2*c*beta, -c*beta^2).

Computing the correction in these coordinates accounts for correlation
between reconstructed S and Q. Do not clip the noisy Q or the e-value
inputs. A public mixture over both signs and 12 geometrically decreasing
bets per sign is also an e-value. Reject at e>20 for nominal 95% coverage,
and invert pointwise tests without a multiple-testing penalty over beta.
This is a fixed-horizon guarantee, not a sequential release guarantee.
It relies on the exact conditional mean restriction; arbitrary clipping,
endogeneity or serially correlated score innovations can invalidate it.

## Benchmark

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py
    python -m pytest -q test_study.py

The script writes per-configuration results.json. Seed 728412; 96
configurations, 256 paired replicates per configuration, 24,576 private
releases (12,288 independently simulated paths, each evaluated at two
rho values), comparing two tests on the same release. Parameters:
n=128,512,2048,8192; beta=0,.5,.9; rho=.25,2; innovation scale=.35,.9;
constant or predictable state-dependent amplitude. Innovations are
independent random signs multiplied by amplitude <=1-|beta|, so the
conditional mean and the observation bound hold without clipping.

Baseline: bounded-score martingale Hoeffding test with public proxy
(n-1)*(1+|beta|)^2 plus the exact privacy variance of the score.
Both tests use the same C,G noise; the adaptive test also uses U,D,E.
No oracle variance is supplied. This is deliberately a simple baseline,
not a comparison against every martingale confidence method. Confidence
sets are evaluated on a 0.02 grid for descriptive hull widths and
whole-grid acceptance; coverage is computed at the exact true parameter.
The grid is not a certified continuous interval inversion.

| n | Hoeffding whole-grid | Adaptive whole-grid | Hoeffding width | Adaptive width |
|---:|---:|---:|---:|---:|
| 128 | .851 | .752 | 1.980 | 1.980 |
| 512 | .750 | .480 | 1.980 | 1.695 |
| 2048 | .667 | .304 | 1.980 | .590 |
| 8192 | .466 | .087 | 1.895 | .170 |

Whole-grid rates are configuration averages; widths are medians of
configuration median hull widths. Minimum observed coverage for either
method is .9961, so both are highly conservative at nominal .95.
The adaptive test is promising but not yet suitable as a default
statistical procedure. Three tests passed locally (discrete sensitivity
and saturation, reconstruction/e-value algebra, bounded simulator).

## Next

Compare a tighter variance-aware martingale baseline and more realistic
innovation models; derive continuous confidence sets and sharper e-value
mixtures. Generalize the score geometry to AR(p) and VAR before attempting
general HAC, which is necessary when score dependence is not a martingale
difference. Explore trajectory-level adjacency separately. No private
data, certified floating-point sensitivity, or native OpenDP sampler
was used.
