//! Boolean randomized response with p = 3/4 (OpenDP `make_randomized_response_bool`).

use crate::core::*;

/// Report `arg` with probability 192/256 = 3/4, otherwise its negation.
fn rr_function(arg: &bool, tape: Tape) -> bool {
    if tape < 64 {
        !*arg
    } else {
        *arg
    }
}

/// ln(3) <= 2, so a conservative epsilon of 2 suffices.
fn rr_privacy_map(d_in: &u32) -> u32 {
    if *d_in == 0 {
        0
    } else {
        2
    }
}

/// OpenDP `make_randomized_response_bool(prob = 3/4, constant_time = false)`.
///
/// Guarantee: the returned measurement satisfies the generic validity
/// predicate for the function and privacy map it actually installs.
#[hax_lib::ensures(|m| m.valid())]
// Proof: `hax_mvcgen` uses `Measurement::new`'s contract. Its precondition is
// discharged by `OpenDPHax.rr_measurement_valid` once the installed function
// and map are shown to compute `rrSpec` / `rrMapSpec`; its postcondition gives ours.
#[hax_lib::lean::proof(
    "by hax_mvcgen [make_randomized_response_bool] <;> first \
  | exact OpenDPHax.rr_measurement_valid _ _ _ _ _ (fun _ _ _ => rfl) (fun _ _ _ => rfl) \
      (by intro x r; simp [OpenDPHax.rrSpec]) \
      (by intro d; simp [OpenDPHax.rrMapSpec]) \
  | exact fun _ _ h => h"
)]
pub fn make_randomized_response_bool(
) -> Measurement<AtomDomainBool, bool, DiscreteDistance, MaxDivergence> {
    Measurement::new(
        AtomDomainBool {},
        Function {
            function: rr_function,
        },
        DiscreteDistance {},
        MaxDivergence {},
        PrivacyMap {
            map: rr_privacy_map,
        },
    )
}
