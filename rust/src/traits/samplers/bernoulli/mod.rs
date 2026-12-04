use dashu::{integer::Sign, rational::RBig};
use num::{One, Zero};
use opendp_derive::proven;

use crate::{
    error::Fallible,
    traits::{ExactIntCast, Float, InfDiv},
};

use super::{
    Entropy, SystemEntropy, fill_bytes, sample_from_uniform_bytes, sample_geometric_buffer,
    uniform::sample_uniform_ubig_below_from,
};

#[cfg(test)]
mod test;

/// Sample from `Bernoulli(p=0.5)`.
///
/// # Proof Definition
/// Return `Err(e)` if there is insufficient system entropy, or
/// `Ok(sample)`, where `sample` is a draw from `Bernoulli(p=0.5)`.
pub fn sample_standard_bernoulli() -> Fallible<bool> {
    let mut buffer = [0u8; 1];
    fill_bytes(&mut buffer)?;
    Ok(buffer[0] & 1 == 1)
}

pub(crate) const BERNOULLI_U64_DENOMINATOR: u128 = 1u128 << 64;

/// Round a binary64 probability upward to a multiple of 2^-64.
/// Multiplication by a power of two is exact for binary64 inputs.
pub(crate) fn bernoulli_u64_threshold(prob: f64) -> u128 {
    debug_assert!((0.0..=1.0).contains(&prob));
    (prob * BERNOULLI_U64_DENOMINATOR as f64).ceil() as u128
}

/// `ceil(value * 2^64)`, where `value` is the binary64 number with bit pattern `bits`:
/// `bernoulli_u64_threshold`, in integer arithmetic (see `traits::binary64`).
///
/// # Proof Definition
/// For `bits` encoding a value in `[0, 1]` (either zero, or a positive float at most 1),
/// returns `ceil(value * 2^64)`. Integer arithmetic only: no floating-point rounding.
#[cfg(feature = "contrib")]
pub(crate) fn bernoulli_u64_threshold_from_bits(bits: u64) -> u128 {
    // the sign of -0.0 does not change its value
    let magnitude = bits & !(1u64 << 63);
    let biased_exponent = (magnitude >> 52) as u32;
    let fraction = magnitude & ((1u64 << 52) - 1);
    // value = significand * 2^(exponent_field - 1075), for normal and subnormal values
    let (significand, exponent_field) = if biased_exponent == 0 {
        (fraction, 1u32)
    } else {
        (fraction | (1u64 << 52), biased_exponent)
    };
    // value * 2^64 = significand * 2^(exponent_field - 1011)
    if exponent_field >= 1011 {
        u128::from(significand) << (exponent_field - 1011)
    } else {
        let shift = 1011 - exponent_field;
        if shift < 64 {
            (u128::from(significand) + (1u128 << shift) - 1) >> shift
        } else if significand == 0 {
            // 0 <= significand < 2^53 < 2^shift
            0
        } else {
            1
        }
    }
}

/// A Bernoulli outcome from one uniform u64 tape: `tape < threshold`.
///
/// # Proof Definition
/// For `threshold <= 2^64` and `tape` uniform on u64, returns `true` with probability `threshold / 2^64`.
#[cfg(feature = "contrib")]
pub(crate) fn bernoulli_u64_from_tape(tape: u64, threshold: u128) -> bool {
    u128::from(tape) < threshold
}

/// Recover the exact grid probability for a threshold returned by `bernoulli_u64_threshold`.
pub(crate) fn bernoulli_u64_probability(threshold: u128) -> f64 {
    threshold as f64 / BERNOULLI_U64_DENOMINATOR as f64
}

/// # Proof Definition
/// For a threshold in [0, 2^64], return true with probability threshold / 2^64
/// by comparing one uniform u64 draw against the threshold, or fail due to insufficient entropy.
pub(crate) fn sample_bernoulli_u64(threshold: u128) -> Fallible<bool> {
    debug_assert!(threshold <= BERNOULLI_U64_DENOMINATOR);
    Ok(u128::from(sample_from_uniform_bytes::<u64, 8>()?) < threshold)
}

#[proven]
/// Sample a single bit with arbitrary probability of success.
///
/// Uses only an unbiased source of coin flips.
/// The strategy for doing this with 2 flips in expectation is described [here](https://web.archive.org/web/20160418185834/https://amakelov.wordpress.com/2013/10/10/arbitrarily-biasing-a-coin-in-2-expected-tosses/).
///
/// # Arguments
/// * `prob`- The desired probability of success (bit = 1).
/// * `constant_time` - Whether or not to enforce the algorithm to run in constant time
///
/// # Return
/// A true boolean with probability "prob".
///
/// # Examples
///
/// ```
/// // returns a true with Pr(bit = 1) = 0.7
/// use opendp::traits::samplers::sample_bernoulli_float;
/// let n = sample_bernoulli_float(0.7, false);
/// # n.unwrap();
/// ```
///
/// # Proof Definition
/// For any setting of the input parameters,
/// where `prob` is within $[0, 1]$,
/// returns `Err(e)` if there is a lack of system entropy,
/// or `Ok(out)` where `out` is `true` with probability `prob`, otherwise `false`.
///
/// If `constant_time` is set, the implementation's runtime is constant.
pub fn sample_bernoulli_float<T>(prob: T, constant_time: bool) -> Fallible<bool>
where
    T: Float,
    T::Bits: PartialOrd + ExactIntCast<usize>,
    usize: ExactIntCast<T::Bits>,
{
    // if prob == 1., then exponent is T::EXPONENT_BIAS and mantissa is zero
    if prob.is_one() {
        return Ok(true);
    }

    // Consider the binary expansion of prob into an infinite sequence b_i
    //    prob = sum_{i=0}^\inf b_i / 2^(i + 1)
    // This algorithm samples i ~ Geometric(p=0.5), then returns b_i.

    // Step 1. sample first_heads_index = i ~ Geometric(p=0.5)
    let first_heads_index = {
        // Since prob has finite precision, there is some j for which b_i = 0 for all i > j.
        // Thus, it is equivalent to sample i from the truncated geometric, and return false if i > j.
        // j is the index of the last element of the binary expansion that could possibly be 1.
        //    j = max_coin_flips
        //      = max_{prob} [leading_zeros(prob) + mantissa_digits]
        //      = max_{prob} [max_prob_exponent - exponent(prob) + mantissa_digits]
        //      = max_{prob} [max_raw_prob_exponent - raw_exponent(prob) + mantissa_digits]
        //      = max_raw_exponent + mantissa_digits
        //               where max_raw_prob_exponent = T::EXPONENT_BIAS - 1 because prob < 1.
        //      = (T::EXPONENT_BIAS - 1) + (T::MANTISSA_BITS + 1)
        //      = T::EXPONENT_BIAS + T::MANTISSA_BITS
        let max_coin_flips =
            usize::exact_int_cast(T::EXPONENT_BIAS)? + usize::exact_int_cast(T::MANTISSA_BITS)?;

        // We need to sample at least j bits. The smallest sample size is a byte. Round up to the nearest byte:
        //    buffer_len = j.div_ceil(8)
        // When T = f64, we sample 135 bytes.
        //        = f32, we sample 19 bytes.
        // If the first heads is found after j flips, but before buffer_len * 8 flips,
        //    then it will always index into the trailing zeros of the binary expansion.
        let buffer_len = max_coin_flips.inf_div(&8)?;

        // repeatedly flip a fair coin (up to j times) to identify 0-based index i of first heads
        match sample_geometric_buffer(buffer_len, constant_time)? {
            // i is in terms of T::Bits, not usize; assign to first_heads_index
            Some(i) => T::Bits::exact_int_cast(i)?,
            // otherwise return early because i > j
            // i is beyond the greatest possible nonzero b_i
            None => return Ok(false),
        }
    };

    // Step 2. index into the binary expansion of prob at first_heads_index to get b_i

    // number of leading zeros in binary representation of prob
    //    exponent is bounded in [0, EXPONENT_BIAS - 1] by:
    //      1. check for valid probability
    //      2. and by returning when prob == 1
    let leading_zeros = T::EXPONENT_BIAS - T::Bits::one() - prob.raw_exponent();

    // if prob is >=.5, then leading_zeros = 0, and b_0 = 1, because the implicit bit is set.
    // if prob is .25,  then leading_zeros = 1, b_0 = 0, b_1 = 1, b_i = 0 for all i > 1
    // if prob is .125, then leading_zeros = 2, b_0 = 0, b_1 = 0, b_2 = 1, b_i = 0 for all i > 2
    // if prob is 0.3203125, then leading_zeros = 1, and only b_1, b_3, b_6 are set:
    //    b_1 + b_3 + b_6 = 2^-2 + 2^-4 + 2^-7 = 0.3203125

    Ok(match first_heads_index {
        // index into the leading zeros of the binary representation
        i if i < leading_zeros => false,
        // mantissa bit index -1 is implicitly set in ieee-754 when the exponent is nonzero
        i if i == leading_zeros => !prob.raw_exponent().is_zero(),
        // all other digits out-of-bounds are not float-approximated/are-implicitly-zero
        i if i > leading_zeros + T::MANTISSA_BITS => false,
        // retrieve the bit from the mantissa at `i` slots shifted from the left
        i => !(prob.to_bits() & T::Bits::one() << (leading_zeros + T::MANTISSA_BITS - i)).is_zero(),
    })
}

#[proven]
/// Sample a single bit with arbitrary probability of success.
///
/// # Arguments
/// * `prob`- The desired probability of success (bit = 1).
///
/// # Return
/// A true boolean with probability "prob".
///
/// # Proof Definition
/// For any setting of the input parameters,
/// where `prob` is within $[0, 1]$,
/// returns `Err(e)` if there is a lack of system entropy,
/// or `Ok(out)` where `out` is `true` with probability `prob`, otherwise `false`.
pub fn sample_bernoulli_rational(prob: RBig) -> Fallible<bool> {
    sample_bernoulli_rational_from(prob, &mut SystemEntropy)
}

/// [`sample_bernoulli_rational`], drawing from `rng`.
pub(crate) fn sample_bernoulli_rational_from<R: Entropy>(prob: RBig, rng: &mut R) -> Fallible<bool> {
    let (numer, denom) = prob.into_parts();
    let (Sign::Positive, numer) = numer.into_parts() else {
        return fallible!(FailedFunction, "numerator must not be negative");
    };
    if numer > denom {
        return fallible!(FailedFunction, "prob must not be greater than one");
    }
    sample_uniform_ubig_below_from(denom, rng).map(|s| numer > s)
}
