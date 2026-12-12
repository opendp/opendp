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

#[test]
fn test_poisson_generic_bound() -> Fallible<()> {
    let base = Function::new(|_: &f64| 0.01);
    let curve = RdpAccountant::poisson(2.0)?.curve(base)?;
    let generic = 2.0 * (0.02f64).exp_m1() / 2.0;
    let got = curve.eval(&3.0)?;
    assert!(got >= generic - 1e-14 && got <= generic + 1e-14);
    Ok(())
}

#[test]
fn test_poisson_specialized_bound() -> Fallible<()> {
    let base = Function::new(|_: &f64| 0.4);
    let mean = 100.0;
    let curve = RdpAccountant::poisson(mean)?.curve(base)?;
    let alpha = 3.0;
    let generic = mean * (0.8f64).exp_m1() / 2.0;
    let specialized = 0.4 + mean * (1.0 / 3.0) * (2.0f64 / 3.0).powi(2) + mean.ln() / 2.0;
    let got = curve.eval(&alpha)?;
    assert!(got < generic);
    assert!((got - specialized).abs() < 1e-12);
    Ok(())
}

#[test]
fn test_auxiliary_order_improves_bound() -> Fallible<()> {
    let base = Function::new(|a: &f64| a * 0.01);
    let x = solve_nb_x_from_mean(100.0, 1.0)?;
    let curve = RdpAccountant::negative_binomial(1.0, x, 100.0)?.curve(base)?;
    let alpha = 4.0;
    // Minimize c*(beta-1) + L/beta at beta=sqrt(L/c).
    let l = 100.0_f64.ln();
    let optimal = 0.04 + 2.0 * (2.0 * (0.01 * l).sqrt() - 0.01) + l / 3.0;
    let got = curve.eval(&alpha)?;
    assert!(got >= optimal - 1e-12 && got <= optimal + 1e-10);
    Ok(())
}

#[test]
fn test_selection_bounds_against_exact_bernoulli_divergence() -> Fallible<()> {
    let base = Function::new(|_: &f64| (50.0f64 / 49.0).ln());
    let mean = 10.0;
    let p = 0.5;
    let q = 0.51;
    let divergence = |p: f64, q: f64, a: f64| {
        (p.powf(a) * q.powf(1.0 - a) + (1.0 - p).powf(a) * (1.0 - q).powf(1.0 - a)).ln() / (a - 1.0)
    };
    for eta in [-0.99, -0.5, 0.0, 0.5, 1.0] {
        let x = solve_nb_x_from_mean(mean, eta)?;
        let r = (-x).exp();
        let gamma = -(-x).exp_m1();
        let pgf = |s: f64| {
            if eta == 0.0 {
                (-r * s).ln_1p() / gamma.ln()
            } else {
                ((-eta * (-r * s).ln_1p()).exp_m1()) / ((-eta * gamma.ln()).exp_m1())
            }
        };
        let selected_p = 1.0 - pgf(1.0 - p);
        let selected_q = 1.0 - pgf(1.0 - q);
        let curve = RdpAccountant::negative_binomial(eta, x, mean)?.curve(base.clone())?;
        for alpha in [1.1, 1.5, 2.0, 4.0, 16.0] {
            let actual = divergence(selected_p, selected_q, alpha)
                .max(divergence(selected_q, selected_p, alpha));
            assert!(curve.eval(&alpha)? >= actual);
        }
    }
    let gamma = 1.0 / mean;
    let accept = |p| p / (p + (1.0 - p) * gamma);
    let curve = RdpAccountant::conditional(mean)?.curve(base)?;
    for alpha in [1.1, 1.5, 2.0, 4.0, 16.0] {
        let actual =
            divergence(accept(p), accept(q), alpha).max(divergence(accept(q), accept(p), alpha));
        assert!(curve.eval(&alpha)? >= actual);
    }
    Ok(())
}

#[test]
fn test_auxiliary_optimization_runs_once() -> Fallible<()> {
    use std::{cell::Cell, rc::Rc};

    let calls = Rc::new(Cell::new(0));
    let calls_for_base = calls.clone();
    let base = Function::new(move |alpha: &f64| {
        calls_for_base.set(calls_for_base.get() + 1);
        alpha * 0.01
    });
    let x = solve_nb_x_from_mean(100.0, 1.0)?;
    let accountant = RdpAccountant::negative_binomial(1.0, x, 100.0)?;
    let curve = accountant.curve(base)?;
    let initial = calls.get();
    assert!(initial > 1);

    for alpha in [2.0, 4.0, 8.0, 16.0] {
        assert!(curve.eval(&alpha)?.is_finite());
    }
    assert_eq!(calls.get(), initial + 4);
    Ok(())
}

#[test]
fn test_zero_privacy_loss() -> Fallible<()> {
    let x = solve_nb_x_from_mean(10.0, 1.0)?;
    let base = Function::new(|_: &f64| 0.0);
    let accountants = [
        RdpAccountant::conditional(10.0)?,
        RdpAccountant::negative_binomial(1.0, x, 10.0)?,
        RdpAccountant::poisson(10.0)?,
    ];
    for accountant in accountants {
        let curve = accountant.curve(base.clone())?;
        for alpha in [1.5, 2.0, 4.0, 100.0] {
            assert_eq!(curve.eval(&alpha)?, 0.0);
        }
    }
    Ok(())
}

#[test]
fn test_poisson_empty_atom() -> Fallible<()> {
    // Both directions of the exact three-point distribution, including
    // the independent empty atom. Check the boundary and larger means.
    for mean in [1.0_f64, 1.01, 2.0, 10.0, 100.0] {
        let pmf = |p: f64| {
            [
                (-mean).exp(),
                (-mean * p).exp() * (-mean * (1.0 - p)).exp_m1().abs(),
                -(-mean * p).exp_m1(),
            ]
        };
        for q in [0.5001_f64, 0.51, 0.6] {
            let p = 0.5_f64;
            let epsilon = (p / q).ln().abs().max(((1.0 - p) / (1.0 - q)).ln().abs());
            let base = Function::new(move |_: &f64| epsilon + 1e-15);
            let curve = RdpAccountant::poisson(mean)?.curve(base)?;
            for alpha in [1.1, 2.0, 4.0, 16.0] {
                for (p, q) in [(pmf(p), pmf(q)), (pmf(q), pmf(p))] {
                    let moment: f64 = p
                        .iter()
                        .zip(q)
                        .map(|(&p, q)| p * ((alpha - 1.0) * (p / q).ln()).exp())
                        .sum();
                    let actual = moment.ln() / (alpha - 1.0);
                    assert!(curve.eval(&alpha)? + 1e-12 >= actual);
                }
            }
        }
    }
    Ok(())
}

#[test]
fn test_unexpected_map_error_propagates() -> Fallible<()> {
    let base = Function::new_fallible(|_: &f64| fallible!(Interrupted));
    let result = RdpAccountant::conditional(10.0)?.curve(base);
    assert!(matches!(result, Err(e) if e.variant == ErrorVariant::Interrupted));
    Ok(())
}

#[test]
fn test_overflow_fallback() -> Fallible<()> {
    let base = Function::new_fallible(|alpha: &f64| {
        if *alpha == 3.0 {
            Ok(0.1)
        } else {
            fallible!(Overflow)
        }
    });
    let curve = RdpAccountant::conditional(10.0)?.curve(base)?;
    assert!(curve.eval(&3.0)?.is_finite());
    assert_eq!(curve.eval(&4.0)?, f64::INFINITY);

    let base = Function::new(|_: &f64| 1000.0);
    let curve = RdpAccountant::poisson(2.0)?.curve(base)?;
    assert_eq!(curve.eval(&4.0)?, f64::INFINITY);
    Ok(())
}
