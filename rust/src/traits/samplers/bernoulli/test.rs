use crate::traits::samplers::test::{
    ALPHA, BASE_N, assert_close_normal, run_wilson_test, sample_mean_bool,
};

use super::*;
use dashu::rbig;

#[test]
fn bernoulli_u64_threshold_boundaries() -> Fallible<()> {
    assert_eq!(bernoulli_u64_threshold(0.5), 1u128 << 63);
    assert_eq!(bernoulli_u64_threshold(1.0), BERNOULLI_U64_DENOMINATOR);
    assert_eq!(bernoulli_u64_threshold(f64::from_bits(1)), 1);
    assert_eq!(bernoulli_u64_threshold(0.0), 0);
    assert_eq!(bernoulli_u64_threshold(2f64.powi(-64)), 1);
    assert_eq!(
        bernoulli_u64_threshold(f64::from_bits(0.5f64.to_bits() + 1)),
        (1u128 << 63) + 2048
    );
    assert!(!sample_bernoulli_u64(0)?);
    assert!(sample_bernoulli_u64(BERNOULLI_U64_DENOMINATOR)?);
    Ok(())
}

pub const N_RATIONAL: usize = 2 * BASE_N;
pub const N_FLOAT: usize = 3 * BASE_N;

#[test]
fn bernoulli_rational_boundaries() -> Fallible<()> {
    assert!(!sample_bernoulli_rational(rbig!(0))?);
    assert!(sample_bernoulli_rational(rbig!(1))?);
    Ok(())
}

#[test]
fn bernoulli_rational_rejects_invalid_inputs() {
    assert!(sample_bernoulli_rational(rbig!(-1 / 2)).is_err());
    assert!(sample_bernoulli_rational(rbig!(3 / 2)).is_err());
}

#[test]
fn wilson_rational_fixed_points() {
    let ps = vec![
        rbig!(0 / 1),
        rbig!(1 / 16),
        rbig!(1 / 2),
        rbig!(15 / 16),
        rbig!(1 / 1),
    ];

    for p in ps {
        let p0 = p.to_f64().value();
        run_wilson_test(
            || sample_bernoulli_rational(p.clone()).unwrap(),
            p0,
            N_RATIONAL,
            ALPHA,
            "sample_bernoulli_rational",
        );
    }
}

fn run_wilson_test_float<T: Float>(p: T, constant_time: bool, n: usize, label: &str)
where
    T::Bits: ExactIntCast<usize>,
    usize: ExactIntCast<T::Bits>,
{
    run_wilson_test(
        || sample_bernoulli_float::<T>(p, constant_time).unwrap(),
        p.to_f64().unwrap(),
        n,
        ALPHA,
        label,
    );
}

#[test]
fn bernoulli_float_boundaries_f64() -> Fallible<()> {
    for _ in 0..20_000 {
        assert!(!sample_bernoulli_float::<f64>(0.0, false)?);
        assert!(!sample_bernoulli_float::<f64>(0.0, true)?);
        assert!(sample_bernoulli_float::<f64>(1.0, false)?);
        assert!(sample_bernoulli_float::<f64>(1.0, true)?);
    }
    Ok(())
}

const PROBS: [f64; 10] = [0.0, 0.5, 0.25, 0.125, 0.75, 0.1, 0.2, 0.3, 0.7, 0.99];

#[test]
fn wilson_float_f64_fixed_points() {
    for &p in &PROBS {
        run_wilson_test_float::<f64>(p, false, N_FLOAT, "bernoulli_float f64 non-constant-time");
        run_wilson_test_float::<f64>(p, true, N_FLOAT, "bernoulli_float f64 constant-time");
    }
}

#[test]
fn wilson_float_f32_fixed_points() {
    for &p in &PROBS {
        run_wilson_test_float::<f32>(
            p as f32,
            false,
            N_FLOAT / 2,
            "bernoulli_float f32 non-constant-time",
        );
        run_wilson_test_float::<f32>(
            p as f32,
            true,
            N_FLOAT / 2,
            "bernoulli_float f32 constant-time",
        );
    }
}

#[test]
fn bernoulli_float_constant_time_and_nonconstant_match_f64() {
    // Compare ct vs non-ct at same p via a mean-difference test
    for &p in &PROBS {
        let m_ct = sample_mean_bool(|| sample_bernoulli_float::<f64>(p, true).unwrap(), N_FLOAT);
        let m_nc = sample_mean_bool(|| sample_bernoulli_float::<f64>(p, false).unwrap(), N_FLOAT);

        // Under the null, both estimators target the same mean p, so
        // SE(diff) = sqrt(Var(hat1)+Var(hat2)) with Var(hat)=p(1-p)/N.
        let se_diff = (2.0 * p * (1.0 - p) / (N_FLOAT as f64)).sqrt();
        assert_close_normal(m_ct, m_nc, se_diff, "ct vs non-ct (f64)");
    }
}

#[test]
fn bernoulli_float_power_of_two_spot_checks_f64() {
    let ps: Vec<f64> = vec![0.5, 0.25, 0.125, 0.0625, 0.03125];
    for &p in &ps {
        run_wilson_test_float::<f64>(p, false, N_FLOAT, "dyadic f64 non-constant-time");
        run_wilson_test_float::<f64>(p, true, N_FLOAT, "dyadic f64 constant-time");
    }
}

/// The integer threshold agrees with the floating-point definition `ceil(prob * 2^64)`,
/// which is exact for binary64 `prob` in `[0, 1]`.
#[cfg(feature = "contrib")]
#[test]
fn bernoulli_u64_threshold_from_bits_matches_float() {
    use rand::RngCore;
    let float_threshold = |prob: f64| (prob * BERNOULLI_U64_DENOMINATOR as f64).ceil() as u128;
    let mut edges = vec![
        0.0,
        -0.0,
        1.0,
        0.5,
        f64::MIN_POSITIVE,
        5e-324,
        2f64.powi(-64),
        2f64.powi(-65),
    ];
    edges.extend([
        1.0 - f64::EPSILON / 2.0,
        0.5 + f64::EPSILON / 2.0,
        2f64.powi(-11),
        2f64.powi(-12),
    ]);
    edges.extend([3e-20, 0.1, 0.75, 1.0 / 3.0]);
    for prob in edges {
        assert_eq!(
            bernoulli_u64_threshold_from_bits(prob.to_bits()),
            float_threshold(prob),
            "{prob:e}"
        );
    }
    let mut rng = rand::thread_rng();
    for _ in 0..200_000 {
        // uniform over the bit patterns of [0, 1]
        let bits = rng.next_u64() % (1.0f64.to_bits() + 1);
        let prob = f64::from_bits(bits);
        assert_eq!(
            bernoulli_u64_threshold_from_bits(bits),
            float_threshold(prob),
            "{prob:e}"
        );
    }
}
