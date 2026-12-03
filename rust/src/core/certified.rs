//! Certified measurement construction: verify the concrete closures, then erase.
//!
//! A [`CertifiedMeasurement`] holds a mechanism's *concrete* closures:
//! a function of the input and a fixed-width uniform random tape,
//! and a privacy map. It can only be built through [`CertifiedMeasurement::new`],
//! whose Hax precondition [`measurement_valid`] states the privacy guarantee
//! of exactly those closures. The precondition is discharged in Lean,
//! against the closures as Hax extracts them from this crate,
//! under the assumptions listed in `proofs/README.md`. Calling `new` is not proof by itself:
//! a constructor is verified when it is a root of the `opendp` scenario in `hax.toml` and its
//! theorem is audited in `proofs/Audit.lean`.
//!
//! [`CertifiedMeasurement::into_measurement`] then erases the closures into OpenDP's
//! `Arc<dyn Fn>`-based [`Measurement`]. Erasure and entropy are the two trusted steps,
//! and they are kept apart:
//! * entropy: [`UniformTape::sample`] returns a uniform draw from `[0, 2^BITS)`
//!   (through `from_index`), or an error that does not depend on the input;
//! * erasure: `into_measurement` stores `move |x| f(x, T::sample()?)` and
//!   the privacy map, unchanged.
//!
//! Neither step depends on the mechanism, so one argument covers every certified constructor.
//! The ghost items below (`measurement_valid`, [`CertifiedMeasure::bounded`]) have no runtime meaning:
//! they only appear in Hax specifications, and Lean gives them their definitions.

use std::marker::PhantomData;

use crate::core::{Domain, Function, Measure, Measurement, Metric, MetricSpace, PrivacyMap};
use crate::error::Fallible;

/// A fixed-width uniform random tape.
///
/// A tape is uniform over the `2^BITS` values `from_index(i)`, `i < 2^BITS`.
#[allow(dead_code)] // `BITS` and `from_index` are read only by the Lean semantics
pub(crate) trait UniformTape: Sized {
    /// The tape has `2^BITS` equally likely values.
    const BITS: u32;

    /// The tape value with index `index`, for `index < 2^BITS`.
    fn from_index(index: u128) -> Self;

    /// Draw a tape from system entropy.
    ///
    /// # Trusted
    /// Returns `Ok(from_index(i))` with `i` uniform on `[0, 2^BITS)`,
    /// or `Err(e)` if there is insufficient entropy.
    fn sample() -> Fallible<Self>;
}

impl UniformTape for u64 {
    const BITS: u32 = 64;

    fn from_index(index: u128) -> Self {
        index as u64
    }

    fn sample() -> Fallible<Self> {
        crate::traits::samplers::sample_from_uniform_bytes::<u64, 8>()
    }
}

/// A metric with a neighboring relation on carriers.
#[allow(dead_code)] // `close` is read only by the ghost `measurement_valid`
pub(crate) trait CertifiedMetric: Metric {
    /// Whether `d(x, y) <= d_in`.
    fn close<T: PartialEq>(&self, x: &T, y: &T, d_in: &Self::Distance) -> bool;
}

/// A privacy measure with a ghost bound on randomized functions of a uniform tape.
#[allow(dead_code)] // `bounded` is a ghost
pub(crate) trait CertifiedMeasure: Measure {
    /// Ghost: the output distributions of `f(x, ·)` and `f(y, ·)`,
    /// over a uniform tape, are within `d_out` under this measure.
    fn bounded<TI, TO, T: UniformTape, F: Fn(&TI, T) -> Fallible<TO>>(
        &self,
        f: &F,
        x: &TI,
        y: &TI,
        d_out: &Self::Distance,
    ) -> hax_lib::Prop;
}

/// Ghost: the privacy guarantee of a measurement built from these concrete closures.
///
/// For all members `x`, `y` of `input_domain` and every `d_in` with `close(x, y, d_in)`,
/// every `d_out` that `privacy_map(d_in)` returns satisfies `bounded(function, x, y, d_out)`.
/// A map that refuses certifies nothing. Lean defines this predicate.
#[hax_lib::opaque]
#[allow(unused_variables, dead_code)] // ghost: referenced only by hax specifications
pub(crate) fn measurement_valid<DI, MI, MO, TO, T, F, P>(
    input_domain: &DI,
    input_metric: &MI,
    output_measure: &MO,
    function: &F,
    privacy_map: &P,
) -> hax_lib::Prop
where
    DI: Domain,
    DI::Carrier: PartialEq,
    MI: CertifiedMetric,
    MO: CertifiedMeasure,
    T: UniformTape,
    F: Fn(&DI::Carrier, T) -> Fallible<TO>,
    P: Fn(&MI::Distance) -> Fallible<MO::Distance>,
{
    hax_lib::Prop::from_bool(true)
}

/// A measurement whose concrete closures satisfy [`measurement_valid`].
pub(crate) struct CertifiedMeasurement<DI, MI, MO, T, F, P> {
    input_domain: DI,
    input_metric: MI,
    output_measure: MO,
    function: F,
    privacy_map: P,
    tape: PhantomData<T>,
}

#[hax_lib::attributes]
impl<DI, MI, MO, TO, T, F, P> CertifiedMeasurement<DI, MI, MO, T, F, P>
where
    DI: Domain,
    DI::Carrier: PartialEq,
    MI: CertifiedMetric,
    MO: CertifiedMeasure,
    T: UniformTape,
    F: Fn(&DI::Carrier, T) -> Fallible<TO>,
    P: Fn(&MI::Distance) -> Fallible<MO::Distance>,
{
    /// The only constructor. Its precondition is the privacy guarantee of the closures.
    #[hax_lib::requires(measurement_valid(&input_domain, &input_metric, &output_measure, &function, &privacy_map))]
    #[hax_lib::ensures(|m| m.valid())]
    pub(crate) fn new(
        input_domain: DI,
        input_metric: MI,
        output_measure: MO,
        function: F,
        privacy_map: P,
    ) -> Self {
        CertifiedMeasurement {
            input_domain,
            input_metric,
            output_measure,
            function,
            privacy_map,
            tape: PhantomData,
        }
    }

    /// Ghost: the privacy guarantee of the installed closures.
    #[allow(dead_code)]
    pub(crate) fn valid(&self) -> hax_lib::Prop {
        measurement_valid(
            &self.input_domain,
            &self.input_metric,
            &self.output_measure,
            &self.function,
            &self.privacy_map,
        )
    }

    /// The installed function on one tape (used by tests and the Lean theorems).
    #[allow(dead_code)]
    pub(crate) fn invoke_with_tape(&self, arg: &DI::Carrier, tape: T) -> Fallible<TO> {
        (self.function)(arg, tape)
    }

    /// The installed privacy map (used by tests and the Lean theorems).
    #[allow(dead_code)]
    pub(crate) fn map(&self, d_in: &MI::Distance) -> Fallible<MO::Distance> {
        (self.privacy_map)(d_in)
    }
}

impl<DI, MI, MO, TO, T, F, P> CertifiedMeasurement<DI, MI, MO, T, F, P>
where
    DI: Domain,
    DI::Carrier: PartialEq,
    MI: CertifiedMetric,
    MO: CertifiedMeasure,
    T: UniformTape,
    F: Fn(&DI::Carrier, T) -> Fallible<TO> + 'static,
    P: Fn(&MI::Distance) -> Fallible<MO::Distance> + 'static,
    (DI, MI): MetricSpace,
{
    /// Erase into an OpenDP [`Measurement`].
    ///
    /// # Trusted
    /// The function draws a fresh tape per invocation and passes it to the certified closure;
    /// the privacy map is the certified closure. Nothing else is added.
    pub(crate) fn into_measurement(self) -> Fallible<Measurement<DI, MI, MO, TO>> {
        let function = self.function;
        Measurement::new(
            self.input_domain,
            self.input_metric,
            self.output_measure,
            Function::new_fallible(move |arg: &DI::Carrier| function(arg, T::sample()?)),
            PrivacyMap::new_fallible(self.privacy_map),
        )
    }
}

impl CertifiedMetric for crate::metrics::DiscreteDistance {
    fn close<T: PartialEq>(&self, x: &T, y: &T, d_in: &u32) -> bool {
        x == y || *d_in >= 1
    }
}

#[hax_lib::attributes]
impl CertifiedMeasure for crate::measures::MaxDivergence {
    /// Ghost: for every output event, `P[f(x, ·) ∈ E] <= exp(d_out) · P[f(y, ·) ∈ E]`,
    /// where `d_out` is read as an extended real (`+∞` allowed, NaN never satisfies the bound).
    #[hax_lib::opaque]
    #[allow(unused_variables)]
    fn bounded<TI, TO, T: UniformTape, F: Fn(&TI, T) -> Fallible<TO>>(
        &self,
        f: &F,
        x: &TI,
        y: &TI,
        d_out: &f64,
    ) -> hax_lib::Prop {
        hax_lib::Prop::from_bool(true)
    }
}
