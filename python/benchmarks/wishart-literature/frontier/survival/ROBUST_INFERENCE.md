# Count-free robust population inference for bounded exposure ratios

Checkpoint 8. Subject addition/removal, common entry, bounded exposure
tau in [0,1] after public horizon normalization, terminal event delta in
{0,1}, binary static covariate. This is population inference for a
working-model moment estimand under independent sampling, not an
inference theorem for the structural Cox coefficient under arbitrary
hazard misspecification. No new privacy mechanism or production API.

## 1. Exact affine exponential bets for a bounded mean ratio

More generally let (U,V) in [0,1]^2, with null E[U-r V]=0, r>0.
No joint distribution, likelihood, or independence between U and V is
required. Conditional versions of this moment assumption also suffice.
For -1<lambda<1/r define

    h=log(1+lambda), b=log(1-r lambda).

Then for every admissible record,

    exp(h U+b V) <= 1+lambda(U-r V).

Proof: exponential of an affine function minus an affine function is
convex. At the vertices (0,0),(1,0),(0,1) equality holds. At (1,1)
the left is (1+lambda)(1-r lambda), which is smaller than the right
by r lambda^2. The maximum of the convex difference over the rectangle
is attained at a vertex; hence the inequality holds everywhere.
Taking expectation gives a nonnegative e-factor of mean at most one
under the null. This needs neither a second moment nor a count penalty.

**Exact restricted frontier.** A finite affine exponent h U+b V
with no constant/count term is a valid e-factor for EVERY law on
[0,1]^2 satisfying the null if and only if

    r (exp(h)-1) + exp(b)-1 <= 0.

Necessity: put probability r/(1+r) on (1,0) and 1/(1+r) on (0,1).
The null holds, and the claimed condition is exactly E exp<=1.
Sufficiency: set lambda=exp(h)-1. The condition and exp(b)>0 imply
lambda<1/r and b<=log(1-r lambda); lambda>-1 automatically.
Use the vertex inequality and V>=0. If positive event duration is
required, use a sequence of two-point null laws with U=1,V approaching
0 and U=0,V=1; necessity follows by continuity. The frontier is
exact for the stated full bounded rectangle, not for more restricted
record laws or for exponents containing additional coordinates or
count penalties. Bounds U<=Umax,V<=Vmax reduce to this by rescaling.
This is an optimal coefficient frontier, not a claim that any fixed
mixture of its bets is an optimal test.

For independent observations satisfying the null, the product of the
factors has expectation <=1. The same follows for predictable
conditional mean-zero differences at a fixed horizon (or for a
nonnegative supermartingale under suitable stopping). In the experiment
we condition on all sampled group labels; within a group the observations
are independent with the corresponding conditional population mean
ratio. The cohort size need not be released or bounded. Outcome-dependent
selection and general dependent censoring require their own moment
assumptions. The null is about the observed bounded outcomes, so no
independent censoring assumption is required for validity for that target.

## 2. Same four-coordinate Gaussian release

For each group g, define D_g=sum delta_i, A_g=sum tau_i. The target is
r_g=E[delta|g]/E[tau|g] for positive denominator and positive rate,
beta_work=log(r_1/r_0). Under a correctly specified exponential hazard
and independent censoring conditional on group, r_g is the true
dimensionless hazard rate. Otherwise it is the observed-data working
rate, in general censoring-dependent. Under the correctly specified
model, E delta = r E tau follows from integrating the hazard against
the at-risk probability. It is not a Cox partial-likelihood identity.

The joint four-coordinate release of INFERENCE.md has exact squared
sensitivity 2, covariance I/rho. For a candidate r, one corrected bet
is

    E_lambda(r)=exp(h Dtilde+b Atilde-(h^2+b^2)/(2 rho)).

Conditional on the evaluation data its Gaussian expectation is the
product of the raw factors. Thus its population expectation is <=1.
A fixed/public mixture of lambda values (allowed to depend on the
null candidate r) preserves this. Group mixtures can be multiplied
because, conditional on group labels, both the evaluation records and
their Gaussian noises are independent across groups. For general
correlated Gaussian noise, correct each joint exponent by its actual
full covariance and average joint bets instead. Do not apply the simple
correction after clipping or choose bets by maximizing on the same
release. The proof permits public or genuinely independent pilot
tuning under the conditional moment assumption.

Unlike the likelihood ratio of INFERENCE.md, this guarantee requires
only the mean-ratio moment, not an exponential survival likelihood.
The likelihood-ratio exponent is not generally valid under the weaker
null: with h !=0 and lambda=exp(h)-1, its exposure coefficient is
b=-r lambda, strictly greater than log(1-r lambda) when the latter
exists. The two-point null witness above gives expectation >1 because
exp(-r lambda)>1-r lambda. If lambda>=1/r the inequality fails as well.
This gives a concrete separation between model-based and moment-based
validity, even though their numerical coverage can happen to agree for
a specific misspecified working target.

## 3. Continuous inversion and nuisance projection

Public candidate rates [.01,8], 400 geometric cells as in INFERENCE.md.
For each candidate, mix equal weights over 16 bets:
lambda=f/r and lambda=-f, for f in
{1/64,1/32,1/16,1/8,1/4,1/2,3/4,7/8}. For the positive bets b is
constant and h decreases with r; for negative bets h is constant and
b increases with r. Each term of the corrected log e-value is a concave
quadratic in its varying coefficient. Therefore its minimum over a
continuous rate cell is at one of the endpoints. In code use the sum of
endpoint minima for the two coefficient terms (equal to the component
minimum here, since one coefficient is constant). Sum exponentials of
these lower bounds to bound the mixture. Exclude a joint cell rectangle
only if the product lower bound exceeds 1/alpha. Use the sorted-prefix
extrema projection from INFERENCE.md; keep the full outer hull of log
rate ratios. This is a continuous parameter certificate in real arithmetic,
not a grid-only confidence statement. No floating-point interval proof.

## 4. Locally executed comparison

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python robust.py --repetitions 256

Executed with NumPy 2.3.5 and SciPy 1.17.0; script writes
robust-results.json (regenerable). Same seed and 24 configurations as
INFERENCE.md, 256 cohorts each (6,144). Same exact four-coordinate
private release, and same likelihood mixture comparator. No additional
privacy expenditure for robust inference. A nonprivate robust mixture
with zero Gaussian noise is an oracle diagnostic, not a DP release and
not an optimal honest-test baseline. Include the previous heuristic
noise-corrected Wald for comparison; it has no finite-sample proof here.

Cohort sizes 256/2048, rho=.05/.5/2, baseline a=.12/.8, Weibull shape
k=1/2, true structural log-HR log(2). Censor hazards .3 and 2 by group,
independent of failure conditional on group. The true working rates
are calculated by deterministic quadrature:
E tau=int_0^1 exp(-r_g t^k-c_g t) dt, and
E delta=int_0^1 k r_g t^(k-1) exp(-r_g t^k-c_g t) dt,
where r_g=a 2^g. With k=1 the working log-HR is log(2). With k=2
it is .348376 (a=.12) or .258478 (a=.8), not .693147.
Quadrature accuracy is numerical, not interval-certified.

Equal-weight pooled coverage and mean hull width over the 12
configurations for each shape (3072 cohorts per shape):

| Shape | Method | Working target coverage | Structural HR coverage | Mean log-HR width |
|---|---|---:|---:|---:|
|1|Robust private|.9997|.9997|2.3931|
|1|Likelihood private|.9997|.9997|2.0057|
|1|Robust nonprivate|.9997|.9997|1.9765|
|1|Wald noise corrected|.9564|.9564|1.0096|
|2|Robust private|1.0000|.8382|2.5434|
|2|Likelihood private|1.0000|.7448|2.2182|
|2|Robust nonprivate|1.0000|.8294|2.1128|
|2|Wald noise corrected|.9805|.4958|1.2420|

No empty hulls. Robust private working coverage 6143/6144, minimum
configuration coverage .9961. All robust working-target guarantees
are 95% under the stated moment model, not 99.97% or 100% guarantees.
The likelihood comparator has the same numerical working coverage
here but no general moment-model theorem, as section 2 proves.
Robust hulls are wider than the likelihood hulls by ~19% for shape 1
and ~15% for shape 2; the zero-noise robust procedure remains wide.
Removing privacy noise alone shrinks its mean hull widths by only
~17% in both shapes. This is a comparison of a fixed test, not a
lower bound on the informativeness of any honest inference procedure.

Under shape 2, baseline .8, n=2048, structural HR coverage for the
robust procedure at rho=.05/.5/2 is .4414/.3203/.3086, while working
coverage is 1 in each. Robust inference for a misspecified moment
estimand does NOT recover the true structural hazard ratio.
The interval cannot repair a scientific identification failure.
For recovery of a structural Cox coefficient, need a proportional
hazards and conditional censoring model and a different estimating
equation. A valid finite-sample working-target interval is valuable
but should not be marketed as general survival inference.

The script checks the record inequality on a dense mesh (the proof is
analytic), continuous-cell lower bounds at midpoints and the known
exponential working rates. The existing rectangle-projection check in
inference.py applies to the same sorting algorithm. No numeric privacy
certification, real-data coverage, continuous-covariate evaluation, or
inference under arbitrary dependence is claimed.

## 5. Further directions and reusable insight

Flag for reviewer: for bounded nonnegative numerator/denominator
moments the exact two-coordinate, count-free exponential bet frontier
above can yield Gaussian-corrected robust e-values on an existing
linear release. Rescaling permits other known coordinate bounds.
This complements XREV-005: no squared scores or private-count penalty,
at the price of the specific nonnegative ratio geometry. Possible
applications include exposure-adjusted count rates, bounded ratios
of means, and nonnegative moment equations in other model families.
It does not give general signed-score e-values or a free method for
arbitrary nuisance-dependent scores. Check related betting literature
before making novelty claims.

Next: investigate structural Cox inference rather than another
mixture sweep. In particular, public risk-denominator truncation and
martingale methods that respect risk-set dependence; alternatively
finite-sample conditional tests for categorical covariates under PH.
Evaluate more public cohorts and competing-risk models. Compare
statistical informativeness against honest nonprivate and private
experiment benchmarks where tractable; do not mistake the observed
nonprivate robust width for the identification bound in XREV-007.
No production changes.
