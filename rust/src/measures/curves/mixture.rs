use crate::{error::Fallible, traits::SInterval};

use super::{
    invert_delta_budgets,
    logspace::{delta_to_log_upper_unchecked, log_to_delta_upper, logaddexp_upper},
};

// Both distributions admit a mixture with the same good mass 1-s.
// H_epsilon(P,Q) <= s + (1-s) H_epsilon(P_good,Q_good).
fn weight(s: f64) -> Fallible<SInterval> {
    SInterval::point(1.0)? - SInterval::point(s)?
}

pub(super) fn delta(
    s: f64,
    epsilons: &[f64],
    evaluate: impl FnOnce(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<f64>> {
    if s == 1.0 {
        return Ok(vec![1.0; epsilons.len()]);
    }
    let logs = evaluate(epsilons)?;
    let weight = weight(s)?;
    logs.into_iter()
        .map(|core| {
            if s == 0.0 {
                return log_to_delta_upper(core, 0.0);
            }
            if core == f64::NEG_INFINITY {
                return Ok(s);
            }
            let core = SInterval::point(core.max(-1024.0))?.exp()?;
            (SInterval::point(s)? + (weight.clone() * core)?)?
                .min(SInterval::point(1.0)?)
                .upper_f64()
        })
        .collect()
}

pub(super) fn log_delta(
    s: f64,
    epsilons: &[f64],
    evaluate: impl FnOnce(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<f64>> {
    if s == 1.0 {
        return Ok(vec![0.0; epsilons.len()]);
    }
    let logs = evaluate(epsilons)?;
    if s == 0.0 {
        return Ok(logs);
    }
    let log_s = delta_to_log_upper_unchecked(s)?;
    let log_weight = weight(s)?.ln()?;
    logs.into_iter()
        .map(|core| {
            if core == f64::NEG_INFINITY {
                return Ok(log_s);
            }
            if core == 0.0 {
                return Ok(0.0);
            }
            let weighted = (SInterval::point(core)? + log_weight.clone())?
                .upper_f64()?
                .max(-f64::MAX);
            logaddexp_upper(log_s, weighted)
        })
        .collect()
}

pub(super) fn invert(
    s: f64,
    budgets: &[f64],
    log_budget: bool,
    invert_core: impl FnOnce(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<f64>> {
    let log_weight = if s == 1.0 {
        // No nonvacuous budget reaches the core.
        0.0
    } else {
        weight(s)?.ln()?.upper_f64()?
    };
    invert_delta_budgets(budgets, s, log_weight, log_budget, invert_core)
}

pub(super) fn beta(
    s: f64,
    alphas: &[f64],
    evaluate: impl FnOnce(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<f64>> {
    if s == 1.0 {
        return Ok(vec![0.0; alphas.len()]);
    }
    if s == 0.0 {
        return evaluate(alphas);
    }

    // alpha_good <= alpha/(1-s), beta >= (1-s)*beta_good.
    let weight = weight(s)?;
    let targets = alphas
        .iter()
        .map(|&alpha| {
            (SInterval::point(alpha)? / weight.clone())?
                .min(SInterval::point(1.0)?)
                .upper_f64()
        })
        .collect::<Fallible<Vec<_>>>()?;
    evaluate(&targets)?
        .into_iter()
        .map(|beta| (weight.clone() * SInterval::point(beta)?)?.lower_f64())
        .collect()
}
