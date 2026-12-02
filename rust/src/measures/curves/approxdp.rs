use crate::{error::Fallible, traits::SInterval};

use super::{check_delta, check_epsilon, delta_to_log_upper_unchecked};

/// An (epsilon, delta)-DP bound, stored without rounding the parameters.
/// A zero delta certifies pure DP.
#[derive(Clone, Debug, PartialEq)]
pub(super) struct ApproxDPRepr {
    pub(super) epsilon: f64,
    pub(super) delta: f64,
}

impl ApproxDPRepr {
    pub(super) fn new(epsilon: f64, delta: f64) -> Fallible<Self> {
        check_epsilon(epsilon)?;
        if !epsilon.is_finite() {
            return fallible!(FailedMap, "certificate epsilon must be finite");
        }
        check_delta(delta)?;
        Ok(Self { epsilon, delta })
    }

    // For p=P(S), q=Q(S), a=exp(epsilon0), b=exp(epsilon)<=a,
    // combine p-a*q<=delta0 and a*p-q<=a-1+delta0 with
    // nonnegative weights (a*b-1)/(a*a-1), (a-b)/(a*a-1), respectively.
    // This bounds p-b*q by 1-(1-delta0)*(1+b)/(1+a).
    // Use expm1 to preserve the endpoint.
    fn delta_interval(&self, epsilon: f64) -> Fallible<SInterval> {
        let delta = SInterval::point(self.delta)?;
        if epsilon >= self.epsilon || self.delta == 1.0 {
            return Ok(delta);
        }

        let one = SInterval::point(1.0)?;
        let difference = (SInterval::point(epsilon)? - SInterval::point(self.epsilon)?)?;
        // For extreme arguments the trivial upper bound avoids exhausting
        // the software exponent range.
        if difference.lower_f64()? < -1024.0 {
            return Ok(one);
        }
        let numerator = -difference.exp_m1()?;
        let denominator = self.denominator()?;
        Ok((delta.clone() + (((one.clone() - delta)? * numerator)? / denominator)?)?.min(one))
    }

    // A lower enclosure of 1+exp(-epsilon) is sufficient for the forward
    // conversion. Beyond this range use the weaker lower bound one.
    fn denominator(&self) -> Fallible<SInterval> {
        let one = SInterval::point(1.0)?;
        if self.epsilon > 1024.0 {
            return Ok(one);
        }
        one + SInterval::point(-self.epsilon)?.exp()?
    }

    pub(super) fn delta(&self, epsilon: f64) -> Fallible<f64> {
        self.delta_interval(epsilon)?.upper_f64()
    }

    pub(super) fn log_delta(&self, epsilon: f64) -> Fallible<f64> {
        if epsilon >= self.epsilon {
            return delta_to_log_upper_unchecked(self.delta);
        }
        let delta = self.delta_interval(epsilon)?;
        Ok(delta.ln()?.upper_f64()?.min(0.0))
    }

    pub(super) fn epsilon(&self, delta: f64) -> Fallible<f64> {
        if delta == 1.0 {
            return Ok(0.0);
        }
        if delta < self.delta {
            return Ok(f64::INFINITY);
        }
        if delta == self.delta {
            return Ok(self.epsilon);
        }
        self.epsilon_from_complement((SInterval::point(1.0)? - SInterval::point(delta)?)?)
    }

    pub(super) fn epsilon_from_log_delta(&self, log_delta: f64) -> Fallible<f64> {
        if log_delta == 0.0 {
            return Ok(0.0);
        }
        if log_delta < delta_to_log_upper_unchecked(self.delta)? {
            return Ok(f64::INFINITY);
        }
        if log_delta == f64::NEG_INFINITY || log_delta < -1024.0 {
            return Ok(self.epsilon);
        }
        self.epsilon_from_complement(-SInterval::point(log_delta)?.exp_m1()?)
    }

    fn epsilon_from_complement(&self, complement: SInterval) -> Fallible<f64> {
        if self.epsilon == 0.0 {
            return Ok(0.0);
        }
        // Invert the symmetric tradeoff: exp(epsilon-epsilon0)
        // = r - (1-r)*exp(-epsilon0), r=(1-delta)/(1-delta0).
        let one = SInterval::point(1.0)?;
        let ratio = (complement / (one.clone() - SInterval::point(self.delta)?)?)?.min(one.clone());
        let exponent = if self.epsilon > 1024.0 {
            // Omitting the nonnegative correction gives an upper bound.
            ratio
        } else {
            let inverse = SInterval::point(-self.epsilon)?.exp()?;
            (ratio.clone() - ((one - ratio)? * inverse.clone())?)?.max(inverse)
        };
        Ok((SInterval::point(self.epsilon)? + exponent.ln()?)?
            .upper_f64()?
            .max(0.0)
            .min(self.epsilon))
    }
}
