use std::sync::Arc;

use crate::{
    error::Fallible,
    measures::rdp_to_approxdp::batch::{rdp_epsilon_batch, rdp_log_delta_batch},
};

use super::{Profile, mixture};

pub(super) type RenyiFn = dyn Fn(&[f64]) -> Fallible<Vec<f64>> + Send + Sync;

#[derive(Clone)]
pub(super) struct RenyiRepresentation {
    pub(super) curve: Arc<RenyiFn>,
    pub(super) delta: f64,
}

impl std::fmt::Debug for RenyiRepresentation {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.debug_struct("RenyiRepresentation")
            .field("delta", &self.delta)
            .finish_non_exhaustive()
    }
}

impl RenyiRepresentation {
    pub(super) fn delta(&self, epsilons: &[f64]) -> Fallible<Vec<f64>> {
        mixture::delta(self.delta, epsilons, |eps| {
            rdp_log_delta_batch(self.curve.as_ref(), eps)
        })
    }

    pub(super) fn log_delta(&self, epsilons: &[f64]) -> Fallible<Vec<f64>> {
        mixture::log_delta(self.delta, epsilons, |eps| {
            rdp_log_delta_batch(self.curve.as_ref(), eps)
        })
    }

    pub(super) fn epsilon(&self, delta: &[f64]) -> Fallible<Vec<f64>> {
        self.invert(delta, false)
    }

    pub(super) fn epsilon_from_log_delta(&self, log_delta: &[f64]) -> Fallible<Vec<f64>> {
        self.invert(log_delta, true)
    }

    fn invert(&self, budgets: &[f64], log_budget: bool) -> Fallible<Vec<f64>> {
        mixture::invert(self.delta, budgets, log_budget, |targets| {
            rdp_epsilon_batch(self.curve.as_ref(), targets)
        })
    }

    pub(super) fn beta(&self, alphas: &[f64]) -> Fallible<Vec<f64>> {
        mixture::beta(self.delta, alphas, |targets| {
            let curve = self.curve.clone();
            Profile::new_log(move |eps| rdp_log_delta_batch(curve.as_ref(), eps)).beta(targets)
        })
    }
}
