//! Boolean randomized response with a runtime probability `numerator / 256`.
use crate::core::{
    AtomDomainBool, CertifiedMeasurement, DiscreteDistance, Error, Fallible, MaxDivergence, Tape,
};
use crate::erasure::{erase, Measurement};

/// Smallest integer `k` with `numerator <= 2^k * (256 - numerator)`. Since
/// `2 <= e`, this bounds the log-likelihood ratio `ln(n / (256 - n))` by `k`.
pub fn rr_epsilon(numerator: u8) -> u32 {
    let n = numerator as u32;
    let q = 256 - n;
    if n <= 2 * q {
        1
    } else if n <= 4 * q {
        2
    } else if n <= 8 * q {
        3
    } else if n <= 16 * q {
        4
    } else if n <= 32 * q {
        5
    } else if n <= 64 * q {
        6
    } else if n <= 128 * q {
        7
    } else {
        8
    }
}

/// Build the verified (pre-erasure) measurement. The function reports the
/// true bit on the `numerator` tapes below `numerator` and flips it on the
/// rest, so the truth is reported with probability `numerator / 256`.
///
/// Its contract is the Lean theorem `rr_certified_spec`
/// (`proofs/lean/OpendpHaxPoc/Verification/RandomizedResponse.lean`): a Rust
/// `ensures` here crashes Aeneas, because the return type contains
/// `impl Fn` (see README, "Upstream issues").
pub fn make_randomized_response_bool_certified(
    numerator: u8,
) -> Fallible<
    CertifiedMeasurement<
        AtomDomainBool,
        DiscreteDistance,
        MaxDivergence,
        impl Fn(&bool, Tape) -> Fallible<bool>,
        impl Fn(&u32) -> Fallible<u32>,
    >,
> {
    if numerator < 128 {
        return Err(Error);
    }
    let epsilon = rr_epsilon(numerator);
    Ok(CertifiedMeasurement::new(
        AtomDomainBool,
        DiscreteDistance,
        MaxDivergence,
        move |arg: &bool, tape: Tape| Ok(if tape < numerator { *arg } else { !*arg }),
        move |d_in: &u32| Ok(if *d_in == 0 { 0 } else { epsilon }),
    ))
}

/// Public OpenDP-style constructor: verify, then erase.
#[hax_lib::exclude]
pub fn make_randomized_response_bool(
    numerator: u8,
) -> Fallible<Measurement<AtomDomainBool, DiscreteDistance, MaxDivergence, bool>> {
    Ok(erase(make_randomized_response_bool_certified(numerator)?))
}
