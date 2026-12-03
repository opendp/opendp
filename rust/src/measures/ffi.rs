use std::{cmp::Ordering, ffi::c_char};

use crate::ffi::{
    any::{AnyObject, CallbackFn, Downcast, wrap_func},
    util::{ExtrinsicObject, c_bool},
};
use opendp_derive::bootstrap;

use crate::{
    core::{FfiResult, Measure},
    domains::ffi::ExtrinsicElement,
    error::Fallible,
    ffi::{
        any::AnyMeasure,
        util::{self, into_c_char_p},
    },
    measures::{
        AccountingPreference, Approximate, MaxDivergence, MultiDP, ZeroConcentratedDivergence,
    },
    traits::ProductOrd,
};

use super::{
    PrivacyBudget, PrivacyGuarantee, PrivacyProfile, RenyiDivergence, SmoothedMaxDivergence,
};

#[bootstrap(
    name = "_measure_free",
    arguments(this(do_not_convert = true)),
    returns(c_type = "FfiResult<void *>")
)]
/// Internal function. Free the memory associated with `this`.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___measure_free(this: *mut AnyMeasure) -> FfiResult<*mut ()> {
    util::into_owned(this).map(|_| ()).into()
}

#[bootstrap(
    name = "_measure_equal",
    returns(c_type = "FfiResult<bool *>", hint = "bool")
)]
/// Check whether two measures are equal.
///
/// # Arguments
/// * `left` - Measure to compare.
/// * `right` - Measure to compare.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___measure_equal(
    left: *mut AnyMeasure,
    right: *const AnyMeasure,
) -> FfiResult<*mut c_bool> {
    let status = try_as_ref!(left) == try_as_ref!(right);
    FfiResult::Ok(util::into_raw(util::from_bool(status)))
}

#[bootstrap(
    name = "measure_debug",
    arguments(this(rust_type = b"null")),
    returns(c_type = "FfiResult<char *>")
)]
/// Debug a `measure`.
///
/// # Arguments
/// * `this` - The measure to debug (stringify).
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__measure_debug(this: *mut AnyMeasure) -> FfiResult<*mut c_char> {
    let this = try_as_ref!(this);
    FfiResult::Ok(try_!(into_c_char_p(format!("{:?}", this))))
}

#[bootstrap(
    name = "measure_type",
    arguments(this(rust_type = b"null")),
    returns(c_type = "FfiResult<char *>")
)]
/// Get the type of a `measure`.
///
/// # Arguments
/// * `this` - The measure to retrieve the type from.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__measure_type(this: *mut AnyMeasure) -> FfiResult<*mut c_char> {
    let this = try_as_ref!(this);
    FfiResult::Ok(try_!(into_c_char_p(this.type_.descriptor.to_string())))
}

#[bootstrap(
    name = "measure_distance_type",
    arguments(this(rust_type = b"null")),
    returns(c_type = "FfiResult<char *>")
)]
/// Get the distance type of a `measure`.
///
/// # Arguments
/// * `this` - The measure to retrieve the distance type from.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__measure_distance_type(
    this: *mut AnyMeasure,
) -> FfiResult<*mut c_char> {
    let this = try_as_ref!(this);
    FfiResult::Ok(try_!(into_c_char_p(
        this.distance_type.descriptor.to_string()
    )))
}

#[bootstrap(name = "max_divergence")]
/// Privacy measure used to define $\epsilon$-pure differential privacy.
///
/// In the following proof definition, $d$ corresponds to $\epsilon$ when also quantified over all adjacent datasets.
/// That is, $\epsilon$ is the greatest possible $d$
/// over all pairs of adjacent datasets $x, x'$ where $Y \sim M(x)$, $Y' \sim M(x')$.
/// $M(\cdot)$ is a measurement (commonly known as a mechanism).
/// The measurement's input metric defines the notion of adjacency,
/// and the measurement's input domain defines the set of possible datasets.
///
/// # Proof Definition
///
/// For any two distributions $Y, Y'$ and any non-negative $d$,
/// $Y, Y'$ are $d$-close under the max divergence measure whenever
///
/// $D_\infty(Y, Y') = \max_{S \subseteq \textrm{Supp}(Y)} \Big[\ln \dfrac{\Pr[Y \in S]}{\Pr[Y' \in S]} \Big] \leq d$.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__max_divergence() -> FfiResult<*mut AnyMeasure> {
    Ok(AnyMeasure::new(MaxDivergence)).into()
}

#[bootstrap(
    name = "multi_dp",
    arguments(preference(c_type = "char *", rust_type = b"null", default = b"null"))
)]
/// Privacy measure that retains all independently certified representations
/// returned by a mechanism's privacy map.
///
/// # Arguments
/// * `preference` - Optional accounting preference: "pure_dp", "zcdp", or "auto".
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__multi_dp(
    preference: *const c_char,
) -> FfiResult<*mut AnyMeasure> {
    let preference = match try_!(util::to_option_str(preference)) {
        None | Some("auto") => AccountingPreference::Auto,
        Some("pure_dp") => AccountingPreference::PureDp,
        Some("zcdp") => AccountingPreference::Zcdp,
        _ => return err!(FailedCast, "unknown accounting preference").into(),
    };
    Ok(AnyMeasure::new(MultiDP::new(preference))).into()
}

#[bootstrap(name = "smoothed_max_divergence")]
/// Privacy measure used to define $\epsilon(\delta)$-approximate differential privacy.
///
/// In the following proof definition, $d$ corresponds to a privacy profile when also quantified over all adjacent datasets.
/// That is, a privacy profile $\epsilon(\delta)$ is no smaller than $d(\delta)$ for all possible choices of $\delta$,
/// and over all pairs of adjacent datasets $x, x'$ where $Y \sim M(x)$, $Y' \sim M(x')$.
/// $M(\cdot)$ is a measurement (commonly known as a mechanism).
/// The measurement's input metric defines the notion of adjacency,
/// and the measurement's input domain defines the set of possible datasets.
///
/// The distance $d$ is of type PrivacyProfile, so it can be invoked with an $\epsilon$
/// to retrieve the corresponding $\delta$.
///
/// # Proof Definition
///
/// For any two distributions $Y, Y'$ and any curve $d(\cdot)$,
/// $Y, Y'$ are $d$-close under the smoothed max divergence measure whenever,
/// for any choice of non-negative $\epsilon$, and $\delta = d(\epsilon)$,
///
/// $D_\infty^\delta(Y, Y') = \max_{S \subseteq \textrm{Supp}(Y)} \Big[\ln \dfrac{\Pr[Y \in S] + \delta}{\Pr[Y' \in S]} \Big] \leq \epsilon$.
///
/// Note that $\epsilon$ and $\delta$ are not privacy parameters $\epsilon$ and $\delta$ until quantified over all adjacent datasets,
/// as is done in the definition of a measurement.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__smoothed_max_divergence() -> FfiResult<*mut AnyMeasure> {
    Ok(AnyMeasure::new(SmoothedMaxDivergence)).into()
}

#[bootstrap(name = "fixed_smoothed_max_divergence")]
/// Privacy measure used to define $(\epsilon, \delta)$-approximate differential privacy.
///
/// In the following definition, $d$ corresponds to $(\epsilon, \delta)$ when also quantified over all adjacent datasets.
/// That is, $(\epsilon, \delta)$ is no smaller than $d$ (by product ordering),
/// over all pairs of adjacent datasets $x, x'$ where $Y \sim M(x)$, $Y' \sim M(x')$.
/// $M(\cdot)$ is a measurement (commonly known as a mechanism).
/// The measurement's input metric defines the notion of adjacency,
/// and the measurement's input domain defines the set of possible datasets.
///
/// # Proof Definition
///
/// For any two distributions $Y, Y'$ and any 2-tuple $d$ of non-negative numbers $\epsilon$ and $\delta$,
/// $Y, Y'$ are $d$-close under the fixed smoothed max divergence measure whenever
///
/// $D_\infty^\delta(Y, Y') = \max_{S \subseteq \textrm{Supp}(Y)} \Big[\ln \dfrac{\Pr[Y \in S] + \delta}{\Pr[Y' \in S]} \Big] \leq \epsilon$.
///
/// Note that this $\epsilon$ and $\delta$ are not privacy parameters $\epsilon$ and $\delta$ until quantified over all adjacent datasets,
/// as is done in the definition of a measurement.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__fixed_smoothed_max_divergence() -> FfiResult<*mut AnyMeasure> {
    Ok(AnyMeasure::new(Approximate(MaxDivergence))).into()
}

#[bootstrap(
    rust_path = "measures/struct.Approximate",
    generics(M(suppress)),
    arguments(measure(c_type = "AnyMeasure *", rust_type = b"null")),
    returns(c_type = "FfiResult<AnyMeasure *>", hint = "ApproximateDivergence")
)]
/// Privacy measure used to define $\delta$-approximate PM-differential privacy.
///
/// In the following definition, $d$ corresponds to privacy parameters $(d', \delta)$
/// when also quantified over all adjacent datasets
/// ($d'$ is the privacy parameter corresponding to privacy measure PM).
/// That is, $(d', \delta)$ is no smaller than $d$ (by product ordering),
/// over all pairs of adjacent datasets $x, x'$ where $Y \sim M(x)$, $Y' \sim M(x')$.
/// $M(\cdot)$ is a measurement (commonly known as a mechanism).
/// The measurement's input metric defines the notion of adjacency,
/// and the measurement's input domain defines the set of possible datasets.
///
/// # Arguments
/// * `measure` - inner privacy measure
///
/// # Proof Definition
///
/// For any two distributions $Y, Y'$ and 2-tuple $d = (d', \delta)$,
/// where $d'$ is the distance with respect to privacy measure PM,
/// $Y, Y'$ are $d$-close under the approximate PM measure whenever,
/// for any choice of $\delta \in [0, 1]$,
/// there exist events $E$ (depending on $Y$) and $E'$ (depending on $Y'$)
/// such that $\Pr[E] \ge 1 - \delta$, $\Pr[E'] \ge 1 - \delta$, and
///
/// $D_{\mathrm{PM}}^\delta(Y|_E, Y'|_{E'}) = D_{\mathrm{PM}}(Y|_E, Y'|_{E'})$
///
/// where $Y|_E$ denotes the distribution of $Y$ conditioned on the event $E$.
///
/// Note that this $\delta$ is not privacy parameter $\delta$ until quantified over all adjacent datasets,
/// as is done in the definition of a measurement.
fn approximate<M: Measure>(measure: M) -> Approximate<M> {
    Approximate(measure)
}

#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__approximate(
    measure: *const AnyMeasure,
) -> FfiResult<*mut AnyMeasure> {
    fn monomorphize<MO: 'static + Measure>(measure: &AnyMeasure) -> Fallible<AnyMeasure> {
        let measure = measure.downcast_ref::<MO>()?.clone();
        Ok(AnyMeasure::new(approximate(measure)))
    }

    let measure = try_as_ref!(measure);
    let MO = measure.type_.clone();

    dispatch!(
        monomorphize,
        [(
            MO,
            [
                MaxDivergence,
                SmoothedMaxDivergence,
                ZeroConcentratedDivergence,
                ExtrinsicDivergence
            ]
        )],
        (measure)
    )
    .into()
}

#[bootstrap(name = "_approximate_divergence_get_inner_measure")]
/// Retrieve the inner privacy measure of an approximate privacy measure.
///
/// # Arguments
/// * `privacy_measure` - The privacy measure to inspect
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___approximate_divergence_get_inner_measure(
    privacy_measure: *const AnyMeasure,
) -> FfiResult<*mut AnyMeasure> {
    let privacy_measure = try_as_ref!(privacy_measure);
    let M = privacy_measure.type_.clone();
    let T = try_!(M.get_atom());

    fn monomorphize<M: 'static + Measure>(privacy_measure: &AnyMeasure) -> Fallible<AnyMeasure> {
        let privacy_measure = privacy_measure.downcast_ref::<Approximate<M>>()?.clone();
        Ok(AnyMeasure::new(privacy_measure.0.clone()))
    }

    dispatch!(
        monomorphize,
        [(
            T,
            [
                MaxDivergence,
                SmoothedMaxDivergence,
                ZeroConcentratedDivergence,
                ExtrinsicDivergence
            ]
        )],
        (privacy_measure)
    )
    .into()
}

#[bootstrap(name = "zero_concentrated_divergence")]
/// Privacy measure used to define $\rho$-zero concentrated differential privacy.
///
/// In the following proof definition, $d$ corresponds to $\rho$ when also quantified over all adjacent datasets.
/// That is, $\rho$ is the greatest possible $d$
/// over all pairs of adjacent datasets $x, x'$ where $Y \sim M(x)$, $Y' \sim M(x')$.
/// $M(\cdot)$ is a measurement (commonly known as a mechanism).
/// The measurement's input metric defines the notion of adjacency,
/// and the measurement's input domain defines the set of possible datasets.
///
/// # Proof Definition
///
/// For any two distributions $Y, Y'$ and any non-negative $d$,
/// $Y, Y'$ are $d$-close under the zero-concentrated divergence measure if,
/// for every possible choice of $\alpha \in (1, \infty)$,
///
/// $D_\alpha(Y, Y') = \frac{1}{1 - \alpha} \mathbb{E}_{x \sim Y'} \Big[\ln \left( \dfrac{\Pr[Y = x]}{\Pr[Y' = x]} \right)^\alpha \Big] \leq d \cdot \alpha$.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__zero_concentrated_divergence() -> FfiResult<*mut AnyMeasure> {
    Ok(AnyMeasure::new(ZeroConcentratedDivergence)).into()
}

#[bootstrap(name = "renyi_divergence")]
/// Privacy measure used to define $\epsilon(\alpha)$-Rényi differential privacy.
///
/// In the following proof definition, $d$ corresponds to an RDP curve when also quantified over all adjacent datasets.
/// That is, an RDP curve $\epsilon(\alpha)$ is no smaller than $d(\alpha)$ for any possible choices of $\alpha$,
/// and over all pairs of adjacent datasets $x, x'$ where $Y \sim M(x)$, $Y' \sim M(x')$.
/// $M(\cdot)$ is a measurement (commonly known as a mechanism).
/// The measurement's input metric defines the notion of adjacency,
/// and the measurement's input domain defines the set of possible datasets.
///
/// # Proof Definition
///
/// For any two distributions $Y, Y'$ and any curve $d$,
/// $Y, Y'$ are $d$-close under the Rényi divergence measure if,
/// for any given $\alpha \in (1, \infty)$,
///
/// $D_\alpha(Y, Y') = \frac{1}{1 - \alpha} \mathbb{E}_{x \sim Y'} \Big[\ln \left( \dfrac{\Pr[Y = x]}{\Pr[Y' = x]} \right)^\alpha \Big] \leq d(\alpha)$
///
/// Note that this $\epsilon$ and $\alpha$ are not privacy parameters $\epsilon$ and $\alpha$ until quantified over all adjacent datasets,
/// as is done in the definition of a measurement.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__renyi_divergence() -> FfiResult<*mut AnyMeasure> {
    Ok(AnyMeasure::new(RenyiDivergence)).into()
}

#[derive(Clone)]
pub struct ExtrinsicDivergence {
    pub element: ExtrinsicElement,
}

// TODO: drop requirement for Default on privacy measures
impl Default for ExtrinsicDivergence {
    fn default() -> Self {
        Self {
            element: ExtrinsicElement::new(
                "UserDivergence".to_string(),
                ExtrinsicObject(std::ptr::null()),
            ),
        }
    }
}

impl std::fmt::Debug for ExtrinsicDivergence {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "{:?}", self.element)
    }
}

impl PartialEq for ExtrinsicDivergence {
    fn eq(&self, other: &Self) -> bool {
        self.element
            .value
            .total_cmp(&other.element.value)
            .map(|ordering| ordering == Ordering::Equal)
            .unwrap_or(false)
    }
}

impl Measure for ExtrinsicDivergence {
    type Distance = ExtrinsicObject;
}

#[bootstrap(
    name = "user_divergence",
    features("honest-but-curious"),
    arguments(
        identifier(c_type = "char *", rust_type = b"null"),
        descriptor(default = b"null", rust_type = "ExtrinsicObject")
    )
)]
/// Privacy measure with meaning defined by an OpenDP Library user (you).
///
/// Any two instances of UserDivergence are equal if their descriptors compare equal.
///
/// # Proof definition
///
/// For any two distributions $Y, Y'$ and any $d$,
/// $Y, Y'$ are $d$-close under the user divergence measure ($D_U$) if,
///
/// $D_U(Y, Y') \le d$.
///
/// For $D_U$ to qualify as a privacy measure, then for any postprocessing function $f$,
/// $D_U(Y, Y') \ge D_U(f(Y), f(Y'))$.
///
/// # Arguments
/// * `identifier` - A string description of the privacy measure.
/// * `descriptor` - Additional constraints on the privacy measure.
///
/// # Why honest-but-curious?
/// The essential requirement of a privacy measure is that it is closed under postprocessing.
/// Your privacy measure `D` must satisfy that, for any pure function `f` and any two distributions `Y, Y'`, then $D(Y, Y') \ge D(f(Y), f(Y'))$.
///
/// Beyond this, you should also consider whether your privacy measure can be used to provide meaningful privacy guarantees to your privacy units.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__user_divergence(
    identifier: *mut c_char,
    descriptor: *mut ExtrinsicObject,
) -> FfiResult<*mut AnyMeasure> {
    let value = try_as_ref!(descriptor).clone();
    let identifier = try_!(crate::ffi::util::to_str(identifier)).to_string();
    let element = ExtrinsicElement::new(identifier, value);
    Ok(AnyMeasure::new(ExtrinsicDivergence { element })).into()
}

#[bootstrap(
    name = "_extrinsic_measure_descriptor",
    arguments(measure(rust_type = b"null")),
    returns(c_type = "FfiResult<ExtrinsicObject *>")
)]
/// Retrieve the descriptor value stored in an extrinsic measure.
///
/// # Arguments
/// * `measure` - The ExtrinsicDivergence to extract the descriptor from
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___extrinsic_measure_descriptor(
    measure: *mut AnyMeasure,
) -> FfiResult<*mut ExtrinsicObject> {
    let measure = try_!(try_as_ref!(measure).downcast_ref::<ExtrinsicDivergence>()).clone();
    FfiResult::Ok(util::into_raw(measure.element.value.clone()))
}

#[bootstrap(
    name = "new_privacy_profile",
    features("contrib", "honest-but-curious"),
    arguments(curve(rust_type = "f64")),
    returns(rust_type = "PrivacyProfile")
)]
/// Construct a PrivacyProfile from a user-defined callback.
///
/// # Arguments
/// * `curve` - A privacy curve mapping epsilon to delta
///
/// # Why honest-but-curious?
///
/// The privacy profile should implement a well-defined $\delta(\epsilon)$ curve:
///
/// * monotonically decreasing
/// * rejects epsilon values that are less than zero or nan
/// * returns delta values only within $[0, 1]$
#[allow(dead_code)]
fn new_privacy_profile(curve: *const CallbackFn) -> Fallible<AnyObject> {
    let _ = curve;
    panic!("this signature only exists for code generation")
}

#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__new_privacy_profile(
    curve: *const CallbackFn,
) -> FfiResult<*mut AnyObject> {
    let curve = wrap_func(try_as_ref!(curve).clone());
    FfiResult::Ok(AnyObject::new_raw(PrivacyProfile::new(
        move |epsilon: f64| curve(&AnyObject::new(epsilon))?.downcast::<f64>(),
    )))
}

#[bootstrap(
    name = "_new_privacy_guarantee",
    features("contrib"),
    returns(rust_type = "PrivacyGuarantee")
)]
/// Construct an empty privacy guarantee.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___new_privacy_guarantee() -> FfiResult<*mut AnyObject> {
    FfiResult::Ok(AnyObject::new_raw(PrivacyGuarantee::new()))
}

#[bootstrap(
    name = "_privacy_guarantee_with_approx_dp",
    features("contrib"),
    arguments(this(rust_type = "PrivacyGuarantee")),
    returns(rust_type = "PrivacyGuarantee")
)]
/// Attach an (epsilon, delta)-DP bound.
/// The parameters are checked, but the caller must establish that the bound holds.
///
/// # Arguments
/// * `this` - The existing guarantee.
/// * `epsilon` - Finite nonnegative epsilon.
/// * `delta` - Delta in `[0, 1]`, with zero for pure DP.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___privacy_guarantee_with_approx_dp(
    this: *const AnyObject,
    epsilon: f64,
    delta: f64,
) -> FfiResult<*mut AnyObject> {
    let this = try_!(try_as_ref!(this).downcast_ref::<PrivacyGuarantee>()).clone();
    FfiResult::Ok(AnyObject::new_raw(try_!(
        this.with_approx_dp(epsilon, delta)
    )))
}

#[bootstrap(
    name = "_privacy_guarantee_with_log_profile",
    features("contrib", "honest-but-curious"),
    arguments(this(rust_type = "PrivacyGuarantee"), curve(rust_type = "Vec<f64>")),
    returns(rust_type = "PrivacyGuarantee")
)]
/// Attach a function that bounds log(delta) at each epsilon.
/// The total delta bound is `min(1, exp(curve(epsilon)) + delta_slack)`.
///
/// # Arguments
/// * `this` - The existing guarantee.
/// * `curve` - A function of a sorted list of epsilons, including duplicates.
/// * `delta_slack` - Additive slack specific to this bound.
///
/// # Why honest-but-curious?
///
/// The callback must implement conservative bounds and be functionally pure:
///
/// * It must have no side effects or dependence on mutable external state.
/// * It receives nondecreasing epsilons in `[0, infinity]`, including duplicates,
///   and must return one upper bound on log(delta) per input.
///
/// * Outputs must be nonincreasing within the batch and lie in `[-infinity, 0]`.
/// * Bounds may depend on the entire batch.
/// * Negative infinity must certify zero delta before adding slack.
///
/// Only output lengths and ranges are checked.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___privacy_guarantee_with_log_profile(
    this: *const AnyObject,
    curve: *const CallbackFn,
    delta_slack: f64,
) -> FfiResult<*mut AnyObject> {
    let this = try_!(try_as_ref!(this).downcast_ref::<PrivacyGuarantee>()).clone();
    let curve = wrap_func(try_as_ref!(curve).clone());
    let callback =
        move |epsilon: &[f64]| curve(&AnyObject::new(epsilon.to_vec()))?.downcast::<Vec<f64>>();
    FfiResult::Ok(AnyObject::new_raw(try_!(
        this.with_log_profile(callback, delta_slack)
    )))
}

#[bootstrap(
    name = "_privacy_guarantee_with_renyiDP",
    features("contrib", "honest-but-curious"),
    arguments(this(rust_type = "PrivacyGuarantee"), curve(rust_type = "Vec<f64>")),
    returns(rust_type = "PrivacyGuarantee")
)]
/// Attach an RDP bound, with delta zero for ordinary RDP.
///
/// For tight approximate-DP conversion, RDP bounds should be nondecreasing
/// in alpha and the cumulant `(alpha - 1) * RDP(alpha)` should be convex.
/// Violations may reduce search tightness but do not affect soundness.
///
/// # Why honest-but-curious?
///
/// The callback must be functionally pure, with no side effects or dependence on
/// mutable external state. It receives sorted finite orders greater than one
/// (including duplicates), and returns conservative nonnegative RDP bounds.
/// All orders must bound the same pair of distributions, in both directions.
/// With positive delta, these are the distributions conditioned on
/// fixed good events of probability at least one minus delta.
/// The bounds may depend on the entire batch. Only lengths and ranges are checked.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___privacy_guarantee_with_renyiDP(
    this: *const AnyObject,
    curve: *const CallbackFn,
    delta: f64,
) -> FfiResult<*mut AnyObject> {
    let this = try_!(try_as_ref!(this).downcast_ref::<PrivacyGuarantee>()).clone();
    let curve = wrap_func(try_as_ref!(curve).clone());
    let callback =
        move |orders: &[f64]| curve(&AnyObject::new(orders.to_vec()))?.downcast::<Vec<f64>>();
    FfiResult::Ok(AnyObject::new_raw(try_!(
        this.with_renyiDP(callback, delta)
    )))
}

#[bootstrap(
    name = "privacy_guarantee_delta",
    arguments(curve(rust_type = "PrivacyGuarantee"), epsilon(rust_type = "Vec<f64>"))
)]
/// Return delta upper bounds at the given epsilons.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__privacy_guarantee_delta(
    curve: *const AnyObject,
    epsilon: *const AnyObject,
) -> FfiResult<*mut AnyObject> {
    let epsilon = try_!(try_as_ref!(epsilon).downcast_ref::<Vec<f64>>());
    try_!(try_as_ref!(curve).downcast_ref::<PrivacyGuarantee>())
        .delta_batch(epsilon)
        .map(AnyObject::new)
        .into()
}

#[bootstrap(
    name = "privacy_guarantee_epsilon",
    arguments(curve(rust_type = "PrivacyGuarantee"), delta(rust_type = "Vec<f64>"))
)]
/// Return sufficient epsilons for the given deltas.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__privacy_guarantee_epsilon(
    curve: *const AnyObject,
    delta: *const AnyObject,
) -> FfiResult<*mut AnyObject> {
    let delta = try_!(try_as_ref!(delta).downcast_ref::<Vec<f64>>());
    try_!(try_as_ref!(curve).downcast_ref::<PrivacyGuarantee>())
        .epsilon_batch(delta)
        .map(AnyObject::new)
        .into()
}

#[bootstrap(
    name = "privacy_guarantee_log_delta",
    arguments(curve(rust_type = "PrivacyGuarantee"), epsilon(rust_type = "Vec<f64>"))
)]
/// Return log-delta upper bounds at the given epsilons.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__privacy_guarantee_log_delta(
    curve: *const AnyObject,
    epsilon: *const AnyObject,
) -> FfiResult<*mut AnyObject> {
    let epsilon = try_!(try_as_ref!(epsilon).downcast_ref::<Vec<f64>>());
    try_!(try_as_ref!(curve).downcast_ref::<PrivacyGuarantee>())
        .log_delta_batch(epsilon)
        .map(AnyObject::new)
        .into()
}

#[bootstrap(
    name = "privacy_guarantee_epsilon_from_log_delta",
    arguments(
        curve(rust_type = "PrivacyGuarantee"),
        log_delta(rust_type = "Vec<f64>")
    )
)]
/// Return sufficient epsilons for the given log-delta budgets.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures__privacy_guarantee_epsilon_from_log_delta(
    curve: *const AnyObject,
    log_delta: *const AnyObject,
) -> FfiResult<*mut AnyObject> {
    let log_delta = try_!(try_as_ref!(log_delta).downcast_ref::<Vec<f64>>());
    try_!(try_as_ref!(curve).downcast_ref::<PrivacyGuarantee>())
        .epsilon_from_log_delta_batch(log_delta)
        .map(AnyObject::new)
        .into()
}

#[bootstrap(
    name = "_privacy_guarantee_with_zCDP",
    features("contrib"),
    arguments(this(rust_type = "PrivacyGuarantee"), delta(default = 0.0)),
    returns(rust_type = "PrivacyGuarantee")
)]
/// Attach a rho-zCDP bound, with delta zero for ordinary zCDP.
/// Positive delta has the same good-event interpretation as RDP.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___privacy_guarantee_with_zCDP(
    this: *const AnyObject,
    rho: f64,
    delta: f64,
) -> FfiResult<*mut AnyObject> {
    let this = try_!(try_as_ref!(this).downcast_ref::<PrivacyGuarantee>()).clone();
    FfiResult::Ok(AnyObject::new_raw(try_!(this.with_zCDP(rho, delta))))
}

#[bootstrap(
    name = "_privacy_guarantee_with_gaussianDP",
    features("contrib", "idealized-numerics"),
    arguments(this(rust_type = "PrivacyGuarantee")),
    returns(rust_type = "PrivacyGuarantee")
)]
/// Attach the Gaussian-DP representation corresponding to `mu`.
#[cfg(feature = "idealized-numerics")]
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___privacy_guarantee_with_gaussianDP(
    this: *const AnyObject,
    mu: f64,
) -> FfiResult<*mut AnyObject> {
    let this = try_!(try_as_ref!(this).downcast_ref::<PrivacyGuarantee>()).clone();
    FfiResult::Ok(AnyObject::new_raw(try_!(this.with_gaussianDP(mu))))
}

#[bootstrap(
    name = "_new_privacy_budget",
    features("contrib"),
    arguments(kind(rust_type = "String"), parameters(rust_type = "Vec<f64>")),
    returns(rust_type = "PrivacyBudget")
)]
/// Construct a fixed numeric privacy budget.
/// # Arguments
/// * `kind` - One of approx_dp, zCDP, or renyiDP.
/// * `parameters` - Parameters for the chosen budget.
#[unsafe(no_mangle)]
pub extern "C" fn opendp_measures___new_privacy_budget(
    kind: *const c_char,
    parameters: *const AnyObject,
) -> FfiResult<*mut AnyObject> {
    let kind = try_!(util::to_str(kind));
    let parameters = try_!(try_as_ref!(parameters).downcast_ref::<Vec<f64>>());
    let budget = match (kind, parameters.as_slice()) {
        ("approx_dp", &[epsilon, delta]) => PrivacyBudget::ApproxDP(epsilon, delta),
        ("zCDP", &[rho, delta]) => PrivacyBudget::ZCDP(rho, delta),
        ("renyiDP", &[order, epsilon, delta]) => PrivacyBudget::RenyiDP(order, epsilon, delta),
        _ => {
            return err!(FailedMap, "invalid privacy budget kind or parameter count").into();
        }
    };
    try_!(budget.validate());
    FfiResult::Ok(AnyObject::new_raw(budget))
}
