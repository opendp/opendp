use crate::{
    error::Fallible,
    utilities::search::optimize::{Bracket, Candidate, probe_candidates, refine_maxima},
};

struct Seed {
    candidate: Candidate,
    // Optimistic score for the interval ending at the next sample.
    priority: f64,
}

fn priority(
    query: usize,
    left: Candidate,
    right: Candidate,
    score: &impl Fn(usize, f64, f64) -> f64,
) -> f64 {
    let midpoint = (left.arg + right.arg) * 0.5;
    if left.arg < midpoint && midpoint < right.arg {
        score(query, left.arg, right.bound)
    } else {
        f64::NEG_INFINITY
    }
}

/// Find promising candidates for objectives that share a batched source.
/// The optimistic interval scores guide exploration but do not certify optimality.
/// Each returned candidate retains its source bound for certified evaluation.
pub(super) fn maximize_batch(
    grid: &[f64],
    queries: usize,
    evaluate: impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    score: impl Fn(usize, f64, f64) -> f64,
) -> Fallible<Vec<Candidate>> {
    let bounds = evaluate(grid)?;
    let mut seeds: Vec<Vec<Seed>> = (0..queries)
        .map(|query| {
            let mut samples: Vec<_> = grid
                .iter()
                .zip(&bounds)
                .map(|(&arg, &bound)| Seed {
                    candidate: Candidate {
                        arg,
                        bound,
                        score: score(query, arg, bound),
                    },
                    priority: f64::NEG_INFINITY,
                })
                .collect();
            for i in 0..samples.len() - 1 {
                samples[i].priority = priority(
                    query,
                    samples[i].candidate,
                    samples[i + 1].candidate,
                    &score,
                );
            }
            samples
        })
        .collect();

    let fallible_score = |query, arg, bound| Ok(score(query, arg, bound));
    let probe = |requests: &[(usize, f64)]| probe_candidates(requests, &evaluate, &fallible_score);

    // Smooth profiles need little exploration before local refinement. If a
    // promising probe repeats an endpoint bound, spend more of the budget
    // resolving possible steps and competing maxima.
    let mut flat = vec![false; queries];
    for round in 0..64 {
        let requests: Vec<_> = seeds
            .iter()
            .enumerate()
            .filter_map(|(query, samples)| {
                if round >= 12 && !flat[query] {
                    return None;
                }
                let best = samples
                    .iter()
                    .map(|s| s.candidate.score)
                    .fold(f64::NEG_INFINITY, f64::max);
                let (i, left) = samples
                    .iter()
                    .enumerate()
                    .max_by(|(_, l), (_, r)| l.priority.total_cmp(&r.priority))?;
                (left.priority > best).then(|| {
                    (
                        query,
                        (left.candidate.arg + samples[i + 1].candidate.arg) * 0.5,
                    )
                })
            })
            .collect();
        if requests.is_empty() {
            break;
        }
        for ((query, arg), candidate) in requests.iter().copied().zip(probe(&requests)?) {
            let samples = &mut seeds[query];
            let i = samples.partition_point(|s| s.candidate.arg < arg);
            let left = samples[i - 1].candidate;
            let right = samples[i].candidate;
            flat[query] |= candidate.bound == left.bound || candidate.bound == right.bound;
            samples[i - 1].priority = priority(query, left, candidate, &score);
            samples.insert(
                i,
                Seed {
                    candidate,
                    priority: priority(query, candidate, right, &score),
                },
            );
        }
    }

    let mut best = Vec::with_capacity(queries);
    let mut brackets = Vec::with_capacity(queries);
    for (query, samples) in seeds.into_iter().enumerate() {
        let mut i = 0;
        for j in 1..samples.len() {
            if samples[j].candidate.score > samples[i].candidate.score {
                i = j;
            }
        }
        let candidate = samples[i].candidate;
        // Skip refinement when no sampled interval looks promising.
        let (lo, hi) = if samples.iter().any(|s| s.priority > candidate.score) {
            (
                samples[i.saturating_sub(1)].candidate.arg,
                samples[(i + 1).min(samples.len() - 1)].candidate.arg,
            )
        } else {
            (candidate.arg, candidate.arg)
        };
        best.push(candidate);
        brackets.push(Bracket::new(query, lo, hi));
    }
    refine_maxima(&mut brackets, &mut best, &evaluate, &fallible_score)?;

    // Rounding or a jump in the profile can hide the best adjacent float.
    let requests: Vec<_> = brackets
        .iter()
        .enumerate()
        .flat_map(|(query, bracket)| {
            [
                bracket.lo,
                bracket.hi,
                best[query].arg.next_down().max(grid[0]),
                best[query].arg.next_up().min(grid[grid.len() - 1]),
            ]
            .map(|arg| (query, arg))
        })
        .collect();
    for ((query, _), candidate) in requests.iter().copied().zip(probe(&requests)?) {
        best[query].consider(candidate);
    }
    Ok(best)
}
