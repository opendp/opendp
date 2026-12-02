use std::sync::Arc;

use crate::{
    error::Fallible, traits::SInterval, utilities::search::fallible_invert_decreasing_batch,
};

pub(crate) mod logspace;
use logspace::{
    check_delta, check_log_delta, delta_to_log_lower_unchecked, delta_to_log_upper_unchecked,
    log_to_delta_upper, logaddexp_upper,
};

#[cfg(test)]
mod test;

type LogDeltaFn = dyn Fn(&[f64]) -> Fallible<Vec<f64>> + Send + Sync;

/// An analytical privacy profile with a conservative log-delta core.
///
/// The total delta bound is `min(1, delta_slack + exp(log_delta(epsilon)))`.
/// Callbacks must be functionally pure and pointwise conservative, with
/// nonincreasing bounds within each batch. Bounds may depend on the whole
/// batch; the same epsilon need not receive the same bound in different batches.
/// Inputs must be nondecreasing, permitting duplicates. Only output ranges and
/// lengths are checked. Inversion returns a certified passing finite epsilon
/// when found, not necessarily the least possible epsilon.
#[derive(Clone)]
pub(crate) struct Profile {
    log_delta: Arc<LogDeltaFn>,
    delta_slack: f64,
}

impl Profile {
    pub(crate) fn new_log(
        log_delta: impl Fn(&[f64]) -> Fallible<Vec<f64>> + 'static + Send + Sync,
    ) -> Self {
        Self {
            log_delta: Arc::new(log_delta),
            delta_slack: 0.0,
        }
    }

    /// Set this profile's additive delta slack, independently of its core.
    pub(crate) fn with_delta_slack(mut self, delta_slack: f64) -> Fallible<Self> {
        check_delta(delta_slack)?;
        self.delta_slack = delta_slack.max(0.0);
        Ok(self)
    }

    /// Evaluate total delta bounds for nondecreasing epsilons with one core call.
    /// Bounds round upward and are capped at one; finite logs never underflow to zero.
    pub(crate) fn delta(&self, epsilon: &[f64]) -> Fallible<Vec<f64>> {
        eval_log_profile(self.log_delta.as_ref(), epsilon)?
            .into_iter()
            .map(|core| log_to_delta_upper(core, self.delta_slack))
            .collect()
    }

    /// Evaluate total log-delta upper bounds with one core call for the whole batch.
    pub(crate) fn log_delta(&self, epsilon: &[f64]) -> Fallible<Vec<f64>> {
        eval_log_profile(self.log_delta.as_ref(), epsilon)?
            .into_iter()
            .map(|core| {
                if self.delta_slack == 0.0 {
                    return Ok(core);
                }
                logaddexp_upper(core, delta_to_log_upper_unchecked(self.delta_slack)?)
            })
            .collect()
    }

    /// Invert nondecreasing delta budgets, subtracting profile-specific slack.
    pub(crate) fn epsilon(&self, delta: &[f64]) -> Fallible<Vec<f64>> {
        self.invert(delta, check_delta, 1.0, |delta| {
            if delta < self.delta_slack {
                return Ok(None);
            }
            if delta == self.delta_slack {
                return Ok(Some(f64::NEG_INFINITY));
            }
            let target = if self.delta_slack == 0.0 {
                delta_to_log_lower_unchecked(delta)?
            } else {
                (SInterval::point(delta)? - SInterval::point(self.delta_slack)?)?
                    .ln()?
                    .lower_f64()?
            };
            Ok(Some(target))
        })
    }

    /// Invert log-delta budgets, rounding the remaining core budget down.
    pub(crate) fn epsilon_from_log_delta(&self, log_delta: &[f64]) -> Fallible<Vec<f64>> {
        self.invert(log_delta, check_log_delta, 0.0, |log_delta| {
            if self.delta_slack == 0.0 {
                return Ok(Some(log_delta));
            }
            if log_delta < delta_to_log_lower_unchecked(self.delta_slack)? {
                return Ok(None);
            }
            let remaining =
                (SInterval::point(log_delta)?.exp()? - SInterval::point(self.delta_slack)?)?;
            if !remaining.is_nonnegative() {
                return Ok(None);
            }
            Ok(Some(if remaining.contains_zero() {
                f64::NEG_INFINITY
            } else {
                remaining.ln()?.lower_f64()?
            }))
        })
    }

    fn invert(
        &self,
        budgets: &[f64],
        check: fn(f64) -> Fallible<()>,
        vacuous: f64,
        core_target: impl Fn(f64) -> Fallible<Option<f64>>,
    ) -> Fallible<Vec<f64>> {
        check_inputs(budgets, check)?;
        let mut results = vec![f64::INFINITY; budgets.len()];
        let mut targets = Vec::new();
        let mut indices = Vec::new();
        for (index, &budget) in budgets.iter().enumerate() {
            if budget == vacuous {
                results[index] = 0.0;
            } else if let Some(target) = core_target(budget)? {
                targets.push(target);
                indices.push(index);
            }
        }
        let epsilons = fallible_invert_decreasing_batch(
            |epsilon| eval_log_profile(self.log_delta.as_ref(), epsilon),
            &targets,
        )?;
        for (index, epsilon) in indices.into_iter().zip(epsilons) {
            results[index] = epsilon;
        }
        Ok(results)
    }

    /// Derive a pure-DP endpoint by inversion; no support metadata is stored.
    pub(crate) fn pure_epsilon(&self) -> Fallible<Option<f64>> {
        let epsilon = self.epsilon(&[0.0])?[0];
        Ok(epsilon.is_finite().then_some(epsilon))
    }
}

fn check_inputs(values: &[f64], check: fn(f64) -> Fallible<()>) -> Fallible<()> {
    for &value in values {
        check(value)?;
    }
    if values.windows(2).any(|pair| pair[0] > pair[1]) {
        return fallible!(FailedMap, "privacy profile inputs must be nondecreasing");
    }
    Ok(())
}

fn check_length(inputs: &[f64], outputs: &[f64]) -> Fallible<()> {
    if outputs.len() != inputs.len() {
        return fallible!(
            FailedMap,
            "privacy profile callback output length ({}) must match input length ({})",
            outputs.len(),
            inputs.len()
        );
    }
    Ok(())
}

fn eval_log_profile(profile: &LogDeltaFn, epsilon: &[f64]) -> Fallible<Vec<f64>> {
    check_inputs(epsilon, check_epsilon)?;
    let values = profile(epsilon)?;
    check_length(epsilon, &values)?;
    for &value in &values {
        check_log_delta(value)?;
    }
    Ok(values)
}

fn check_epsilon(epsilon: f64) -> Fallible<()> {
    if epsilon.is_nan() || epsilon < 0.0 {
        return fallible!(
            FailedMap,
            "epsilon ({epsilon}) must be non-negative and not NaN"
        );
    }
    Ok(())
}
