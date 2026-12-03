use std::sync::Arc;

use crate::{
    error::Fallible,
    measures::rdp_to_approxdp::{
        Sample,
        batch::{rdp_epsilon_batch, rdp_log_delta_batch},
        renyi_grid, renyi_midpoint, renyi_order, softplus,
    },
    traits::SInterval,
    utilities::search::{
        BinarySearchable,
        optimize::{Candidate, probe_subdivision},
    },
};

use super::mixture;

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
            beta_batch(self.curve.as_ref(), targets)
        })
    }
}

// Search only until further improvements are negligible relative to beta.
const BETA_TOL: f64 = 1e-10;

pub(super) fn beta_batch(curve: &RenyiFn, alphas: &[f64]) -> Fallible<Vec<f64>> {
    let start = alphas.partition_point(|&alpha| alpha == 0.0);
    let end = alphas.partition_point(|&alpha| alpha < 1.0);
    let mut out = vec![0.0; alphas.len()];
    if end == 0 {
        return Ok(out);
    }

    let min_gamma = std::cell::Cell::new(f64::INFINITY);
    let evaluate = |args: &[f64]| {
        let orders = args.iter().map(|&arg| renyi_order(arg)).collect::<Vec<_>>();
        let bounds = evaluate_renyi(curve, &orders)?;
        min_gamma.set(bounds.iter().copied().fold(min_gamma.get(), f64::min));
        Ok(bounds)
    };
    let queries: Vec<_> = alphas[start..end]
        .iter()
        .map(|&a| Bernoulli::new(a))
        .collect();
    let mut best = vec![
        Candidate {
            arg: -52.0,
            bound: f64::INFINITY,
            score: 0.0,
        };
        queries.len()
    ];
    let mut samples = Vec::new();
    for points in renyi_grid() {
        let bounds = evaluate(&points)?;
        if min_gamma.get() == 0.0 || queries.is_empty() {
            break;
        }
        for (arg, bound) in points.into_iter().zip(bounds) {
            for (q, best) in queries.iter().zip(&mut best) {
                q.consider(best, arg, bound)?;
            }
            samples.push((arg, bound));
        }
        // At larger orders the pure-DP limit for the last RDP bound
        // upper-bounds all possible improvements, by RDP monotonicity.
        let gamma = samples.last().unwrap().1;
        if !queries
            .iter()
            .zip(&best)
            .any(|(q, best)| q.tail_possible(best.score * (1.0 + BETA_TOL), gamma))
        {
            break;
        }
    }

    // The same coarse intervals are used for every type-I error.
    let mut intervals = Vec::new();
    for (i, w) in samples.windows(2).enumerate() {
        let (lo, hi) = (w[0], w[1]);
        let left = if i == 0 {
            lo.1
        } else {
            secant(samples[i - 1], lo).max(lo.1)
        };
        let right = samples
            .get(i + 2)
            .map_or(f64::INFINITY, |&next| secant(hi, next));
        intervals.push(Segment {
            lo,
            hi,
            left,
            right,
        });
    }
    let mut pending = vec![intervals; queries.len()];
    for _ in 0..64 {
        if min_gamma.get() == 0.0 {
            break;
        }
        let probes = probe_subdivision(&mut pending, &evaluate, |i, segment| {
            let arg = renyi_midpoint(segment.lo.0, segment.hi.0)?;
            let (order, gamma) = segment.optimistic_bound();
            let gap = queries[i].gap(best[i].score * (1.0 + BETA_TOL), order, gamma);
            (gap > 0.0).then_some((gap, arg))
        })?;
        if probes.is_empty() {
            break;
        }
        for (i, segment, arg, bound) in probes {
            queries[i].consider(&mut best[i], arg, bound)?;
            pending[i].extend(segment.split((arg, bound)));
        }
    }

    if min_gamma.get() == 0.0 {
        return alphas
            .iter()
            .map(|&alpha| (SInterval::point(1.0)? - SInterval::point(alpha)?)?.lower_f64())
            .collect();
    }
    if min_gamma.get().is_finite() {
        out[..start].fill(1.0);
    }
    for (i, candidate) in best.into_iter().enumerate() {
        out[start + i] = beta_at_order_lower(
            alphas[start + i],
            renyi_order(candidate.arg),
            candidate.bound,
        )?;
    }
    let mut best = 0.0_f64;
    for value in out.iter_mut().rev() {
        best = best.max(*value);
        *value = best;
    }
    Ok(out)
}

// Slope of the chord of K(t) = t * RDP(1+t). An unavailable
// chord disables its extrapolation.
fn secant(lo: Sample, hi: Sample) -> f64 {
    let t = renyi_order(lo.0) - 1.0;
    let u = renyi_order(hi.0) - 1.0;
    if t == u || !lo.1.is_finite() || !hi.1.is_finite() {
        return f64::INFINITY;
    }
    hi.1 + (t / (u - t)) * (hi.1 - lo.1)
}

#[derive(Clone, Copy)]
struct Segment {
    lo: Sample,
    hi: Sample,
    left: f64,
    right: f64,
}

impl Segment {
    // Convexity of K gives affine lower bounds by extrapolating its
    // neighboring secants. The Bernoulli cumulants are also convex,
    // so feasibility at the sampled endpoints and the intersection of
    // these two lines implies feasibility throughout the interval.
    // Without a right secant, check the left line at the right endpoint.
    // All of this is heuristic pruning, not certification.
    fn optimistic_bound(&self) -> (f64, f64) {
        let t = renyi_order(self.lo.0) - 1.0;
        let u = renyi_order(self.hi.0) - 1.0;
        let g = self.lo.1;
        if !g.is_finite() {
            return (1.0 + u, g);
        }
        let left = if self.left.is_finite() { self.left } else { g };
        let mut v = u;
        if self.right.is_finite() && self.right > left && self.hi.1.is_finite() {
            let x = (self.right - secant(self.lo, self.hi)) / (self.right - left);
            if x > 0.0 && x < 1.0 {
                v = t + (u - t) * x;
            }
        }
        (1.0 + v, g + (left - g) * (1.0 - t / v))
    }

    fn split(self, mid: Sample) -> [Self; 2] {
        [
            Self {
                hi: mid,
                right: secant(mid, self.hi),
                ..self
            },
            Self {
                lo: mid,
                left: secant(self.lo, mid).max(mid.1),
                ..self
            },
        ]
    }
}

// Search only positive interior probabilities. The lower endpoint is a
// certified lower bound whenever the predicate excludes that probability.
fn search_beta(
    mut lo: f64,
    mut hi: f64,
    maybe_contains: impl Fn(f64) -> Fallible<bool>,
) -> Fallible<f64> {
    loop {
        let mid = <f64 as BinarySearchable>::midpoint(&lo, &hi);
        if mid == lo || mid == hi {
            return Ok(lo);
        }
        if maybe_contains(mid)? {
            hi = mid;
        } else {
            lo = mid;
        }
    }
}

fn beta_at_order_lower(type_i: f64, order: f64, gamma: f64) -> Fallible<f64> {
    let complement = (SInterval::point(1.0)? - SInterval::point(type_i)?)?.lower_f64()?;
    if gamma == 0.0 {
        return Ok(complement);
    }
    if gamma.is_infinite() {
        return Ok(0.0);
    }
    let one = SInterval::point(1.0)?;
    let t = (SInterval::point(order)? - one.clone())?;
    let budget = (t.clone() * SInterval::point(gamma)?)?;
    let p = [
        SInterval::point(type_i)?.ln()?,
        (-SInterval::point(type_i)?).ln_1p()?,
    ];
    search_beta(0.0, complement, |beta| {
        let q = [
            (-SInterval::point(beta)?).ln_1p()?,
            SInterval::point(beta)?.ln()?,
        ];
        Ok(bernoulli_moment(&p, &q, &t)?.lower() <= budget.upper()
            && bernoulli_moment(&q, &p, &t)?.lower() <= budget.upper())
    })
}

// Lower-bound the log moment, (order-1) times Bernoulli Rényi divergence.
// Log-probabilities avoid rounding either probability complement to f64.
fn bernoulli_moment(p: &[SInterval; 2], q: &[SInterval; 2], t: &SInterval) -> Fallible<SInterval> {
    let term = |i: usize| p[i].clone() + (t.clone() * (p[i].clone() - q[i].clone())?)?;
    let a = term(0)?;
    let b = term(1)?;
    let pivot = a.clone().max(b.clone());
    let gap = (a.min(b) - pivot.clone())?.min(SInterval::point(0.0)?);
    if gap.lower() < SInterval::point(-1024.0)?.lower() {
        // Omitting the positive correction gives a lower bound.
        return Ok(pivot);
    }
    pivot + gap.exp()?.ln_1p()?
}

// Native Bernoulli moments only select candidates.
struct Bernoulli {
    p: [f64; 2],
    complement: f64,
}

impl Bernoulli {
    fn new(alpha: f64) -> Self {
        Self {
            p: [alpha.ln(), (-alpha).ln_1p()],
            complement: 1.0 - alpha,
        }
    }

    // Positive precisely when beta is excluded by either moment constraint.
    fn gap(&self, beta: f64, order: f64, gamma: f64) -> f64 {
        if !gamma.is_finite() || beta >= self.complement {
            return -gamma;
        }
        if beta == 0.0 {
            return f64::INFINITY;
        }
        let t = order - 1.0;
        let q = [(-beta).ln_1p(), beta.ln()];
        bernoulli_moment_fast(self.p, q, t).max(bernoulli_moment_fast(q, self.p, t)) / t - gamma
    }

    fn tail_possible(&self, beta: f64, gamma: f64) -> bool {
        if !gamma.is_finite() || beta >= self.complement {
            return false;
        }
        let q = [(-beta).ln_1p(), beta.ln()];
        (self.p[0] - q[0]).abs().max((self.p[1] - q[1]).abs()) > gamma
    }

    fn consider(&self, best: &mut Candidate, arg: f64, gamma: f64) -> Fallible<()> {
        let order = renyi_order(arg);
        if self.gap(best.score, order, gamma) > 0.0 {
            let score = if gamma == 0.0 {
                self.complement
            } else {
                search_beta(best.score, self.complement, |beta| {
                    Ok(self.gap(beta, order, gamma) <= 0.0)
                })?
            };
            best.consider(Candidate {
                arg,
                bound: gamma,
                score,
            });
        }
        Ok(())
    }
}

fn bernoulli_moment_fast(p: [f64; 2], q: [f64; 2], t: f64) -> f64 {
    let u = t * (p[0] - q[0]);
    let v = t * (p[1] - q[1]);
    if u.abs().max(v.abs()) < 0.5 {
        // Preserve the small moment near order one.
        return (p[0].exp() * u.exp_m1() + p[1].exp() * v.exp_m1()).ln_1p();
    }
    let a = p[0] + u;
    let b = p[1] + v;
    a.max(b) + (a.min(b) - a.max(b)).exp().ln_1p()
}

/// Tight RDP bound implied by pure DP (the binary randomized-response extremum).
/// Factor exp(alpha * epsilon) from the numerator to avoid positive
/// exponential overflow. Pure DP itself supplies a fallback upper bound.
#[allow(non_snake_case)]
pub(crate) fn rdp_from_pureDP(alpha: f64, epsilon: f64) -> Fallible<f64> {
    if !alpha.is_finite() || alpha <= 1.0 {
        return fallible!(FailedMap, "Rényi order must be finite and greater than one");
    }
    super::check_epsilon(epsilon)?;
    if epsilon == 0.0 || epsilon >= 64.0 {
        return Ok(epsilon);
    }

    let evaluate = || -> Fallible<f64> {
        let eps = SInterval::point(epsilon)?;
        let t = (SInterval::point(alpha)? - SInterval::point(1.0)?)?;
        let exponent = -((SInterval::point(2.0)? * t.clone())? + SInterval::point(1.0)?)?;
        let numerator = softplus((exponent * eps.clone())?)?;
        let denominator = (-eps.clone()).exp()?.ln_1p()?;
        (eps + ((numerator - denominator)? / t)?)?.upper_f64()
    };
    // Failure of the optional numerical refinement cannot invalidate epsilon-DP.
    Ok(evaluate().unwrap_or(epsilon).clamp(0.0, epsilon))
}

pub(super) use crate::measures::rdp_to_approxdp::evaluate_renyi;

#[cfg(test)]
mod test {
    use super::*;

    #[test]
    fn test_tiny_tradeoff_and_order_expansion() -> Fallible<()> {
        let curve = |orders: &[f64]| Ok(vec![100.0; orders.len()]);
        let alpha = 0.99;
        let expected = (1.0 - alpha) * (-100.0_f64).exp();
        let beta = beta_batch(&curve, &[alpha])?[0];
        assert!((beta - expected).abs() < expected * 1e-10);
        Ok(())
    }

    #[test]
    fn test_competing_tradeoff_maxima() -> Fallible<()> {
        // Piecewise-linear convex cumulant approximating a subsampled Gaussian.
        // The old coarse-grid golden search selected order 3 instead of 4.
        let cumulants = [
            0.0,
            0.017036863,
            0.063424601,
            0.176017821,
            0.519509733,
            1.855471765,
            5.068281669,
            9.648529879,
        ];
        let curve = move |orders: &[f64]| {
            Ok(orders
                .iter()
                .map(|&order| {
                    let t = order - 1.0;
                    let i = (t.floor() as usize).min(cumulants.len() - 2);
                    let w = t - i as f64;
                    ((cumulants[i] + w * (cumulants[i + 1] - cumulants[i])) / t).next_up()
                })
                .collect::<Vec<_>>())
        };
        let expected = beta_at_order_lower(0.98, 4.0, curve(&[4.0])?[0])?;
        assert!(beta_batch(&curve, &[0.98])?[0] >= expected * (1.0 - 1e-10));
        Ok(())
    }

    #[test]
    fn pure_dp_renyi_matches_randomized_response() -> Fallible<()> {
        for (alpha, epsilon) in [(1.5_f64, 0.5_f64), (2.0, 1.0), (8.0, 0.25)] {
            let expected =
                ((alpha * epsilon).exp() + ((1.0 - alpha) * epsilon).exp()) / (epsilon.exp() + 1.0);
            let expected = expected.ln() / (alpha - 1.0);
            let bound = rdp_from_pureDP(alpha, epsilon)?;
            assert!((bound - expected).abs() < 1e-13);
            assert!(bound <= epsilon);
        }
        assert_eq!(rdp_from_pureDP(2.0, 0.0)?, 0.0);
        assert_eq!(rdp_from_pureDP(2.0_f64.powi(128), 0.5)?, 0.5);
        assert!(rdp_from_pureDP(f64::MAX, f64::MAX)?.is_finite());
        Ok(())
    }

    #[test]
    fn test_bernoulli_kernel() -> Fallible<()> {
        assert_eq!(
            beta_at_order_lower(2.0_f64.powi(-54), 2.0, 0.0)?,
            1.0_f64.next_down()
        );
        for (type_i, arg, gamma) in [(0.25, 0.0, 0.1), (0.01, -1.0, 0.3), (0.9, 5.96875, 1.0)] {
            let mut best = Candidate {
                arg,
                bound: f64::INFINITY,
                score: 0.0,
            };
            Bernoulli::new(type_i).consider(&mut best, arg, gamma)?;
            let certified = beta_at_order_lower(type_i, renyi_order(arg), gamma)?;
            assert!((best.score - certified).abs() < 1e-10);
        }
        Ok(())
    }
}
