//! Batched conversion from RDP to approximate DP.
//!
//! For a convex cumulant K(t) = t * RDP(1 + t), the Balle--Canonne
//! log-delta objective K(t) - t * epsilon + t * ln(t) - (1+t) * ln(1+t)
//! is convex. Its inverse is unimodal: the sign of its derivative is
//! the sign of t * K'(t) - K(t) + ln(1+t) + log(delta), which increases.
//! The callback's upper bounds should therefore have a convex cumulant
//! for tight conversion. The Asoodeh objective need not be unimodal, so
//! search it by subdivision, using monotonicity of RDP bounds to prune intervals.
//!
//! Search is heuristic, even for convex cumulants. Each candidate is
//! certified at its sampled order and RDP bound, independently of search.

use std::cell::Cell;

use crate::{
    error::Fallible,
    traits::{Approximate, Interval, N64, SInterval},
    utilities::search::optimize::{Bracket, Candidate, probe_subdivision, refine_maxima},
};

use super::{
    Bound, Direction, Sample, certify, evaluate_bound, evaluate_renyi, monotone, renyi_grid,
    renyi_midpoint, renyi_order,
};

/// Log-delta upper bounds at nondecreasing epsilon queries.
pub(crate) fn rdp_log_delta_batch(
    rdp: impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    epsilon: &[f64],
) -> Fallible<Vec<f64>> {
    convert(&rdp, epsilon, Direction::Delta)
}

/// Epsilon upper bounds at nondecreasing log-delta targets.
pub(crate) fn rdp_epsilon_batch(
    rdp: impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    log_delta: &[f64],
) -> Fallible<Vec<f64>> {
    convert(&rdp, log_delta, Direction::Epsilon)
}

fn convert(
    rdp: &impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    queries: &[f64],
    direction: Direction,
) -> Fallible<Vec<f64>> {
    if queries.iter().any(|&q| {
        q.is_nan()
            || match direction {
                Direction::Delta => q < 0.0,
                Direction::Epsilon => q > 0.0,
            }
    }) || queries.windows(2).any(|w| w[0] > w[1])
    {
        return fallible!(
            FailedMap,
            "RDP conversion queries must be valid and nondecreasing"
        );
    }
    if queries.is_empty() {
        return Ok(Vec::new());
    }

    let targets: Vec<_> = queries
        .iter()
        .map(|&q| match direction {
            Direction::Delta => q,
            Direction::Epsilon => -q,
        })
        .collect();
    let (start, end) = match direction {
        Direction::Delta => (0, targets.partition_point(|q| q.is_finite())),
        Direction::Epsilon => (
            targets.partition_point(|q| q.is_infinite()),
            targets.partition_point(|&q| q > 0.0),
        ),
    };
    let search_targets = &targets[start..end];

    // Search on an octave scale. Track identity and absolute continuity
    // certificates independently of numerical scoring.
    let min_gamma = Cell::new(f64::INFINITY);
    let evaluate = |args: &[f64]| -> Fallible<Vec<f64>> {
        let orders = args.iter().map(|&arg| renyi_order(arg)).collect::<Vec<_>>();
        let bounds = evaluate_renyi(rdp, &orders)?;
        min_gamma.set(bounds.iter().copied().fold(min_gamma.get(), f64::min));
        Ok(bounds)
    };
    let score = |query: usize, arg: f64, gamma: f64| -> Fallible<f64> {
        Ok(candidate(
            Bound::BalleCanonne,
            direction,
            search_targets[query],
            (arg, gamma),
        )
        .score)
    };
    let mut bc = vec![VACUOUS; search_targets.len()];

    let mut samples = Vec::new();
    for points in renyi_grid() {
        let bounds = evaluate(&points)?;
        if min_gamma.get() == 0.0 {
            return Ok(vec![identity(direction); queries.len()]);
        }
        for sample in points.into_iter().zip(bounds) {
            for (best, &target) in bc.iter_mut().zip(search_targets) {
                best.consider(candidate(Bound::BalleCanonne, direction, target, sample));
            }
            samples.push(sample);
        }
        let last = samples[samples.len() - 1];
        if !bc.iter().zip(search_targets).any(|(best, &target)| {
            (best.score.is_finite() && best.arg == last.0)
                || asoodeh_possible(direction, last, target)
        }) {
            break;
        }
    }

    let mut brackets = Vec::new();
    for (query, best) in bc.iter().enumerate() {
        if !best.score.is_finite() {
            continue;
        }
        let i = samples.partition_point(|&(arg, _)| arg < best.arg);
        brackets.push(Bracket::new(
            query,
            samples[i.saturating_sub(1)].0,
            samples[(i + 1).min(samples.len() - 1)].0,
        ));
    }
    refine_maxima(&mut brackets, &mut bc, &evaluate, &score)?;
    if min_gamma.get() == 0.0 {
        return Ok(vec![identity(direction); queries.len()]);
    }
    let asoodeh = refine_asoodeh(direction, search_targets, samples, &mut bc, &evaluate)?;
    if min_gamma.get() == 0.0 {
        return Ok(vec![identity(direction); queries.len()]);
    }

    let mut out = targets
        .iter()
        .enumerate()
        .map(|(i, &target)| {
            match direction {
                Direction::Epsilon if target == 0.0 => return Ok(0.0),
                Direction::Epsilon if target.is_infinite() => return Ok(f64::INFINITY),
                Direction::Delta if target.is_infinite() => {
                    return Ok(if min_gamma.get().is_finite() {
                        f64::NEG_INFINITY
                    } else {
                        0.0
                    });
                }
                _ => (),
            }
            let mut bound = direction.vacuous();
            for candidate in [bc[i - start], asoodeh[i - start]] {
                if candidate.bound.is_finite() {
                    for theorem in [Bound::BalleCanonne, Bound::Asoodeh] {
                        bound = bound.min(certify(
                            direction,
                            theorem,
                            SInterval::point(renyi_order(candidate.arg))?,
                            SInterval::point(candidate.bound)?,
                            target,
                        )?);
                    }
                }
            }
            Ok(bound)
        })
        .collect::<Fallible<Vec<_>>>()?;
    monotone(&mut out);
    Ok(out)
}

const VACUOUS: Candidate = Candidate {
    arg: -52.0,
    bound: f64::INFINITY,
    score: f64::NEG_INFINITY,
};

fn candidate(bound: Bound, direction: Direction, target: f64, (arg, gamma): Sample) -> Candidate {
    Candidate {
        arg,
        bound: gamma,
        score: -fast(bound, direction, renyi_order(arg), gamma, target),
    }
}

// At t >= 1 and K(t) >= ln(2), Balle--Canonne dominates Asoodeh:
// delta_A / delta_BC = (1-exp(-K)) / (1-exp(-t*epsilon)) * (1+1/t)^t >= 1.
// The dominance transfers to epsilon inversion. For a nondecreasing RDP
// envelope, neither dominance nor inapplicability can disappear at larger t.
fn asoodeh_possible(direction: Direction, (arg, gamma): Sample, target: f64) -> bool {
    let alpha = renyi_order(arg);
    gamma.is_finite()
        && !(alpha >= 2.0 && (alpha - 1.0) * gamma >= std::f64::consts::LN_2)
        && match direction {
            Direction::Delta => gamma < target,
            Direction::Epsilon => alpha.ln() < target,
        }
}

#[derive(Clone, Copy)]
struct Segment {
    lo: Sample,
    hi: f64,
    lower: f64,
}

impl Segment {
    fn new(direction: Direction, lo: Sample, hi: f64, target: f64) -> Option<Self> {
        if !asoodeh_possible(direction, lo, target) {
            return None;
        }
        // For fixed gamma the Asoodeh objective decreases with order
        // throughout its applicability range, and increases with gamma.
        // Thus holding gamma at its left endpoint and order at the right
        // endpoint bounds the objective below for a monotone RDP envelope.
        // At the inverse applicability boundary (alpha * delta = 1),
        // the limiting epsilon is gamma.
        let alpha = renyi_order(hi);
        let lower = if matches!(direction, Direction::Epsilon) && alpha.ln() >= target {
            lo.1
        } else {
            fast(Bound::Asoodeh, direction, alpha, lo.1, target)
        };
        Some(Self {
            lo,
            hi,
            // A numerical failure in scoring need not exclude an interval.
            lower: if lower.is_finite() {
                lower
            } else {
                f64::NEG_INFINITY
            },
        })
    }
}

// Subdivide the most promising intervals, pruning against either theorem.
// Native bounds and the finite refinement budget affect only tightness.
fn refine_asoodeh(
    direction: Direction,
    targets: &[f64],
    mut samples: Vec<Sample>,
    bc: &mut [Candidate],
    evaluate: &impl Fn(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<Candidate>> {
    // Share all Balle--Canonne winners across the batch.
    samples.extend(
        bc.iter()
            .filter(|c| c.bound.is_finite())
            .map(|c| (c.arg, c.bound)),
    );
    samples.sort_by(|a, b| a.0.total_cmp(&b.0).then(a.1.total_cmp(&b.1)));
    samples.dedup_by(|a, b| a.0 == b.0);
    let mut asoodeh = vec![VACUOUS; targets.len()];
    let mut pending = Vec::with_capacity(targets.len());
    for (i, &target) in targets.iter().enumerate() {
        for &sample in &samples {
            bc[i].consider(candidate(Bound::BalleCanonne, direction, target, sample));
            asoodeh[i].consider(candidate(Bound::Asoodeh, direction, target, sample));
        }
        pending.push(
            samples
                .windows(2)
                .filter_map(|w| Segment::new(direction, w[0], w[1].0, target))
                .collect::<Vec<_>>(),
        );
    }
    // Relative epsilon tolerance, absolute log-delta tolerance.
    for _ in 0..64 {
        let probes = probe_subdivision(&mut pending, evaluate, |i, segment| {
            let incumbent = -bc[i].score.max(asoodeh[i].score);
            let cutoff = match direction {
                Direction::Delta => incumbent.min(0.0) - 1e-8,
                Direction::Epsilon if incumbent <= 0.0 => return None,
                Direction::Epsilon => incumbent * (1.0 - 1e-8),
            };
            if segment.lower >= cutoff {
                return None;
            }
            Some((-segment.lower, renyi_midpoint(segment.lo.0, segment.hi)?))
        })?;
        if probes.is_empty() {
            break;
        }
        for (i, segment, arg, bound) in probes {
            let mid = (arg, bound);
            asoodeh[i].consider(candidate(Bound::Asoodeh, direction, targets[i], mid));
            bc[i].consider(candidate(Bound::BalleCanonne, direction, targets[i], mid));
            if bound == 0.0 {
                return Ok(asoodeh);
            }
            pending[i].extend(Segment::new(direction, segment.lo, arg, targets[i]));
            pending[i].extend(Segment::new(direction, mid, segment.hi, targets[i]));
        }
    }
    Ok(asoodeh)
}

fn identity(direction: Direction) -> f64 {
    match direction {
        Direction::Delta => f64::NEG_INFINITY,
        Direction::Epsilon => 0.0,
    }
}

// Native arithmetic only selects candidates. Unavailable bounds need not
// participate in search.
fn fast(bound: Bound, direction: Direction, a: f64, g: f64, x: f64) -> f64 {
    if g == 0.0 {
        return f64::NEG_INFINITY;
    }
    if !g.is_finite() {
        return f64::INFINITY;
    }
    let evaluate = || -> Fallible<Option<f64>> {
        let value = evaluate_bound::<N64<Approximate>>(
            direction,
            bound,
            Interval::point(a)?,
            Interval::point(g)?,
            Interval::point(x)?,
        )?;
        value.map(|v| v.upper_f64()).transpose()
    };
    evaluate().ok().flatten().unwrap_or(f64::INFINITY)
}

#[cfg(test)]
mod test {
    use super::*;

    #[test]
    fn batch_gaussian_tightness_and_shared_callback() -> Fallible<()> {
        let calls = Cell::new(0);
        let curve = |orders: &[f64]| {
            calls.set(calls.get() + 1);
            assert!(orders.windows(2).all(|w| w[0] <= w[1]));
            Ok(orders.iter().map(|a| (0.05 * a).next_up()).collect())
        };
        // Independent reference values from the stationary equations for
        // K(t) = 0.05 * t * (1+t), solved at high precision.
        let logs = rdp_log_delta_batch(curve, &[0.0, 0.1, 0.5, 1.0, 4.0])?;
        for (actual, expected) in logs.into_iter().zip([
            -1.6596119467953165,
            -1.9532831441902743,
            -3.7708838493803984,
            -7.860426934296489,
            -82.70445940135605,
        ]) {
            assert!((actual - expected).abs() < 1e-10);
        }
        // All five queries share the same batches of callback evaluations.
        assert!(calls.get() <= 100);

        calls.set(0);
        let eps = rdp_epsilon_batch(curve, &[-1000.0, -100.0, -20.0, -5.0, -1.0, 0.0])?;
        for (actual, expected) in eps.into_iter().zip([
            14.149981943532737,
            4.413717799180481,
            1.84286910872799,
            0.6811384705716178,
            0.0,
            0.0,
        ]) {
            assert!((actual - expected).abs() < 1e-10);
        }
        assert!(calls.get() <= 100);
        Ok(())
    }

    #[test]
    fn constant_rdp() -> Fallible<()> {
        let curve = |orders: &[f64]| Ok(vec![2.0; orders.len()]);
        let epsilons = [0.0_f64, 0.5, 1.0, 1.9];
        for (actual, epsilon) in rdp_log_delta_batch(curve, &epsilons)?
            .into_iter()
            .zip(epsilons)
        {
            let expected = (-(epsilon - 2.0).exp_m1()).ln();
            assert!((actual - expected).abs() < 1e-12);
        }
        let deltas = [0.2_f64, 0.5, 0.9];
        for (actual, delta) in rdp_epsilon_batch(curve, &deltas.map(f64::ln))?
            .into_iter()
            .zip(deltas)
        {
            let expected = (2.0 + (-delta).ln_1p()).max(0.0);
            assert!((actual - expected).abs() < 1e-12);
        }
        assert!(rdp_log_delta_batch(curve, &[3.0])?[0] < -100.0);
        Ok(())
    }

    #[test]
    fn finite_order_support() -> Fallible<()> {
        let curve = |orders: &[f64]| {
            Ok(orders
                .iter()
                .map(|&a| if a <= 10.0 { 0.1 } else { f64::INFINITY })
                .collect())
        };
        // The optimum lies beyond the finite prefix, so the minimizing
        // feasible order is its right endpoint.
        let actual = rdp_log_delta_batch(curve, &[0.0])?[0];
        let expected = certify(
            Direction::Delta,
            Bound::BalleCanonne,
            SInterval::point(10.0)?,
            SInterval::point(0.1)?,
            0.0,
        )?;
        assert!((actual - expected).abs() < 1e-10);
        Ok(())
    }

    #[test]
    fn asoodeh_searches_competing_minima() -> Fallible<()> {
        // Convex piecewise-linear cumulant, approximating the integer-order
        // cumulant of a subsampled Gaussian. The Asoodeh inverse has competing
        // minima at orders 9 and 10; the coarse grid favors the wrong region.
        let cumulants = [
            0.0, 0.000172, 0.000530, 0.001090, 0.001875, 0.002918, 0.004282, 0.006256, 0.014254,
            0.344434, 4.407050, 10.758129,
        ];
        let curve = |orders: &[f64]| {
            Ok(orders
                .iter()
                .map(|&alpha| {
                    let t = alpha - 1.0;
                    if t >= 11.0 {
                        return ((cumulants[11] + (t - 11.0) * 7.0) / t).next_up();
                    }
                    let i = t.floor() as usize;
                    let w = t - i as f64;
                    ((cumulants[i] * (1.0 - w) + cumulants[i + 1] * w) / t).next_up()
                })
                .collect::<Vec<_>>())
        };
        let target = -1e-12_f64.ln();
        let gamma = curve(&[9.0])?[0];
        let expected = certify(
            Direction::Epsilon,
            Bound::Asoodeh,
            SInterval::point(9.0)?,
            SInterval::point(gamma)?,
            target,
        )?;
        let actual = rdp_epsilon_batch(curve, &[-target])?[0];
        assert!(actual <= expected + 1e-7, "{actual} vs {expected}");
        Ok(())
    }

    #[test]
    fn retain_sampled_asoodeh_certificate() -> Fallible<()> {
        // Only one sampled order has a finite certificate. The nonconvex
        // callback must remain supported, and Asoodeh is stronger here.
        let curve = |orders: &[f64]| {
            Ok(orders
                .iter()
                .map(|&a| if a == 2.0 { 1e-6 } else { f64::INFINITY })
                .collect())
        };
        let expected = certify(
            Direction::Delta,
            Bound::Asoodeh,
            SInterval::point(2.0)?,
            SInterval::point(1e-6)?,
            0.01,
        )?;
        let actual = rdp_log_delta_batch(curve, &[0.01])?[0];
        assert_eq!(actual, expected);
        Ok(())
    }

    #[test]
    fn batch_boundaries_and_callback_contract() -> Fallible<()> {
        let zero = |orders: &[f64]| Ok(vec![0.0; orders.len()]);
        let infinite = |orders: &[f64]| Ok(vec![f64::INFINITY; orders.len()]);
        assert_eq!(rdp_log_delta_batch(zero, &[0.0])?, vec![f64::NEG_INFINITY]);
        assert_eq!(rdp_epsilon_batch(zero, &[f64::NEG_INFINITY])?, vec![0.0]);
        assert_eq!(rdp_log_delta_batch(infinite, &[1.0])?, vec![0.0]);
        assert_eq!(rdp_epsilon_batch(infinite, &[-1.0])?, vec![f64::INFINITY]);
        // Adding endpoints must not change the search for interior queries.
        let gaussian = |orders: &[f64]| Ok(orders.iter().map(|a| (0.05 * a).next_up()).collect());
        let log_delta = rdp_log_delta_batch(gaussian, &[2.0])?[0];
        assert_eq!(
            rdp_log_delta_batch(gaussian, &[2.0, f64::INFINITY, f64::INFINITY])?,
            vec![log_delta, f64::NEG_INFINITY, f64::NEG_INFINITY],
        );
        let epsilon = rdp_epsilon_batch(gaussian, &[-100.0])?[0];
        assert_eq!(
            rdp_epsilon_batch(
                gaussian,
                &[f64::NEG_INFINITY, f64::NEG_INFINITY, -100.0, 0.0]
            )?,
            vec![f64::INFINITY, f64::INFINITY, epsilon, 0.0],
        );
        assert!(rdp_log_delta_batch(zero, &[1.0, 0.0]).is_err());
        assert!(rdp_epsilon_batch(zero, &[f64::NAN]).is_err());
        assert!(rdp_log_delta_batch(|_| Ok(vec![]), &[0.0]).is_err());
        assert_eq!(
            rdp_log_delta_batch(|_| unreachable!(), &[])?,
            Vec::<f64>::new()
        );
        Ok(())
    }
}
