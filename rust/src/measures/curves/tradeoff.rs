use crate::{error::Fallible, traits::SInterval};

use super::{ApproxDPRepr, Profile, maximize::maximize_batch};

const EPS_TRUE_MIN: f64 = 744.4400719213812;

impl ApproxDPRepr {
    pub(super) fn beta(&self, alpha: f64) -> Fallible<f64> {
        let complement = (SInterval::point(1.0)? - SInterval::point(self.delta)?)?;
        beta_via_complement(self.epsilon, complement, alpha)
    }
}

impl Profile {
    /// Convert the profile into tradeoff lower bounds, sharing evaluations across queries.
    pub(super) fn beta(&self, alphas: &[f64]) -> Fallible<Vec<f64>> {
        let start = alphas.partition_point(|&alpha| alpha == 0.0);
        let end = alphas.partition_point(|&alpha| alpha < 1.0);
        let mut out = vec![0.0; alphas.len()];
        if start > 0 {
            // At alpha=0 the infinity endpoint gives the strongest bound.
            let complement = one_minus_delta(self.log_delta(&[f64::INFINITY])?[0])?;
            out[..start].fill(complement.lower_f64()?);
        }
        if start == end {
            return Ok(out);
        }
        let alphas = &alphas[start..end];
        let log_alphas: Vec<_> = alphas.iter().map(|alpha| alpha.ln()).collect();

        // Resolve the neighborhood of zero and every scale at which a positive
        // representable lower bound is possible.
        let grid: Vec<_> = std::iter::once(0.0)
            .chain((-52..=9).map(|i| 2.0_f64.powi(i)))
            .chain([EPS_TRUE_MIN])
            .collect();
        let candidates = maximize_batch(
            &grid,
            alphas.len(),
            |eps| self.log_delta(eps),
            |query, epsilon, log_delta| log_score(log_alphas[query], epsilon, log_delta),
        )?;
        for (i, (&alpha, candidate)) in alphas.iter().zip(candidates).enumerate() {
            out[start + i] =
                beta_via_complement(candidate.arg, one_minus_delta(candidate.bound)?, alpha)?;
        }
        // A lower bound at a larger alpha also holds at all smaller alphas.
        let mut best = 0.0_f64;
        for value in out.iter_mut().rev() {
            best = best.max(*value);
            *value = best;
        }
        Ok(out)
    }
}

/// Evaluate both supporting lines using a conservative enclosure of one minus delta.
///
/// For a test with errors alpha and beta, symmetric approximate DP implies
/// beta >= 1 - delta - exp(epsilon) * alpha and
/// beta >= exp(-epsilon) * (1 - delta - alpha).
/// Interval arithmetic rounds these bounds downward.
/// Any sampled epsilon and its conservative delta bound suffice,
/// so heuristic candidate selection cannot invalidate the result.
fn beta_via_complement(epsilon: f64, one_minus_delta: SInterval, alpha: f64) -> Fallible<f64> {
    if alpha == 0.0 {
        return one_minus_delta.lower_f64();
    }
    // Above this threshold neither branch has a positive representable
    // lower bound for nonzero f64 alpha.
    if alpha == 1.0 || epsilon >= 1024.0 {
        return Ok(0.0);
    }

    let epsilon = SInterval::point(epsilon)?;
    let alpha = SInterval::point(alpha)?;
    let zero = SInterval::point(0.0)?;
    let z = (epsilon.clone() + alpha.clone().ln()?)?;
    let t1 = if z.upper_f64()? >= 0.0 {
        zero.clone()
    } else {
        (one_minus_delta.clone() - z.exp()?)?
    };
    let base = (one_minus_delta - alpha)?.max(zero.clone());
    let t2 = ((-epsilon).exp()? * base)?;
    t1.max(t2).max(zero).lower_f64()
}

/// Score both supporting lines in log space.
/// These approximate scores select candidates; only interval evaluation certifies bounds.
fn log_score(log_alpha: f64, epsilon: f64, log_delta: f64) -> f64 {
    let log_complement = if log_delta < -std::f64::consts::LN_2 {
        (-log_delta.exp()).ln_1p()
    } else {
        (-log_delta.exp_m1()).ln()
    };
    logdiffexp(log_complement, log_alpha + epsilon)
        .max(logdiffexp(log_complement, log_alpha) - epsilon)
}

/// Logarithm of the positive part of exp(left) minus exp(right).
fn logdiffexp(left: f64, right: f64) -> f64 {
    if right >= left {
        f64::NEG_INFINITY
    } else {
        left + (-(right - left).exp_m1()).ln()
    }
}

/// Conservative enclosure of the complement of an upper log-delta bound.
fn one_minus_delta(log_delta: f64) -> Fallible<SInterval> {
    if log_delta == f64::NEG_INFINITY {
        return SInterval::point(1.0);
    }
    // Clamping the log upward can only decrease the complement.
    Ok(-SInterval::point(log_delta.max(-1024.0))?.exp_m1()?)
}
