#[cfg(feature = "contrib")]
mod non_adaptive;
#[cfg(feature = "contrib")]
pub use non_adaptive::*;

#[cfg(feature = "contrib")]
mod adaptive;
#[cfg(feature = "contrib")]
pub use adaptive::*;

#[cfg(feature = "contrib")]
mod fully_adaptive;
#[cfg(feature = "contrib")]
pub use fully_adaptive::*;
use opendp_derive::proven;

#[cfg(feature = "ffi")]
mod ffi;

use crate::{
    core::{Function, Measure},
    error::Fallible,
    measures::{Approximate, MaxDivergence, RenyiDivergence, ZeroConcentratedDivergence},
    traits::InfAdd,
};

#[derive(Debug)]
pub enum Adaptivity {
    /// All queries are executed together in a single batch.
    NonAdaptive,
    /// The privacy loss parameters are non-adaptive,
    /// but the queries can be chosen adaptively based on the results of previous queries.
    Adaptive,
    /// The privacy loss parameters and queries can be chosen adaptively
    /// based on the results of previous queries.
    FullyAdaptive,
}

#[derive(Debug)]
pub enum Composability {
    /// Previous interactive mechanisms are locked when a new query is submitted.
    Sequential,
    /// Previous interactive mechanisms are not locked when a new query is submitted.
    Concurrent,
}

/// # Proof Definition
/// `composability` returns `Ok(out)` if the composition of a vector of privacy parameters `d_mids`
/// is bounded above by `self.compose(d_mids)` under `adaptivity` adaptivity and `out`-composability.
/// Otherwise returns an error.
/// The accumulator starts at the empty composition. After each successful
/// `accumulate`, `accumulated` bounds the composition of all appended distances
/// under the same adaptivity and composability. An unsuccessful accumulation
/// leaves the state unchanged. The bound may be looser than `compose`.
pub trait CompositionMeasure: Measure {
    type Accumulator: 'static;

    fn new_accumulator(&self) -> Fallible<Self::Accumulator>;
    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()>;
    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance>;

    fn composability(&self, adaptivity: Adaptivity) -> Fallible<Composability>;
    fn compose(&self, d_mids: Vec<Self::Distance>) -> Fallible<Self::Distance> {
        let mut accumulator = self.new_accumulator()?;
        for distance in d_mids {
            self.accumulate(&mut accumulator, distance)?;
        }
        self.accumulated(&accumulator)
    }
}

#[proven(
    proof_path = "combinators/sequential_composition/CompositionMeasure_for_MaxDivergence.tex"
)]
impl CompositionMeasure for MaxDivergence {
    type Accumulator = f64;

    fn new_accumulator(&self) -> Fallible<Self::Accumulator> {
        Ok(0.0)
    }

    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()> {
        *accumulator = accumulator.inf_add(&distance)?;
        Ok(())
    }

    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance> {
        Ok(*accumulator)
    }

    fn composability(&self, _adaptivity: Adaptivity) -> Fallible<Composability> {
        Ok(Composability::Concurrent)
    }
}

#[proven(
    proof_path = "combinators/sequential_composition/CompositionMeasure_for_ZeroConcentratedDivergence.tex"
)]
impl CompositionMeasure for ZeroConcentratedDivergence {
    type Accumulator = f64;

    fn new_accumulator(&self) -> Fallible<Self::Accumulator> {
        Ok(0.0)
    }

    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()> {
        *accumulator = accumulator.inf_add(&distance)?;
        Ok(())
    }

    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance> {
        Ok(*accumulator)
    }

    fn composability(&self, _adaptivity: Adaptivity) -> Fallible<Composability> {
        Ok(Composability::Concurrent)
    }
}

#[proven(
    proof_path = "combinators/sequential_composition/CompositionMeasure_for_ApproximateMaxDivergence.tex"
)]
impl CompositionMeasure for Approximate<MaxDivergence> {
    type Accumulator = (f64, f64);

    fn new_accumulator(&self) -> Fallible<Self::Accumulator> {
        Ok((0.0, 0.0))
    }

    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()> {
        *accumulator = (
            accumulator.0.inf_add(&distance.0)?,
            accumulator.1.inf_add(&distance.1)?,
        );
        Ok(())
    }

    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance> {
        Ok(*accumulator)
    }

    fn composability(&self, _adaptivity: Adaptivity) -> Fallible<Composability> {
        Ok(Composability::Concurrent)
    }
}

#[proven(
    proof_path = "combinators/sequential_composition/CompositionMeasure_for_ApproximateZeroConcentratedDivergence.tex"
)]
impl CompositionMeasure for Approximate<ZeroConcentratedDivergence> {
    type Accumulator = (f64, f64);

    fn new_accumulator(&self) -> Fallible<Self::Accumulator> {
        Ok((0.0, 0.0))
    }

    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()> {
        *accumulator = (
            accumulator.0.inf_add(&distance.0)?,
            accumulator.1.inf_add(&distance.1)?,
        );
        Ok(())
    }

    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance> {
        Ok(*accumulator)
    }

    fn composability(&self, _adaptivity: Adaptivity) -> Fallible<Composability> {
        Ok(Composability::Sequential)
    }
}

// Fixed orders used by incremental RDP accounting. Off-grid queries use
// monotonicity of Rényi divergence; above the last order the bound is vacuous.
const RDP_ORDERS: &[f64] = &[
    1.01, 1.02, 1.05, 1.1, 1.2, 1.5, 1.75, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0,
    9.0, 10.0, 12.0, 16.0, 24.0, 32.0, 48.0, 64.0, 128.0, 256.0, 512.0, 1024.0,
];

#[proven(
    proof_path = "combinators/sequential_composition/CompositionMeasure_for_RenyiDivergence.tex"
)]
impl CompositionMeasure for RenyiDivergence {
    // Empty until the first contribution, then one sum per preset order.
    type Accumulator = Vec<f64>;

    fn new_accumulator(&self) -> Fallible<Self::Accumulator> {
        Ok(Vec::new())
    }

    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()> {
        let sums = RDP_ORDERS
            .iter()
            .enumerate()
            .map(|(i, alpha)| {
                let epsilon = distance.eval(alpha)?;
                if epsilon.is_nan() || epsilon < 0.0 {
                    return fallible!(FailedMap, "RDP epsilon must be nonnegative and not NaN");
                }
                let previous = accumulator.get(i).copied().unwrap_or(0.0);
                if previous.is_infinite() || epsilon.is_infinite() {
                    Ok(f64::INFINITY)
                } else {
                    previous.inf_add(&epsilon)
                }
            })
            .collect::<Fallible<Vec<_>>>()?;
        *accumulator = sums;
        Ok(())
    }

    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance> {
        let sums = accumulator.clone();
        Ok(Function::new_fallible(move |alpha: &f64| {
            if !alpha.is_finite() || *alpha <= 1.0 {
                return fallible!(FailedMap, "Rényi order must be finite and greater than one");
            }
            if sums.is_empty() {
                return Ok(0.0);
            }
            let i = RDP_ORDERS.partition_point(|order| order < alpha);
            Ok(sums.get(i).copied().unwrap_or(f64::INFINITY))
        }))
    }

    fn composability(&self, _adaptivity: Adaptivity) -> Fallible<Composability> {
        Ok(Composability::Concurrent)
    }

    fn compose(&self, d_mids: Vec<Self::Distance>) -> Fallible<Self::Distance> {
        Ok(Function::new_fallible(move |alpha| {
            d_mids
                .iter()
                .map(|f| f.eval(alpha))
                .try_fold(0.0, |sum, eps| sum.inf_add(&eps?))
        }))
    }
}
