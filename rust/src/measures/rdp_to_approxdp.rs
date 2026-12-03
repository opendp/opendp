//! Fixed-order RDP to approximate-DP conversion kernels.
//!
//! These formulas are generic over the interval scalar:
//!
//! - instantiate with `N64<Approximate>` while selecting a promising Renyi order;
//! - instantiate with `SoftFloat` for the final certified evaluation.
//!
//! The search instantiation affects only tightness. The certified instantiation
//! is the privacy-critical evaluation.
//!
//! The implementation builds these elementary functions from the interval
//! arithmetic and transcendental operators.

pub(crate) mod batch;

use crate::{
    error::{ErrorVariant, Fallible},
    traits::{DirectedScalar, DirectedTranscendental, Interval, SInterval},
};

type I<S> = Interval<S>;

#[derive(Clone, Copy)]
pub(super) enum Direction {
    Delta,
    Epsilon,
}

impl Direction {
    fn vacuous(self) -> f64 {
        match self {
            Self::Delta => 0.0,
            Self::Epsilon => f64::INFINITY,
        }
    }
}

#[derive(Clone, Copy)]
pub(super) enum Bound {
    BalleCanonne,
    Asoodeh,
}

// The same formulas select an order in native arithmetic and certify it in
// directed arithmetic. Targets are epsilon or negative log-delta.
fn evaluate_bound<S: DirectedTranscendental>(
    direction: Direction,
    bound: Bound,
    alpha: I<S>,
    gamma: I<S>,
    target: I<S>,
) -> Fallible<Option<I<S>>> {
    match (direction, bound) {
        (Direction::Delta, Bound::BalleCanonne) => {
            Ok(Some(rdp_log_delta0_on(alpha, gamma, target)?))
        }
        (Direction::Delta, Bound::Asoodeh) => rdp_log_delta1_on(alpha, gamma, target),
        (Direction::Epsilon, Bound::BalleCanonne) => {
            Ok(Some(rdp_epsilon0_log_on(alpha, gamma, -target)?))
        }
        (Direction::Epsilon, Bound::Asoodeh) => rdp_epsilon1_log_on(alpha, gamma, -target),
    }
}

// The order search is not part of the privacy proof. Only this directed
// evaluation certifies a bound. Positive finite RDP never certifies zero
// delta at finite epsilon, even when log(delta) exceeds the f64 range.
pub(super) fn certify(
    direction: Direction,
    bound: Bound,
    alpha: SInterval,
    gamma: SInterval,
    target: f64,
) -> Fallible<f64> {
    let evaluate = || -> Fallible<Option<f64>> {
        let Some(value) =
            evaluate_bound(direction, bound, alpha, gamma, SInterval::point(target)?)?
        else {
            return Ok(None);
        };
        let value = match direction {
            Direction::Delta => value
                .min(SInterval::point(0.0)?)
                .max(SInterval::point(-f64::MAX)?),
            Direction::Epsilon => value.max(SInterval::point(0.0)?),
        };
        Ok(Some(value.upper_f64()?))
    };
    match evaluate() {
        Ok(Some(value)) => Ok(value),
        Ok(None) => Ok(direction.vacuous()),
        Err(error) if error.variant == ErrorVariant::Overflow => Ok(direction.vacuous()),
        Err(error) => Err(error),
    }
}

// A bound valid at a smaller query is valid at every subsequent query.
pub(super) fn monotone(values: &mut [f64]) {
    let mut best = f64::INFINITY;
    for value in values {
        best = best.min(*value);
        *value = best;
    }
}

fn log_expm1<S: DirectedTranscendental>(value: I<S>) -> Fallible<I<S>> {
    // Beyond 1024 the magnitude of log(1-exp(-x)) is below the least
    // positive f64. Enclose the correction without evaluating exp(-x).
    if value.lower_f64()? >= 1024.0 {
        return value + I::between(-f64::from_bits(1), 0.0)?;
    }
    if value.lower_f64()? >= std::f64::consts::LN_2 {
        // log(expm1(x)) = x + log1p(-exp(-x)). This avoids overflowing
        // exp(x) for the large arguments induced by very high Renyi orders.
        let exp_neg = (-value.clone()).exp()?;
        let correction = (-exp_neg).ln_1p()?;
        value + correction
    } else {
        // expm1 avoids cancellation as the Renyi order approaches one.
        value.exp_m1()?.ln()
    }
}

pub(super) fn softplus<S: DirectedTranscendental>(value: I<S>) -> Fallible<I<S>> {
    // The omitted correction is positive and smaller than the least f64.
    if value.lower_f64()? >= 1024.0 {
        return value + I::between(0.0, f64::from_bits(1))?;
    }
    if value.upper_f64()? <= -1024.0 {
        return I::between(0.0, f64::from_bits(1));
    }
    if value.lower_f64()? >= 0.0 {
        // softplus(x) = x + log1p(exp(-x)) is stable for large positive x.
        let correction = (-value.clone()).exp()?.ln_1p()?;
        value + correction
    } else {
        value.exp()?.ln_1p()
    }
}

/// Fixed-order Balle--Canonne upper bound on `log(delta)`.
///
/// Given an `(alpha, gamma)`-RDP guarantee, for every `epsilon >= 0`,
///
/// ```text
/// log(delta) = (alpha - 1) * (gamma - epsilon)
///            + alpha * ln(1 - 1 / alpha)
///            - ln(alpha - 1).
/// ```
///
/// The returned interval encloses the exact right-hand side.
/// For the likelihood ratio $L=dP/dQ$, bound $(L-e^\epsilon)_+$ by
/// $L^\alpha$ times the maximum of $(x-e^\epsilon)/x^\alpha$ over
/// $x\ge e^\epsilon$. The maximum occurs at $x=e^\epsilon\alpha/(\alpha-1)$.
pub(crate) fn rdp_log_delta0_on<S: DirectedTranscendental>(
    alpha: I<S>,
    gamma: I<S>,
    epsilon: I<S>,
) -> Fallible<I<S>> {
    check_order(&alpha)?;
    check_nonnegative(&gamma, "RDP epsilon")?;
    check_nonnegative(&epsilon, "epsilon")?;

    let one = I::<S>::point(1.0)?;
    let alpha_m1 = (alpha.clone() - one.clone())?;

    let correction = fixed_order_correction(alpha, alpha_m1.clone())?;

    (alpha_m1 * (gamma - epsilon)?)? + correction
}

/// Fixed-order Asoodeh et al. upper bound on `log(delta)`.
///
/// Returns `None` when the theorem's strict `epsilon > gamma` condition cannot
/// be established with the selected interval backend.
/// For $c=e^\epsilon$, the convex function $x^\alpha-1-\alpha(x-1)$
/// dominates $\alpha(c^{\alpha-1}-1)(x-c)_+$ by its tangent at $c$.
/// Taking expectations under $Q$ gives the bound.
pub(crate) fn rdp_log_delta1_on<S: DirectedTranscendental>(
    alpha: I<S>,
    gamma: I<S>,
    epsilon: I<S>,
) -> Fallible<Option<I<S>>> {
    check_order(&alpha)?;
    check_nonnegative(&gamma, "RDP epsilon")?;
    check_nonnegative(&epsilon, "epsilon")?;

    // The identity case should be handled by the caller because log(0) is an
    // extended-real value and Interval intentionally stores finite endpoints.
    if gamma.upper_f64()? == 0.0 {
        return Ok(None);
    }

    if epsilon.lower_f64()? <= gamma.upper_f64()? {
        return Ok(None);
    }

    let one = I::<S>::point(1.0)?;
    let alpha_m1 = (alpha.clone() - one)?;
    let numerator_arg = (alpha_m1.clone() * gamma)?;
    let denominator_arg = (alpha_m1 * epsilon)?;

    if numerator_arg.lower_f64()? <= 0.0 || denominator_arg.lower_f64()? <= 0.0 {
        return Ok(None);
    }

    let value = ((log_expm1(numerator_arg)? - alpha.ln()?)? - log_expm1(denominator_arg)?)?;

    Ok(Some(value))
}

/// Fixed-order Balle--Canonne bound without converting the log target to delta.
fn rdp_epsilon0_log_on<S: DirectedTranscendental>(
    alpha: I<S>,
    gamma: I<S>,
    log_delta: I<S>,
) -> Fallible<I<S>> {
    let one = I::<S>::point(1.0)?;
    let alpha_m1 = (alpha.clone() - one.clone())?;

    let correction = fixed_order_correction(alpha, alpha_m1.clone())?;

    let correction_delta = (correction - log_delta)?;
    let correction_ratio = (correction_delta / alpha_m1)?;
    gamma + correction_ratio
}

/// Fixed-order Asoodeh bound with a log-delta target.
fn rdp_epsilon1_log_on<S: DirectedTranscendental>(
    alpha: I<S>,
    gamma: I<S>,
    log_delta: I<S>,
) -> Fallible<Option<I<S>>> {
    let one = I::<S>::point(1.0)?;
    let zero = I::<S>::point(0.0)?;

    if (alpha.clone().ln()? + log_delta.clone())?.upper_f64()? >= 0.0 {
        return Ok(None);
    }

    if gamma.upper_f64()? == 0.0 {
        return Ok(Some(zero));
    }

    let alpha_m1 = (alpha.clone() - one)?;
    let numerator_arg = (alpha_m1.clone() * gamma)?;
    if numerator_arg.lower_f64()? <= 0.0 {
        return Ok(None);
    }

    // epsilon = softplus(
    //     log(expm1((alpha - 1) * gamma)) - log(alpha) - log(delta)
    // ) / (alpha - 1)
    let log_ratio = ((log_expm1(numerator_arg)? - alpha.ln()?)? - log_delta)?;

    Ok(Some((softplus(log_ratio)? / alpha_m1)?.max(zero)))
}

// Interpolate between exact powers of two so certification reconstructs the sampled order.
pub(super) fn renyi_order(arg: f64) -> f64 {
    let exponent = arg.floor();
    let scale = f64::from_bits(((1023 + exponent as i32) as u64) << 52);
    1.0 + scale * (1.0 + (arg - exponent))
}

pub(super) type Sample = (f64, f64);

pub(super) fn renyi_grid() -> impl Iterator<Item = Vec<f64>> {
    std::iter::once(vec![-52.0, -12.0, -8.0, -4.0, 0.0, 4.0, 8.0]).chain((3..9).map(|i| {
        let cap = 1_i32 << i;
        (cap + 4..=cap * 2).step_by(4).map(f64::from).collect()
    }))
}

pub(super) fn renyi_midpoint(lo: f64, hi: f64) -> Option<f64> {
    let mid = (lo + hi) / 2.0;
    (renyi_order(lo) < renyi_order(mid) && renyi_order(mid) < renyi_order(hi)).then_some(mid)
}

pub(crate) fn evaluate_renyi<R>(curve: &R, orders: &[f64]) -> Fallible<Vec<f64>>
where
    R: Fn(&[f64]) -> Fallible<Vec<f64>> + ?Sized,
{
    for &order in orders {
        if !(order > 1.0) || !order.is_finite() {
            return fallible!(
                FailedMap,
                "alpha ({}) must be finite and greater than 1",
                order
            );
        }
    }
    if orders.windows(2).any(|pair| pair[0] > pair[1]) {
        return fallible!(FailedMap, "RDP orders must be nondecreasing");
    }
    let values = curve(orders)?;
    if values.len() != orders.len() {
        return fallible!(
            FailedMap,
            "RDP callback output length ({}) must match input length ({})",
            values.len(),
            orders.len()
        );
    }
    for &value in &values {
        if value.is_nan() {
            return fallible!(NumericError, "RDP value must not be NaN");
        }
        if value < 0.0 {
            return fallible!(FailedMap, "RDP value ({}) must be non-negative", value);
        }
    }
    Ok(values)
}

// Use t*ln(t) - (1+t)*ln1p(t) near one and the equivalent
// alpha*ln1p(-1/alpha) - ln(t) at large orders.
fn fixed_order_correction<S: DirectedTranscendental>(alpha: I<S>, t: I<S>) -> Fallible<I<S>> {
    if t.upper_f64()? <= 1.0 {
        return (t.clone() * t.clone().ln()?)? - (alpha * t.ln_1p()?)?;
    }
    let neg_recip_alpha = -(I::point(1.0)? / alpha.clone())?;
    (alpha * neg_recip_alpha.ln_1p()?)? - t.ln()?
}

fn check_order<S: DirectedScalar>(alpha: &I<S>) -> Fallible<()> {
    if alpha.lower_f64()? <= 1.0 {
        return fallible!(
            FailedMap,
            "Renyi order alpha must be strictly greater than one"
        );
    }
    Ok(())
}

fn check_nonnegative<S: DirectedScalar>(value: &I<S>, name: &str) -> Fallible<()> {
    if value.lower_f64()? < 0.0 {
        return fallible!(FailedMap, "{name} must be non-negative");
    }
    Ok(())
}

#[cfg(test)]
mod test {
    use super::*;
    use crate::traits::{Approximate, N64, SoftFloat};

    #[test]
    fn test_fixed_order_kernels_match_oracle() -> Fallible<()> {
        let cases = [
            (2.0, 0.5, 1.0),
            (1.0000000149011612, 0.5, 1.0),
            (2f64.powi(53), 0.5, 1.0),
            (1e150, 1e-150, 2e-150),
        ];

        use rug::Float;
        let log_expm1_oracle = |x: Float| {
            if x >= std::f64::consts::LN_2 {
                let correction = (-(-x.clone()).exp()).ln_1p();
                x + correction
            } else {
                x.exp_m1().ln()
            }
        };

        for (alpha, gamma, epsilon) in cases {
            // The certified interval may be much tighter than ordinary-f64
            // cancellation in this formula near alpha=1. Use an independent
            // high-precision oracle instead of requiring it to enclose that error.
            let a = Float::with_val(512, alpha);
            let a_m1: Float = a.clone() - 1.0_f64;
            let g = Float::with_val(512, gamma);
            let e = Float::with_val(512, epsilon);
            let correction =
                a.clone() * (-Float::with_val(512, 1) / a.clone()).ln_1p() - a_m1.clone().ln();
            let expected0 = a_m1.clone() * (g.clone() - e.clone()) + correction.clone();
            let actual0 = rdp_log_delta0_on::<SoftFloat>(
                I::point(alpha)?,
                I::point(gamma)?,
                I::point(epsilon)?,
            )?;
            assert!(Float::with_val(512, actual0.lower_f64()?) <= expected0);
            assert!(Float::with_val(512, actual0.upper_f64()?) >= expected0);

            let numerator = log_expm1_oracle(a_m1.clone() * g.clone()) - a.ln();
            let expected1 = numerator.clone() - log_expm1_oracle(a_m1.clone() * e);
            let actual1 = rdp_log_delta1_on::<SoftFloat>(
                I::point(alpha)?,
                I::point(gamma)?,
                I::point(epsilon)?,
            )?
            .expect("strict epsilon > gamma applicability");
            assert!(Float::with_val(512, actual1.lower_f64()?) <= expected1);
            assert!(Float::with_val(512, actual1.upper_f64()?) >= expected1);

            let expected0 = g + (correction + 1000.0_f64) / a_m1.clone();
            let ratio = numerator + 1000.0_f64;
            let expected1 = (ratio.clone() + (-ratio).exp().ln_1p()) / a_m1;
            for (bound, expected) in [
                (Bound::BalleCanonne, expected0),
                (Bound::Asoodeh, expected1),
            ] {
                let actual = evaluate_bound::<SoftFloat>(
                    Direction::Epsilon,
                    bound,
                    I::point(alpha)?,
                    I::point(gamma)?,
                    I::point(1000.0)?,
                )?
                .unwrap();
                assert!(Float::with_val(512, actual.lower_f64()?) <= expected);
                assert!(Float::with_val(512, actual.upper_f64()?) >= expected);
            }
        }
        Ok(())
    }

    #[test]
    fn test_theorem_branch_applicability() -> Fallible<()> {
        assert!(
            rdp_log_delta1_on::<N64<Approximate>>(I::point(2.0)?, I::point(0.5)?, I::point(0.5)?,)?
                .is_none()
        );
        assert!(
            rdp_epsilon1_log_on::<N64<Approximate>>(
                I::point(2.0)?,
                I::point(0.5)?,
                I::point(0.5_f64.ln())?,
            )?
            .is_none()
        );
        assert!(
            rdp_log_delta0_on::<SoftFloat>(I::point(1.0)?, I::point(0.5)?, I::point(0.1)?,)
                .is_err()
        );
        Ok(())
    }
}
