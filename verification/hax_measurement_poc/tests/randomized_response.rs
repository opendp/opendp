//! Runtime checks, including of the trusted erasure boundary (which Lean does
//! not see): the erased measurement agrees with the certified one.
use opendp_hax_poc::measurements::randomized_response::{
    make_randomized_response_bool, make_randomized_response_bool_certified, rr_epsilon,
};

#[test]
fn certified_distribution_is_exact() {
    for n in 128u8..=255 {
        let m = make_randomized_response_bool_certified(n).ok().unwrap();
        for x in [false, true] {
            let truthful = (0..=255u8)
                .filter(|&t| m.invoke_with_tape(&x, t) == Ok(x))
                .count();
            assert_eq!(truthful, n as usize);
        }
    }
    assert!(make_randomized_response_bool_certified(127).is_err());
}

#[test]
fn erased_map_matches_certified_map() {
    for n in 128u8..=255 {
        let c = make_randomized_response_bool_certified(n).ok().unwrap();
        let m = make_randomized_response_bool(n).unwrap();
        for d in [0u32, 1, 2, 7, u32::MAX] {
            assert_eq!(m.map(&d), c.map(&d));
        }
    }
    assert_eq!(rr_epsilon(128), 1);
    assert_eq!(rr_epsilon(255), 8);
}

#[test]
fn erased_invoke_frequency() {
    // n = 192: truthful with probability 3/4. 40k draws, ±3% tolerance.
    let m = make_randomized_response_bool(192).unwrap();
    let draws = 40_000;
    let truthful = (0..draws).filter(|_| m.invoke(&true) == Ok(true)).count();
    let rate = truthful as f64 / draws as f64;
    assert!((rate - 0.75).abs() < 0.03, "rate = {rate}");
}
