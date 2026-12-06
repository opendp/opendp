use super::*;
use crate::traits::InfLn;
use num::Float as _;

#[test]
fn test_bool() -> Fallible<()> {
    let m_rr = make_randomized_response_bool(0.75)?;
    assert!(m_rr.invoke(&false).is_ok());
    assert_eq!(m_rr.map(&1)?, 3.0.ln());
    Ok(())
}

#[test]
fn test_bool_extremes() -> Fallible<()> {
    // 50% chance that the output is correct means all information is lost, query is ε=0 dp
    let m_rr = make_randomized_response_bool(0.5)?;
    assert_eq!(m_rr.map(&1)?, 0.0);

    // 100% chance that the output is correct is ε=inf dp
    let m_rr = make_randomized_response_bool(1.0)?;
    assert_eq!(m_rr.map(&1)?, f64::INFINITY);
    Ok(())
}

#[test]
fn test_cat() -> Fallible<()> {
    let m_rr = make_randomized_response(HashSet::from([2, 3, 5, 6]), 0.625)?;
    assert!(m_rr.invoke(&3).is_ok());

    // The uniform-mixture probability is exactly 1/2, so the ratio is 5.
    let epsilon = m_rr.map(&1)?;
    assert!((5f64.inf_ln()?..=5f64.ln() + 1e-14).contains(&epsilon));
    Ok(())
}

#[test]
fn test_cat_extremes() -> Fallible<()> {
    let categories = HashSet::from([0, 1, 2]);
    // The uniform boundary must remain exactly 0-DP for non-power-of-two k.
    let m_rr = make_randomized_response(categories.clone(), 1.0 / 3.0)?;
    assert_eq!(m_rr.map(&1)?, 0.0);

    // Rounding toward uniformity can give zero privacy loss just above the boundary.
    let p = f64::from_bits((1.0f64 / 3.0).to_bits() + 1);
    let m_rr = make_randomized_response(categories.clone(), p)?;
    assert!((0.0..=1e-14).contains(&m_rr.map(&1)?));

    // A near-certain honesty probability still has finite privacy loss.
    let p = f64::from_bits(1.0f64.to_bits() - 1);
    let m_rr = make_randomized_response(categories.clone(), p)?;
    assert!(m_rr.map(&1)?.is_finite());

    let m_rr = make_randomized_response(categories.clone(), 1.)?;
    assert_eq!(m_rr.map(&1)?, f64::INFINITY);
    assert_eq!(m_rr.invoke(&2)?, 2);
    assert!(categories.contains(&m_rr.invoke(&3)?));
    Ok(())
}

/// The bit-pattern range check accepts exactly the values in `[0.5, 1]`.
#[test]
fn test_bool_range_check_matches_float_range() {
    use rand::RngCore;
    let mut rng = rand::thread_rng();
    let mut probs = vec![
        0.5,
        1.0,
        -0.0,
        0.0,
        f64::NAN,
        -f64::NAN,
        f64::INFINITY,
        -1.0,
        0.4999999999999999,
        1.0000000000000002,
    ];
    probs.extend((0..100_000).map(|_| f64::from_bits(rng.next_u64())));
    probs.extend((0..100_000).map(|_| f64::from_bits(rng.next_u64() % 0x4000_0000_0000_0000)));
    for prob in probs {
        let accepted = make_randomized_response_bool_certified(prob).is_ok();
        assert_eq!(accepted, (0.5..=1.0).contains(&prob), "{prob:e}");
    }
}

/// Erasure keeps the certified privacy map.
#[test]
fn test_bool_erased_map_matches_certified_map() -> Fallible<()> {
    for prob in [0.5, 0.75, 0.9, 0.999, 1.0 - f64::EPSILON / 2.0, 1.0] {
        let certified = make_randomized_response_bool_certified(prob)?;
        let erased = make_randomized_response_bool(prob)?;
        for d_in in [0, 1, 2, u32::MAX] {
            assert_eq!(
                certified.map(&d_in)?.to_bits(),
                erased.map(&d_in)?.to_bits()
            );
        }
        // the certified function on the extreme tapes
        let threshold = bernoulli_u64_threshold(prob);
        assert_eq!(certified.invoke_with_tape(&true, 0)?, true);
        assert_eq!(
            certified.invoke_with_tape(&true, u64::MAX)?,
            u128::from(u64::MAX) < threshold
        );
    }
    Ok(())
}

/// The erased function is truthful with probability `prob`.
#[test]
fn test_bool_erased_frequency() -> Fallible<()> {
    let m_rr = make_randomized_response_bool(0.75)?;
    let n = 20_000;
    let truthful = (0..n).filter(|_| m_rr.invoke(&true).unwrap()).count() as f64 / n as f64;
    // 6 standard deviations
    assert!(
        (truthful - 0.75).abs() < 6.0 * (0.75f64 * 0.25 / n as f64).sqrt(),
        "{truthful}"
    );
    Ok(())
}
