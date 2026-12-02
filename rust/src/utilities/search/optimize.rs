use crate::error::Fallible;

/// A heuristic score together with its source bound for certified evaluation.
#[derive(Clone, Copy)]
pub(crate) struct Candidate {
    pub arg: f64,
    pub bound: f64,
    pub score: f64,
}

impl Candidate {
    pub(crate) fn consider(&mut self, other: Self) {
        if other.score > self.score {
            *self = other;
        }
    }
}

// Evaluate sorted, distinct arguments once, retaining request order.
fn probe_values(
    requests: &[(usize, f64)],
    evaluate: &impl Fn(&[f64]) -> Fallible<Vec<f64>>,
) -> Fallible<Vec<f64>> {
    if requests.is_empty() {
        return Ok(Vec::new());
    }
    let mut points: Vec<_> = requests.iter().map(|&(_, arg)| arg).collect();
    points.sort_by(f64::total_cmp);
    points.dedup_by(|a, b| a.total_cmp(b).is_eq());
    let bounds = evaluate(&points)?;
    Ok(requests
        .iter()
        .map(|&(_, arg)| bounds[points.binary_search_by(|p| p.total_cmp(&arg)).unwrap()])
        .collect())
}

/// Evaluate a batch and score each request at its sampled argument and bound.
pub(crate) fn probe_candidates(
    requests: &[(usize, f64)],
    evaluate: &impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    score: &impl Fn(usize, f64, f64) -> Fallible<f64>,
) -> Fallible<Vec<Candidate>> {
    requests
        .iter()
        .zip(probe_values(requests, evaluate)?)
        .map(|(&(query, arg), bound)| {
            Ok(Candidate {
                arg,
                bound,
                score: score(query, arg, bound)?,
            })
        })
        .collect()
}

/// Select promising intervals for one batched subdivision round.
/// A rank supplies a priority and probe argument, or discards the interval.
pub(crate) fn probe_subdivision<T>(
    rows: &mut [Vec<T>],
    evaluate: &impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    rank: impl Fn(usize, &T) -> Option<(f64, f64)>,
) -> Fallible<Vec<(usize, T, f64, f64)>> {
    let mut requests = Vec::new();
    let mut intervals = Vec::new();
    for (i, row) in rows.iter_mut().enumerate() {
        let mut ranked: Vec<_> = row
            .drain(..)
            .filter_map(|s| rank(i, &s).map(|(priority, arg)| (priority, arg, s)))
            .collect();
        ranked.sort_by(|a, b| b.0.total_cmp(&a.0));
        for (_, arg, interval) in ranked.drain(..ranked.len().min(16)) {
            requests.push((i, arg));
            intervals.push(interval);
        }
        row.extend(ranked.into_iter().map(|(_, _, interval)| interval));
    }
    let bounds = probe_values(&requests, evaluate)?;
    Ok(requests
        .into_iter()
        .zip(intervals)
        .zip(bounds)
        .map(|(((i, arg), interval), bound)| (i, interval, arg, bound))
        .collect())
}

pub(crate) struct Bracket {
    pub query: usize,
    pub lo: f64,
    pub hi: f64,
    interior: [Option<Candidate>; 2],
}

impl Bracket {
    pub(crate) fn new(query: usize, lo: f64, hi: f64) -> Self {
        Self {
            query,
            lo,
            hi,
            interior: [None; 2],
        }
    }

    fn probes(&mut self) -> Option<[f64; 2]> {
        let fresh = [
            self.lo + (self.hi - self.lo) * 0.3819660112501051,
            self.lo + (self.hi - self.lo) * 0.6180339887498949,
        ];
        let cached = [
            self.interior[0].map_or(fresh[0], |c| c.arg),
            self.interior[1].map_or(fresh[1], |c| c.arg),
        ];
        let (lo, hi) = (self.lo, self.hi);
        let ordered = |[left, right]: [f64; 2]| lo < left && left < right && right < hi;
        if ordered(cached) {
            return Some(cached);
        }
        // Cached coordinates can collide near floating-point precision.
        self.interior = [None; 2];
        ordered(fresh).then_some(fresh)
    }
}

/// Heuristically refine local maxima over finite brackets of finite width.
/// Several brackets can contribute to the same query's best candidate.
/// Neither the scores nor the remaining brackets certify optimality.
pub(crate) fn refine_maxima(
    brackets: &mut [Bracket],
    best: &mut [Candidate],
    evaluate: &impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    score: &impl Fn(usize, f64, f64) -> Fallible<f64>,
) -> Fallible<()> {
    // Golden-section search normally needs only one new evaluation per bracket
    // per round. A finite budget also terminates searches near zero.
    for _ in 0..80 {
        let mut requests = Vec::new();
        for (index, bracket) in brackets.iter_mut().enumerate() {
            if let Some(args) = bracket.probes() {
                for (arg, cached) in args.into_iter().zip(bracket.interior) {
                    if cached.is_none() {
                        requests.push((index, arg));
                    }
                }
            }
        }
        if requests.is_empty() {
            break;
        }
        let candidates = probe_candidates(&requests, evaluate, &|index, arg, bound| {
            score(brackets[index].query, arg, bound)
        })?;
        for ((index, _), candidate) in requests.into_iter().zip(candidates) {
            let bracket = &mut brackets[index];
            *bracket.interior.iter_mut().find(|c| c.is_none()).unwrap() = Some(candidate);
            best[bracket.query].consider(candidate);
        }
        for bracket in brackets.iter_mut() {
            if let [Some(left), Some(right)] = bracket.interior {
                if left.score < right.score {
                    bracket.lo = left.arg;
                    bracket.interior = [Some(right), None];
                } else {
                    bracket.hi = right.arg;
                    bracket.interior = [None, Some(left)];
                }
            }
        }
    }
    Ok(())
}

#[cfg(test)]
mod test {
    use std::cell::Cell;

    use super::*;

    #[test]
    fn test_batched_refinement() -> Fallible<()> {
        let calls = Cell::new(0);
        let evaluate = |points: &[f64]| {
            assert!(points.windows(2).all(|pair| pair[0] < pair[1]));
            if calls.get() == 0 {
                // Both brackets request the same two initial probes.
                assert_eq!(points.len(), 2);
            }
            calls.set(calls.get() + 1);
            Ok(points.iter().map(|x| x * x).collect())
        };
        let targets = [0.25, 0.5];
        let score = |query: usize, _arg: f64, bound: f64| Ok(-(bound - targets[query]).abs());
        let mut best = targets.map(|target| Candidate {
            arg: 0.0,
            bound: 0.0,
            score: -target,
        });
        let mut brackets = [Bracket::new(0, 0.0, 1.0), Bracket::new(1, 0.0, 1.0)];
        refine_maxima(&mut brackets, &mut best, &evaluate, &score)?;
        for (target, candidate) in targets.into_iter().zip(best) {
            assert!((candidate.bound - target).abs() < 1e-12);
            assert_eq!(candidate.bound, candidate.arg * candidate.arg);
        }
        Ok(())
    }
}
