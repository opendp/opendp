use opendp::{error::Fallible, measures::PrivacyGuarantee};

// This external-crate test also runs without honest-but-curious enabled.
#[test]
fn public_builders_are_ungated() -> Fallible<()> {
    let guarantee = PrivacyGuarantee::new()
        .with_approx_dp(1.0, 0.1)?
        .with_log_profile(|epsilon| Ok(vec![0.0; epsilon.len()]), 0.0)?
        .with_renyiDP(|orders| Ok(vec![f64::INFINITY; orders.len()]), 0.0)?;
    assert_eq!(guarantee.delta(1.0)?, 0.1);
    assert_eq!(guarantee.beta(&[1.0])?, vec![0.0]);
    Ok(())
}
