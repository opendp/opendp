# Signed-gradient objective perturbation privacy profiles

2026-11-28. Ideal arithmetic, add/remove, binary logistic regression,
unit feature bound, fixed public sum ridge lambda>0, unconstrained
exact optimizer. No certified privacy numerics or novelty claim
(the specialization below is derived independently).

## 1. Retain the fixed sign of the row gradient

Compare D and D'=D plus one row. Let F be the sum loss plus
lambda ||theta||^2/2 for D, H its Hessian; write the added gradient
g(theta)=-p(theta) z, z=(2y-1)x, p=sigmoid(-z^T theta) in [0,1].
The added Hessian is K=p(1-p)zz^T, PSD rank one. For the exact
unconstrained objective perturbation output theta, the unique
Gaussian perturbation vectors giving this output are b=-grad F(theta)
and b'=b-g. Strong convexity and coercivity of the perturbed
objective imply a bijective gradient map, and its Hessian is
positive definite everywhere, so the densities are given by the
usual change of variables (see Redberg, Koskela, Wang, NeurIPS 2023,
https://arxiv.org/abs/2401.00583, Appendix C/D).

Set j=log(1+beta/lambda), beta=1/4 for logistic. The determinant
lemma and H>=lambda I imply 0<=log det(H+K)/det H<=j. In contrast
to the more general published -log(1-beta/lambda) penalty this
uses the addition/removal orientation and PSD row Hessian;
lambda need not exceed beta for this step.

The two directional privacy losses at a common output are

    ell_D = -log(det(H+K)/det H) + (||b-g||^2-||b||^2)/(2 sigma^2)
    ell_D' = -ell_D.

Under D, b has the sampled N(0,sigma^2 I) law. If z !=0, write
Z=b^T z/(sigma ||z||), which is standard normal for this fixed
adjacent row, and k=p||z||/sigma in [0,q], q=1/sigma.
Then the quadratic difference term is k Z+k^2/2.
For any real Z, convexity in k gives

    k Z+k^2/2 <= max(0,q Z+q^2/2).

Therefore ell_D <= max(0,q Z+q^2/2). Under D', b' is the sampled
Gaussian; with Z=-b'^T z/(sigma||z||), the same argument gives
ell_D' <= j+max(0,q Z+q^2/2). Zero feature rows have zero
privacy loss. It is unnecessary and wasteful to replace Z by
|Z|: the gradient direction is fixed up to a NONNEGATIVE scalar.
No independence between p and Z is assumed. The argument
extends to globally bounded, convex, smooth rank-one GLM row
losses whose derivative has a fixed sign for each row. For a
general gradient magnitude bound L, use q=L/sigma.

The hockey-stick identity is delta(e)=E[(1-exp(e-ell))_+].
For e>=j, applying that monotone function to the upper bound
j+max(0,q Z+q^2/2) gives exactly the same value as applying it
to j+q Z+q^2/2, since the discarded negative part contributes zero.
Consequently the exact logistic OP mechanism satisfies

    delta_OP(e) <= delta_G(e-j;q), e>=j,
    delta_G(e;q)=Phi(q/2-e/q)-exp(e)*Phi(-q/2-e/q).

The D to D' direction alone satisfies delta_G(e;q) for e>=0.
For e<j the hockey-stick of the positive-part envelope can
still be evaluated, but the shifted Gaussian formula above
is asserted only on e>=j. This is not a GDP guarantee or a
zCDP guarantee. In particular one cannot just substitute
q^2/2 for rho_OP in OBJECTIVE.md's all-orders accountant.
The sign-changing corrected Poisson score generally does NOT
satisfy the fixed-sign assumption for interior observed counts;
the smaller PSD Jacobian penalty and half-normal bound still
apply there. Replacement of two rows needs a separate argument.

## 2. Asymptotic lower bound for unbounded size

Fix lambda>0 and a unit vector u. Use n rows all with signed
feature -u, and add one row with signed feature +u. Along u
the smaller-dataset perturbed minimizer solves

    lambda t+n sigmoid(t)+b_u=0.

For every fixed b_u, t tends to minus infinity as n increases:
the left-hand side at any fixed finite t tends to infinity and
it is strictly increasing. Then the new row's gradient tends
to -u and its Hessian to zero. The smaller-to-larger privacy loss
therefore tends pointwise to b_u/sigma^2+1/(2sigma^2), since
the determinant correction is bounded by the added curvature
divided by lambda. The hockey-stick integrand is bounded by
one, so dominated convergence under the sampled b proves

    delta_G(e;q) <= sup_{adjacent D,D'} delta(e;D,D')
                <= delta_G(e-j;q), e>=j,

in a domain of unbounded dataset size with fixed lambda. The
lower bound holds also at e>=0. This does not apply directly
if public size bounds prevent the sequence. For fixed public
normalizer N, lambda=N*ridge can be fixed independently of
actual n, so the distinction matters. This lower bound
concerns exact minimizers, not repaired outputs or their
subsequent clipping. No claim of exact worst-case profile.

Numerical check of this limiting construction in d=1, lambda=5,
sigma=2, epsilon=1: solve the scalar root for each b in a
quadrature on [-20,20], integrate the forward hockey-stick
integrand against N(0,4). For n=1,10,100,1000,100000 the values
were .0006696853, .0012205712, .0038527271, .0061296737,
.0068140218. The Gaussian limit is .0068295950. Truncation
and quadrature are for illustration, not privacy certification.

## 3. Matched approximate-DP calibration

Compare the signed bound with the published half-normal
profile (Theorem 3.1, same reference) using its original
j_old=-log(1-beta/lambda). For c=e-j_old-q^2/2>=0 this
bound is 2 delta_G(e-j_old;q); otherwise it is
1-exp(c)+exp(c)*2 delta_G(q^2/2;q). We implement the
piecewise expression, capped by 1. This is a conservative
general-GLM comparator, not the strongest possible
half-normal accountant with the improved PSD penalty.

For OP approximate solver repair use the reduction of their
Appendix E: conditional on the exact private optimum, release
approximate-minus-exact with sensitivity 2 tau/lambda, then
add to the exact optimum. Basic adaptive approximate-DP
composition allows a public 1% of BOTH epsilon and delta to
be reserved for repair; calibrate that Gaussian directly.
The remaining 99% goes to the respective OP profile. This
allocation is not optimized; profile convolution may improve
it. tau=1e-5, existing objective.py solver. Final radial
clipping to public R is postprocessing.

For other mechanisms use the exact Gaussian privacy profile,
not a loose zCDP conversion. Each release with normalized
precision has conditional mu=sqrt(2 rho_i)-GDP; the fixed
public allocation of local.py composes adaptively to
sqrt(2 sum rho_i)-GDP (Dong, Roth, Su, Gaussian Differential
Privacy, https://arxiv.org/abs/1905.02383, composition theorem
and Corollary 2). This applies even when the conditional
sensitivity or covariance is a function of prior DP outputs,
provided the conditional GDP bound holds for every history.
Invert the Gaussian profile to select the total rho=m^2/2
used in local.trial. All alternatives therefore satisfy the
same requested (epsilon,delta) guarantee in ideal arithmetic.
This does not say their entire privacy profiles are identical.

Calibration via ordinary double precision log CDFs and root
finding (no conservative enclosures). Delta=1e-6, ridge=.02:

| N | epsilon | Gaussian rho | Published OP SD | Signed OP SD | Signed SD / unit Gaussian SD |
|---:|---:|---:|---:|---:|---:|
| 256 | .5 | .00770117 | 9.31901 | 8.94582 | 1.11023 |
| 256 | 1 | .02801448 | 4.62676 | 4.46635 | 1.05720 |
| 256 | 3 | .20977483 | 1.62771 | 1.58145 | 1.02434 |
| 2048 | .5 | .00770117 | 8.53065 | 8.23255 | 1.02171 |
| 2048 | 1 | .02801448 | 4.43382 | 4.29082 | 1.01566 |
| 2048 | 3 | .20977483 | 1.60583 | 1.56143 | 1.01138 |

The signed result reduces SD by roughly 3-4% compared to the
published profile in these settings. The large apparent cost
of all-orders accounting in OBJECTIVE.md is not inherent to
a fixed approximate-DP guarantee. The unit Gaussian SD is
a comparison of calibrated perturbations, not coefficient risk.

## 4. Paired fitting experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python profile.py 6

Executed locally (NumPy 2.3.5, SciPy 1.17.0), using the existing
local.py and objective.py. 16 configurations, six replicates
each = 96 paired synthetic logistic datasets, N=256,2048;
d=3,8; R=1,4; epsilon=.5,3; delta=1e-6; ridge=.02. Same
feature distribution, signal, public reference N and
holdout size as LOCAL.md; all methods independently private,
not jointly released. OP variants share standard normal
draws and repair draws, repair independent of objective noise.
Existing local comparators use their original public
hyperparameters. OP targets unconstrained optimization plus
radial clipping, comparators constrained optimization, with
all errors measured relative to constrained exact reference.
All numerical residuals passed, maximum 9.101988e-6. Also
checked the directional density bounds at 100,000 scalar
output points across 100 random adjacent pairs, both
directions; largest bound residual -4.642393e-9. These
are sanity checks, not a proof of numerical privacy or
uniform solver completion. Solver failure raises; deployment
would need a guaranteed or privacy-accounted policy.

Median across four configuration means per column of squared
coefficient distances to constrained nonprivate fit:

| Method | R=1,e=.5 | R=1,e=3 | R=4,e=.5 | R=4,e=3 |
|---|---:|---:|---:|---:|
| Global quadratic | .074975 | .003508 | .446035 | .186008 |
| Global quartic | .081012 | .003569 | .340980 | .022845 |
| Local Newton .25,.5R | .159488 | .009741 | .969057 | .010168 |
| GD40 average | .173681 | .013942 | .621062 | .015475 |
| OP published profile | .130689 | .009818 | .428643 | .014908 |
| OP signed profile | .121759 | .009271 | .391850 | .014070 |

Signed OP improves on published OP in 16/16 cell means.
At tight epsilon=.5 global moments remain strong, especially
quadratic at small R. At R=4,e=3 local Newton has the lowest
median coefficient error. The signed-profile refinement is
incremental rather than a dramatic estimator improvement;
the major lesson is the common privacy guarantee. Across all
16 cells median holdout excess loss relative to exact reference:
global2 -.00001069, global4 .00023473, local .00068019,
GD40 .00002444, OP published .00050786, OP signed .00047594.
Prediction rankings differ from coefficient fidelity. Only
six replicates per cell; no reliable uncertainty intervals,
no real-data or cap/ridge sensitivity comparison in this round.
No common optimal full-profile guarantee, no privacy tuning,
runtime comparison or production sampler. Full results
regenerate in profile-results.json.

## Coordination

Checked SUGGESTIONS.md (18b27ddb...) and REVIEW_FRONTIER.md
(692f62ae...); unchanged. XREV-007 remains accepted and deferred
for inference. XREV-001 through XREV-006 dispositions unchanged;
no transfer of reconstruction results to this privacy theorem.
Generalization for reviewer: the sign refinement applies to
convex fixed-ray derivative GLMs, not just binary logistic.
The Jacobian refinement applies to PSD rank-one additions
even when gradients change sign. The lower-bound construction
isolates the regime where a bounded row gradient can approach
its extreme while curvature vanishes. Related fixed-ray
objectives in other branches should check assumptions
independently. No review-branch or other branch edits.

Next: corrected Poisson OP (sign-changing case), real count
data and misspecification, or identification-aware inference.
Do not overinvest in accountant tuning for this single
profile: the signed bound already brackets the unbounded-size
worst case within a small epsilon shift for large lambda.
No public API proposed.
