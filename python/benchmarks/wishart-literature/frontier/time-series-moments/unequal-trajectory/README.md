# Unequal trajectory lengths and private count

Research only; ideal Gaussian arithmetic, trajectory addition/removal
adjacency. Each trajectory has an integer number L of complete causal
windows in a fixed public interval [Lmin,Lmax], with 0<Lmin<Lmax.
L itself and the trajectory count N are private. Vector observations
have L2 norm <=1. For inference, lengths must be determined before
the trajectory's score increments (e.g. exogenous lengths), and the
conditional mean assumption must hold given those lengths and earlier
trajectories. Normalizing by an outcome-dependent stopping time does
not in general preserve the martingale argument. The sensitivity
result does not need this statistical assumption.

## Joint release

For m=p+1 blocks of dimension d, let A_g be the average of complete
window outer products for trajectory g. It is PSD, with s_g=tr(A_g)
in [0,m] and ||A_g||_F<=s_g. Define the signed length contrast

    r_g = 2*(1/L_g-1/Lmax)/(1/Lmin-1/Lmax)-1,

which lies in [-1,1]. Let G=sum A_g, T=sum r_g*A_g, N=count,
and D=m*N-tr(G). The full idealized query with precision allocation
a in (0,1] is

    (sqrt(a)*svec(G), sqrt(1-a)*svec(T), N, D).

At a=1 omit T. Its exact squared add/remove sensitivity is m^2+1:
a single trajectory contributes squared norm at most

    (a+(1-a)*r_g^2)*s_g^2 + 1 + (m-s_g)^2 <= m^2+1.

The bound is attained by a constant unit-vector trajectory at either
length endpoint (or by a zero trajectory). No calibration depends on
private lengths, group count, or sampled sensitivity maxima. The
contrast allocates some precision away from G; it is not a free
second Gram. At a=1, the deficit D provides extra count/trace
information without worsening the original Gram+count calibration.

Avoid sampling a redundant deficit coordinate by letting h be its
linear coefficient in raw coordinates (svec(G),N,svec(T)), and H be
diag(a*I,1,(1-a)*I)+h*h^T. The compact release is obtained by
encoding with a factor of H, adding independent ideal Gaussian
noise at variance (m^2+1)/(2*rho), and decoding. Equivalently,
the decoded noise covariance is (m^2+1)/(2*rho)*H^-1, as used
in the experiment. The trace/count block has normalized count
variance (relative to the direct count noise variance at the same
sensitivity)

    1/(1 + m^2*a/(a+m*d)).

This is a covariance contraction compared to omitting D at the
same a. It is not a comparison of the original Gram accuracy at
different a. The count estimate is a noisy real number, not yet
an integer postprocessed count or a production API.

## Predictable range inference

For unit response direction v, predictor direction u, and candidate
coefficient B, the per-window score is

    r_t=(u^T x_lag)*v^T(y-B^T x_lag).

Under the conditional mean restriction, conditional Hoeffding gives
a valid e-process factor exp(lambda*r_t-lambda^2*(u^T x_lag)^2/2).
For trajectory-normalized scores, the exponent uses r_t/L_g and
(u^T x_lag)^2/L_g^2 instead. Across trajectories, the total score
is linear in G, while the predictable range proxy is linear in

    P = sum_g A_g/L_g
      = (1/Lmin+1/Lmax)*G/2 + (1/Lmin-1/Lmax)*T/2.

Use the predictor block of P. This is a range-based proxy, not
the actual conditional variance. It is exact for this proxy even
when the lengths are private, with no length-class histogram.
If only G is released, P <= G/Lmin in PSD order, so G/Lmin
is a conservative alternative. In either case subtract half the
variance of the full noisy exponent lambda*S-lambda^2*V/2,
using the actual joint Gaussian covariance. The public mixture
uses fixed scale hypotheses and both signs; it never chooses
bet sizes using the true private count or length distribution.
Under the model, inversion at e>20 gives at least 95% fixed-horizon
coverage in ideal arithmetic. The proof applies to general
fixed candidate B and fixed directions; the benchmark only
inverts the one-parameter submodel B=beta*I, not a general
matrix region. No claim of HAC coverage or optional stopping
of the release.

## Experiment

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q test_study.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python study.py --reps 96

NumPy 2.3.5, SciPy 1.17.0. Two tests passed: sensitivity and
saturation at length endpoints, score and proxy reconstruction,
covariance and finite test outputs. Tests supplement the proof;
they do not establish privacy or confidence coverage.

Seed 67121; 72 configurations, 96 paired replicates each,
6,912 data/privacy-budget replicates and 20,736 release/inference
evaluations across a=1,.75,.5. d=2,p=1, beta=.2,.65,.85,
N=32,128,512, rho=.25,2, constant or predictable heterogeneous
innovation amplitudes, and public length range [4,64].
Synthetic exogenous lengths have probabilities (.7,.2,.1)
or (.1,.2,.7) at L=(4,16,64), designated short or long mix.
The true N and mix only drive simulation, not calibration or
bet selection. All methods share the same data and standard
Gaussian draws before covariance transforms. Coverage is
evaluated at the exact parameter; width uses the hull of the
accepted 191-point grid on [-.95,.95]. This is not certified
continuous inversion.

Median of per-configuration median hull widths:

| Mix | N | Gram-only upper proxy (a=1) | Exact proxy (a=.75) | Exact proxy (a=.5) |
|---|---:|---:|---:|---:|
| Short | 32 | 1.900 | 1.900 | 1.900 |
| Short | 128 | 1.145 | 1.215 | 1.443 |
| Short | 512 | .595 | .545 | .570 |
| Long | 32 | 1.900 | 1.900 | 1.900 |
| Long | 128 | 1.125 | 1.108 | 1.285 |
| Long | 512 | .535 | .390 | .435 |

Mean coverage .99971,.99913,.99928, minimum .98958 for all
methods; no empty grids. Substantial conservatism remains.
For a=.75 and .5 the median Gram MSE ratios relative to a=1
are 1.323 and 1.964; width improves in 32/72 and 24/72
configurations, respectively. Count variance ratios compared
to direct count noise at the same a are .556,.613,.692.
The exact proxy is useful when long trajectories dominate and
sample size is sufficiently large, but may not justify its
cost when short trajectories dominate. Even in the long mix
at N=512, a=.75 has a larger whole-grid acceptance frequency
than a=1 (.1363 vs .1233), despite its smaller median hull.
Do not claim uniform confidence-set dominance.

The script regenerates results.json (not checked in). No
observational datasets, native OpenDP implementation, or
certified floating-point arithmetic.

## Decision

Keep the simple Gram-only bound as the default research
baseline. Treat the length contrast as an optional public
design allocation justified by known workload/length
assumptions, not a choice made after inspecting private lengths.
The count/trace deficit fusion is useful even without the
contrast. Avoid further weight sweeps without a new workload.
Next study arbitrary dependent scores (HAC), and general
coefficient contrasts with unknown nuisance parameters. The
sampling model here is a normalized per-trajectory estimand;
pooled per-observation regression would be a different target.
