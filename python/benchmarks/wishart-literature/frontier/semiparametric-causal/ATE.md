# Private ATE: nuisance structure, positivity and centered score release

Research checkpoint 2026-11-28. Ideal Gaussian addition/removal privacy,
bounded single-row users, stable public fold assignment, finite public
covariate domain, iid sampling within fixed public fold sizes for
statistical analysis only. No production API, certified numerics or
empirical confidence interval guarantee.

## 1. Double robustness versus privacy risk

Write e0=P(D=1|X), mu_d=E[Y|D=d,X], and pilot predictions e,h0,h1.
Assume consistency, conditional exchangeability and positivity for
the ATE interpretation. Define

    w=h1-h0 + D*(Y-h1)/e - (1-D)*(Y-h0)/(1-e).

The exact conditional population bias relative to the ATE is

    B=E[(e-e0)*((h1-mu1)/e+(h0-mu0)/(1-e))].

This identity holds for arbitrary fixed pilots, including clipped,
misspecified and DP fits. One correct nuisance is sufficient for zero
bias provided the correct propensity is not altered by clipping.
It is not sufficient for low variance: even with correct e, outcome
misspecification increases score variance, and privacy calibration
depends on the attainable score range, not its population expectation.
For IPW (h0=h1=0), the analogous bias is first order in e-e0;
for outcome regression it is E[h1-h0-(mu1-mu0)].

If e=clip(ehat,delta,1-delta), let e_delta=clip(e0,delta,1-delta).
Projection gives |e-e_delta|<=|ehat-e0|, hence

    |B| <= (||ehat-e0||_2+||e_delta-e0||_2)
            *(||h1-mu1||_2+||h0-mu0||_2)/delta.

The second term is the deterministic overlap-tail contribution.
If delta is larger than the true minimum propensity, propensity
consistency alone no longer suffices for exact double robustness.
Outcome consistency still suffices. Stronger clipping can reduce
finite-sample MSE at the cost of a larger approximation bias;
there is no universal optimal clipping threshold. The displayed
bound can be loose: retain the signed exact bias in public
simulations and use sharper weighted error products when justified.
Clipping the *propensity* does not necessarily change the ATE
estimand when the outcome nuisance is correct, unlike trimming
the target population or clipping the final pseudo-outcome.

## 2. Centered adaptive count, score and variance mechanism

For each fixed private pilot, calculate the exact minimum l and maximum
h of the pseudo-outcome w over the public finite X domain, both
treatment values and Y endpoints. All three scores are affine in Y;
the extrema are exact for the bounded domain, not sampled maxima.
Put c=(l+h)/2, r=(h-l)/2, z=(w-c)/r when r>0, z=0 otherwise.
The center and radius are postprocessing of the private pilot
and public domain. Release additive (N,S,Q)=(sum 1,sum z,sum(z²-1))
with independent precisions a,b,b, a+b=2rho_S. The inequality

    a+b*z²+b*(z²-1)² <= a+b

is saturated at z=+/-1, and also at z=0 in the envelope. The new
mechanism keeps both count and score precision while obtaining the
square correction for free. The target mean is c+r*S/N with a public
denominator floor and public target bounds. If r=0 the score is constant
and the target mean can be returned directly (for nonempty population);
the benchmark still runs the common mechanism. All privacy claims
are conditional on fixed pilot, composed with rho_N. The simulated
methods are alternative releases, not a simultaneous release of
all scores or all clipping thresholds.

In contrast, the previous direct method releases uncentered W=sum w
with sensitivity max(|l|,|h|), then divides by the private training
count whose variance is 2*K*G/rho_N. New count variance 1/a is
dimension-free; the centered score numerator noise variance is r²/b.
For a fixed population target mu and nonzero r, the first-order
Gaussian numerator of the ratio in the centered representation has
variance

    (mu-c)^2/a+r²/b.

Its best diagonal allocation under a+b=2rho_S is a:b=|mu-c|:r;
the minimum is (|mu-c|+r)^2/(2rho_S). If mu=c the infimum
discards count precision, so identification/unknown-size guards
require a separate minimum. For a fixed public reference mu,
this is globally optimal for the local score among all Gaussian
precisions on the count/score rectangle, by the corner witness
bound from XREV-001. The exact endpoint support is attained for
a finite domain; if a more restrictive contribution domain does
not attain an endpoint, the envelope optimum need not be exact.
Use a public reference or separately private pilot to choose the
allocation, not the realized target. This is a local risk result,
not a finite-sample ratio guarantee.

## 3. Exact private-count correction for bias-aware e-values

This resolves the private-count caveat in README.md for a single
independent evaluation split (or each cross-fit fold separately).
Given fixed pilot, candidate mu and r>0, set k=(mu-c)/r. For a row
s=z-k, let |s|<=R_k=1+|k| and |E[s]|<=beta_k at the true target.
A justified deterministic bound beta_k may be obtained from a
nuisance error certificate divided by r. For 0<lambda<1/R_k let

    C=(-log(1-lambda*R_k)-lambda*R_k)/R_k²,
    d=log(1+lambda*beta_k).

The pointwise inequality exp(+-lambda*s-C*s²)<=1+-lambda*s
gives E exp(+-lambda*s-C*s²-d)<=1. For independent evaluation
rows conditional on their own pilot, multiply these factors.
For realized count n, the exponent is an EXACT LINEAR FUNCTION
of the three released coordinates:

    score S_k = S-k*N
    square T_k = Q-2*k*S+(1+k²)*N
    E0 = +-lambda*S_k-C*T_k-d*N
       = v_N*N+v_S*S+v_Q*Q

    v_N = -sign*lambda*k-C*(1+k²)-d
    v_S = sign*lambda+2*C*k
    v_Q = -C.

With Gaussian noisy moments, define

    e_value = exp(v^T (Ntilde,Stilde,Qtilde)
                  - (v_N²/a+v_S²/b+v_Q²/b)/2).

Conditional on evaluation data and pilot the Gaussian mgf exactly
cancels. Conditional on the pilot the expectation at the true
target is <=1 for any fixed n; this needs neither a public n nor
a public upper bound on n. Random n is allowed when the sampling
assumptions hold conditional on n (or a suitable predictable
sampling argument is separately proved). A data-dependent
stopping rule is not automatically covered. The count coefficient
includes the covariance of count with the reconstructed square and
score; replacing d*n by d*Ntilde without the corresponding
variance term would be incorrect.

This applies to arbitrary bounded scalar estimating equations of
mean form, not just AIPW, including bounded influence functions
and weighted mean targets with an analogous affine score
representation. A free square correction and a single known
Gaussian covariance suffice. For r=0 use the deterministic score
or a separate degenerate-case test. For cross-fitting release
fold-specific triples in parallel conditional on all pilots, then
average fold e-values; condition for statistical validity only
on the respective complement pilot. Pooled score triples do not
justify independent-fold e-value products. If pilots provide
high-probability nuisance error certificates, add the certificate
failure probability as in README.md. No claim that this supplies
such a certificate. Inverting the mixture on a continuous public
target interval, or safely enclosing its inverse, remains to
be implemented and empirically validated.

## 4. Benchmark and results

Run node ate.mjs or node ate.mjs --test. Seed 917236. 12
configurations: nref=256,1024,4096, true minimum propensity
.03,.25, rho=.1,1. 100 datasets each, 1,200 total. Two fixed
folds; training spends .65*rho and final target .35*rho. Public
64-category domain uniformly distributed, eight true groups,
Y in [0,1], heterogeneous treatment effect .2+.08*zX with
uniform group mean .2. Public nref fixed across adjacent
datasets. Alternative training representations: correctly
specified eight groups or saturated 64 categories. Per-cell
release (count,sum(2Y-1)) by treatment, variance 1/rho_N,
exact squared sensitivity 2. Training outcomes reconstructed
with denominator floor 1 and clipped predictions. This is an
oracle structural grouping comparison, not evidence that the
best grouping can be learned without cost. Target clipped to
[-1,1]; count floor .1*nref. Joint target uses count fraction
.2 and score fraction .8, free square correction. Old target
uses the training count and all final budget on scalar score.
No private selection among alternatives.

Each dataset is evaluated under 108 combinations (2 group
representations, 3 clipping thresholds, 6 nuisance modes,
3 estimating equations), giving 129,600 paired comparisons
of the old and new releases. Common random draws across methods;
no claim they could be jointly released at the same budget.
Oracle-e and oracle-h modes use known synthetic truths as public
reference diagnostics, not a claim of learnable oracle accuracy.
Bad-e uses constant .5; bad-h sets both outcomes to .4; both-bad
combines them. Bias diagnostic evaluates exact conditional
population bias on the uniform public synthetic distribution,
averaging two folds, not a DP error certificate. Mean squared
population bias can exceed observed clipped estimator MSE
because the estimator is constrained to [-1,1].
The Gaussian RNG is idealized research only. Execution used
the checked-in computation with Node file I/O replaced by
an in-memory return; endpoint, augmentation, double-robustness
checks passed.

Mean MSE across configurations, fitted nuisances:

| groups | delta | AIPW joint | AIPW old | IPW joint | OR joint |
|---:|---:|---:|---:|---:|---:|
| 8 | .05 | .033872 | .033691 | .034378 | .003464 |
| 8 | .15 | .004655 | .004667 | .006570 | .003464 |
| 8 | .25 | .002180 | .002164 | .004776 | .003464 |
| 64 | .05 | .116226 | .115897 | .255950 | .007211 |
| 64 | .15 | .022605 | .027456 | .102245 | .007211 |
| 64 | .25 | .008468 | .012307 | .037050 | .007211 |

Joint count becomes useful in high-dimensional, more strongly
clipped AIPW, but is not uniformly better than the old release.
It provides square information regardless. For eight groups
outcome regression beats AIPW at delta=.05,.15, even though
it lacks double robustness; stronger clipping reverses the
comparison. For 64 strata, outcome regression is still better
at delta=.25. The average exact score radius for 8-group AIPW
falls from 10.987 to 2.863 when delta rises from .05 to .25;
mean squared population bias falls from .017772 to .001178
in this simulation because noisy e estimates are stabilized.
This is not a proof that clipping reduces population bias
when propensities are accurately estimated.

Eight groups, delta=.05, mean squared conditional population
bias (AIPW only):

| nuisance mode | true overlap .03 | true overlap .25 |
|---|---:|---:|
| fitted | see results | see results |
| bad-e | .002211 | .000246 |
| bad-h | .001736 | .002700 |
| both-bad | .025967 | .007347 |
| oracle-e | .000297 | 0 |
| oracle-h | 0 | 0 |

Oracle-e incurs bias when clipping .05 exceeds true minimum
.03. Oracle-h retains exact population unbiasedness. The
deterministic check with clipping .01 and overlap .03 confirms
both oracle modes have zero bias to numerical tolerance.
Even oracle-h AIPW MSE is .007232 under weak overlap despite
zero population bias; oracle-h outcome regression MSE is
.000005 (a deliberately favorable oracle comparator).
This is the distinction between orthogonality and useful
finite-sample precision. The benchmark reports no confidence
coverage, real-data utility or uniform allocation optimality.

## 5. Coordination and next steps

Rechecked review SUGGESTIONS.md and REVIEW_FRONTIER.md: no new
stable IDs. XREV-001 applied to the centered local-score allocation,
XREV-003 to the count/score/square mechanism as previously
established. XREV-002 remains outside independent-row causal scope.
Potentially cross-cutting result: absorb a private sample-count
nuisance-bias penalty into the same linear Gaussian e-value
correction, with exact sampling assumptions. No review/sibling
branch edits. Next prioritize bias-certificate construction and
empirical coverage, and investigate continuous nuisance learners
and public causal datasets. Avoid treating oracle bias diagnostics
as usable inference bounds.
