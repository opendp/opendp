# Free fourth-order score information for residualized regression

Checkpoint 2026-11-28. Research only. Independent review suggestions
XREV-001 and XREV-003 (statistical-mechanism-review/SUGGESTIONS.md and
THEORY.md). This is a model-specific analytical application, not a
general-purpose production design.

## 1. Free simultaneous variance corrections

For fixed nuisance predictions, normalized residuals x,y in [-1,1],
write t=x², s=y². Release the baseline (A,B,C) with per-row features

    A=x², B=xy, C=1-x²

and independent precisions a,b,a+b, respectively, where a,b>0 and
a+b=2 rho. Its exact addition/removal squared sensitivity is a+b.
Set L=2a+b. The exact slack is

    slack = L*t*(1-t) + b*t*(1-s).

Add three independent coordinates with per-row features

    F=x^4-x², G=x³*y-x*y, Q=x²*y²-x²

and precisions L,L,b respectively. The squared new contribution is

    L*t²*(1-t)² + L*t*(1-t)²*s + b*t²*(1-s)².

The first two terms are bounded above by

    L*t*(1-t) * [t*(1-t)+(1-t)]
    = L*t*(1-t)*(1-t²)

and the last by b*t*(1-s). Thus the augmented six-coordinate
release is feasible with exactly the same sensitivity a+b. Each
baseline noise variance is unchanged. Baseline corner contributions
still attain equality; no numerical optimization or grid argument.

Recover (sum x^4, sum x³*y, sum x²*y²) as (A+F,B+G,A+Q).
For k=theta*U/L_y, where L_y is the outcome residual bound (not L
above), the entire score and squared-score polynomials are

    S(k)=B-k*A
    T(k)=(1+k²)*A-2*k*B+k²*F-2*k*G+Q.

Here the residual score in original units is U*L_y*S and its
square (U*L_y)²*T. Count is A+C. This is sufficient for both
ratio estimation and Gaussian-corrected inference over all k.
No assumption that nuisance fitting is statistically accurate is
needed for the privacy result. Statistical validity still requires
the appropriate nuisance bias certificate and sampling assumptions.

For independent Gaussian coordinate noises, write the linear
coefficients in order A,B,C,F,G,Q:

    vS=(-k,1,0,0,0,0)
    vT=(1+k²,-2*k,0,k²,-2*k,1)
    vN=(1,0,1,0,0,0)

and Sigma=diag(1/a,1/b,1/(a+b),1/L,1/L,1/b).
Thus covariance of any released linear combination is the
corresponding quadratic form in Sigma. In particular
Cov(S,T)=-k*(1+k²)/a-2*k/b. Do not drop this covariance in the
parent Gaussian e-value correction. Noisy T may be negative;
the exponential correction does not require clipping it.

## 2. Pareto maximality by near-contact rates

The reviewer correctly notes that exact saturation witnesses
alone may be insufficient. This example gives a concrete statistical
workload where the stronger criterion matters.

For the full six-dimensional rectangle contribution space, the
contacts (x,y)=(0,0),(1,1),(1,-1) span the A,B,C coordinates.
The contact (1,0) adds the Q direction. Any feasible PSD increment
therefore must be supported in the F,G plane. It suffices to rule
out every nonzero rank-one increment in that plane.

Take x=sqrt(t), y=+/-1 for t approaching zero from above. The
remaining slack of the augmented mechanism is exactly

    L*t³*(1-t).

F=-t*(1-t), G=-(+/-sqrt(t))*(1-t). For a nonzero rank-one
direction (p,q) in the F,G plane, the squared projection is
(1-t)²*(p*t +/- q*sqrt(t))². If q is nonzero, the slack-to-square
ratio tends to zero at rate t². If q=0 and p is nonzero, it tends
to zero at rate t. Hence no positive increment is feasible.
This proves covariance Pareto maximality on the full rectangle
among arbitrary precision matrices. The exact contact span is
only four-dimensional (the remaining contacts have t=0 or t=1);
the two extra directions are certified by near-contact rates.

This is a rectangle-envelope result: a particular binary treatment
pilot may not attain the required contacts. On a smaller actual
support the design remains feasible but maximality need not hold.
Replacement adjacency, adaptive pilot accounting and user-level
cluster scores require separate analyses.

## 3. Exact diagonal design family for the correction block

For nonnegative correction precisions f,g,q retaining baseline
a,b,a+b, maximize weighted squared norm over s at fixed t.
It is convex in s, so endpoints suffice. At s=1 the necessary
and sufficient constraint is

    f*t*(1-t)+g*(1-t) <= L  for all t in [0,1],

by dividing by t*(1-t) and taking limits at endpoints.
At s=0 the constraint is

    f*t*(1-t)²+q*t <= L*(1-t)+b.

Taking t=1 gives q<=b. Conversely q<=b and the s=1 inequality
imply the s=0 inequality (since f*t*(1-t)<=L and
q*t<=b). Thus the full exact region is q<=b and the first
one-dimensional inequality. In particular q=b dominates any
smaller q without tradeoff. The boundary in (f,g) is

    0<=g<=L, 0<=f<infinity,
    if f<=g: g<=L;
    if f>g: (f+g)²/(4*f)<=L.

The maximum of (1-t)*(f*t+g) is g for f<=g and
(f+g)²/(4*f) for f>g. Endpoints (f,g)=(4L,0),(L,L)
show a real variance-workload tradeoff; zero precision means
omission or limiting precision, not a finite variance observation.
The simple balanced (L,L,b) is covariance maximal but not necessarily
best for a particular squared-score loss. For a fixed k, correction
variance is k^4/f+4*k²/g+1/b, so choosing f/g can be reduced
to a one-dimensional public optimization. At k=0 both F and G
are irrelevant. For inference over a public parameter region retain
positive precision in both unless the corresponding statistic is
unneeded. No finite-sample coverage or interval-width benefit has
yet been measured.

## 4. Disposition of XREV-001 (workload certificate)

For the fixed two-coordinate workload (A,B), target local score
direction c=(-k,1), any feasible H satisfies

    c^T H^-1 c >= max_v (c^T v)²/(2 rho)
                 = (1+|k|)²/(2 rho),

by Cauchy-Schwarz and the attainable corners (1,+/-1).
This is the rank-one specialization of the reviewer's witness
bound. The diagonal design with a:b=|k|:1 attains it for k!=0.
At k=0 the infimum is approached as a->0, so identification or
uniform workload constraints can require additional variance.
This certifies global local-score optimality among full precision
matrices on the two-coordinate rectangle, not merely diagonal
ones. It also certifies the score workload in the augmented
experiment: embed c with zero coefficients in added coordinates;
the same witness lower bound applies and the augmented design
retains its attainment. This is not a ratio-risk or full inference
workload certificate.

## 5. Coordination and reuse

* XREV-003: accepted, with the exact uniform slack proof above;
  near-contact argument is essential to maximality. New result:
  simultaneous fourth-order score coefficients free relative to
  the baseline, including the count-deficit statistic.
* XREV-001: accepted for rank-one local score workloads; no reason
  to optimize dense Gaussian covariance further for that fixed
  workload on the rectangle. Squared-score and interval-width
  workloads remain separate.
* XREV-002: not applicable to iid PLR; revisit only if longitudinal
  causal scores or lagged treatment models are studied.

Potentially reusable in scalar OLS, residualized IV where the
instrument and residual are independently bounded, and GLM local
linear score approximations that have the product structure
x*(y-k*x). The last two need separate verification of the score
identity; arbitrary GLM or IV scores do not have that form.
The generic mechanism idea is to encode fourth-order residual
products as differences from already-released quadratic moments,
then certify uniform slack and near-contact optimality. Cluster
score squares involve cross-record products and are not covered
by this row proof. Notify the reviewer via this checkpoint only;
do not edit its branch.

Next retain the causal research agenda: evaluate reconstructed
versus direct cross-fit scores from reusable nuisance statistics,
then AIPW and clipping. Inference comparisons should use this
new free variance baseline but not assume variance precision is
the limiting factor in finite-sample intervals.
