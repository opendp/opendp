use crate::{core::Function, domains::AtomDomain, metrics::DiscreteDistance, traits::InfExp};

use super::*;

#[test]
fn test_fix_delta_adp() -> Fallible<()> {
    let meas = Measurement::new(
        AtomDomain::<bool>::default(),
        DiscreteDistance,
        SmoothedMaxDivergence,
        Function::new(|&v| v),
        PrivacyMap::new(|_d_in| PrivacyProfile::new(|eps| (-eps).inf_exp())),
    )?;
    let m_fixed = make_fix_delta(&meas, 1e-7)?;

    let (eps, del) = m_fixed.map(&1)?;

    // -ln(1e-7)
    assert_eq!(eps, 16.11809565095832);
    assert_eq!(del, 1e-7);
    Ok(())
}

#[test]
fn test_fix_delta_approx_adp() -> Fallible<()> {
    let meas = Measurement::new(
        AtomDomain::<bool>::default(),
        DiscreteDistance,
        Approximate(SmoothedMaxDivergence),
        Function::new(|&v| v),
        PrivacyMap::new(|_d_in| (PrivacyProfile::new(|eps| (-eps).inf_exp()), 1e-7)),
    )?;
    let m_fixed = make_fix_delta(&meas, 2e-7)?;

    let (eps, del) = m_fixed.map(&1)?;

    // -ln(1e-7)
    assert_eq!(eps, 16.11809565095832);
    assert_eq!(del, 2e-7);
    Ok(())
}

#[test]
fn test_fix_delta_exact_remainder() -> Fallible<()> {
    let measure = Approximate(SmoothedMaxDivergence);
    let curve = |fixed| (PrivacyProfile::new(|_| Ok(0.0)), fixed);
    for delta in [0.0, 1e-7] {
        assert_eq!(measure.fix_delta(&curve(delta), delta)?, (0.0, delta));
    }
    let step = PrivacyProfile::new(|eps| Ok(if eps < 1.0 { 0.5 } else { 0.0 }));
    assert_eq!(measure.fix_delta(&(step, 1e-7), 1e-7)?, (1.0, 1e-7));
    assert!(measure.fix_delta(&curve(1e-7), 0.0).is_err());
    assert!(measure.fix_delta(&curve(2.0), 2.0).is_err());
    assert!(measure.fix_delta(&curve(0.0), -0.0).is_err());
    Ok(())
}
