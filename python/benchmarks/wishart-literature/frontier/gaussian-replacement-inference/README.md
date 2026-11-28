# Gaussian quadratic moments: replacement calibration and score inference

Research experiments; no native OpenDP execution or production changes.
Requires NumPy, SciPy, threadpoolctl. Run replacement.py, score_inference.py,
and iv_score.py. The two imported scripts are retained unchanged from the
previous multivariate study for reproducibility. Each experiment writes JSON.

## Fixed-size multivariate regression

For unit L2 bounded x,y, z=(x,y,1), u=||x||², v=||y||²,

    ||zz' - ww'||_F² = (1+u+v)² + (1+u'+v')² - 2(z·w)² <= 18.

The bound is tight when both rows have unit block norms and are orthogonal
as augmented vectors (possible if at least one block has dimension >=2).
For d=q=1 the bound is safe but need not be sharp. With public count, omit
its constant coordinate. Add scalar energy information K, bounding squared
sensitivity by the expression above after dropping the negative term and
adding (u-u',v-v')^T K (u-u',v-v'). For K PSD this upper envelope is convex;
its 16 corners suffice. K=4I and K=[[4.5,-.5],[-.5,4.5]] both give 18.
The latter dominates the former in PSD order. This is not a characterization
of the entire feasible replacement information region.

Use scalar precision (diag(1/d,1/q)+K)/18; all remaining block precisions
are unchanged from the normalized isotropic Gram baseline. The simulation
factors this small matrix rather than sampling redundant energies. 288
configurations, 8 paired replicates, 6912 evaluations. The solver uses a
one-sided Gaussian matrix-series floor computed from actual noise covariance.
Results are ratios of trial-mean squared errors (empirical design prediction,
intercept, residual covariance, residual trace), medians across configurations.
For the independent and correlated strategies respectively, median ratios:
(1.0017,1.0015,.9449,.6668), (1.0017,1.0014,.9455,.6652).

### Generalization to k bounded blocks

For z=(x_1,...,x_k,1), with u_i=||x_i||²<=1, the squared addition
sensitivity of its Gram is (k+1)². Add independent deficit statistics
sqrt(k+2)*(1-u_i). By separate convexity the maximum is at corners;
if j blocks have zero energy, squared contribution is
(k+1-j)²+(k+2)j <= (k+1)², since the difference is j(k-j).
For fixed size, use energy differences instead. On pairs of corners,
||u-u'||²<=j+j', so the same argument gives 2(k+1)² as a replacement
bound, dropping the negative inner product term. This is tight when
orthogonal fully saturated augmented rows exist; otherwise conservative.

More generally select only required block cross products and first moments.
For separately bounded vector blocks and invariant precisions the squared
addition norm is a sum of A_i(1-1/d_i)u_i², B_i u_i,
C_ij u_i u_j and a PSD quadratic in affine scalar energy/count coordinates.
It is separately convex and the exact maximum is over the 2^k corners,
provided block vectors may vary independently. Shared covariates and
other restrictions change attainability. This is a straightforward route
to IV and other quadratic models, not a general replacement oracle.

## Finite-sample score-test confidence sets

Fixed design, public n, scalar no-intercept conditional-mean regression,
independent bounded y_i with E[y_i|x_i]=beta*x_i, |x_i|,|y_i|<=1.
For true beta, sampling score sum_i x_i(y_i-beta*x_i) is conditionally
sub-Gaussian with proxy G=sum x_i² by Hoeffding's lemma. Independent
Gaussian privacy noise adds proxy v_C+beta²v_G-2beta cov_GC. Obtain an
upper confidence bound U on G from its noisy value plus the appropriate
one-sided Gaussian quantile, clipped to [0,n], spending gamma failure
probability. On U>=G, rejection at threshold based on U implies rejection
at deterministic G threshold. The union bound gives coverage >=1-alpha
with delta=alpha-gamma for the score. No independence of U and score is
needed. All quantities are postprocessing; coverage is under the model,
not a consequence of DP itself. The result is a set given by a quadratic
inequality, possibly unbounded/disconnected. Code uses independent noise;
its inversion routine computes bounded-set width or infinity and coverage
by the inequality, not endpoints of disconnected sets.

Scalar fixed-size Gram and cross encoding weights 1, 1/sqrt(2), squared
replacement sensitivity 2 (the sharp scalar joint bound at the transition).
At rho, v_G=1/rho, v_C=2/rho. Public n upper bound or private G upper bound
(gamma=.005); nominal 95% sets. Binary conditional outcomes with exact
mean, beta=0 or .6; n=128,512,2048; rho=.1,1,8; feature RMS=.03,.1,.4
before clipping. 54 configurations x 4000 fits = 216000 replicates. Delta
method is a plug-in with floored Gram, RSS and Gaussian noise propagation.
The score tests overcover substantially (minimum observed coverage .992
with private upper bound); mean unbounded fractions .8560,.3330,.00004
by RMS. Delta minimum observed coverage .9435. Scores are conservative;
no claim of narrower intervals than delta. This example is one-dimensional;
vector/nuisance-parameter inference and stronger tail bounds remain open.

## Just-identified instrumental variables

For scalar instrument z, regressor x, response y, moment condition
E[z(y-beta*x)]=0, use private B=sum zx and C=sum zy. A public bound on
|z(y-beta*x)| gives a sampling sub-Gaussian proxy under independent
mean-zero scores. Invert the same quadratic inequality using B in place
of G. In the experiment z,u,e are independent Rademacher variables,
x=strength*z+.35*u, y=.5*x+.25*u+.2*e, all bounded by one. Conditional
on instruments, the score at truth has bound .45 and the sharper known
proxy .25²+.2² per row. x is endogenous (correlated with residual).
Only B,C are required. Their squared replacement sensitivity is at most 8,
so independent noise variance 4/rho per coordinate suffices. Compare
conservative bounded-error and sharper model-proxy score sets to a Wald
interval using oracle sampling variance (favorable comparison). 36
configurations x 4000 fits=144000 replicates. All score sets have a
finite-sample guarantee with their respective assumptions. Weak instruments
frequently produce unbounded sets; this does not mean that all finite sets
identify a unique plausible structural model. No nuisance intercept, multiple
instruments, or weak-IV robust covariance estimator is implemented.

The next useful steps are multivariate moment integration, confidence sets
for coefficient contrasts with nuisance parameters, sharper valid test
thresholds, and overidentified IV/GMM using the exact multi-block addition
sensitivity geometry. Keep numerical optimizers offline until demonstrated
need for a runtime mechanism. All experiments here are ideal real-arithmetic
calibration and synthetic NumPy simulations, not privacy-certified encodings.
