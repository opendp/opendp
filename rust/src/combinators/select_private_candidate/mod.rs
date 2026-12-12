use crate::{
    core::{Domain, Function, Measurement, Metric, MetricSpace, PrivacyMap},
    error::Fallible,
    measures::MaxDivergence,
    traits::{CastInternalRational, InfMul, samplers::sample_bernoulli_rational},
};
use dashu::rational::RBig;
use opendp_derive::bootstrap;
use std::fmt::Debug;

#[cfg(feature = "ffi")]
mod ffi;

#[cfg(test)]
mod test;

/// Repetition law for private candidate selection.
#[derive(Clone, Debug)]
pub enum Repetitions {
    NegativeBinomial { eta: f64 },
}

impl Repetitions {
    #[allow(non_upper_case_globals)]
    pub const Geometric: Self = Self::NegativeBinomial { eta: 1.0 };
}

impl Default for Repetitions {
    fn default() -> Self {
        Self::Geometric
    }
}

/// Return the first private candidate whose score is at least `min_score`.
///
/// The expected number of invocations is at most `mean_repetitions`.
/// Geometric repetitions stop with probability 1 / mean_repetitions after each failure.
/// A base measurement satisfying epsilon-DP yields a 2*epsilon-DP measurement.
pub fn make_select_private_candidate_at_least<
    DI: 'static + Domain,
    MI: 'static + Metric,
    TO: 'static + Debug,
>(
    measurement: Measurement<DI, MI, MaxDivergence, (f64, TO)>,
    mean_repetitions: f64,
    min_score: f64,
    distribution: Repetitions,
) -> Fallible<Measurement<DI, MI, MaxDivergence, Option<(f64, TO)>>>
where
    (DI, MI): MetricSpace,
{
    if !mean_repetitions.is_finite() || mean_repetitions < 1.0 {
        return fallible!(
            MakeMeasurement,
            "mean_repetitions must be finite and at least 1"
        );
    }
    if !min_score.is_finite() {
        return fallible!(MakeMeasurement, "min_score must be finite");
    }
    let Repetitions::NegativeBinomial { eta } = distribution;
    if eta != 1.0 {
        return fallible!(MakeMeasurement, "only geometric repetitions are supported");
    }

    let stop_probability = RBig::ONE / mean_repetitions.into_rational()?;
    let function = measurement.function.clone();
    let privacy_map = measurement.privacy_map.clone();
    let factor = if mean_repetitions == 1.0 { 1.0 } else { 2.0 };

    Measurement::new(
        measurement.input_domain.clone(),
        measurement.input_metric.clone(),
        measurement.output_measure.clone(),
        Function::new_fallible(move |arg| {
            loop {
                let next = function.eval(arg)?;
                if next.0 >= min_score {
                    return Ok(Some(next));
                }
                if stop_probability == RBig::ONE
                    || sample_bernoulli_rational(stop_probability.clone())?
                {
                    return Ok(None);
                }
            }
        }),
        PrivacyMap::new_fallible(move |d_in| privacy_map.eval(d_in)?.inf_mul(&factor)),
    )
}

#[bootstrap(
    features("contrib"),
    arguments(measurement(rust_type = "AnyMeasurement"),),
    generics(DI(suppress), MI(suppress), TO(suppress))
)]
#[deprecated(
    since = "0.16.0",
    note = "Use make_select_private_candidate_at_least instead"
)]
/// Legacy thresholded private selection with a geometric stopping probability.
///
/// Delegates to [`make_select_private_candidate_at_least`] with
/// `mean_repetitions = 1 / stop_probability` and geometric repetitions.
/// The stopping probability must be in `(0, 1)` with a finite reciprocal.
///
/// # Arguments
/// * `measurement` - A measurement releasing a pair of (score, candidate).
/// * `stop_probability` - Probability of stopping after a failed draw.
/// * `threshold` - Minimum acceptable score.
pub fn make_select_private_candidate<
    DI: 'static + Domain,
    MI: 'static + Metric,
    TO: 'static + Debug,
>(
    measurement: Measurement<DI, MI, MaxDivergence, (f64, TO)>,
    stop_probability: f64,
    threshold: f64,
) -> Fallible<Measurement<DI, MI, MaxDivergence, Option<(f64, TO)>>>
where
    (DI, MI): MetricSpace,
{
    if !(0.0 < stop_probability && stop_probability < 1.0) {
        return fallible!(MakeMeasurement, "stop_probability must be in (0, 1)");
    }
    make_select_private_candidate_at_least(
        measurement,
        stop_probability.recip(),
        threshold,
        Repetitions::Geometric,
    )
}
