use super::*;

#[test]
fn test_mean_certification() -> Fallible<()> {
    for eta in [-0.9, -0.5, 0.0, 0.1, 0.5, 1.0] {
        for mean in [1.000001, 1.01, 2.0, 10.0, 1000.0] {
            let x = solve_nb_x_from_mean(mean, eta)?;
            let upper = expected_mean(eta, x)?.upper_f64()?;
            assert!(upper <= mean);
            assert!(expected_mean(eta, x)?.lower() >= point(mean * (1.0 - 1e-9))?.upper());
        }
    }
    Ok(())
}
