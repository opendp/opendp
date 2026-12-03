#[cfg(feature = "ffi")]
mod ffi;

use std::collections::HashSet;

use opendp_derive::bootstrap;

use crate::core::{CertifiedMeasurement, Function, Measurement, PrivacyMap};
use crate::domains::AtomDomain;
use crate::error::Fallible;
use crate::measures::MaxDivergence;
use crate::metrics::{DiscreteDistance, IntDistance};
use crate::traits::samplers::{
    bernoulli_u64_from_tape, bernoulli_u64_probability, bernoulli_u64_threshold,
    bernoulli_u64_threshold_from_bits, sample_bernoulli_u64,
};
use crate::traits::{ExactIntCast, Hashable, InfDiv, InfLn1P, InfMul, InfSub, SInterval};

#[bootstrap(features("contrib"))]
/// Make a Measurement that implements randomized response on a boolean value.
///
/// # Citations
/// * [Warner65 Randomized Response: A Survey Technique for Eliminating Evasive Answer Bias](https://doi.org/10.1080/01621459.1965.10480775)
///
/// # Runtime
/// Per release, runtime is `O(1)`.
///
/// # Utility
/// The released bit matches the input with probability `prob`,
/// so the expected 0-1 loss is `O(1 - prob)`.
///
/// # Arguments
/// * `prob` - Probability of returning the correct answer. Must be in `[0.5, 1]`
pub fn make_randomized_response_bool(
    prob: f64,
) -> Fallible<Measurement<AtomDomain<bool>, DiscreteDistance, MaxDivergence, bool>> {
    make_randomized_response_bool_certified(prob)?.into_measurement()
}

/// Bit pattern of `0.5_f64`.
const HALF_BITS: u64 = 0x3FE0_0000_0000_0000;
/// Bit pattern of `1.0_f64`.
const ONE_BITS: u64 = 0x3FF0_0000_0000_0000;
/// Bit pattern of `f64::INFINITY`.
const INFINITY_BITS: u64 = 0x7FF0_0000_0000_0000;

/// Randomized response on a boolean, before erasure.
///
/// The function and privacy map are the concrete closures of the released measurement.
/// The Hax precondition of `CertifiedMeasurement::new` (the privacy guarantee of these closures)
/// is proved in Lean for every `prob` that passes the range check.
///
/// Float values are handled through their bit patterns,
/// so that the verified code performs no floating-point arithmetic or comparison:
/// for binary64 values, `bits` in `[HALF_BITS, ONE_BITS]` holds exactly when `prob` is in `[0.5, 1]`.
pub(crate) fn make_randomized_response_bool_certified(
    prob: f64,
) -> Fallible<
    CertifiedMeasurement<
        AtomDomain<bool>,
        DiscreteDistance,
        MaxDivergence,
        u64,
        impl Fn(&bool, u64) -> Fallible<bool>,
        impl Fn(&IntDistance) -> Fallible<f64>,
    >,
> {
    let prob_bits = prob.to_bits();
    if prob_bits < HALF_BITS || prob_bits > ONE_BITS {
        return fallible!(MakeMeasurement, "probability must be within [0.5, 1]");
    }

    // exact: for prob in [0.5, 1], prob * 2^64 is an integer
    let threshold = bernoulli_u64_threshold_from_bits(prob_bits);
    let privacy_constant = randomized_response_bool_epsilon(prob)?;
    let zero = f64::from_bits(0);

    Ok(CertifiedMeasurement::new(
        AtomDomain::default(),
        DiscreteDistance,
        MaxDivergence,
        move |arg: &bool, tape: u64| {
            // truthful with probability threshold / 2^64 = prob
            Ok(if bernoulli_u64_from_tape(tape, threshold) {
                *arg
            } else {
                !*arg
            })
        },
        move |d_in: &IntDistance| Ok(if *d_in == 0 { zero } else { privacy_constant }),
    ))
}

/// `ln(prob / (1 - prob))`, rounded up, or `+∞` when `prob` is 1.
///
/// # Proof Definition
/// For `prob` in `[0.5, 1]`, returns `Ok(eps)` with `eps >= ln(prob / (1 - prob))`, or an error.
fn randomized_response_bool_epsilon(prob: f64) -> Fallible<f64> {
    if prob.to_bits() == ONE_BITS {
        return Ok(f64::from_bits(INFINITY_BITS));
    }
    let prob = SInterval::point(prob)?;
    let one = SInterval::point(f64::from_bits(ONE_BITS))?;
    (prob.clone() / (one - prob)?)?.ln()?.upper_f64()
}

#[bootstrap(
    features("contrib"),
    arguments(categories(rust_type = "Vec<T>")),
    generics(T(example = "$get_first(categories)"))
)]
/// Make a Measurement that implements randomized response on a categorical value.
///
/// # Citations
/// * [Warner65 Randomized Response: A Survey Technique for Eliminating Evasive Answer Bias](https://doi.org/10.1080/01621459.1965.10480775)
///
/// # Runtime
/// Per release, runtime is `O(t)`, where `t` is the number of categories,
/// because the implementation linearly searches for the input in `categories`.
///
/// # Utility
/// If the input is a member of `categories`,
/// the mechanism returns the truthful category with approximately probability `prob`,
/// so the expected 0-1 loss is `O(1 - prob)`.
/// Otherwise, the output is sampled uniformly from `categories`.
///
/// # Arguments
/// * `categories` - Set of valid outcomes
/// * `prob` - Probability of returning the correct answer. Must be in `[1/num_categories, 1]`
///
/// # Generics
/// * `T` - Data type of a category.
pub fn make_randomized_response<T: Hashable>(
    categories: HashSet<T>,
    prob: f64,
) -> Fallible<Measurement<AtomDomain<T>, DiscreteDistance, MaxDivergence, T>> {
    use crate::traits::samplers::sample_uniform_uint_below;

    let categories = categories.into_iter().collect::<Vec<_>>();
    if categories.len() < 2 {
        return fallible!(MakeMeasurement, "length of categories must be at least two");
    }
    let num_categories = f64::exact_int_cast(categories.len())?;

    if !(num_categories.recip()..=1f64).contains(&prob) {
        return fallible!(
            MakeMeasurement,
            "probability must be within [1/num_categories, 1]"
        );
    }

    // Mix truthful reporting with a uniform draw from all categories.
    // Round the uniform-mixture probability up to preserve the requested privacy bound.
    let randomize_prob = if prob == num_categories.recip() {
        1.0
    } else {
        (1.0)
            .inf_sub(&prob)?
            .inf_mul(&num_categories)?
            .inf_div(&(num_categories - 1.0))?
            .min(1.0)
    };
    let threshold = bernoulli_u64_threshold(randomize_prob);

    // Bound privacy loss using the actual mixture probability.
    let q = bernoulli_u64_probability(threshold);
    let privacy_constant = if q == 0.0 {
        f64::INFINITY
    } else {
        1.0f64
            .inf_sub(&q)?
            .inf_mul(&num_categories)?
            .inf_div(&q)?
            .inf_ln_1p()?
    };

    Measurement::new(
        AtomDomain::default(),
        DiscreteDistance,
        MaxDivergence,
        Function::new_fallible(move |truth: &T| {
            let sample = sample_uniform_uint_below(categories.len())?;
            let randomize = sample_bernoulli_u64(threshold)?;
            Ok(if randomize || !categories.contains(truth) {
                &categories[sample]
            } else {
                truth
            }
            .clone())
        }),
        PrivacyMap::new(move |d_in| if *d_in == 0 { 0.0 } else { privacy_constant }),
    )
}

#[cfg(test)]
mod test;
