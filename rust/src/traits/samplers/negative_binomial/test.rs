use super::*;
use crate::traits::samplers::test::{BASE_N, check_chi_square};
use dashu::rbig;

#[test]
fn test_truncated_family() -> Fallible<()> {
    for (eta, shape, x, rate) in [
        (rbig!(-1 / 2), -0.5, rbig!(1), 1.0_f64),
        (rbig!(0), 0.0, rbig!(1), 1.0),
        (rbig!(1 / 2), 0.5, rbig!(1 / 10), 0.1),
        (rbig!(1), 1.0, rbig!(1), 1.0),
        // A tiny gamma makes the geometric envelope impractical.
        (rbig!(-9 / 10), -0.9, rbig!(1 / 1000000), 1e-6),
        // Small negative shape exercises the original envelope at small x.
        (rbig!(-1 / 100), -0.01, rbig!(1 / 10), 0.1),
    ] {
        let q = (-rate).exp();
        let gamma = -(-rate).exp_m1();
        let mut mass = if shape == 0.0 {
            q / (-gamma.ln())
        } else {
            shape * q / ((-shape * gamma.ln()).exp_m1())
        };
        // Preserve individual bins through eight, then resolve the tail
        // geometrically. Limit the last edge to avoid negligible masses.
        let last_edge = if rate >= 1.0 {
            16
        } else if rate >= 0.1 {
            128
        } else {
            1024
        };
        let edges: Vec<u64> = (1..=8)
            .chain([16, 32, 64, 128, 256, 512, 1024])
            .filter(|&edge| edge <= last_edge)
            .collect();
        let mut expected = Vec::new();
        let mut k = 1u64;
        for &edge in &edges {
            let mut bin_mass = 0.0;
            while k <= edge {
                bin_mass += mass;
                mass *= q * (k as f64 + shape) / (k as f64 + 1.0);
                k += 1;
            }
            expected.push(bin_mass * BASE_N as f64);
        }
        expected.push(BASE_N as f64 - expected.iter().sum::<f64>());

        let mut observed = vec![0; edges.len() + 1];
        for _ in 0..BASE_N {
            let sample = sample_truncated_negative_binomial_rational(eta.clone(), x.clone())?;
            assert!(sample >= UBig::ONE);
            let bin = edges.partition_point(|&edge| UBig::from(edge) < sample);
            observed[bin] += 1;
        }
        check_chi_square(&observed, &expected)?;
    }
    Ok(())
}
