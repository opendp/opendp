use super::{sample_poisson, sample_poisson_0_1};
use crate::{
    error::Fallible,
    traits::samplers::test::{BASE_N, check_chi_square, histogram_ubig},
};

use dashu::{integer::UBig, rbig};

fn poisson_expected_counts(n: usize, lambda: f64, explicit_bins: usize) -> Vec<f64> {
    let mut expected = Vec::with_capacity(explicit_bins + 1);

    let mut pk = (-lambda).exp();
    let mut mass = 0.0;

    // explicit bins for k = 0, 1, ..., explicit_bins - 1
    for k in 0..explicit_bins {
        expected.push(n as f64 * pk);
        mass += pk;

        let kf = k as f64;
        pk *= lambda / (kf + 1.0);
    }

    // tail bin for k >= explicit_bins
    expected.push((n as f64) * (1.0 - mass));
    expected
}

#[test]
fn test_poisson_zero() -> Fallible<()> {
    assert_eq!(sample_poisson(rbig!(0))?, UBig::ZERO);
    Ok(())
}

#[test]
fn test_poisson_0_1_chi_square_half() -> Fallible<()> {
    let n = BASE_N;
    let explicit_bins = 7;

    let observed = histogram_ubig(|| sample_poisson_0_1(rbig!(1 / 2)), n, 0, explicit_bins);
    let expected = poisson_expected_counts(n, 0.5, explicit_bins);

    check_chi_square(&observed, &expected)
}

#[test]
fn test_poisson_chi_square_three_halves() -> Fallible<()> {
    let n = BASE_N;
    let explicit_bins = 9;

    let observed = histogram_ubig(|| sample_poisson(rbig!(3 / 2)), n, 0, explicit_bins);
    let expected = poisson_expected_counts(n, 1.5, explicit_bins);

    check_chi_square(&observed, &expected)
}
