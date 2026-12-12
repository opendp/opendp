use crate::{
    core::Function,
    error::{ErrorVariant, Fallible},
    traits::SInterval,
    utilities::search::{
        fallible_binary_search,
        optimize::{Bracket, Candidate, probe_candidates, refine_maxima},
    },
};

#[cfg(test)]
mod test;

fn point(x: f64) -> Fallible<SInterval> {
    SInterval::point(x)
}

// Use complementary expressions near the two endpoints to avoid cancellation.
fn log_gamma(x: f64) -> Fallible<SInterval> {
    let neg_x = -point(x)?;
    if x <= 1.0 {
        (-neg_x.exp_m1()?).ln()
    } else {
        (-neg_x.exp()?).ln_1p()
    }
}

/// Definition 1: upper and lower enclosure of E[K] for the actual sampler.
fn expected_mean(eta: f64, x: f64) -> Fallible<SInterval> {
    let q = (-point(x)?).exp()?;
    let gamma = -(-point(x)?).exp_m1()?;
    let log_gamma = log_gamma(x)?;
    if eta == 0.0 {
        return q / (gamma * -log_gamma)?;
    }
    let eta = point(eta)?;
    let denom = -(eta.clone() * log_gamma)?.exp_m1()?;
    (eta * q)? / (gamma * denom)?
}

/// The passing endpoint is certified to have expected count at most mean.
/// The mean decreases with x (the family is an exponential tilt by -x*k).
pub(super) fn solve_nb_x_from_mean(mean: f64, eta: f64) -> Fallible<f64> {
    let target = point(mean)?;
    let passes = |x: &f64| -> Fallible<bool> {
        if *x == 0.0 {
            return Ok(false);
        }
        Ok(expected_mean(eta, *x)?.upper() <= target.lower())
    };
    if eta == 1.0 {
        // The positive geometric mean is 1/gamma. Verify the rounded
        // parameter also satisfies the mean predicate before returning it.
        let x = (-(-target.clone().recip()?).ln_1p()?).upper_f64()?;
        if x.is_finite() && x > 0.0 && passes(&x)? {
            return Ok(x);
        }
    }

    let mut hi = 1.0;
    while !passes(&hi)? {
        hi *= 2.0;
        if !hi.is_finite() {
            return fallible!(MakeMeasurement, "cannot resolve repetition mean");
        }
    }
    let x = fallible_binary_search(passes, (0.0, hi))?;
    if !passes(&x)? {
        return fallible!(MakeMeasurement, "cannot certify repetition mean");
    }
    Ok(x)
}

// Distribution-dependent constants are computed at measurement construction.
#[derive(Clone)]
pub(super) enum RdpAccountant {
    Selection {
        log_inv_gamma: SInterval,
        factor: SInterval,
        log_mean: SInterval,
    },
    Poisson {
        mean: SInterval,
        log_mean: SInterval,
    },
}

impl RdpAccountant {
    pub(super) fn conditional(mean: f64) -> Fallible<Self> {
        let log_mean = point(mean)?.ln()?;
        Ok(Self::Selection {
            log_inv_gamma: log_mean.clone(),
            factor: point(1.0)?,
            log_mean,
        })
    }

    pub(super) fn negative_binomial(eta: f64, x: f64, mean: f64) -> Fallible<Self> {
        Ok(Self::Selection {
            log_inv_gamma: -log_gamma(x)?,
            factor: (point(1.0)? + point(eta)?)?,
            log_mean: point(mean)?.ln()?,
        })
    }

    pub(super) fn poisson(mean: f64) -> Fallible<Self> {
        debug_assert!(mean >= 1.0 && mean.is_finite());
        Ok(Self::Poisson {
            mean: point(mean)?,
            log_mean: point(mean)?.ln()?,
        })
    }

    // Called once per evaluation of the base privacy map at d_in.
    pub(super) fn curve(&self, base: Function<f64, f64>) -> Fallible<Function<f64, f64>> {
        Ok(match self.clone() {
            Self::Selection {
                log_inv_gamma,
                factor,
                log_mean,
            } => selection_curve(base, log_inv_gamma, factor, log_mean)?,
            Self::Poisson { mean, log_mean } => poisson_curve(base, mean, log_mean),
        })
    }
}

fn valid_order(alpha: f64) -> bool {
    alpha > 1.0 && alpha.is_finite()
}

// Only a representational overflow is an infinite bound. Preserve unexpected
// errors (especially callback interruptions and invalid arithmetic).
fn or_infinity(result: Fallible<f64>) -> Fallible<f64> {
    match result {
        Err(e) if e.variant == ErrorVariant::Overflow => Ok(f64::INFINITY),
        other => other,
    }
}

// A feasible auxiliary order certifies the common penalty for both the
// conditional bound and Theorem 2, irrespective of optimizer accuracy.
fn auxiliary_bound(order: f64, epsilon: f64, log_inv_gamma: &SInterval) -> Fallible<SInterval> {
    let inv = point(order)?.recip()?;
    let term1 = ((point(1.0)? - inv.clone())? * point(epsilon)?)?;
    let term2 = (inv * log_inv_gamma.clone())?;
    term1 + term2
}

fn optimize_auxiliary(base: &Function<f64, f64>, log_inv_gamma: &SInterval) -> Fallible<SInterval> {
    let log_hi = log_inv_gamma.upper_f64()?;
    let evaluate = |orders: &[f64]| -> Fallible<Vec<f64>> {
        orders
            .iter()
            .map(|order| or_infinity(base.eval(order)))
            .collect()
    };
    let score = |_: usize, order: f64, epsilon: f64| {
        let objective = (1.0 - 1.0 / order) * epsilon + log_hi / order;
        Ok(if objective.is_finite() {
            -objective
        } else {
            f64::NEG_INFINITY
        })
    };

    // The limit beta -> 1 is L whenever a finite base bound exists at
    // some order > 1 (by monotonicity of the actual divergence).
    // No need to query the base curve arbitrarily close to one.
    let orders: Vec<_> = (1..=10).map(|i| 2.0f64.powi(i)).collect();
    let requests: Vec<_> = orders.iter().map(|&a| (0, a)).collect();
    let candidates = probe_candidates(&requests, &evaluate, &score)?;
    let index = candidates
        .iter()
        .enumerate()
        .max_by(|(_, a), (_, b)| a.score.total_cmp(&b.score))
        .map(|(i, _)| i)
        .unwrap();
    let mut best: [Candidate; 1] = [candidates[index]];
    if !best[0].score.is_finite() {
        return Ok(log_inv_gamma.clone());
    }
    let lo = if index == 0 { 1.001 } else { orders[index - 1] };
    let hi = orders[(index + 1).min(orders.len() - 1)];
    let mut brackets = [Bracket::new(0, lo, hi)];
    refine_maxima(&mut brackets, &mut best, &evaluate, &score)?;
    let witness = auxiliary_bound(best[0].arg, best[0].bound, log_inv_gamma)?;
    Ok(log_inv_gamma.clone().min(witness))
}

/// Theorem 2 and the conditional bound from Hölder's inequality have
/// the same form: eps(alpha) + factor * C + log_mean / (alpha - 1).
fn selection_curve(
    base: Function<f64, f64>,
    log_inv_gamma: SInterval,
    factor: SInterval,
    log_mean: SInterval,
) -> Fallible<Function<f64, f64>> {
    let optimized = match optimize_auxiliary(&base, &log_inv_gamma) {
        Ok(bound) => bound,
        Err(e) if e.variant == ErrorVariant::Overflow => log_inv_gamma.clone(),
        Err(e) => return Err(e),
    };
    Ok(Function::new_fallible(move |alpha: &f64| {
        if !valid_order(*alpha) {
            return Ok(f64::INFINITY);
        }
        let eps = or_infinity(base.eval(alpha))?;
        if eps == 0.0 || eps == f64::INFINITY {
            return Ok(eps);
        }
        let bound = || -> Fallible<f64> {
            let same_order = auxiliary_bound(*alpha, eps, &log_inv_gamma)?;
            let auxiliary = same_order.min(optimized.clone());
            let penalty = (factor.clone() * auxiliary)?;
            let mean_term = log_mean.clone() / (point(*alpha)? - point(1.0)?)?;
            ((point(eps)? + penalty)? + mean_term?)?.upper_f64()
        };
        or_infinity(bound())
    }))
}

/// Poisson composition and Theorem 6 of Papernot--Steinke (mean >= 1).
fn poisson_curve(
    base: Function<f64, f64>,
    mean: SInterval,
    log_mean: SInterval,
) -> Function<f64, f64> {
    Function::new_fallible(move |alpha: &f64| {
        if !valid_order(*alpha) {
            return Ok(f64::INFINITY);
        }
        let eps = or_infinity(base.eval(alpha))?;
        if eps == 0.0 || eps == f64::INFINITY {
            return Ok(eps);
        }
        let d = (point(*alpha)? - point(1.0)?)?;
        let specialized = || -> Fallible<f64> {
            let inv = point(*alpha)?.recip()?;
            let log = (-inv.clone()).ln_1p()?;
            if point(eps)?.upper() > (-log.clone()).lower() {
                return Ok(f64::INFINITY);
            }
            let delta = (inv * (d.clone() * log)?.exp()?)?;
            let term = (point(eps)? + (mean.clone() * delta)?)?;
            (term + (log_mean.clone() / d.clone())?)?.upper_f64()
        };
        let generic = || -> Fallible<f64> {
            let exponent = (d.clone() * point(eps)?)?;
            // exp(exponent) is certainly larger than f64::MAX / mean * d
            // for exponent > 2300: mean is at least the smallest positive
            // f64 and d is at most f64::MAX. Avoid backend exponent limits.
            if exponent.lower() > point(2300.0)?.upper() {
                return Ok(f64::INFINITY);
            }
            let moment = exponent.exp_m1()?;
            ((mean.clone() * moment)? / d.clone())?.upper_f64()
        };
        Ok(or_infinity(generic())?.min(or_infinity(specialized())?))
    })
}
