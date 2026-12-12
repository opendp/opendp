use opendp_derive::bootstrap;
use std::os::raw::c_char;

use crate::{
    core::{FfiResult, Function, Measure, Measurement, PrivacyMap},
    error::Fallible,
    ffi::{
        any::{AnyDomain, AnyMeasure, AnyMeasurement, AnyMetric, AnyObject, Downcast},
        util::{self, Type, to_str},
    },
    measures::{MaxDivergence, RenyiDivergence},
    traits::RoundCast,
};

use super::{PrivateCandidateMeasure, Repetitions};

fn to_f64<T: 'static>(obj: AnyObject) -> Fallible<f64>
where
    f64: RoundCast<T>,
{
    f64::round_cast(obj.downcast::<T>()?)
}

// Adapt the FFI's dynamically typed scored candidate to the strongly typed
// (score, candidate) representation expected by both selection algorithms.
fn into_scored_measurement<MO: 'static + Measure>(
    measurement: &AnyMeasurement,
) -> Fallible<Measurement<AnyDomain, AnyMetric, MO, (f64, AnyObject)>> {
    let function = measurement.function.clone();
    let privacy_map = measurement.privacy_map.clone();

    Measurement::new(
        measurement.input_domain.clone(),
        measurement.input_metric.clone(),
        measurement.output_measure.downcast_ref::<MO>()?.clone(),
        Function::new_fallible(move |arg: &AnyObject| {
            let release = function.eval(arg)?;
            Ok(if release.type_ == Type::of::<(f64, AnyObject)>() {
                release.downcast::<(f64, AnyObject)>()?
            } else if let Ok(val) = release.downcast::<Vec<AnyObject>>() {
                if let Ok([score, value]) = <[AnyObject; 2]>::try_from(val) {
                    let score = dispatch!(to_f64, [(score.type_, @numbers)], (score));
                    (score.unwrap_or(f64::NAN), value)
                } else {
                    (f64::NAN, AnyObject::new(()))
                }
            } else {
                (f64::NAN, AnyObject::new(()))
            })
        }),
        PrivacyMap::new_fallible(move |d_in: &AnyObject| privacy_map.eval(d_in)?.downcast()),
    )
}

fn into_any_measurement<MO: 'static + Measure>(
    measurement: Measurement<AnyDomain, AnyMetric, MO, Option<(f64, AnyObject)>>,
) -> Fallible<AnyMeasurement> {
    let privacy_map = measurement.privacy_map.clone();
    let function = measurement.function.clone();

    Measurement::new(
        measurement.input_domain.clone(),
        measurement.input_metric.clone(),
        AnyMeasure::new(measurement.output_measure.clone()),
        Function::new_fallible(move |arg: &AnyObject| function.eval(arg).map(AnyObject::new)),
        PrivacyMap::new_fallible(move |d_in: &AnyObject| {
            privacy_map.eval(d_in).map(AnyObject::new)
        }),
    )
}

fn monomorphize<MO: 'static + Measure + PrivateCandidateMeasure>(
    measurement: &AnyMeasurement,
    mean: f64,
    threshold: Option<f64>,
    repetitions: Repetitions,
) -> Fallible<AnyMeasurement> {
    let scored = into_scored_measurement::<MO>(measurement)?;
    let selected = super::make_select_private_candidate_impl(scored, mean, threshold, repetitions)?;
    into_any_measurement(selected)
}

fn parse_repetitions(distribution: &str, eta: Option<f64>) -> Fallible<Repetitions> {
    match distribution {
        "negative_binomial" => Ok(Repetitions::NegativeBinomial {
            eta: eta.unwrap_or(1.0),
        }),
        "poisson" => {
            if eta.is_some() {
                return fallible!(FFI, "eta must be omitted when distribution is \"poisson\"");
            }
            Ok(Repetitions::Poisson)
        }
        _ => fallible!(FFI, "unrecognized distribution value: {}", distribution),
    }
}

fn parse_eta(eta: *const AnyObject) -> Fallible<Option<f64>> {
    util::as_ref(eta)
        .map(|param| param.downcast_ref::<f64>().copied())
        .transpose()
}

#[bootstrap(
    features("contrib"),
    arguments(
        distribution(c_type = "char *", default = "negative_binomial"),
        eta(c_type = "AnyObject *", default = b"null")
    )
)]
/// Select the first private candidate whose score is at least `min_score`, or None.
/// `measurement` releases a pair `(score, candidate)` with a numeric score converted to f64.
/// `mean_repetitions` bounds the expected number of invocations.
/// Negative-binomial rate rounding may reduce the actual mean, especially near eta = -1.
/// Only the selected output is accounted for, not intermediate releases, timing or failures.
/// `distribution` is "negative_binomial" or "poisson".
/// For negative binomial, `eta` must be in (-1, 1] and defaults to 1 (geometric).
/// For Poisson, omit `eta` and use a Rényi-DP base measurement.
/// Geometric threshold selection uses the tighter conditional-selection bound.
///
/// # Arguments
/// * `measurement` - A measurement releasing a pair of (score, candidate).
/// * `mean_repetitions` - Upper bound on the expected number of invocations.
/// * `min_score` - Minimum acceptable score.
/// * `distribution` - Repetition distribution (negative_binomial or poisson).
/// * `eta` - Negative-binomial shape in (-1, 1], defaults to 1; omit for Poisson.
fn make_select_private_candidate_at_least(
    measurement: &AnyMeasurement,
    mean_repetitions: f64,
    min_score: f64,
    distribution: String,
    eta: Option<f64>,
) -> Fallible<AnyMeasurement> {
    let repetitions = parse_repetitions(&distribution, eta)?;
    let MO_ = measurement.output_measure.type_.clone();
    dispatch!(
        monomorphize,
        [(MO_, [MaxDivergence, RenyiDivergence])],
        (measurement, mean_repetitions, Some(min_score), repetitions)
    )
}

#[unsafe(no_mangle)]
pub extern "C" fn opendp_combinators__make_select_private_candidate_at_least(
    measurement: *const AnyMeasurement,
    mean_repetitions: f64,
    min_score: f64,
    distribution: *const c_char,
    eta: *const AnyObject,
) -> FfiResult<*mut AnyMeasurement> {
    FfiResult::from(make_select_private_candidate_at_least(
        try_as_ref!(measurement),
        mean_repetitions,
        min_score,
        try_!(to_str(distribution)).to_string(),
        try_!(parse_eta(eta)),
    ))
}

#[bootstrap(
    features("contrib"),
    arguments(
        distribution(c_type = "char *", default = "negative_binomial"),
        eta(c_type = "AnyObject *", default = b"null")
    )
)]
/// Return the highest-scoring private candidate among a random number of draws.
/// `measurement` releases a pair `(score, candidate)` with a numeric score converted to f64.
/// `mean_repetitions` bounds the expected number of invocations.
/// Negative-binomial rate rounding may reduce the actual mean, especially near eta = -1.
/// Only the selected output is accounted for, not intermediate releases, timing or failures.
/// `distribution` is "negative_binomial" or "poisson".
/// For negative binomial, `eta` must be in (-1, 1] and defaults to 1 (geometric).
/// For Poisson, omit `eta` and use a Rényi-DP base measurement.
/// NaN scores are ignored; ties favor the latest draw. Returns None if no valid score is drawn.
///
/// # Arguments
/// * `measurement` - A measurement releasing a pair of (score, candidate).
/// * `mean_repetitions` - Upper bound on the expected number of invocations.
/// * `distribution` - Repetition distribution (negative_binomial or poisson).
/// * `eta` - Negative-binomial shape in (-1, 1], defaults to 1; omit for Poisson.
fn make_select_private_candidate_best(
    measurement: &AnyMeasurement,
    mean_repetitions: f64,
    distribution: String,
    eta: Option<f64>,
) -> Fallible<AnyMeasurement> {
    let repetitions = parse_repetitions(&distribution, eta)?;
    let MO_ = measurement.output_measure.type_.clone();
    dispatch!(
        monomorphize,
        [(MO_, [MaxDivergence, RenyiDivergence])],
        (measurement, mean_repetitions, None, repetitions)
    )
}

#[unsafe(no_mangle)]
pub extern "C" fn opendp_combinators__make_select_private_candidate_best(
    measurement: *const AnyMeasurement,
    mean_repetitions: f64,
    distribution: *const c_char,
    eta: *const AnyObject,
) -> FfiResult<*mut AnyMeasurement> {
    FfiResult::from(make_select_private_candidate_best(
        try_as_ref!(measurement),
        mean_repetitions,
        try_!(to_str(distribution)).to_string(),
        try_!(parse_eta(eta)),
    ))
}

fn make_select_private_candidate(
    measurement: &AnyMeasurement,
    stop_probability: f64,
    threshold: f64,
) -> Fallible<AnyMeasurement> {
    let scored = into_scored_measurement::<MaxDivergence>(measurement)?;
    #[allow(deprecated)]
    let selected = super::make_select_private_candidate(scored, stop_probability, threshold)?;
    into_any_measurement(selected)
}

#[unsafe(no_mangle)]
pub extern "C" fn opendp_combinators__make_select_private_candidate(
    measurement: *const AnyMeasurement,
    stop_probability: f64,
    threshold: f64,
) -> FfiResult<*mut AnyMeasurement> {
    FfiResult::from(make_select_private_candidate(
        try_as_ref!(measurement),
        stop_probability,
        threshold,
    ))
}
