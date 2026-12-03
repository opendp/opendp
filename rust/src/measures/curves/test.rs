use std::sync::{
    Arc,
    atomic::{AtomicUsize, Ordering},
};

use super::*;
use crate::error::ErrorVariant;

// Scalar mathematical fixtures below exercise the vector API with singleton queries.
pub(super) fn batch(
    f: impl Fn(f64) -> Fallible<f64> + Send + Sync,
) -> impl Fn(&[f64]) -> Fallible<Vec<f64>> + Send + Sync {
    move |values| values.iter().map(|&value| f(value)).collect()
}

#[test]
fn test_log_inversion_extremes() -> Fallible<()> {
    let profile = Profile::new_log(batch(|epsilon| Ok(-epsilon)));
    for target in [-f64::MAX, -1000.0, -1.0, -f64::from_bits(1), -0.0] {
        assert_eq!(profile.epsilon_from_log_delta(&[target])?[0], -target);
        assert_eq!(profile.log_delta(&[-target])?[0], target);
    }
    assert_eq!(profile.epsilon(&[0.0])?[0], f64::INFINITY);
    assert_eq!(profile.delta(&[f64::MAX])?[0], f64::from_bits(1));
    assert_eq!(profile.delta(&[f64::INFINITY])?[0], 0.0);
    Ok(())
}

#[test]
fn test_source_slack_equality() -> Fallible<()> {
    let calls = Arc::new(AtomicUsize::new(0));
    let counter = calls.clone();
    let profile = Profile::new_log(batch(move |epsilon| {
        counter.fetch_add(1, Ordering::Relaxed);
        Ok(if epsilon < 7.0 {
            0.0
        } else {
            f64::NEG_INFINITY
        })
    }));
    assert_eq!(calls.load(Ordering::Relaxed), 0);
    for slack in [0.0, f64::from_bits(1), 0.1, 0.5] {
        let slack_profile = profile.clone().with_delta_slack(slack)?;
        assert_eq!(slack_profile.epsilon(&[slack])?[0], 7.0);
        if slack > 0.0 {
            let before = calls.load(Ordering::Relaxed);
            assert_eq!(
                slack_profile.epsilon(&[slack.next_down()])?[0],
                f64::INFINITY
            );
            assert_eq!(calls.load(Ordering::Relaxed), before);
            assert_eq!(slack_profile.pure_epsilon()?, None);
        }
    }
    assert_eq!(profile.with_delta_slack(1.0)?.epsilon(&[1.0])?[0], 0.0);
    Ok(())
}

#[test]
fn test_slack_log_budget_and_underflow() -> Fallible<()> {
    let profile = Profile::new_log(batch(|epsilon| Ok(-epsilon))).with_delta_slack(0.1)?;
    assert_eq!(profile.epsilon(&[0.1])?[0], f64::INFINITY);
    assert_eq!(
        profile.epsilon_from_log_delta(&[-10000.0])?[0],
        f64::INFINITY
    );
    let target = -2.0;
    let epsilon = profile.epsilon_from_log_delta(&[target])?[0];
    let total = (SInterval::point(0.1)? + SInterval::point(-epsilon)?.exp()?)?;
    assert!(total.upper() <= SInterval::point(target)?.exp()?.lower());

    let tiny = Profile::new_log(batch(|_| Ok(-f64::MAX))).with_delta_slack(0.5)?;
    assert_eq!(tiny.delta(&[0.0])?[0], 0.5_f64.next_up());
    let zero = Profile::new_log(batch(|_| Ok(f64::NEG_INFINITY))).with_delta_slack(0.5)?;
    assert_eq!(zero.delta(&[0.0])?[0], 0.5);
    Ok(())
}

#[cfg(feature = "honest-but-curious")]
#[test]
fn test_directed_rounding_against_512_bit_reference() -> Fallible<()> {
    use rug::{Float, float::Round, ops::AddAssignRound};
    for slack in [0.0, f64::from_bits(1), 0.1, 1.0_f64.next_down()] {
        let profile = Profile::new_log(batch(|epsilon| Ok(-epsilon))).with_delta_slack(slack)?;
        for epsilon in [0.0, 0.1, 1.0, 40.0, 740.0, 1000.0] {
            let mut reference = Float::with_val(512, -epsilon);
            reference.exp_round(Round::Up);
            reference.add_assign_round(slack, Round::Up);
            if reference > 1.0 {
                reference = Float::with_val(512, 1);
            }
            assert!(Float::with_val(512, profile.delta(&[epsilon])?[0]) >= reference);
            if slack == 0.0 {
                assert_eq!(profile.log_delta(&[epsilon])?[0], -epsilon);
            } else {
                reference.ln_round(Round::Up);
                assert!(
                    Float::with_val(512, profile.log_delta(&[epsilon])?[0]) >= reference,
                    "slack={slack}, epsilon={epsilon}"
                );
            }
        }
        for target in [0.1_f64.next_up(), 0.5, 1.0_f64.next_down()] {
            if target <= slack {
                continue;
            }
            let mut reference = Float::with_val(512, target);
            reference.add_assign_round(-slack, Round::Down);
            reference.ln_round(Round::Down);
            reference = -reference;
            assert!(Float::with_val(512, profile.epsilon(&[target])?[0]) >= reference);
        }
    }
    Ok(())
}

#[test]
fn test_log_target_rounding_is_never_weakened() -> Fallible<()> {
    let target = 0.1_f64;
    let upper = delta_to_log_upper_unchecked(target)?;
    let lower = delta_to_log_lower_unchecked(target)?;
    assert!(SInterval::point(upper)?.exp()?.lower() > SInterval::point(target)?.upper());
    let profile = Profile::new_log(batch(move |epsilon| {
        Ok(if epsilon < 2.0 {
            0.0
        } else if epsilon < 4.0 {
            upper
        } else if epsilon < 6.0 {
            lower
        } else {
            f64::NEG_INFINITY
        })
    }));
    assert_eq!(profile.epsilon(&[target])?[0], 4.0);
    assert_eq!(profile.epsilon_from_log_delta(&[upper])?[0], 2.0);
    assert_eq!(profile.epsilon(&[0.0])?[0], 6.0);
    assert!(profile.delta(&[4.0])?[0] <= target);
    Ok(())
}

#[test]
fn test_inversion_propagates_callback_errors() -> Fallible<()> {
    use crate::traits::CInterval;
    let profile = Profile::new_log(batch(|epsilon| {
        if epsilon < 2.0 {
            return Ok(0.0);
        }
        let intermediate = (CInterval::point(f64::MAX)? * CInterval::point(2.0)?)?;
        (-intermediate).upper_f64()
    }));
    assert_eq!(
        profile.epsilon(&[0.1]).unwrap_err().variant,
        ErrorVariant::Overflow
    );

    let profile = Profile::new_log(batch(|epsilon| {
        if epsilon == 1.5 {
            return fallible!(Search, "bisection callback failure");
        }
        Ok(if epsilon < 1.5 { 0.0 } else { -1.0 })
    }));
    let error = profile.epsilon_from_log_delta(&[-1.0]).unwrap_err();
    assert_eq!(error.variant, ErrorVariant::Search);
    assert_eq!(error.message.as_deref(), Some("bisection callback failure"));
    Ok(())
}

#[test]
fn test_profile_validates_inputs_and_outputs() -> Fallible<()> {
    let profile = Profile::new_log(|_| panic!("invalid input must be rejected before callback"));
    assert!(profile.delta(&[-1.0]).is_err());
    assert!(profile.log_delta(&[f64::NAN]).is_err());
    assert!(profile.delta(&[1.0, 0.0]).is_err());
    assert!(profile.epsilon(&[1.1]).is_err());
    assert!(profile.epsilon_from_log_delta(&[-1.0, -2.0]).is_err());
    assert!(profile.epsilon_from_log_delta(&[1.0]).is_err());
    assert!(profile.clone().with_delta_slack(-0.1).is_err());

    let invalid = Profile::new_log(|_| Ok(vec![f64::NAN]));
    assert!(invalid.delta(&[0.0]).is_err());
    assert!(invalid.epsilon(&[0.1]).is_err());
    let wrong_length = Profile::new_log(|_| Ok(Vec::new()));
    assert!(wrong_length.epsilon(&[0.1]).is_err());
    assert!(wrong_length.log_delta(&[0.0, 1.0]).is_err());
    Ok(())
}

#[test]
fn test_profile_evaluates_whole_batch_once() -> Fallible<()> {
    let calls = Arc::new(AtomicUsize::new(0));
    let counter = calls.clone();
    let profile = Profile::new_log(move |epsilon| {
        counter.fetch_add(1, Ordering::Relaxed);
        assert_eq!(epsilon, &[0.0, 1.0, 1.0, 10000.0]);
        Ok(epsilon.iter().map(|&x| -x).collect())
    });
    assert_eq!(calls.load(Ordering::Relaxed), 0);
    assert_eq!(
        profile.log_delta(&[0.0, 1.0, 1.0, 10000.0])?,
        vec![0.0, -1.0, -1.0, -10000.0]
    );
    assert_eq!(calls.load(Ordering::Relaxed), 1);
    Ok(())
}

#[test]
fn test_batched_profile_inversion() -> Fallible<()> {
    let batches = Arc::new(AtomicUsize::new(0));
    let counter = batches.clone();
    let profile = Profile::new_log(move |inputs| {
        assert!(inputs.windows(2).all(|w| w[0] < w[1]));
        if inputs.len() > 1 {
            counter.fetch_add(1, Ordering::Relaxed);
        }
        Ok(inputs
            .iter()
            .map(|&epsilon| {
                if epsilon < 2.0 {
                    0.0
                } else if epsilon < 3.0 {
                    -1.0
                } else if epsilon < 4.0 {
                    -2.0
                } else {
                    f64::NEG_INFINITY
                }
            })
            .collect())
    });
    assert_eq!(
        profile.epsilon_from_log_delta(&[f64::NEG_INFINITY, -2.0, -1.0, -1.0, 0.0])?,
        vec![4.0, 3.0, 2.0, 2.0, 0.0]
    );
    assert!(batches.load(Ordering::Relaxed) > 0);
    Ok(())
}

#[test]
fn test_fixed_approx_dp_tradeoff_is_conservative() -> Fallible<()> {
    use dashu::rational::RBig;

    // Round epsilon upward so the rational oracle is an upper bound.
    for (epsilon, delta, factor) in [(0.0, 0.0, 1), (2.0_f64.ln().next_up(), 0.125, 2)] {
        let guarantee = PrivacyGuarantee::new().with_approx_dp(epsilon, delta)?;
        let complement = RBig::from(1) - RBig::try_from(delta)?;
        let factor = RBig::from(factor);
        let alphas = [0.0, 0.125, 0.5_f64.next_down(), 0.5, 1.0];
        for (alpha, beta) in alphas.into_iter().zip(guarantee.beta(&alphas)?) {
            let alpha = RBig::try_from(alpha)?;
            let first = complement.clone() - alpha.clone() * factor.clone();
            let second = (complement.clone() - alpha) / factor.clone();
            let reference = first.max(second).max(RBig::from(0));
            let beta = RBig::try_from(beta)?;
            assert!(beta <= reference);
            assert!(reference - beta < RBig::try_from(1e-14)?);
        }
    }
    Ok(())
}

#[test]
fn test_pure_dp_profile_tradeoff_oracle() -> Fallible<()> {
    let epsilon_0 = 1024.0_f64.ln().next_up();
    let calls = Arc::new(AtomicUsize::new(0));
    let counter = calls.clone();
    let guarantee = PrivacyGuarantee::new().with_log_profile(
        move |epsilons| {
            counter.fetch_add(1, Ordering::Relaxed);
            Ok(epsilons
                .iter()
                .map(|&epsilon| {
                    if epsilon < epsilon_0 {
                        0.0
                    } else {
                        f64::NEG_INFINITY
                    }
                })
                .collect())
        },
        0.0,
    )?;
    let alphas = [1.0 / 2048.0, 0.5, 0.875];
    let values = guarantee.beta(&alphas)?;
    let batch_calls = calls.swap(0, Ordering::Relaxed);
    for (&alpha, beta) in alphas.iter().zip(values) {
        // The exact dyadic reference uses a slightly smaller epsilon.
        let expected = (1.0_f64 - 1024.0 * alpha).max((1.0 - alpha) / 1024.0);
        assert!(beta <= expected);
        assert!((beta - expected).abs() < expected * 1e-12);
        assert!((beta - guarantee.beta(&[alpha])?[0]).abs() < expected * 1e-12);
    }
    assert!(batch_calls < calls.load(Ordering::Relaxed));
    Ok(())
}

#[test]
fn test_profile_tradeoff_competing_maxima() -> Fallible<()> {
    // Three competing maxima in the second supporting line.
    let guarantee = PrivacyGuarantee::new().with_log_profile(
        batch(|epsilon| {
            Ok(if epsilon < 4.25 {
                0.0
            } else if epsilon < 7.375 {
                (-0.501953125_f64).ln_1p()
            } else if epsilon < 10.0 {
                (-0.546875_f64).ln_1p()
            } else {
                f64::NEG_INFINITY
            })
        }),
        0.0,
    )?;
    let expected = (0.546875 - 0.5) * (-7.375_f64).exp();
    let beta = guarantee.beta(&[0.5])?[0];
    assert!((beta - expected).abs() < expected * 1e-12);
    Ok(())
}

#[test]
fn test_smooth_profile_tradeoff() -> Fallible<()> {
    // For delta(epsilon) = exp(-epsilon), the optimal two supporting
    // lines give max(1 - 2 sqrt(alpha), (1 - alpha)^2 / 4).
    let guarantee = PrivacyGuarantee::new().with_log_profile(batch(|epsilon| Ok(-epsilon)), 0.0)?;
    let alphas = [0.0625, 0.25, 0.5, 0.75];
    for (beta, expected) in guarantee
        .beta(&alphas)?
        .into_iter()
        .zip([0.5, 0.140625, 0.0625, 0.015625])
    {
        assert!(beta <= expected);
        assert!(expected - beta < expected * 1e-12);
    }
    Ok(())
}

#[test]
fn test_aggregate_tradeoff_reporting() -> Fallible<()> {
    let calls = Arc::new(AtomicUsize::new(0));
    let counter = calls.clone();
    let profile = PrivacyGuarantee::new().with_log_profile(
        move |epsilons| {
            counter.fetch_add(1, Ordering::Relaxed);
            Ok(vec![-1.0; epsilons.len()])
        },
        0.0,
    )?;
    let certificate = PrivacyGuarantee::new().with_approx_dp(1.0, 0.1)?;
    let combined = profile.clone().with_approx_dp(1.0, 0.1)?;
    let alphas = [0.0, 0.25, 0.25, 1.0];
    let expected: Vec<_> = profile
        .beta(&alphas)?
        .into_iter()
        .zip(certificate.beta(&alphas)?)
        .map(|(a, b)| a.max(b))
        .collect();
    // A constant profile requires no local refinement.
    assert!(calls.load(Ordering::Relaxed) <= 3);
    assert_eq!(combined.beta(&alphas)?, expected);
    assert!(combined.beta(&[])?.is_empty());
    assert!(combined.beta(&[0.5, 0.25]).is_err());
    assert!(combined.beta(&[1.1]).is_err());

    let failed = certificate.with_log_profile(|_| fallible!(Overflow, "profile failed"), 0.0)?;
    assert_eq!(
        failed.beta(&[0.5]).unwrap_err().variant,
        ErrorVariant::Overflow
    );
    Ok(())
}

#[test]
fn test_tradeoff_large_epsilon_small_alpha() -> Fallible<()> {
    let guarantee = PrivacyGuarantee::new().with_approx_dp(710.0, 0.0)?;
    let beta = guarantee.beta(&[1e-310])?[0];
    assert!(beta > 0.9 && beta < 1.0);
    Ok(())
}

#[test]
fn test_renyi_source_mixture() -> Fallible<()> {
    let identity = PrivacyGuarantee::new().with_renyiDP(batch(|_| Ok(0.0)), 0.25)?;
    assert_eq!(
        identity.delta_batch(&[0.0, 1.0, f64::INFINITY])?,
        vec![0.25; 3]
    );
    assert_eq!(
        identity.epsilon_batch(&[0.0, 0.25, 1.0])?,
        vec![f64::INFINITY, 0.0, 0.0]
    );
    assert_eq!(
        identity.beta(&[0.0, 0.375, 0.75, 1.0])?,
        vec![0.75, 0.375, 0.0, 0.0]
    );

    // Constant RDP gamma certifies a pure-DP bound in the limit. At epsilon
    // zero, the optimal Balle--Canonne bound is 1-exp(-gamma).
    let core = PrivacyGuarantee::new().with_renyiDP(batch(|_| Ok(2.0)), 0.0)?;
    let mixture = core.clone().with_renyiDP(batch(|_| Ok(2.0)), 0.25)?;
    let expected = 0.25 + 0.75 * core.delta(0.0)?;
    assert!((mixture.delta(0.0)? - expected).abs() < 1e-14);
    assert!((mixture.log_delta(0.0)?.exp() - expected).abs() < 1e-14);
    let epsilon = mixture.epsilon(0.5)?;
    let log_epsilon = mixture.epsilon_from_log_delta(0.5_f64.ln())?;
    assert!((epsilon - (2.0 + (-(1.0_f64 / 3.0)).ln_1p())).abs() < 1e-12);
    assert!((epsilon - log_epsilon).abs() < 1e-12);
    Ok(())
}

#[test]
fn test_renyi_callback_and_aggregation() -> Fallible<()> {
    let certificate = PrivacyGuarantee::new().with_approx_dp(1.0, 0.1)?;
    let calls = Arc::new(AtomicUsize::new(0));
    let recorded = calls.clone();
    let curve = move |orders: &[f64]| {
        assert!(orders.windows(2).all(|w| w[0] <= w[1]));
        assert!(orders.iter().all(|a| a.is_finite() && *a > 1.0));
        if orders.len() > 1 {
            recorded.fetch_add(1, Ordering::Relaxed);
        }
        Ok(orders
            .iter()
            .map(|a| (0.05 * a).min(2.0).next_up())
            .collect())
    };
    let rdp = PrivacyGuarantee::new().with_renyiDP(curve.clone(), 0.0)?;
    let combined = certificate.clone().with_renyiDP(curve, 0.0)?;
    let epsilons = [0.0, 0.5, 1.0, f64::INFINITY];
    let alphas = [0.0, 0.125, 0.5, 0.75, 1.0];
    for (actual, (a, b)) in combined.delta_batch(&epsilons)?.into_iter().zip(
        certificate
            .delta_batch(&epsilons)?
            .into_iter()
            .zip(rdp.delta_batch(&epsilons)?),
    ) {
        assert_eq!(actual, a.min(b));
    }
    for (actual, (a, b)) in combined.beta(&alphas)?.into_iter().zip(
        certificate
            .beta(&alphas)?
            .into_iter()
            .zip(rdp.beta(&alphas)?),
    ) {
        assert_eq!(actual, a.max(b));
    }
    assert!(calls.load(Ordering::Relaxed) > 0);

    let failed = certificate.with_renyiDP(|_| fallible!(Overflow, "RDP callback failed"), 0.0)?;
    for result in [
        failed.delta(1.0),
        failed.epsilon(0.5),
        failed.beta(&[0.5]).map(|v| v[0]),
    ] {
        assert_eq!(result.unwrap_err().variant, ErrorVariant::Overflow);
    }
    let malformed = PrivacyGuarantee::new().with_renyiDP(|_| Ok(vec![]), 0.0)?;
    assert!(malformed.delta(1.0).is_err());
    Ok(())
}

#[test]
fn test_zcdp_representation() -> Fallible<()> {
    let exact = PrivacyGuarantee::new().with_zCDP(0.5, 0.0)?;
    let approximate = exact.clone().with_zCDP(0.5, 0.1)?;
    assert_eq!(exact.delta(f64::INFINITY)?, 0.0);
    assert_eq!(approximate.delta(f64::INFINITY)?, 0.1);
    assert!(approximate.epsilon(0.1)?.is_infinite());
    let epsilon = approximate.epsilon(0.2)?;
    assert!((epsilon - exact.epsilon(1.0 / 9.0)?).abs() < 1e-12);
    // zCDP uses the same good-event mixture as RDP, and its tradeoff
    // is the direct Bernoulli inversion of the linear RDP envelope.
    let expected = 0.1 + 0.9 * exact.delta(0.0)?;
    assert!((approximate.delta(0.0)? - expected).abs() < 1e-14);
    assert!((approximate.log_delta(0.0)?.exp() - expected).abs() < 1e-14);
    let rdp = PrivacyGuarantee::new().with_renyiDP(batch(|a| Ok(0.5 * a)), 0.1)?;
    let alphas = [0.0, 0.5, 0.9, 1.0];
    assert_eq!(approximate.beta(&alphas)?, rdp.beta(&alphas)?);
    assert!(exact.log_delta(100.0)? < -1000.0);
    let combined = approximate.with_renyiDP(batch(|_| Ok(0.0)), 0.7)?;
    assert_eq!(combined.delta(f64::INFINITY)?, 0.1);
    assert_eq!(combined.clone().with_zCDP(0.0, 0.2)?.epsilon(0.2)?, 0.0);
    assert!(PrivacyGuarantee::new().with_zCDP(f64::NAN, 0.0).is_err());
    let vacuous = PrivacyGuarantee::new().with_zCDP(f64::INFINITY, 0.0)?;
    assert_eq!(vacuous.delta(f64::INFINITY)?, 1.0);
    assert_eq!(vacuous.beta(&[0.0])?, vec![0.0]);
    Ok(())
}

#[cfg(feature = "idealized-numerics")]
#[test]
fn test_gaussian_curve_queries() -> Fallible<()> {
    let curve = PrivacyGuarantee::new().with_gaussianDP(1.0)?;
    let delta = curve.delta(1.0)?;
    assert!((delta - 0.12693673750664395).abs() < 3e-8);
    assert!(curve.epsilon(delta)? <= 1.0);
    let beta = curve.beta(&[0.0, 0.5, 1.0])?;
    assert_eq!(beta[0], 1.0);
    assert!((beta[1] - 0.15865525393145707).abs() < 3e-8);
    assert_eq!(beta[2], 0.0);
    assert!(curve.log_delta(100.0)? < -1000.0);
    let combined = curve.clone().with_approx_dp(0.0, 0.0)?;
    assert_eq!(combined.delta(1.0)?, 0.0);
    assert_eq!(combined.beta(&[0.5])?, vec![0.5]);
    Ok(())
}
