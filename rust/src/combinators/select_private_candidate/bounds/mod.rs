use crate::{error::Fallible, traits::SInterval, utilities::search::fallible_binary_search};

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
