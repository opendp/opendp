# Compact AR(p) score corrections and sharper precision

Follow-up to [coordinate scores](../coordinate-scores/README.md). Same
bounded scalar series, complete causal windows, public length n and lag
order p, replacement of one event. Ideal Gaussian arithmetic only.

## Remove redundant square products

Let m=p+1, S=p*m/2, and N=n-p be the public number of complete
windows. Keep the previous Gram G (off-diagonal precision 1 and
diagonal precision 8*S/m) and off-diagonal corrections

    H_i[j,k] = sum (z_i^2-1) z_j z_k, j<k, 1<=i<=p.

Replace all diagonal corrections with one symmetric block

    K[j,k] = sum (1-z_j^2)(1-z_k^2), j<=k, k>0.

The omitted K[0,0] is not needed for any predictor score. Exactly,

    H_i[j,j] = K[min(i,j),max(i,j)] + G[i,i] - N.

Thus the diagonal of the squared-score matrix G+H_i is recovered by
affine postprocessing, with no redundant release of K[i,j] and K[j,i].
There are p*S+S+p correction coordinates instead of p*(S+m), saving
p*(p-1)/2 coordinates. The leading order remains cubic; the main
benefit of this change is precision, not a new asymptotic complexity.

## Sharper event-replacement sensitivity

Use independent coordinates at precision

    w_H = 1/(24*p)
    w_K = 23*S/(32*(S+p)).

The exact weighted squared sensitivity is still 16*S for n>=2p+1,
and this is an upper bound for shorter series. Keep every original
Gram weight and the same noise covariance on G.

Use d,k=2-d and pair partner deficits L_jl from the preceding proof.
The Gram contribution is at most

    d^2 sum_(j<l) (2-L_jl)^2 + 8*S*d^2*k^2.

For off-diagonal H, the preceding bound
|delta H_i[j,l]| <= d*(k+2*L_ij+2*L_il) still applies.
With L_ii=0, each unordered pair appears at most 2*p times across
the L terms, since a fixed partner appears in p off-diagonal pairs,
and either element of the unordered pair may be the instrument.
Consequently, after squaring by Cauchy-Schwarz and weighting,

    sum w_H (delta H)^2 <= (S/8)*d^2*k^2 + d^2 sum L_jl^2.

For K[j,l], changing one event can change up to two terms, each by
at most d*k, since each deficit lies in [0,1]. For j=l there is one
term and |delta (1-x^2)^2|<=2*d*k. This also holds at boundaries.
There are S+p K coordinates, so their weighted contribution is
bounded by (23*S/8)*d^2*k^2.

Combining all three blocks gives

    d^2 sum_(j<l) ((2-L_jl)^2+L_jl^2) + 11*S*d^2*k^2
    <= 4*S*d^2 + 11*S*d^2*(2-d)^2
    <= 16*S.

The first inequality uses L in [0,2]. For the second, divide by
2-d for d<2. The maximum of d^2*(2-d)/(2+d) on [0,2] is
10*sqrt(5)-22, attained at sqrt(5)-1 by differentiation.
11*(10*sqrt(5)-22)<4; the endpoint d=2 holds by continuity.
The all-ones interior sign flip saturates 16*S with zero corrections.
Thus the calibration is analytical, not fitted to sampled neighbors.
These weights are sufficient, not proved Pareto maximal.

Relative to the old correction weight 1/(24*(p+2)), H precision
increases by (p+2)/p and K precision is much larger. This does not
automatically imply covariance dominance for reconstructed scores:
K is a different statistic and the reconstruction reuses noisy G.
The mechanism uses variance 16*S/(2*rho*w) for each raw coordinate.

## Inference comparison

Reconstruct S_i and Q_i as before. Q_i is affine in released
coordinates, with offset -N*sum_j v_j^2. Apply the previous
Gaussian-corrected e-test to the actual coefficient vector of
lambda*S_i-c*Q_i (including shared Gram and K terms) and subtract
the deterministic offset term. No independence is assumed between
reconstructed Q and S or across score directions. The exact same
martingale assumption and fixed-horizon guarantee apply. This is
not general HAC and does not handle outcome clipping that violates
the conditional mean restriction.

## Reproduce

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q test_study.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py

Two tests passed locally, covering sensitivity including saturation
and endpoints, exact score reconstruction, and unchanged Gram weights
for p=1,2,4,8. The tests check the derivation but are not a proof.
NumPy 2.3.5, SciPy 1.17.0. Seed 93811. The script regenerates
results.json (not committed).

The independent-seed comparison uses 48 AR(2) configurations, 96
replicates per configuration, 9,216 mechanism/test evaluations across
two encodings (2,304 simulated paths, two rho values each). Identical
paths and identical Gaussian Gram noise for both encodings; correction
noise is independent between methods. Same beta, rho, n and innovation
families as the preceding study. Both use exactly the same 24 bets
per coordinate and 181-point public coefficient grid. Width is the
median first-coordinate hull width; coverage is evaluated at the true
coefficient, not the grid. Whole-grid fractions are configuration
averages; widths are medians of configuration medians.

| n | Original whole grid | Compact whole grid | Original hull | Compact hull |
|---:|---:|---:|---:|---:|
| 256 | .7969 | .7543 | 1.80 | 1.80 |
| 1024 | .3585 | .3438 | 1.40 | 1.30 |
| 4096 | .2535 | .1944 | .65 | .60 |
| 8192 | .0790 | .0495 | .55 | .50 |

Every configuration had observed coverage 1.0 in both methods and
no empty grid. This is highly conservative versus nominal .95 and
finite simulation cannot establish coverage. The ratio of compact to
original Gaussian variance of Q (averaged across predictor coordinates
at the true beta within each configuration) ranges .108-.334, median
.282. The score S itself has identical noise. The substantial reduction
in Q noise translates into only modest interval improvements; do not
keep optimizing this encoding solely for smaller Q variance. Neither
mechanism has certified continuous inversion or production numerics.

## Decision

Keep this analytical encoding as a stronger baseline rather than the
original redundant release, but prioritize better inference over
additional weight tuning. Compare tight predictable-variance
martingale tests and public bet mixtures, and test public dense
directions that can be reconstructed from the same moments where
possible. General VAR and trajectory-level adjacency remain separate
problems.
