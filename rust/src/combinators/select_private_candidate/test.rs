use dashu::{integer::IBig, rational::RBig};

use crate::{
    core::{Function, Measurement, PrivacyMap},
    domains::AtomDomain,
    measures::{MaxDivergence, RenyiDivergence},
    metrics::AbsoluteDistance,
    traits::{SaturatingCast, samplers::sample_discrete_laplace},
};

use super::*;
use super::{
    make_select_private_candidate_at_least as select_at_least,
    make_select_private_candidate_best as select_best,
};

fn make_test_scorer()
-> Fallible<Measurement<AtomDomain<u32>, AbsoluteDistance<u32>, MaxDivergence, (f64, &'static str)>>
{
    Measurement::new(
        AtomDomain::<u32>::default(),
        AbsoluteDistance::<u32>::default(),
        MaxDivergence,
        Function::new_fallible(|arg| {
            let noisy =
                i64::saturating_cast(IBig::from(*arg) + sample_discrete_laplace(RBig::ONE)?);
            Ok((noisy as f64, "candidate"))
        }),
        PrivacyMap::new(|d_in| *d_in as f64),
    )
}

fn make_nan_test_scorer()
-> Fallible<Measurement<AtomDomain<u32>, AbsoluteDistance<u32>, MaxDivergence, (f64, &'static str)>>
{
    Measurement::new(
        AtomDomain::<u32>::default(),
        AbsoluteDistance::<u32>::default(),
        MaxDivergence,
        Function::new_fallible(|_| Ok((f64::NAN, "arbitrarily typed candidate info"))),
        PrivacyMap::new(|d_in| *d_in as f64),
    )
}

fn make_rdp_test_scorer() -> Fallible<
    Measurement<AtomDomain<u32>, AbsoluteDistance<u32>, RenyiDivergence, (f64, &'static str)>,
> {
    Measurement::new(
        AtomDomain::<u32>::default(),
        AbsoluteDistance::<u32>::default(),
        RenyiDivergence,
        Function::new_fallible(|arg| {
            let noisy =
                i64::saturating_cast(IBig::from(*arg) + sample_discrete_laplace(RBig::ONE)?);
            Ok((noisy as f64, "candidate"))
        }),
        PrivacyMap::new(|d_in| {
            let epsilon = *d_in as f64;
            Function::new(move |_alpha: &f64| epsilon)
        }),
    )
}

#[test]
fn test_private_selection_with_nan() -> Fallible<()> {
    let m_score = make_nan_test_scorer()?;
    let threshold = 12.0;
    let m_select = select_at_least(m_score, 100.0, threshold, Repetitions::Geometric)?;
    assert_eq!(m_select.invoke(&10)?, None);
    Ok(())
}

#[test]
fn test_private_selection_mean_one() -> Fallible<()> {
    let scorer = make_test_scorer()?;
    let thresholded = select_at_least(scorer.clone(), 1.0, 12.0, Repetitions::Geometric)?;
    assert_eq!(thresholded.map(&1)?, scorer.map(&1)?);

    for law in [
        Repetitions::Geometric,
        Repetitions::Logarithmic,
        Repetitions::NegativeBinomial { eta: 0.5 },
    ] {
        let selected = select_best(scorer.clone(), 1.0, law)?;
        assert!(selected.invoke(&10)?.is_some());
        assert_eq!(selected.map(&1)?, scorer.map(&1)?);
    }

    let rdp_scorer = make_rdp_test_scorer()?;
    let rdp_selected = select_at_least(rdp_scorer.clone(), 1.0, 12.0, Repetitions::Geometric)?;
    assert_eq!(
        rdp_selected.map(&1)?.eval(&2.0)?,
        rdp_scorer.map(&1)?.eval(&2.0)?
    );

    let rdp_best = select_best(rdp_scorer.clone(), 1.0, Repetitions::Geometric)?;
    assert_eq!(
        rdp_best.map(&1)?.eval(&2.0)?,
        rdp_scorer.map(&1)?.eval(&2.0)?
    );
    Ok(())
}

#[test]
fn test_private_selection_rejects_unsupported_combinations() -> Fallible<()> {
    let m_max = make_test_scorer()?;
    assert!(select_best(m_max.clone(), 2.0, Repetitions::Poisson).is_err());
    assert!(
        select_best(
            m_max.clone(),
            2.0,
            Repetitions::NegativeBinomial { eta: -1.0 }
        )
        .is_err()
    );
    assert!(
        select_best(
            m_max.clone(),
            1.0,
            Repetitions::NegativeBinomial { eta: -1.0 }
        )
        .is_err()
    );
    assert!(select_at_least(m_max, f64::NAN, 10.0, Repetitions::Geometric).is_err());

    let m_rdp = make_rdp_test_scorer()?;
    for mean in [-1.0, 0.0, 0.5] {
        assert!(select_best(m_rdp.clone(), mean, Repetitions::Poisson).is_err());
    }
    assert!(select_at_least(m_rdp, 2.0, f64::NAN, Repetitions::Geometric).is_err());
    Ok(())
}

#[test]
#[allow(deprecated)]
fn test_private_selection_legacy_stopping_probability() -> Fallible<()> {
    let scorer = make_test_scorer()?;
    let legacy = make_select_private_candidate(scorer.clone(), 0.01, 12.0)?;
    let selected = select_at_least(scorer.clone(), 100.0, 12.0, Repetitions::Geometric)?;
    assert_eq!(legacy.map(&1)?, selected.map(&1)?);
    for p in [0.0, -0.1, 1.0, f64::NAN, f64::from_bits(1)] {
        assert!(make_select_private_candidate(scorer.clone(), p, 12.0).is_err());
    }
    Ok(())
}

#[test]
fn test_select_at_least_includes_minimum() -> Fallible<()> {
    let scorer = Measurement::new(
        AtomDomain::<u32>::default(),
        AbsoluteDistance::<u32>::default(),
        MaxDivergence,
        Function::new(|_| (12.0, "candidate")),
        PrivacyMap::new(|_| 0.0),
    )?;
    let selected = select_at_least(scorer, 1.0, 12.0, Repetitions::Geometric)?;
    assert_eq!(selected.invoke(&0)?, Some((12.0, "candidate")));
    Ok(())
}

#[test]
fn test_generalized_threshold_selection() -> Fallible<()> {
    let scorer = make_test_scorer()?;
    for eta in [-0.5, 0.0, 0.5, 1.0] {
        let law = Repetitions::NegativeBinomial { eta };
        let selected = select_at_least(scorer.clone(), 3.0, 12.0, law.clone())?;
        let best = select_best(scorer.clone(), 3.0, law)?;
        assert_eq!(best.map(&1)?, 2.0 + eta);
        assert_eq!(selected.map(&1)?, if eta == 1.0 { 2.0 } else { 2.0 + eta });
    }

    let scorer = make_rdp_test_scorer()?;
    let mean = 3.0;
    let base = scorer.map(&1)?;
    let geometric = select_at_least(scorer.clone(), mean, 12.0, Repetitions::Geometric)?;
    let conditional = RdpAccountant::conditional(mean)?.curve(base.clone())?;
    assert_eq!(geometric.map(&1)?.eval(&4.0)?, conditional.eval(&4.0)?);

    for (law, accountant) in [
        (
            Repetitions::NegativeBinomial { eta: -0.5 },
            RdpAccountant::negative_binomial(-0.5, solve_nb_x_from_mean(mean, -0.5)?, mean)?,
        ),
        (Repetitions::Poisson, RdpAccountant::poisson(mean)?),
    ] {
        let expected = accountant.curve(base.clone())?.eval(&4.0)?;
        let selected = select_at_least(scorer.clone(), mean, 12.0, law.clone())?;
        let best = select_best(scorer.clone(), mean, law)?;
        assert_eq!(selected.map(&1)?.eval(&4.0)?, expected);
        assert_eq!(best.map(&1)?.eval(&4.0)?, expected);
    }
    Ok(())
}

#[test]
fn test_selection_order_and_early_exit() -> Fallible<()> {
    let candidates = [
        (f64::NAN, "invalid"),
        (2.0, "first passing"),
        (3.0, "first maximum"),
        (3.0, "last maximum"),
        (f64::NAN, "invalid"),
        (1.0, "last"),
    ];
    let mut draws = candidates.into_iter();
    let selected = select_candidates(UBig::from(6u8), Some(2.0), || Ok(draws.next().unwrap()))?;
    assert_eq!(selected, Some((2.0, "first passing")));
    assert_eq!(draws.len(), 4);

    let mut draws = candidates.into_iter();
    let best = select_candidates(UBig::from(6u8), None, || Ok(draws.next().unwrap()))?;
    assert_eq!(best, Some((3.0, "last maximum")));
    assert_eq!(draws.len(), 0);

    for threshold in [None, Some(0.0)] {
        assert_eq!(
            select_candidates(UBig::ONE, threshold, || Ok((f64::NAN, ())))?,
            None
        );
        assert_eq!(
            select_candidates(UBig::ZERO, threshold, || -> Fallible<(f64, ())> {
                panic!("empty repetition budget must not invoke the measurement")
            })?,
            None
        );
    }
    Ok(())
}

#[test]
fn test_threshold_success_probability() -> Fallible<()> {
    use crate::traits::samplers::{sample_standard_bernoulli, test::run_wilson_test};

    let scorer = Measurement::new(
        AtomDomain::<u32>::default(),
        AbsoluteDistance::<u32>::default(),
        RenyiDivergence,
        Function::new_fallible(|_| {
            Ok((
                if sample_standard_bernoulli()? {
                    1.0
                } else {
                    0.0
                },
                (),
            ))
        }),
        PrivacyMap::new(|_| Function::new(|_: &f64| 0.0)),
    )?;

    let mean = 3.0_f64;
    // eta=-1/2 has gamma=1/(2*mean-1)^2.
    let gamma = (2.0 * mean - 1.0).recip().powi(2);
    let nb_failure = (1.0 - ((1.0 + gamma) / 2.0).sqrt()) / (1.0 - gamma.sqrt());
    for (law, probability) in [
        (Repetitions::Geometric, 0.75),
        (
            Repetitions::NegativeBinomial { eta: -0.5 },
            1.0 - nb_failure,
        ),
        (Repetitions::Poisson, -(-mean / 2.0).exp_m1()),
    ] {
        let selected = select_at_least(scorer.clone(), mean, 1.0, law)?;
        run_wilson_test(
            || match selected.invoke(&0).unwrap() {
                Some((score, _)) => {
                    assert_eq!(score, 1.0);
                    true
                }
                None => false,
            },
            probability,
            10_000,
            1e-6,
            "threshold success probability",
        );
    }
    Ok(())
}
