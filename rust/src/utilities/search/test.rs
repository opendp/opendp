use super::*;
use crate::error::ErrorVariant;
use std::cell::Cell;

#[test]
fn test_binary_search() -> Fallible<()> {
    assert_eq!(binary_search::<i32>(|x| *x <= -5, ())?, -5);
    assert_eq!(binary_search::<i32>(|x| *x <= 5, ())?, 5);
    assert_eq!(binary_search::<i32>(|x| *x >= -5, ())?, -5);
    assert_eq!(binary_search::<i32>(|x| *x >= 5, ())?, 5);
    Ok(())
}

#[test]
fn test_binary_search_sorts_bounds() -> Fallible<()> {
    assert_eq!(binary_search(|x: &i32| *x > 5, (10, 0))?, 6);
    assert_eq!(binary_search(|x: &i32| *x < 5, (10, 0))?, 4);
    Ok(())
}

#[test]
fn test_bound_specs_resolve() {
    assert_eq!(BoundSpec::<i32>::resolve(()), (None, None));
    assert_eq!(BoundSpec::resolve((0, 10)), (Some(0), Some(10)));
    assert_eq!(BoundSpec::resolve(Above(0)), (Some(0), None));
    assert_eq!(BoundSpec::resolve(Below(10)), (None, Some(10)));
    assert_eq!(BoundSpec::resolve((Some(0), None)), (Some(0), None::<i32>));
    assert_eq!(
        BoundSpec::resolve((None, Some(10))),
        (None::<i32>, Some(10))
    );
    assert_eq!(BoundSpec::<i32>::resolve(None), (None, None));
    assert_eq!(BoundSpec::resolve(Some((0, 10))), (Some(0), Some(10)));
}

#[test]
fn test_binary_search_one_sided_bounds() -> Fallible<()> {
    let predicate = |x: &i32| *x <= -5;

    assert_eq!(binary_search(predicate, Above(-10))?, -5);
    assert_eq!(binary_search(predicate, Below(-1))?, -5);
    assert_eq!(binary_search(predicate, (Some(-10), None))?, -5);
    assert_eq!(binary_search(predicate, (None, Some(-1)))?, -5);

    let err = binary_search(predicate, Above(0)).unwrap_err();
    assert_eq!(
        err.message.as_deref(),
        Some(
            "the decision boundary is below the lower bound or the predicate does not change above it"
        )
    );

    let err = binary_search(predicate, Below(-10)).unwrap_err();
    assert_eq!(
        err.message.as_deref(),
        Some(
            "the decision boundary is above the upper bound or the predicate does not change below it"
        )
    );
    assert_eq!(binary_search::<i32>(|x| *x >= 5, None)?, 5);
    assert_eq!(binary_search(|x: &i32| *x >= 5, Some((0, 10)))?, 5);
    assert_eq!(binary_search(|x: &u32| *x >= 5, Below(10))?, 5);
    Ok(())
}

#[test]
fn test_signed_binary_search_reports_direction() -> Fallible<()> {
    let calls = Cell::new(0);
    assert_eq!(
        signed_binary_search(
            |x: &i32| {
                calls.set(calls.get() + 1);
                *x >= 5
            },
            (0, 10)
        )?,
        (5, 1)
    );
    assert_eq!(calls.get(), 6); // includes exactly one evaluation of each endpoint
    assert_eq!(signed_binary_search(|x: &i32| *x <= 5, (0, 10))?, (5, -1));
    Ok(())
}

#[test]
fn test_exponential_bounds_search_bands() {
    assert_eq!(exponential_bounds_search::<i32>(&|x| *x > 5), Some((1, 16)));
    assert_eq!(
        exponential_bounds_search::<f64>(&|x| *x > 5.0),
        Some((2.0, 16.0))
    );
}

#[test]
fn test_binary_search_handles_full_signed_ranges() -> Fallible<()> {
    assert_eq!(binary_search(|x: &i32| *x >= 0, (i32::MIN, i32::MAX))?, 0);
    assert_eq!(binary_search(|x: &i8| *x <= 0, (i8::MIN, i8::MAX))?, 0);
    Ok(())
}

#[test]
fn test_binary_search_one_sided_float_ranges() -> Fallible<()> {
    assert_eq!(binary_search(|x: &f32| *x <= 5.0, Above(0.0))?, 5.0);
    assert_eq!(binary_search(|x: &f64| *x <= 5.0, Above(1.0))?, 5.0);
    assert_eq!(binary_search(|x: &f64| *x >= -5.0, Below(-1.0))?, -5.0);
    assert_eq!(binary_search(|x: &f64| *x >= 5.0, Above(0.0))?, 5.0);
    Ok(())
}

#[test]
fn test_binary_search_uses_search_error_variant() {
    let err = binary_search(|x: &i32| *x < 0, (0, 10)).unwrap_err();
    assert_eq!(err.variant, ErrorVariant::Search);
    assert_eq!(
        err.message.as_deref(),
        Some("the decision boundary of the predicate is outside the bounds")
    );
}

#[test]
fn test_float_search() -> Fallible<()> {
    macro_rules! check {
        ($ty:ty, $bits:expr) => {{
            let tiny = <$ty>::from_bits(1);
            let max = <$ty>::MAX;
            for (threshold, sign) in [(tiny, 1.0), (-tiny, -1.0), (max, 1.0), (-max, -1.0)] {
                let calls = Cell::new(0);
                let predicate = |x: &$ty| {
                    calls.set(calls.get() + 1);
                    sign * *x >= sign * threshold
                };
                let result = signed_binary_search(predicate, (-max, max))?;
                assert_eq!(result, (threshold, sign as i8));
                assert!(calls.get() <= $bits + 2);
                assert_eq!(
                    signed_binary_search(predicate, ())?,
                    (threshold, sign as i8)
                );
            }
            let bands = <$ty>::bands(-max, 1);
            assert_eq!(bands.last(), Some(&max));
            assert!(bands.windows(2).all(|w| w[0] < w[1]));
        }};
    }
    check!(f32, 32);
    check!(f64, 64);
    Ok(())
}

#[test]
fn test_nonfinite_float_bounds_are_rejected() {
    for invalid in [f64::NAN, f64::INFINITY, f64::NEG_INFINITY] {
        let error = fallible_binary_search(
            |_: &f64| panic!("invalid bounds must not be evaluated"),
            (Some(invalid), None),
        )
        .unwrap_err();
        assert_eq!(error.variant, ErrorVariant::Search);
    }
}

#[test]
fn test_overflow_bracket_recovery() -> Fallible<()> {
    let predicate = |x: &i32| {
        if *x > 8 {
            return fallible!(Overflow, "unavailable");
        }
        Ok(*x >= 5)
    };
    assert_eq!(fallible_binary_search(predicate, (0, 16))?, 5);
    assert_eq!(fallible_binary_search(predicate, ())?, 5);
    assert_eq!(
        fallible_binary_search(
            |x: &i32| {
                if *x > 0 {
                    return fallible!(Overflow, "positive side blocked");
                }
                Ok(*x <= -5)
            },
            (),
        )?,
        -5
    );
    let error = fallible_binary_search(
        |x: &i32| {
            if *x > 8 {
                return fallible!(Overflow, "unavailable");
            }
            Ok(false)
        },
        (0, 16),
    )
    .unwrap_err();
    assert_eq!(error.variant, ErrorVariant::Overflow);
    Ok(())
}

#[test]
fn test_unexpected_errors_propagate() {
    for point in [16, 8] {
        let error = fallible_binary_search(
            |x: &i32| {
                if *x == point {
                    return fallible!(NumericError, "unexpected error");
                }
                if *x > 10 {
                    return fallible!(Overflow, "unavailable");
                }
                Ok(*x >= 5)
            },
            (0, 16),
        )
        .unwrap_err();
        assert_eq!(error.variant, ErrorVariant::NumericError);
        assert_eq!(error.message.as_deref(), Some("unexpected error"));
    }
    // Even overflow must propagate inside an established Boolean bracket.
    let error = fallible_binary_search(
        |x: &i32| {
            if *x == 5 {
                return fallible!(Overflow, "interior point unavailable");
            }
            Ok(*x >= 5)
        },
        (0, 10),
    )
    .unwrap_err();
    assert_eq!(error.variant, ErrorVariant::Overflow);
}

#[test]
fn test_initial_invalid_segment() -> Fallible<()> {
    let predicate = |x: &i32| {
        if !(3..=16).contains(x) {
            return fallible!(NumericError, "outside evaluable interval");
        }
        Ok(*x >= 5)
    };
    let (lower, upper) = fallible_exponential_bounds_search(&predicate)?.unwrap();
    assert!(lower < upper && !predicate(&lower)? && predicate(&upper)?);
    assert_eq!(fallible_binary_search(predicate, Above(0))?, 5);
    assert_eq!(
        fallible_binary_search(
            |x: &i32| {
                if *x >= 0 {
                    return fallible!(NumericError, "negative parameter required");
                }
                Ok(*x <= -300)
            },
            Below(0),
        )?,
        -300
    );
    Ok(())
}

#[test]
fn test_initial_discovery_failure() {
    let error = fallible_binary_search(
        |x: &i32| {
            if *x == 0 {
                return fallible!(NumericError, "initial error");
            }
            fallible!(FailedFunction, "later error")
        },
        (),
    )
    .unwrap_err();
    assert_eq!(error.variant, ErrorVariant::NumericError);
    assert_eq!(error.message.as_deref(), Some("initial error"));
}

#[test]
fn test_interruption_during_initial_recovery() {
    for interrupted_at in [0, 1, 8] {
        let calls = std::cell::RefCell::new(Vec::new());
        let error = fallible_binary_search(
            |x: &i32| {
                calls.borrow_mut().push(*x);
                if *x == interrupted_at {
                    return fallible!(Interrupted, "interrupted");
                }
                if *x < 10 {
                    return fallible!(NumericError, "unavailable");
                }
                Ok(*x >= 20)
            },
            Above(0),
        )
        .unwrap_err();
        assert_eq!(error.variant, ErrorVariant::Interrupted);
        assert_eq!(calls.into_inner().last(), Some(&interrupted_at));
    }
}
