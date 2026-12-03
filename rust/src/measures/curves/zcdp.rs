// Copyright (c) 2022 President and Fellows of Harvard College
//
// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:
//
// The above copyright notice and this permission notice shall be included in all
// copies or substantial portions of the Software.
//
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
// SOFTWARE.
//
// This file incorporates work covered by the following copyright and
// permission notice:
//
//   Copyright 2020 Thomas Steinke
//
//   Licensed under the Apache License, Version 2.0 (the "License");
//   you may not use this file except in compliance with the License.
//   You may obtain a copy of the License at
//
//       http://www.apache.org/licenses/LICENSE-2.0
//
//   Unless required by applicable law or agreed to in writing, software
//   distributed under the License is distributed on an "AS IS" BASIS,
//   WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
//   See the License for the specific language governing permissions and
//   limitations under the License.

// Algorithm from:
//     Clément Canonne, Gautam Kamath, Thomas Steinke. The Discrete Gaussian for Differential Privacy. 2020.
//     https://arxiv.org/abs/2004.00010
//
// This file is derived from the following implementation by Thomas Steinke:
//     https://github.com/IBM/discrete-gaussian-differential-privacy/blob/cb190d2a990a78eff6e21159203bc888e095f01b/cdp2adp.py#L74-L102

use crate::{
    error::{ErrorVariant, Fallible},
    measures::rdp_to_approxdp::{Bound, Direction, certify, monotone},
    traits::SInterval,
};

use super::{logspace::check_delta, mixture, renyidp::beta_batch};

#[derive(Clone, Copy, Debug)]
pub(super) struct ZCDPRepresentation {
    pub(super) rho: f64,
    pub(super) delta: f64,
}

impl ZCDPRepresentation {
    pub(super) fn new(rho: f64, delta: f64) -> Fallible<Self> {
        if rho.is_nan() || rho < 0.0 {
            return fallible!(FailedMap, "rho must be non-negative and not NaN");
        }
        check_delta(delta)?;
        Ok(Self {
            rho: rho.max(0.0),
            delta: delta.max(0.0),
        })
    }

    pub(super) fn delta(&self, epsilons: &[f64]) -> Fallible<Vec<f64>> {
        mixture::delta(self.delta, epsilons, |eps| {
            zcdp_log_delta_batch(self.rho, eps)
        })
    }

    pub(super) fn log_delta(&self, epsilons: &[f64]) -> Fallible<Vec<f64>> {
        mixture::log_delta(self.delta, epsilons, |eps| {
            zcdp_log_delta_batch(self.rho, eps)
        })
    }

    pub(super) fn invert(&self, budgets: &[f64], log_budget: bool) -> Fallible<Vec<f64>> {
        mixture::invert(self.delta, budgets, log_budget, |targets| {
            zcdp_epsilon_batch(self.rho, targets)
        })
    }

    pub(super) fn beta(&self, alphas: &[f64]) -> Fallible<Vec<f64>> {
        let rho = self.rho;
        mixture::beta(self.delta, alphas, |targets| {
            beta_batch(
                &move |orders| {
                    if rho == 0.0 || rho.is_infinite() {
                        return Ok(vec![rho; orders.len()]);
                    }
                    let rho = SInterval::point(rho)?;
                    orders
                        .iter()
                        .map(|&order| {
                            match (rho.clone() * SInterval::point(order)?)
                                .and_then(|gamma| gamma.upper_f64())
                            {
                                Err(e) if e.variant == ErrorVariant::Overflow => Ok(f64::INFINITY),
                                result => result,
                            }
                        })
                        .collect()
                },
                targets,
            )
        })
    }
}

// Only choose a candidate order. The selected fixed-order theorem certifies
// the bound independently of the search.
fn search_order(upper_log: f64, derivative_negative: impl Fn(f64, f64) -> bool) -> f64 {
    let mut lo = -52.0_f64;
    let mut hi = upper_log;
    loop {
        let mid = lo + (hi - lo) / 2.0;
        if mid == lo || mid == hi {
            break;
        }
        let t = mid.exp2();
        if derivative_negative(t, 1.0 + t) {
            lo = mid;
        } else {
            hi = mid;
        }
    }
    1.0 + hi.exp2()
}

fn zcdp_order(rho: f64, epsilon: f64) -> f64 {
    // Bound the search to finite orders; also avoid unnecessarily large
    // log-delta intermediates when epsilon is close to f64::MAX.
    let cap = (f64::MAX / epsilon.max(1.0)).log2().min(1023.0);
    search_order(cap, |t, alpha| {
        // Half the derivative avoids overflow from 2 * alpha.
        (t * rho + rho / 2.0 - epsilon / 2.0 + (-alpha.recip()).ln_1p() / 2.0).is_sign_negative()
    })
}

fn zcdp_inverse_order(rho: f64, log_delta: f64) -> f64 {
    let sqrt_rho = rho.sqrt();
    search_order(1023.0, |t, _| {
        // The inverse objective has derivative rho + (ln(1+t)+log_delta)/t^2.
        // Compare square roots to avoid overflow in rho*t^2.
        t * sqrt_rho < (-log_delta - t.ln_1p()).max(0.0).sqrt()
    })
}

/// Optimize the Balle--Canonne log-delta bound for linear RDP.
pub(crate) fn zcdp_log_delta(rho: f64, epsilon: f64) -> Fallible<f64> {
    if rho.is_nan() || epsilon.is_nan() {
        return fallible!(NumericError, "invalid zCDP conversion parameters");
    }
    if rho < 0.0 {
        return fallible!(FailedMap, "rho ({rho}) must be non-negative");
    }
    if epsilon < 0.0 {
        return fallible!(FailedMap, "epsilon ({epsilon}) must be non-negative");
    }
    if rho.is_infinite() {
        return Ok(0.0);
    }
    if rho == 0.0 || epsilon.is_infinite() {
        return Ok(f64::NEG_INFINITY);
    }

    let order = SInterval::point(zcdp_order(rho, epsilon))?;
    let gamma = (order.clone() * SInterval::point(rho)?)?;
    certify(Direction::Delta, Bound::BalleCanonne, order, gamma, epsilon)
}

/// Invert the fixed-order zCDP theorem directly in log-delta space.
fn zcdp_epsilon_from_log_delta(rho: f64, log_delta: f64) -> Fallible<f64> {
    if rho.is_nan() || log_delta.is_nan() {
        return fallible!(NumericError, "invalid zCDP conversion parameters");
    }
    if rho < 0.0 || log_delta > 0.0 {
        return fallible!(FailedMap, "invalid rho or log-delta budget");
    }
    if rho == 0.0 || log_delta == 0.0 {
        return Ok(0.0);
    }
    if rho.is_infinite() || log_delta.is_infinite() {
        return Ok(f64::INFINITY);
    }

    let order = SInterval::point(zcdp_inverse_order(rho, log_delta))?;
    let gamma = (order.clone() * SInterval::point(rho)?)?;
    certify(
        Direction::Epsilon,
        Bound::BalleCanonne,
        order,
        gamma,
        -log_delta,
    )
}

/// Evaluate nondecreasing epsilon queries at independently certified orders.
fn zcdp_log_delta_batch(rho: f64, targets: &[f64]) -> Fallible<Vec<f64>> {
    let mut values = targets
        .iter()
        .map(|&target| zcdp_log_delta(rho, target))
        .collect::<Fallible<Vec<_>>>()?;
    monotone(&mut values);
    Ok(values)
}

/// Evaluate nondecreasing log-delta budgets at independently certified orders.
fn zcdp_epsilon_batch(rho: f64, targets: &[f64]) -> Fallible<Vec<f64>> {
    let mut values = targets
        .iter()
        .map(|&target| zcdp_epsilon_from_log_delta(rho, target))
        .collect::<Fallible<Vec<_>>>()?;
    monotone(&mut values);
    Ok(values)
}

#[cfg(test)]
mod test {
    use super::*;
    use crate::measures::curves::logspace::log_to_delta_upper;

    #[test]
    fn test_zcdp_delta_rounding_regression() -> Fallible<()> {
        use rug::Float as MPFloat;

        for (rho, epsilon, previous) in [
            (0.05, 0.25, 8.177275310369558e-2),
            // The optimal order exceeds 2^53.
            (5e-30, 1e-13, 2.6196763297300477e-234),
        ] {
            let alpha = MPFloat::with_val(512, zcdp_order(rho, epsilon));
            let t: MPFloat = alpha.clone() - 1.0;
            let gamma = alpha.clone() * rho;
            let correction = alpha.clone() * (-MPFloat::with_val(512, 1) / alpha).ln_1p();
            let reference = (t.clone() * (gamma - epsilon) + correction - t.ln()).exp();
            let bound = log_to_delta_upper(zcdp_log_delta(rho, epsilon)?, 0.0)?;
            assert!(MPFloat::with_val(512, bound) >= reference);
            assert!(bound <= previous * (1.0 + 1e-12));
        }
        Ok(())
    }

    #[test]
    fn test_zcdp_direct_inverse() -> Fallible<()> {
        use rug::Float as MPFloat;

        for (rho, log_delta) in [(0.05, -5.0), (0.5, -1000.0), (1e-30, -1e6)] {
            let alpha = MPFloat::with_val(512, zcdp_inverse_order(rho, log_delta));
            let t: MPFloat = alpha.clone() - 1.0;
            let gamma = alpha.clone() * rho;
            let correction =
                alpha.clone() * (-MPFloat::with_val(512, 1) / alpha).ln_1p() - t.clone().ln();
            let reference = gamma + (correction - log_delta) / t;
            let epsilon = zcdp_epsilon_from_log_delta(rho, log_delta)?;
            assert!(MPFloat::with_val(512, epsilon) >= reference);
            assert!(zcdp_log_delta(rho, epsilon)? <= log_delta + 1e-8);
        }
        assert_eq!(zcdp_epsilon_from_log_delta(0.0, f64::NEG_INFINITY)?, 0.0);
        assert_eq!(
            zcdp_epsilon_from_log_delta(0.5, f64::NEG_INFINITY)?,
            f64::INFINITY
        );
        Ok(())
    }

    #[test]
    fn test_numeric_errors_propagate() {
        for (rho, eps) in [(f64::NAN, 0.1), (0.1, f64::NAN)] {
            assert_eq!(
                zcdp_log_delta(rho, eps).unwrap_err().variant,
                ErrorVariant::NumericError
            );
        }
    }

    #[test]
    fn test_alpha_heuristic_overflow_preserves_positive_delta() -> Fallible<()> {
        assert!(zcdp_log_delta(f64::from_bits(1), 1.0)? < -1000.0);
        let delta = log_to_delta_upper(zcdp_log_delta(0.03125, f64::MAX)?, 0.0)?;
        // A finite epsilon has no certified pure-DP endpoint here. A rounded-up
        // subnormal is valid; silently returning mathematical zero would not be.
        assert!(delta > 0.0 && delta < f64::MIN_POSITIVE);
        Ok(())
    }

    #[test]
    fn test_edge_cases() -> Fallible<()> {
        // Signed zero is mathematically zero and is accepted.
        assert_eq!(zcdp_log_delta(-0.0, -0.0)?, f64::NEG_INFINITY);
        assert_eq!(zcdp_log_delta(0.1, f64::INFINITY)?, f64::NEG_INFINITY);
        assert_eq!(zcdp_log_delta(f64::INFINITY, 1.0)?, 0.0);
        assert_eq!(zcdp_log_delta(f64::MAX, 0.0)?, 0.0);
        assert_eq!(zcdp_log_delta(f64::MAX, f64::MAX)?, 0.0);

        Ok(())
    }
}
