use super::{AccountingPreference, MultiDP, PrivacyGuarantee};
use crate::{error::Fallible, traits::NextFloat};

fn staircase(epsilon: f64) -> impl Fn(&[f64]) -> Fallible<Vec<f64>> + Send + Sync {
    move |values| {
        Ok(values
            .iter()
            .map(|&value| {
                if value < epsilon {
                    0.0
                } else {
                    f64::NEG_INFINITY
                }
            })
            .collect())
    }
}

#[test]
fn multidp_equality_ignores_preferences() {
    let auto = MultiDP::default();
    for preference in [AccountingPreference::PureDp, AccountingPreference::Zcdp] {
        let measure = MultiDP::new(preference);
        assert_eq!(measure, auto);
        assert_eq!(measure.preference(), preference);
    }
}

#[test]
fn approximate_dp_preserves_exact_certificates() -> Fallible<()> {
    for (epsilon, delta) in [
        (0.0, 0.0),
        (f64::from_bits(1), 0.1),
        (1.0, f64::from_bits(1)),
        (2.0, 1.0),
        (f64::MAX, 0.0),
    ] {
        let guarantee = PrivacyGuarantee::new().with_approx_dp(epsilon, delta)?;
        assert_eq!(guarantee.approx_dp(), Some((epsilon, delta)));
        assert!(guarantee.profile().is_none());
        assert_eq!(guarantee.delta(epsilon)?, delta);
        assert_eq!(guarantee.delta(f64::INFINITY)?, delta);
        assert_eq!(
            guarantee.epsilon(delta)?,
            if delta == 1.0 { 0.0 } else { epsilon }
        );
        if delta > 0.0 {
            assert_eq!(guarantee.epsilon(delta.next_down_())?, f64::INFINITY);
        }
    }
    Ok(())
}

#[cfg(feature = "honest-but-curious")]
#[test]
fn approximate_dp_symmetric_geometry() -> Fallible<()> {
    use rug::Float;

    let guarantee = PrivacyGuarantee::new().with_approx_dp(2.0, 0.1)?;
    let one = Float::with_val(512, 1);
    let normalizer = (one.clone() - Float::with_val(512, 0.1_f64))
        / (one.clone() + Float::with_val(512, 2).exp());
    let invert = |delta: Float| ((one.clone() - delta) / normalizer.clone() - one.clone()).ln();

    for epsilon in [0.5, 1.0] {
        let reference =
            one.clone() - normalizer.clone() * (one.clone() + Float::with_val(512, epsilon).exp());
        let delta = guarantee.delta(epsilon)?;
        let log_delta = guarantee.log_delta(epsilon)?;
        assert!(Float::with_val(512, delta) >= reference);
        assert!(Float::with_val(512, log_delta) >= reference.clone().ln());
        assert!((delta - reference.to_f64()).abs() < 1e-14);

        let inverse = invert(Float::with_val(512, delta));
        let inverse_log = invert(Float::with_val(512, log_delta).exp());
        let recovered = guarantee.epsilon(delta)?;
        let recovered_log = guarantee.epsilon_from_log_delta(log_delta)?;
        assert!(Float::with_val(512, recovered) >= inverse);
        assert!(Float::with_val(512, recovered_log) >= inverse_log);
        assert!((recovered - epsilon).abs() < 1e-13);
        assert!((recovered_log - epsilon).abs() < 1e-13);
    }
    Ok(())
}

#[test]
fn attaching_each_representation_preserves_the_other() -> Fallible<()> {
    for guarantee in [
        PrivacyGuarantee::new()
            .with_approx_dp(1.0, 0.1)?
            .with_log_profile(staircase(2.0), 0.0)?,
        PrivacyGuarantee::new()
            .with_log_profile(staircase(2.0), 0.0)?
            .with_approx_dp(1.0, 0.1)?,
    ] {
        // Each representation supplies the stronger bound at one query.
        assert_eq!(guarantee.delta_batch(&[1.0, 2.0])?, vec![0.1, 0.0]);
        assert_eq!(guarantee.epsilon_batch(&[0.0, 0.1])?, vec![2.0, 1.0]);
        let replaced = guarantee.with_approx_dp(0.5, 0.1)?;
        assert_eq!(replaced.epsilon(0.1)?, 0.5);
        assert_eq!(replaced.epsilon(0.0)?, 2.0);
        assert_eq!(
            replaced
                .with_log_profile(staircase(3.0), 0.0)?
                .epsilon(0.0)?,
            3.0
        );
    }
    Ok(())
}

#[test]
fn missing_and_failed_representations() -> Fallible<()> {
    let empty = PrivacyGuarantee::new();
    assert_eq!(empty.delta_batch(&[0.0, f64::INFINITY])?, vec![1.0, 1.0]);
    assert_eq!(empty.log_delta(0.0)?, 0.0);
    assert_eq!(empty.epsilon_batch(&[0.0, 1.0])?, vec![f64::INFINITY, 0.0]);
    assert_eq!(empty.epsilon_from_log_delta(-1.0)?, f64::INFINITY);
    assert_eq!(empty.epsilon_from_log_delta(0.0)?, 0.0);
    let failed = PrivacyGuarantee::new()
        .with_approx_dp(1.0, 0.1)?
        .with_log_profile(|_| fallible!(FailedFunction, "profile failure"), 0.0)?;
    assert_eq!(
        failed.delta(1.0).unwrap_err().message.as_deref(),
        Some("profile failure")
    );
    assert_eq!(
        failed.epsilon(0.1).unwrap_err().message.as_deref(),
        Some("profile failure")
    );
    Ok(())
}

#[test]
fn certificates_and_queries_validate_ranges() -> Fallible<()> {
    let empty = PrivacyGuarantee::new();
    assert!(empty.clone().with_approx_dp(f64::INFINITY, 0.0).is_err());
    assert!(empty.clone().with_approx_dp(1.0, 1.1).is_err());
    assert!(empty.delta(-1.0).is_err());
    assert!(empty.epsilon(1.1).is_err());
    assert!(empty.delta_batch(&[1.0, 0.0]).is_err());
    Ok(())
}
