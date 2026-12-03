use std::sync::Arc;

use crate::{
    error::Fallible, traits::SInterval, utilities::search::fallible_invert_decreasing_batch,
};

mod approxdp;
mod budget;
pub use budget::PrivacyBudget;
#[cfg(feature = "contrib")]
mod composition;
#[cfg(feature = "idealized-numerics")]
mod gaussiandp;
pub(crate) mod logspace;
mod maximize;
mod mixture;
pub(crate) mod renyidp;

#[cfg(feature = "ffi")]
mod reporting_ffi;
mod tradeoff;
pub(crate) mod zcdp;
use approxdp::ApproxDPRepr;
use logspace::{
    check_delta, check_log_delta, delta_to_log_lower_unchecked, delta_to_log_upper_unchecked,
    log_to_delta_upper, logaddexp_upper,
};
use renyidp::RenyiRepresentation;
use zcdp::ZCDPRepresentation;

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

/// A differential privacy guarantee that can be expressed in multiple ways.
///
/// Query the guarantee to find delta for a given epsilon, or vice versa.
/// Queries return the strongest bound found, or propagate an evaluation error.
/// Each bound must hold for the same privacy relation.
/// Builders replace only the bound of their own kind.
#[derive(Clone, Debug, Default)]
pub struct PrivacyGuarantee {
    approx_dp: Option<ApproxDPRepr>,
    profile: Option<Profile>,
    renyi: Option<RenyiRepresentation>,
    zcdp: Option<ZCDPRepresentation>,
    #[cfg(feature = "idealized-numerics")]
    gaussian: Option<f64>,
}

impl PrivacyGuarantee {
    /// Construct a vacuous guarantee, certifying no nontrivial privacy bound.
    pub fn new() -> Self {
        Self::default()
    }

    /// Attach an (epsilon, delta)-DP bound.
    /// The parameters are checked, but the caller must establish that the bound holds.
    pub fn with_approx_dp(mut self, epsilon: f64, delta: f64) -> Fallible<Self> {
        self.approx_dp = Some(ApproxDPRepr::new(epsilon, delta)?);
        Ok(self)
    }

    /// Attach a function that bounds log(delta) at each epsilon.
    ///
    /// The total delta bound is `min(1, delta_slack + exp(log_delta(epsilon)))`.
    ///
    /// # Why honest-but-curious?
    ///
    /// The callback must implement conservative bounds and be functionally pure:
    ///
    /// * It must have no side effects or dependence on mutable external state.
    /// * It receives nondecreasing epsilons in [0, infinity], including duplicates,
    ///   and must return one upper bound on log(delta) per input.
    /// * Outputs must be nonincreasing within the batch and lie in [-infinity, 0].
    /// * Bounds may depend on the entire batch.
    /// * Negative infinity must certify zero delta before adding slack.
    ///
    /// Only output lengths and ranges are checked.
    pub fn with_log_profile(
        mut self,
        log_delta: impl Fn(&[f64]) -> Fallible<Vec<f64>> + 'static + Send + Sync,
        delta_slack: f64,
    ) -> Fallible<Self> {
        self.profile = Some(Profile::new_log(log_delta).with_delta_slack(delta_slack)?);
        Ok(self)
    }

    /// Attach an RDP bound, with delta zero for ordinary RDP.
    ///
    /// For tight approximate-DP conversion, RDP bounds should be nondecreasing
    /// in alpha and the cumulant `(alpha - 1) * RDP(alpha)` should be convex.
    /// Violations may reduce search tightness but do not affect soundness.
    ///
    /// # Why honest-but-curious?
    ///
    /// The callback must be functionally pure, with no side effects or dependence on
    /// mutable external state. It receives sorted finite orders greater than one
    /// (including duplicates), and returns conservative nonnegative RDP bounds.
    /// All orders must bound the same pair of distributions, in both directions.
    /// With positive delta, these are the distributions conditioned on
    /// fixed good events of probability at least one minus delta.
    /// The bounds may depend on the entire batch. Only lengths and ranges are checked.
    #[allow(non_snake_case)]
    pub fn with_renyiDP(
        mut self,
        curve: impl Fn(&[f64]) -> Fallible<Vec<f64>> + Send + Sync + 'static,
        delta: f64,
    ) -> Fallible<Self> {
        check_delta(delta)?;
        self.renyi = Some(RenyiRepresentation {
            curve: Arc::new(curve),
            delta: delta.max(0.0),
        });
        Ok(self)
    }

    /// Attach a rho-zCDP bound, with delta zero for ordinary zCDP.
    /// Positive delta has the same good-event interpretation as RDP.
    #[allow(non_snake_case)]
    pub fn with_zCDP(mut self, rho: f64, delta: f64) -> Fallible<Self> {
        self.zcdp = Some(ZCDPRepresentation::new(rho, delta)?);
        Ok(self)
    }

    /// Attach a Gaussian-DP representation with parameter `mu`.
    #[cfg(feature = "idealized-numerics")]
    #[allow(non_snake_case)]
    pub fn with_gaussianDP(mut self, mu: f64) -> Fallible<Self> {
        check_mu(mu)?;
        self.gaussian = Some(mu);
        Ok(self)
    }

    /// Best available exact zCDP bound. Pure DP implies
    /// rho = epsilon * tanh(epsilon / 2), and mu-GDP implies rho = mu^2 / 2.
    fn exact_zcdp_rho(&self) -> Fallible<Option<f64>> {
        let mut rho = self.zcdp.filter(|r| r.delta == 0.0).map(|r| r.rho);
        if let Some(repr) = self.approx_dp.as_ref().filter(|r| r.delta == 0.0) {
            let epsilon = repr.epsilon;
            // For large epsilon, the trivial bound is already tight to f64 precision.
            let bound = if epsilon == 0.0 || epsilon >= 64.0 {
                epsilon
            } else {
                let eps = SInterval::point(epsilon)?;
                let negative = -eps.clone();
                let numerator = -negative.clone().exp_m1()?;
                let denominator = (SInterval::point(1.0)? + negative.exp()?)?;
                ((eps * numerator)? / denominator)?
                    .upper_f64()?
                    .min(epsilon)
            };
            rho = Some(rho.map_or(bound, |r| r.min(bound)));
        }
        #[cfg(feature = "idealized-numerics")]
        if let Some(mu) = self.gaussian {
            let mu = SInterval::point(mu)?;
            let bound = ((mu.clone() * mu)? / SInterval::point(2.0)?)?.upper_f64()?;
            rho = Some(rho.map_or(bound, |r| r.min(bound)));
        }
        Ok(rho)
    }

    /// Return an upper bound on delta at the given epsilon.
    pub fn delta(&self, epsilon: f64) -> Fallible<f64> {
        Ok(self.delta_batch(&[epsilon])?[0])
    }

    /// Return a sufficient epsilon, or infinity if no finite bound is found.
    pub fn epsilon(&self, delta: f64) -> Fallible<f64> {
        Ok(self.epsilon_batch(&[delta])?[0])
    }

    /// Return an upper bound on log(delta) at the given epsilon.
    pub fn log_delta(&self, epsilon: f64) -> Fallible<f64> {
        Ok(self.log_delta_batch(&[epsilon])?[0])
    }

    /// Return a sufficient epsilon without converting the log-delta budget to delta.
    pub fn epsilon_from_log_delta(&self, log_delta: f64) -> Fallible<f64> {
        Ok(self.epsilon_from_log_delta_batch(&[log_delta])?[0])
    }

    /// Evaluate a nondecreasing batch of epsilon queries.
    pub fn delta_batch(&self, epsilon: &[f64]) -> Fallible<Vec<f64>> {
        check_inputs(epsilon, check_epsilon)?;
        let mut bounds: Vec<f64> = vec![1.0; epsilon.len()];
        if let Some(repr) = &self.approx_dp {
            for (bound, &query) in bounds.iter_mut().zip(epsilon) {
                *bound = bound.min(repr.delta(query)?);
            }
        }
        if let Some(profile) = &self.profile {
            min_assign(&mut bounds, profile.delta(epsilon)?);
        }
        if let Some(repr) = &self.renyi {
            min_assign(&mut bounds, repr.delta(epsilon)?);
        }
        if let Some(repr) = &self.zcdp {
            min_assign(&mut bounds, repr.delta(epsilon)?);
        }
        #[cfg(feature = "idealized-numerics")]
        if let Some(mu) = self.gaussian {
            let values = gaussiandp::log_delta_via_gaussianDP_batch(mu, epsilon)?
                .into_iter()
                .map(|log_delta| log_to_delta_upper(log_delta, 0.0))
                .collect::<Fallible<Vec<_>>>()?;
            min_assign(&mut bounds, values);
        }
        Ok(bounds)
    }

    /// Evaluate a nondecreasing batch of delta queries.
    pub fn epsilon_batch(&self, delta: &[f64]) -> Fallible<Vec<f64>> {
        check_inputs(delta, check_delta)?;
        let mut bounds: Vec<_> = delta
            .iter()
            .map(|&d| if d == 1.0 { 0.0 } else { f64::INFINITY })
            .collect();
        if let Some(repr) = &self.approx_dp {
            for (bound, &query) in bounds.iter_mut().zip(delta) {
                *bound = bound.min(repr.epsilon(query)?);
            }
        }
        if let Some(profile) = &self.profile {
            min_assign(&mut bounds, profile.epsilon(delta)?);
        }
        if let Some(repr) = &self.renyi {
            min_assign(&mut bounds, repr.epsilon(delta)?);
        }
        if let Some(repr) = &self.zcdp {
            min_assign(&mut bounds, repr.invert(delta, false)?);
        }
        #[cfg(feature = "idealized-numerics")]
        if let Some(mu) = self.gaussian {
            let evaluate = gaussiandp::log_delta_evaluator(mu)?;
            min_assign(
                &mut bounds,
                invert_delta_budgets(delta, 0.0, 0.0, false, |targets| {
                    fallible_invert_decreasing_batch(
                        |epsilons| epsilons.iter().copied().map(&evaluate).collect(),
                        targets,
                    )
                })?,
            );
        }
        Ok(bounds)
    }

    /// Evaluate a nondecreasing batch of epsilon queries in log-delta space.
    pub fn log_delta_batch(&self, epsilon: &[f64]) -> Fallible<Vec<f64>> {
        check_inputs(epsilon, check_epsilon)?;
        let mut bounds: Vec<f64> = vec![0.0; epsilon.len()];
        if let Some(repr) = &self.approx_dp {
            for (bound, &query) in bounds.iter_mut().zip(epsilon) {
                *bound = bound.min(repr.log_delta(query)?);
            }
        }
        if let Some(profile) = &self.profile {
            min_assign(&mut bounds, profile.log_delta(epsilon)?);
        }
        if let Some(repr) = &self.renyi {
            min_assign(&mut bounds, repr.log_delta(epsilon)?);
        }
        if let Some(repr) = &self.zcdp {
            min_assign(&mut bounds, repr.log_delta(epsilon)?);
        }
        #[cfg(feature = "idealized-numerics")]
        if let Some(mu) = self.gaussian {
            min_assign(
                &mut bounds,
                gaussiandp::log_delta_via_gaussianDP_batch(mu, epsilon)?,
            );
        }
        Ok(bounds)
    }

    /// Invert a nondecreasing batch of log-delta budgets.
    pub fn epsilon_from_log_delta_batch(&self, log_delta: &[f64]) -> Fallible<Vec<f64>> {
        check_inputs(log_delta, check_log_delta)?;
        let mut bounds: Vec<_> = log_delta
            .iter()
            .map(|&d| if d == 0.0 { 0.0 } else { f64::INFINITY })
            .collect();
        if let Some(repr) = &self.approx_dp {
            for (bound, &query) in bounds.iter_mut().zip(log_delta) {
                *bound = bound.min(repr.epsilon_from_log_delta(query)?);
            }
        }
        if let Some(profile) = &self.profile {
            min_assign(&mut bounds, profile.epsilon_from_log_delta(log_delta)?);
        }
        if let Some(repr) = &self.renyi {
            min_assign(&mut bounds, repr.epsilon_from_log_delta(log_delta)?);
        }
        if let Some(repr) = &self.zcdp {
            min_assign(&mut bounds, repr.invert(log_delta, true)?);
        }
        #[cfg(feature = "idealized-numerics")]
        if let Some(mu) = self.gaussian {
            let evaluate = gaussiandp::log_delta_evaluator(mu)?;
            min_assign(
                &mut bounds,
                invert_delta_budgets(log_delta, 0.0, 0.0, true, |targets| {
                    fallible_invert_decreasing_batch(
                        |epsilons| epsilons.iter().copied().map(&evaluate).collect(),
                        targets,
                    )
                })?,
            );
        }
        Ok(bounds)
    }

    /// Bound the type-II error from below at each given type-I error.
    /// By symmetry, the same bound applies with the errors exchanged.
    /// Inputs must be sorted, with duplicates allowed.
    pub fn beta(&self, alphas: &[f64]) -> Fallible<Vec<f64>> {
        check_inputs(alphas, check_alpha)?;
        let mut bounds = vec![0.0_f64; alphas.len()];
        if let Some(repr) = &self.approx_dp {
            for (bound, &alpha) in bounds.iter_mut().zip(alphas) {
                *bound = repr.beta(alpha)?;
            }
        }
        if let Some(profile) = &self.profile {
            max_assign(&mut bounds, profile.beta(alphas)?);
        }
        if let Some(repr) = &self.renyi {
            max_assign(&mut bounds, repr.beta(alphas)?);
        }
        if let Some(repr) = &self.zcdp {
            max_assign(&mut bounds, repr.beta(alphas)?);
        }
        #[cfg(feature = "idealized-numerics")]
        if let Some(mu) = self.gaussian {
            max_assign(
                &mut bounds,
                gaussiandp::beta_via_gaussianDP_batch(mu, alphas)?,
            );
        }
        Ok(bounds)
    }

    pub(crate) fn approx_dp(&self) -> Option<(f64, f64)> {
        self.approx_dp
            .as_ref()
            .map(|repr| (repr.epsilon, repr.delta))
    }

    pub(crate) fn profile(&self) -> Option<&Profile> {
        self.profile.as_ref()
    }
}

fn min_assign(bounds: &mut [f64], other: Vec<f64>) {
    for (bound, value) in bounds.iter_mut().zip(other) {
        *bound = bound.min(value);
    }
}

fn max_assign(bounds: &mut [f64], other: Vec<f64>) {
    for (bound, value) in bounds.iter_mut().zip(other) {
        *bound = bound.max(value);
    }
}

impl std::fmt::Debug for Profile {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("Profile")
            .field("delta_slack", &self.delta_slack)
            .finish_non_exhaustive()
    }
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
        invert_delta_budgets(delta, self.delta_slack, 0.0, false, |targets| {
            fallible_invert_decreasing_batch(
                |epsilon| eval_log_profile(self.log_delta.as_ref(), epsilon),
                targets,
            )
        })
    }

    /// Invert log-delta budgets, rounding the remaining core budget down.
    pub(crate) fn epsilon_from_log_delta(&self, log_delta: &[f64]) -> Fallible<Vec<f64>> {
        invert_delta_budgets(log_delta, self.delta_slack, 0.0, true, |targets| {
            fallible_invert_decreasing_batch(
                |epsilon| eval_log_profile(self.log_delta.as_ref(), epsilon),
                targets,
            )
        })
    }

    /// Derive a pure-DP endpoint by inversion; no support metadata is stored.
    pub(crate) fn pure_epsilon(&self) -> Fallible<Option<f64>> {
        let epsilon = self.epsilon(&[0.0])?[0];
        Ok(epsilon.is_finite().then_some(epsilon))
    }
}

// Invert delta <= slack + weight * core_delta. The weight is supplied as
// an upper log bound (zero for additive profile slack).
fn invert_delta_budgets(
    budgets: &[f64],
    slack: f64,
    log_weight_upper: f64,
    log_budget: bool,
    invert_core: impl FnOnce(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<f64>> {
    let (check, vacuous): (fn(f64) -> Fallible<()>, f64) = if log_budget {
        (check_log_delta, 0.0)
    } else {
        (check_delta, 1.0)
    };
    check_inputs(budgets, check)?;
    let mut results = vec![f64::INFINITY; budgets.len()];
    let mut targets = Vec::new();
    let mut indices = Vec::new();
    for (index, &budget) in budgets.iter().enumerate() {
        if budget == vacuous {
            results[index] = 0.0;
            continue;
        }
        let target = if slack == 0.0 {
            if log_budget {
                budget
            } else {
                delta_to_log_lower_unchecked(budget)?
            }
        } else if log_budget {
            if budget < delta_to_log_lower_unchecked(slack)? {
                continue;
            }
            let remaining = (SInterval::point(budget)?.exp()? - SInterval::point(slack)?)?;
            if !remaining.is_nonnegative() {
                continue;
            }
            if remaining.contains_zero() {
                f64::NEG_INFINITY
            } else {
                remaining.ln()?.lower_f64()?
            }
        } else if budget < slack {
            continue;
        } else if budget == slack {
            f64::NEG_INFINITY
        } else {
            (SInterval::point(budget)? - SInterval::point(slack)?)?
                .ln()?
                .lower_f64()?
        };
        let target = if target.is_finite() && log_weight_upper != 0.0 {
            (SInterval::point(target)? - SInterval::point(log_weight_upper)?)?
                .lower_f64()?
                .min(0.0)
        } else {
            target
        };
        targets.push(target);
        indices.push(index);
    }
    for (index, epsilon) in indices.into_iter().zip(invert_core(&targets)?) {
        results[index] = epsilon;
    }
    Ok(results)
}

fn check_inputs(values: &[f64], check: fn(f64) -> Fallible<()>) -> Fallible<()> {
    for &value in values {
        check(value)?;
    }
    if values.windows(2).any(|pair| pair[0] > pair[1]) {
        return fallible!(FailedMap, "privacy inputs must be nondecreasing");
    }
    Ok(())
}

fn check_length(inputs: &[f64], outputs: &[f64]) -> Fallible<()> {
    if outputs.len() != inputs.len() {
        return fallible!(
            FailedMap,
            "privacy callback output length ({}) must match input length ({})",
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

fn check_alpha(alpha: f64) -> Fallible<()> {
    if !alpha.is_finite() || alpha.is_sign_negative() || alpha > 1.0 {
        return fallible!(FailedMap, "alpha ({alpha}) must be between zero and one");
    }
    Ok(())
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

#[cfg(feature = "idealized-numerics")]
fn check_mu(mu: f64) -> Fallible<()> {
    if !mu.is_finite() || mu < 0.0 {
        return fallible!(FailedMap, "mu must be finite and non-negative");
    }
    Ok(())
}
