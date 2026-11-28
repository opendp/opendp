# Variable-size individual addition/removal

Checkpoint 2026-11-28. Ideal real arithmetic, research only. Unlike fixed
public slots, the realized sizes, group count and group identities need not
be public. A public upper bound M on each group size is required, and each
row z=(x,y) has ||z||<=R (separate unit feature and response bounds imply
R=sqrt(2)). Adjacent datasets differ by the addition/removal of all rows
of one protected individual, with at most L0 affected groups, L1 total
rows and Linf rows per group. Both datasets are in the bounded domain.
No requirement that each group corresponds to one individual. Rows of
other individuals and their group keys are unchanged. Groups may appear
or disappear. A naive cap on group size by truncation may displace rows
of other individuals; its stability is NOT established by this argument.
The public size cap must be justified as a domain invariant or by a
separately analyzed contribution-bounding transformation.

## Representation

Use public increasing knots k from 1 to M (all sizes are supported,
including singletons). Let w_j(m) be the nonnegative piecewise linear
interpolation weights as in UNEQUAL.md. For a nonempty group with mean
mu and centered scatter W=sum_i (z_i-mu)(z_i-mu)^T, release the pooled
scatter sum_g W_g/M and between blocks

    B_j = sum_g w_j(m_g) [mu_g;1][mu_g;1]^T.

Empty groups contribute zero. Encode B_j with public multiplier k_j^p
(p=0, 1/2, 1 studied); decode by division after adding Gaussian noise.
The normalized pooled scatter is exact before noise and needs only one
matrix. The total row count is sum_j k_j (B_j)_{last,last}, exact before
noise. Group count is sum_j (B_j)_{last,last}. Likelihood reconstruction
uses the same size interpolation as UNEQUAL.md, so its uniform error
bounds remain valid for all lambda>=0 (actual adjacent knot ratios).
The within matrix is not approximated. No release of group identifiers.

## Direct scatter sensitivity

Adding r rows of mean nu to n existing rows of mean mu increases the
unnormalized within scatter by a PSD matrix

    W_new-W_old = W_added + nr/(n+r)*(mu-nu)(mu-nu)^T.

For n=0 use W_added alone. Its trace bounds its Frobenius norm. Since
trace(W_added)<=r*(R^2-||nu||^2), the trace is at most

    r*R^2 * max_{0<=v<=1} [1-v^2 + n/(n+r)*(1+v)^2],

where v=||nu||/R. Maximizing the concave quadratic gives 4 R^2 n r/(n+r)
if n>=r and R^2(n+r) otherwise. The bound increases in n, so maximize
at n=M-r and divide by M for the encoded scatter. Thus

    a(r) = 4 R^2 r (M-r)/M^2  for r<=M/2,
         = R^2                  otherwise.

This is a concave nondecreasing envelope (a(0)=0), so for T=min(L1,
L0*min(Linf,M)), h=min(L0,T), maximize sum_g a(r_g) by allocating T
as evenly as possible among h groups. The zero case is trivial. This
is the reverse use of majorization compared to the convex squared-norm
allocation. It is an exact maximum of this scalar envelope, not a
claim that all envelope extrema of both query blocks are simultaneous.
It can be evaluated in constant time; code uses a common small integer
allocation routine for both blocks for verification.

## Between-block sensitivity including size movement

Let c=R^2+1 and v(m)=(k_j^p*w_j(m))_j. A group's augmented mean Gram
B is PSD and has Frobenius norm at most c. For n>0, the mean moves by
at most 2R*r/(n+r). With mean midpoint h, the upper-left Gram difference
is h delta^T+delta h^T, and the two symmetric first-moment blocks change
by delta. Hence

    D = 2 sqrt(R^2 (4 R^2+2)) r/(n+r)

bounds ||B_new-B_old||_F. Because weights are nonnegative, write each
block change as the common weight times the Gram difference, plus the
remaining weight times a single Gram. Alternatively the inner product
of the old and new full between contribution is nonnegative by PSD.
Thus a bound on the joint between-block change is the smaller of

    ||min(v(n),v(n+r))*D + abs(v(n+r)-v(n))*c||_2,
    c sqrt(||v(n)||^2+||v(n+r)||^2).

For a newly created group the bound is c||v(r)||. Take the maximum over
public n=0..M-r to define b(r), with b(0)=0. These are safe upper bounds,
not exact group sensitivity. No assumption that the size knot is unchanged.
All between changes may align, so bound their sum by sum_g b(r_g).
For arbitrary b, the maximum over the full contribution triple is a
public separable integer allocation problem. For L0 groups iterate the
max-plus recurrence D_i(t)=max_{0<=r<=min(Linf,M,t)}[D_{i-1}(t-r)+b(r)]
with D_0(0)=0, other states -infinity, and maximize for t<=T. Use at
most min(L0,T) steps. This is O(min(L0,T)*T*min(Linf,M)), done offline.
No convex packing shortcut without a convex envelope: a(r) is concave
and b(r) may be neither concave nor convex. No new production abstraction
is proposed. T alone is insufficient for the separate capped objectives.

Let A=max sum a(r_g), B=max sum b(r_g), under the same public triple.
The joint scaled query (W*/A,B*/B) has L2 sensitivity <=sqrt(2), so
independent Gaussian coordinate noise sd 1/sqrt(rho) in this representation
is rho-zCDP. Equivalently release raw pooled scatter with svec sd
M*A/sqrt(rho), and each decoded between knot with svec sd B/(k_j^p sqrt(rho)).
This is an equal split of squared sensitivity (not a utility-optimal
allocation), valid also when the two block maxima are not jointly
attainable. Zero contribution can be handled without noise. For p=0
coarse comparison uses A=R^2 min(L0,L1), B=sqrt(2)c min(L0,L1), since
within increments are PSD and a whole group has trace<=MR^2, and between
blocks are PSD with nonnegative weights. This comparison is not the
previous group-addition Pareto mechanism and does not establish dominance
against all possible private moment encodings.

## Experiment

Run `python user_addition.py` here with NumPy, SciPy and threadpoolctl;
reuses unequal.py's public variance ratio grid and loss helper. Seed 46125;
72 configurations (N=128,512,2048; d=2,8; rho=.25,2; tau=.05,.2;
triples (1,1,1), (2,3,2), (2,8,4)), six paired trials; 432 synthetic
clipped datasets, 2592 private fits. Sizes 1..32 uniformly distributed;
independent per-row feature and target clipping. User contribution caps
are design parameters; these synthetic datasets do not model actual user
identifiers or contribution-bounding preprocessing. The same underlying
statistics and paired noise are used for all designs. Exact size blocks
1..32 or six soft knots 1,2,4,8,16,32. All use the pooled within matrix;
coarse and user strategies differ in calibration, not representation.
The soft-sqrt and soft-size candidates encode between knots with sqrt(k)
and k, respectively. The exact nonprivate fit on the same data/grid is
the oracle. Count projection, PSD projection and eigenvalue flooring are
heuristics reused from unequal.py (floor uses pre-projection covariance
bound, not a postprojection tail certificate). Empirical design prediction,
not held-out loss or population parameter error. Validation checks 12,000
sampled group addition pairs including creation, all three powers, exact
and soft knots, plus brute-force checks of the allocation recurrence on
128 small triples (both blocks). No floating point privacy certification.

Median per-configuration MSE ratios vs exact-coarse:

| Metric | Soft coarse | Exact user | Soft user | Soft sqrt | Soft size |
|---|---:|---:|---:|---:|---:|
| Prediction | .7817 | .6636 | .3303 | .2242 | .3445 |
| Within variance | .8084 | .3719 | .1886 | .0595 | .1407 |
| Random intercept variance | .1607 | 1.1675 | .1777 | .1347 | .7633 |
| Total variance | .2215 | 1.0368 | .1692 | .0985 | .5941 |

Soft sqrt improves 71,67,61,65 of 72 configurations respectively vs
exact-coarse. Against soft-user directly its median paired ratios are
.7552,.9403,.6352,.6418; p90 1.0671,1.1224,2.3198,1.9938, so the
improvement is not universal. Full size weighting loses badly for
variance components against the unweighted soft user strategy. The
sqrt weighting is a candidate, not an optimized or universal default.
For unweighted between moments the bound is governed by small class
transitions and equals the coarse envelope in this grid; direct scatter
calibration is responsible for the noise reduction there. Example M=32,
triple (1,1,1): A=.2421875 vs coarse 2, B=4.24264 for unweighted soft,
5.64946 for sqrt weighting and 14.69475 for full size weighting. Larger
knot weights make the decoded noise smaller for larger groups, at a
cost to small groups. Results in user-addition-results.json.

Next: compare against stronger covariance-optimized baselines, realistic
user-level contribution-bounding transformations, real grouped public
data, alternative small-size knot spacing and likelihood reconstruction.
Public M is still an assumption, not realized private sizes. If size
truncation displaces other users, rederive adjacency or avoid that
preprocessing. Private confidence intervals and random slopes are not
established. No production code changes.
