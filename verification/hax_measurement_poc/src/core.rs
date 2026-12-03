//! Core abstractions, verified before type erasure.
//!
//! Everything in this module is extracted to Lean. The concrete callables of a
//! measurement are ordinary generic `Fn` values (closures or named types), so
//! the verifier sees their actual bodies. Erasure to OpenDP's `Arc<dyn Fn>`
//! representation happens afterwards, in `crate::erasure`.

/// The explicit random input of a measurement function: one uniformly
/// random byte, supplied by the erasure boundary.
pub type Tape = u8;

/// Simplified OpenDP error.
#[derive(Clone, Copy, PartialEq, Eq)]
pub struct Error;

pub type Fallible<T> = Result<T, Error>;

pub trait Domain {
    type Carrier: PartialEq;
    fn member(&self, x: &Self::Carrier) -> bool;
}

/// A metric. `close(x, y, d)` decides `d_M(x, y) <= d`.
pub trait Metric {
    type Distance;
    fn close<T: PartialEq>(&self, x: &T, y: &T, d: &Self::Distance) -> bool;
}

/// A privacy measure. `bounded` is a ghost predicate: the divergence between
/// the output distributions of `f` on `x` and on `y` is at most `d`. The
/// distribution is the push-forward of a uniform `Tape` through `f`; its
/// meaning is defined in Lean (`proofs/lean/OpenDPHax/Semantics.lean`).
pub trait Measure {
    type Distance;
    fn bounded<TI, TO, F: Fn(&TI, Tape) -> Fallible<TO>>(
        &self,
        f: &F,
        x: &TI,
        y: &TI,
        d: &Self::Distance,
    ) -> hax_lib::Prop;
}

/// Ghost: the generic privacy obligation of a measurement, over the concrete
/// function and privacy map. Defined in Lean as `OpenDPHax.MeasurementValid`
/// (see `Assumptions/FunsExternal.lean`); opaque here.
#[hax_lib::opaque]
#[allow(unused_variables)]
pub fn measurement_valid<DI, MI, MO, TO, F, P>(
    input_domain: &DI,
    input_metric: &MI,
    output_measure: &MO,
    function: &F,
    privacy_map: &P,
) -> hax_lib::Prop
where
    DI: Domain,
    MI: Metric,
    MO: Measure,
    F: Fn(&DI::Carrier, Tape) -> Fallible<TO>,
    P: Fn(&MI::Distance) -> Fallible<MO::Distance>,
{
    hax_lib::Prop::from_bool(true)
}

/// A measurement whose concrete function and privacy map have been verified
/// against `measurement_valid`. The fields are private: `new` is the only
/// constructor.
pub struct CertifiedMeasurement<DI, MI, MO, F, P> {
    input_domain: DI,
    input_metric: MI,
    output_measure: MO,
    function: F,
    privacy_map: P,
}

#[hax_lib::attributes]
impl<DI, MI, MO, TO, F, P> CertifiedMeasurement<DI, MI, MO, F, P>
where
    DI: Domain,
    MI: Metric,
    MO: Measure,
    F: Fn(&DI::Carrier, Tape) -> Fallible<TO>,
    P: Fn(&MI::Distance) -> Fallible<MO::Distance>,
{
    /// The certified constructor (`new_certified` in the Verus experiment).
    /// The obligation names the concrete `function` and `privacy_map`.
    #[hax_lib::requires(measurement_valid(&input_domain, &input_metric, &output_measure, &function, &privacy_map))]
    #[hax_lib::ensures(|m| m.valid())]
    pub fn new(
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
        }
    }

    /// Ghost: the installed components satisfy the obligation.
    pub fn valid(&self) -> hax_lib::Prop {
        measurement_valid(
            &self.input_domain,
            &self.input_metric,
            &self.output_measure,
            &self.function,
            &self.privacy_map,
        )
    }

    /// Run the installed function on an explicit tape.
    pub fn invoke_with_tape(&self, arg: &DI::Carrier, tape: Tape) -> Fallible<TO> {
        (self.function)(arg, tape)
    }

    /// Run the installed privacy map.
    pub fn map(&self, d_in: &MI::Distance) -> Fallible<MO::Distance> {
        (self.privacy_map)(d_in)
    }

    /// Hand the components to the erasure boundary (`crate::erasure`).
    pub fn into_parts(self) -> (DI, MI, MO, F, P) {
        (
            self.input_domain,
            self.input_metric,
            self.output_measure,
            self.function,
            self.privacy_map,
        )
    }
}

/// OpenDP's `AtomDomain<bool>` (no nulls, no bounds).
pub struct AtomDomainBool;

impl Domain for AtomDomainBool {
    type Carrier = bool;
    fn member(&self, _x: &bool) -> bool {
        true
    }
}

/// OpenDP's `DiscreteDistance`: `d(x, y) = 0` if `x == y`, else `1`.
pub struct DiscreteDistance;

impl Metric for DiscreteDistance {
    type Distance = u32;
    fn close<T: PartialEq>(&self, x: &T, y: &T, d: &u32) -> bool {
        x == y || *d >= 1
    }
}

/// OpenDP's `MaxDivergence` (pure DP), with an integer epsilon.
pub struct MaxDivergence;

#[hax_lib::attributes]
impl Measure for MaxDivergence {
    type Distance = u32;
    /// Defined in Lean as `OpenDPHax.MaxDivLe`.
    #[hax_lib::opaque]
    #[allow(unused_variables)]
    fn bounded<TI, TO, F: Fn(&TI, Tape) -> Fallible<TO>>(
        &self,
        f: &F,
        x: &TI,
        y: &TI,
        d: &u32,
    ) -> hax_lib::Prop {
        hax_lib::Prop::from_bool(true)
    }
}
