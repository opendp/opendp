# Adaptive target compression versus reusable nuisance statistics

Research checkpoint 2026-11-28. See README.md and SCORE_VARIANCE.md.
Ideal Gaussian addition/removal, bounded single-row users, stable
public fold membership, finite public categorical covariate support.
No production API or certified numerical sampler.

## Exact reusable representation

For each fold f, category j and treatment d release (N_fdj,Y_fdj/R),
where Y is the sum of outcomes in [-R,R]. A row occupies one block
and contributes (1,y/R), so the squared sensitivity is exactly 2.
Independent noise variance 1/rho_N per coordinate releases all folds
and strata at rho_N, not K*rho_N or G*rho_N. Complement training
uses sums over other folds. Fit m,l and h0,h1 by bounded ratios;
clip propensity e to [delta,1-delta]. Every fit is postprocessing.

Conditional on a fold's complement predictions m,l,e,h0,h1, each
target is an affine function of its treatment cell's count and sum.
For normalized residual B (outcome residual bound L=2R),

    A = sum_d (d-m)^2 N_d
    B = sum_d (d-m)(Y_d-l*N_d)/L.

AIPW numerator W uses c=h1-h0, w_1=1/e, w_0=-1/(1-e):

    W = sum_d [(c-w_d*h_d)*N_d + w_d*Y_d].

Use private count N=sum N_d in the AIPW ratio and public fixed
denominator guards; this gives add/remove privacy even if actual
counts change. The PLR ratio is L*B/A. For reuse, evaluate the
formulas on already noisy evaluation cell statistics. No new
privacy expenditure, even though the prediction and evaluation
noise across different folds are dependent. One must not treat
the reconstructed target as a linear Gaussian release conditional
on the ENTIRE training transcript.

For the adaptive alternative, evaluate the same formulas on raw
evaluation cells or equivalently on raw rows, conditional on the
private pilots. Release pooled (A,B) with equal precision using
exact sensitivity

    Delta^2 = max_f,j,d,y in {-R,R}
        [(d-m_fj)^4 + ((d-m_fj)*(y-l_fj)/L)^2].

AIPW has scalar sensitivity max absolute c+w_d*(y-h_d) over the
same finite endpoint set. Convexity in y makes these exact, not
sampled sensitivity estimates. Conditional on all pilots each
changed user affects only their own evaluation fold. The two
alternative target mechanisms each spend rho_S; if both were
actually released jointly, their costs would compose. Simulation
shares random draws for convenience but makes no joint privacy
claim. For AIPW reuse the private training count in the denominator.
Total privacy rho_N+rho_S. No public realized dataset size is used
in the private mechanisms; nref is a public design parameter
that remains fixed when adding or removing a user. The oracle
ATE comparator uses public true count and is explicitly not
an add/remove mechanism for unknown size.

## Dimension penalty of reconstruction

Consider FIXED oracle pilots and independent cell noise with
variance 1/rho_N (this isolates direct Gaussian perturbation from
nuisance learning). Write k=theta*U/L with U=1, u=d-m.
The PLR normalized score B-k*A has noise variance

    (1/rho_N) sum_f,j,d [
       (-u*l/L-k*u^2)^2 + (u*R/L)^2 ].

Since m^2+(1-m)^2>=1/2, this is at least K*G/(8*rho_N)
for L=2R. This holds even if the true category frequencies are
small, because the full public histogram has Gaussian noise in
every cell. The adaptive score variance at fixed k is at most
(1+k^2)/rho_S under the rectangle bound, independent of G and K.
After normalization by A=Theta(n) under overlap, these translate
to orders KG/(n^2*rho_N) and 1/(n^2*rho_S), respectively.
These are score noise calculations, NOT finite-sample ratio MSE
bounds, nor a lower bound on all possible nonadaptive designs.

For AIPW the centered numerator W-theta*N has variance

    (1/rho_N) sum_f,j,d [
       (c-w_d*h_d-theta)^2 + (w_d*R)^2 ].

Because 1/e^2+1/(1-e)^2>=8, this is at least
8*R^2*K*G/rho_N. The direct numerator has variance
at most (2R/delta)^2/(2*rho_S) by the bounded outcome and pilot
domains. Direct AIPW as implemented still uses the training
count, whose noise variance is 2*K*G/rho_N. Thus the dimension
penalty is NOT fully removed from the ratio by the direct
numerator alone. At fixed oracle pilots, its centered numerator
noise has variance Var(Z_W)+theta^2*2*K*G/rho_N; the direct
score noise is independent in that idealized fixed-pilot case.
With fitted pilots the count and score noise are not generically
independent (the conditional Gaussian scale can depend on pilots).

An independent alternative is to jointly release count and
normalized pseudo-outcome at the score stage, perhaps fuse the
old count with the new one after analyzing dependence. For |z|<=1,
count and z at precisions a,b have exact rectangle squared
sensitivity a+b. Add correction z^2-1 at precision b for free:
b*(1-z^2)^2<=b*(1-z^2), exactly the baseline slack.
Count, sum z and sum z^2 then support AIPW score inference for
any candidate target. This is a second model-specific application
of XREV-003 and applies to arbitrary bounded scalar mean scores.
Not yet benchmarked; the actual attainable z range may be asymmetric.

The more general mechanism principle: a sufficient-statistic
release can be computationally reusable but statistically
expensive for a low-dimensional adaptive workload. Conditional
linear decoder norms quantify the cost of reconstructing from
independent noisy basis coefficients. Adaptivity can instead
privatize the compressed workload after learning its coefficients.
This applies to many fixed-basis nuisance/target problems, not
only causal regression. Correlated or workload-optimized
nonadaptive releases could improve the histogram baseline;
the dimension calculation does not rule them out.

## Statistical dependence and nuisance rates

Each evaluation block is independent of its own complement fit
before observing other fits, including independent Gaussian cell
noise. Consequently the reconstructed score noise of one fold
has conditional mean zero given that complement pilot. The sum
over folds still has mean zero by iterated expectation, but the
cross-fold covariance can be nonzero because each fold's noise
changes other fits. The ratio, denominator guards and clipping
can produce additional bias. Do not apply an independent-fold
Gaussian mgf to the pooled reconstructed scores.

For approximately balanced cells, a complement count is of
order n/G; cell noise SD is sqrt((K-1)/rho_N). Thus the
privacy contribution to bounded ratio nuisance estimates is
of scale G*sqrt(K)/(n*sqrt(rho_N)) away from denominator guards
and for nonrare treatment. Sampling error, clipping, missing
cells and low treatment prevalence change this approximation.
The orthogonality product bound remains useful for the population
remainder; it does not eliminate the reconstructed target noise.

## Benchmark

Run node reuse.mjs, or node reuse.mjs --test for the deterministic
decoder/deletion/bound checks. The execution environment used the
same computational body with Node file I/O replaced by a return.
Seed 839172; 72 configurations per model, 100 replicates each:
14,400 datasets and 100,800 estimates. Public nref=256,1024,4096,
K=2,4, G=4,16,64, minimum propensity .05,.25, rho=.1,1. Known
bounded outcomes and true target .5. PLR uses constant effects,
ATE uses a heterogeneous linear-in-category effect with mean .5.
Saturated cell nuisances; e clipped to [.05,.95]. Outcome domain
[-1.25,1.25], target clipped to [-2,2]. PLR denominator floor
.02*nref, AIPW count floor .1*nref. Same dataset and Gaussian
training/final standard normal draws across allocations; reported
paired SE is Monte Carlo uncertainty of the MSE difference to
reuse, not a statistical interval for a private estimate.
No multiple-testing adjustment or private allocation selection.

Mean of configuration MSEs by G (24 configurations per row):

| Model | G | Reuse | Direct .35 | Direct .65 | Direct .85 |
|---|---:|---:|---:|---:|---:|
| PLR | 4 | .022583 | .009109 | .013180 | .029891 |
| PLR | 16 | .048407 | .016389 | .015985 | .023858 |
| PLR | 64 | .142437 | .018226 | .018031 | .022603 |
| AIPW | 4 | .097259 | .110447 | .097726 | .148149 |
| AIPW | 16 | .375220 | .310198 | .275642 | .315398 |
| AIPW | 64 | .863291 | .666098 | .567410 | .549094 |

At G=64 direct .65 PLR improves over reuse in all 24 configurations
by more than 1.96 paired SE (descriptive, unadjusted). For AIPW
the corresponding count is 14/24. The nonprivate AIPW baseline
itself has mean MSE .428 at G=64, driven by sparse n=256 cells:
the saturated outcome learner defaults toward zero in empty cells,
with propensity clipping and a noisy or sparse denominator.
This is an estimator/overlap failure, not evidence of intrinsic
private ATE impossibility. Use regularization or structured
nuisance learners in future comparisons. The oracle AIPW comparator
uses conservative public sensitivity and known public count;
it is not directly comparable under private count adjacency.
At n=4096 direct .65 mean PLR MSE .000262 versus .000818 reuse;
AIPW .002937 versus .003934. Small samples dominate aggregate MSE.

The four deterministic test configurations check exact agreement
between rowwise and affine cell decoding for arbitrary fixed noisy
pilots, rowwise bounds and actual stable-ID deletion differences.
They are regression checks, not numerical proofs of privacy.
The mathematical proof is above; ideal Gaussian arithmetic only.
Results in reuse-results.json.

## Review disposition and next steps

Rechecked SUGGESTIONS.md and REVIEW_FRONTIER.md: no new stable IDs.
XREV-001 and XREV-003 remain accepted, with the free AIPW variance
correction above a new application of XREV-003. XREV-002 remains
out of scope. The shared workload certificate is not a lower
bound on nonlinear adaptive estimator risk, so do not apply it
to the paired MSE comparison. The decoder norm versus adaptive
compression comparison is relevant across GLM, robust and
structured-feature regression. Other agents' branches unchanged.

Next: improve AIPW with joint score/count/variance and structured
nuisance smoothing, compare AIPW, IPW and outcome regression under
misspecification and overlap; then inference with explicit bias
certificates. Do not keep optimizing covariance for the categorical
pilot at the expense of these distinct statistical questions.
