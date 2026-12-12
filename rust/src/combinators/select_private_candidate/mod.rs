use crate::{
    core::{Domain, Function, Measure, Measurement, Metric, MetricSpace, PrivacyMap},
    error::Fallible,
    measures::{MaxDivergence, RenyiDivergence},
    traits::{
        CastInternalRational, SInterval,
        samplers::{
            negative_binomial::sample_truncated_negative_binomial_rational,
            poisson::sample_poisson, sample_bernoulli_rational,
        },
    },
};
use dashu::{integer::UBig, rational::RBig};
use opendp_derive::bootstrap;
use std::fmt::Debug;

#[cfg(feature = "ffi")]
mod ffi;

#[cfg(test)]
mod test;

mod bounds;

use bounds::{RdpAccountant, solve_nb_x_from_mean};
use private::ResolvedRepetitions;

/// Repetition law for repeated private candidate selection.
///
/// `Poisson` uses a Poisson repetition count with mean `mean >= 1`.
/// `NegativeBinomial { eta }` uses the Papernot--Steinke truncated negative-binomial family,
/// with `-1 < eta <= 1`, `eta = 1` corresponding to the geometric case and `eta = 0` corresponding to the
/// logarithmic case. The rate is rounded conservatively to f64, so the actual
/// mean may be substantially smaller than requested when eta is close to -1.
#[derive(Clone, Debug)]
pub enum Repetitions {
    Poisson,
    NegativeBinomial { eta: f64 },
}

impl Repetitions {
    #[allow(non_upper_case_globals)]
    pub const Geometric: Self = Self::NegativeBinomial { eta: 1.0 };

    #[allow(non_upper_case_globals)]
    pub const Logarithmic: Self = Self::NegativeBinomial { eta: 0.0 };

    // Resolve a law whose expected count is at most the requested mean.
    fn resolve(self, mean: f64) -> Fallible<ResolvedRepetitions> {
        match self {
            Self::Poisson => Ok(ResolvedRepetitions::Poisson { mean }),
            Self::NegativeBinomial { eta } => {
                if !(-1.0 < eta && eta <= 1.0) {
                    return fallible!(MakeMeasurement, "eta must be in (-1, 1]");
                }
                if mean == 1.0 {
                    return Ok(ResolvedRepetitions::FixedOne);
                }

                let x = solve_nb_x_from_mean(mean, eta)?;
                Ok(ResolvedRepetitions::NegativeBinomial { eta, x, mean })
            }
        }
    }
}

impl Default for Repetitions {
    fn default() -> Self {
        Self::Geometric
    }
}

fn make_select_private_candidate_impl<
    DI: 'static + Domain,
    MI: 'static + Metric,
    MO: 'static + PrivateCandidateMeasure,
    TO: 'static + Debug,
>(
    measurement: Measurement<DI, MI, MO, (f64, TO)>,
    mean: f64,
    threshold: Option<f64>,
    distribution: Repetitions,
) -> Fallible<Measurement<DI, MI, MO, Option<(f64, TO)>>>
where
    (DI, MI): MetricSpace,
{
    if !mean.is_finite() || mean < 1.0 {
        return fallible!(
            MakeMeasurement,
            "mean_repetitions must be finite and at least 1"
        );
    }
    if threshold.is_some_and(|score| !score.is_finite()) {
        return fallible!(MakeMeasurement, "min_score must be finite");
    }
    let repetitions = match (threshold, &distribution) {
        (Some(_), Repetitions::NegativeBinomial { eta }) if *eta == 1.0 && mean > 1.0 => {
            ResolvedRepetitions::GeometricThreshold {
                mean,
                stop_probability: RBig::ONE / mean.into_rational()?,
            }
        }
        _ => distribution.resolve(mean)?,
    };

    let function = measurement.function.clone();
    let privacy_map =
        <MO as private::Sealed>::new_privacy_map(measurement.privacy_map.clone(), &repetitions)?;

    Measurement::new(
        measurement.input_domain.clone(),
        measurement.input_metric.clone(),
        measurement.output_measure.clone(),
        Function::new_fallible(move |arg| {
            if let (
                Some(min_score),
                ResolvedRepetitions::GeometricThreshold {
                    stop_probability, ..
                },
            ) = (threshold, &repetitions)
            {
                loop {
                    let next = function.eval(arg)?;
                    if next.0 >= min_score {
                        return Ok(Some(next));
                    }
                    if sample_bernoulli_rational(stop_probability.clone())? {
                        return Ok(None);
                    }
                }
            }
            select_candidates(repetitions.sample()?, threshold, || function.eval(arg))
        }),
        privacy_map,
    )
}

/// Return the first private candidate whose score is at least `min_score`.
///
/// The expected number of invocations is at most `mean_repetitions`.
/// Geometric repetitions use a memoryless stop bit and the tighter conditional bound.
/// Other laws use the corresponding best-selection bound on binary passing scores.
/// Accepts base measurements under pure DP or Rényi DP, subject to the repetition law.
pub fn make_select_private_candidate_at_least<
    DI: 'static + Domain,
    MI: 'static + Metric,
    MO: 'static + PrivateCandidateMeasure,
    TO: 'static + Debug,
>(
    measurement: Measurement<DI, MI, MO, (f64, TO)>,
    mean_repetitions: f64,
    min_score: f64,
    distribution: Repetitions,
) -> Fallible<Measurement<DI, MI, MO, Option<(f64, TO)>>>
where
    (DI, MI): MetricSpace,
{
    make_select_private_candidate_impl(measurement, mean_repetitions, Some(min_score), distribution)
}

/// Return the highest-scoring private candidate among a random number of candidates.
/// Ignores NaN scores, breaking ties in favor of the latest draw.
/// Returns `None` if no valid score is drawn.
///
/// The `mean_repetitions` bounds the expected repetition count; `distribution` selects its law.
/// Accepts base measurements under pure DP or Rényi DP, subject to the
/// distribution-specific privacy analysis.
pub fn make_select_private_candidate_best<
    DI: 'static + Domain,
    MI: 'static + Metric,
    MO: 'static + PrivateCandidateMeasure,
    TO: 'static + Debug,
>(
    measurement: Measurement<DI, MI, MO, (f64, TO)>,
    mean_repetitions: f64,
    distribution: Repetitions,
) -> Fallible<Measurement<DI, MI, MO, Option<(f64, TO)>>>
where
    (DI, MI): MetricSpace,
{
    make_select_private_candidate_impl(measurement, mean_repetitions, None, distribution)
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

impl ResolvedRepetitions {
    /// Sample exactly from the resolved repetition law.
    fn sample(&self) -> Fallible<UBig> {
        match self {
            Self::GeometricThreshold { .. } => {
                unreachable!("threshold selection samples stop bits")
            }
            Self::FixedOne => Ok(UBig::ONE),
            Self::Poisson { mean } => sample_poisson(RBig::try_from(*mean)?),
            Self::NegativeBinomial { eta, x, .. } => {
                let x_r = RBig::try_from(*x)?;
                sample_truncated_negative_binomial_rational(eta.into_rational()?, x_r)
            }
        }
    }
}

// Select from an already sampled repetition budget.
fn select_candidates<T>(
    mut remaining: UBig,
    threshold: Option<f64>,
    mut draw: impl FnMut() -> Fallible<(f64, T)>,
) -> Fallible<Option<(f64, T)>> {
    let mut best = None;
    while remaining > UBig::ZERO {
        let next = draw()?;
        if let Some(min_score) = threshold {
            if next.0 >= min_score {
                return Ok(Some(next));
            }
        } else {
            best = choose(best, next);
        }
        remaining -= UBig::ONE;
    }
    Ok(best)
}

/// Keep the highest non-NaN score, breaking ties in favor of the latest draw.
fn choose<T>(best: Option<(f64, T)>, next: (f64, T)) -> Option<(f64, T)> {
    if next.0.is_nan() {
        return best;
    }

    let Some(best) = best else { return Some(next) };
    Some(if best.0 > next.0 { best } else { next })
}

mod private {
    use crate::{
        core::{Measure, Metric, PrivacyMap},
        error::Fallible,
    };

    use dashu::rational::RBig;

    #[derive(Clone, Debug)]
    pub enum ResolvedRepetitions {
        GeometricThreshold { mean: f64, stop_probability: RBig },
        FixedOne,
        Poisson { mean: f64 },
        NegativeBinomial { eta: f64, x: f64, mean: f64 },
    }

    pub trait Sealed: Measure {
        fn new_privacy_map<MI: 'static + Metric>(
            base_map: PrivacyMap<MI, Self>,
            repetitions: &ResolvedRepetitions,
        ) -> Fallible<PrivacyMap<MI, Self>>;
    }
}

/// Privacy measures supported by repeated private candidate selection.
///
/// Only the implementations supplied by OpenDP are supported.
pub trait PrivateCandidateMeasure: Measure + private::Sealed {}

impl PrivateCandidateMeasure for MaxDivergence {}
impl PrivateCandidateMeasure for RenyiDivergence {}

impl private::Sealed for MaxDivergence {
    fn new_privacy_map<MI: 'static + Metric>(
        base_map: PrivacyMap<MI, Self>,
        repetitions: &ResolvedRepetitions,
    ) -> Fallible<PrivacyMap<MI, Self>> {
        let factor = match repetitions {
            ResolvedRepetitions::FixedOne => return Ok(base_map),
            ResolvedRepetitions::GeometricThreshold { .. } => SInterval::point(2.0)?,
            ResolvedRepetitions::NegativeBinomial { eta, .. } => {
                (SInterval::point(2.0)? + SInterval::point(*eta)?)?
            }
            ResolvedRepetitions::Poisson { .. } => {
                return fallible!(MakeMeasurement, "Poisson selection requires Rényi DP");
            }
        };
        Ok(PrivacyMap::new_fallible(move |d_in| {
            (SInterval::point(base_map.eval(d_in)?)? * factor.clone())?.upper_f64()
        }))
    }
}

impl private::Sealed for RenyiDivergence {
    fn new_privacy_map<MI: 'static + Metric>(
        base_map: PrivacyMap<MI, Self>,
        repetitions: &ResolvedRepetitions,
    ) -> Fallible<PrivacyMap<MI, Self>> {
        let accountant = match repetitions {
            ResolvedRepetitions::FixedOne => return Ok(base_map),
            ResolvedRepetitions::GeometricThreshold { mean, .. } => {
                RdpAccountant::conditional(*mean)?
            }
            ResolvedRepetitions::NegativeBinomial { eta, x, mean } => {
                RdpAccountant::negative_binomial(*eta, *x, *mean)?
            }
            ResolvedRepetitions::Poisson { mean } => RdpAccountant::poisson(*mean)?,
        };

        Ok(PrivacyMap::new_fallible(move |d_in| {
            accountant.curve(base_map.eval(d_in)?)
        }))
    }
}
