use dashu::{integer::IBig, rational::RBig};

use crate::{
    core::{Function, Measurement, PrivacyMap},
    domains::AtomDomain,
    measures::MaxDivergence,
    metrics::AbsoluteDistance,
    traits::{SaturatingCast, samplers::sample_discrete_laplace},
};

use super::make_select_private_candidate_at_least as select_at_least;
use super::*;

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

#[test]
fn test_private_selection_with_nan() -> Fallible<()> {
    let m_score = make_nan_test_scorer()?;
    let threshold = 12.0;
    let m_select = select_at_least(m_score, 100.0, threshold, Repetitions::Geometric)?;
    assert_eq!(m_select.invoke(&10)?, None);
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
fn test_geometric_threshold_map() -> Fallible<()> {
    let scorer = make_test_scorer()?;
    for (mean, factor) in [(1.0, 1.0), (100.0, 2.0)] {
        let selected = select_at_least(scorer.clone(), mean, 12.0, Repetitions::Geometric)?;
        assert_eq!(selected.map(&1)?, factor);
    }
    for mean in [0.0, f64::NAN, f64::INFINITY] {
        assert!(select_at_least(scorer.clone(), mean, 12.0, Repetitions::Geometric).is_err());
    }
    Ok(())
}
