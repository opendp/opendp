//! Domain, Metric, Measure, Function, PrivacyMap and Measurement.
//!
//! Mirrors `opendp::core` and `opendp::traits`, restricted to what the
//! Hax Lean backend can extract faithfully (see README, "Deviations").

use hax_lib::Prop;

/// The random tape. Randomness is explicit: a measurement's
/// function receives one uniformly random byte (`u8`) as its tape.
pub type Tape = u8;

/// A set of values. As in OpenDP, membership is executable.
pub trait Domain {
    type Carrier;
    fn member(&self, val: &Self::Carrier) -> bool;
}

/// A distance between datasets.
pub trait Metric {
    type Distance;
    /// Ghost semantics: `d_M(x, y) <= d`. Never called at runtime.
    fn close<T>(&self, x: &T, y: &T, d: &Self::Distance) -> Prop;
}

/// A divergence between output distributions.
pub trait Measure {
    type Distance;
    /// Ghost semantics: `D_M(f(x, ·), f(y, ·)) <= d`, where `f(x, ·)` is
    /// pushed forward from the uniform distribution on tapes.
    fn bounded<TI, TO>(&self, f: fn(&TI, Tape) -> TO, x: &TI, y: &TI, d: &Self::Distance) -> Prop;
}

/// OpenDP: `Function { function: Arc<dyn Fn(&TI) -> Fallible<TO>> }`.
/// Here: a statically known function pointer with an explicit random tape.
pub struct Function<TI, TO> {
    pub function: fn(&TI, Tape) -> TO,
}

/// OpenDP: `PrivacyMap(Arc<dyn Fn(&MI::Distance) -> Fallible<MO::Distance>>)`.
pub struct PrivacyMap<MI: Metric, MO: Measure> {
    pub map: fn(&MI::Distance) -> MO::Distance,
}

/// Deviation: fields are private (OpenDP's are `pub`), so `Measurement::new`
/// is the only way to build one from outside this module.
pub struct Measurement<DI: Domain, TO, MI: Metric, MO: Measure> {
    input_domain: DI,
    function: Function<DI::Carrier, TO>,
    input_metric: MI,
    output_measure: MO,
    privacy_map: PrivacyMap<MI, MO>,
}

/// Ghost: the generic validity obligation of a measurement, i.e.
/// `OpenDPHax.MeasurementValid` (see `proofs/lean/OpenDPHax/Semantics.lean`)
/// applied to the *actual* domain, function, metric, measure and privacy map.
#[allow(unused_variables)]
pub fn measurement_valid<DI: Domain, TO, MI: Metric, MO: Measure>(
    input_domain: &DI,
    function: &Function<DI::Carrier, TO>,
    input_metric: &MI,
    output_measure: &MO,
    privacy_map: &PrivacyMap<MI, MO>,
) -> Prop {
    hax_lib::lean_prop_expr!(
        "(OpenDPHax.MeasurementValid
            (Domain.member DI ${input_domain})
            (Metric.close MI _ ${input_metric})
            (fun x y d => Measure.bounded MO _ _ ${output_measure} (Function.function ${function}) x y d)
            (PrivacyMap.map ${privacy_map}))"
    )
}

#[hax_lib::attributes]
impl<DI: Domain, TO, MI: Metric, MO: Measure> Measurement<DI, TO, MI, MO> {
    /// The only way to build a `Measurement`.
    ///
    /// Obligation (`requires`): the supplied function and privacy map form a
    /// valid measurement. Guarantee (`ensures`): the result installs exactly
    /// that function and map, and is itself valid.
    #[hax_lib::requires(measurement_valid(&input_domain, &function, &input_metric, &output_measure, &privacy_map))]
    #[hax_lib::ensures(|m| hax_lib::lean_prop_expr!(
        "(${m}.function = ${function} ∧ ${m}.privacy_map = ${privacy_map})"
    ).and(m.valid()))]
    pub fn new(
        input_domain: DI,
        function: Function<DI::Carrier, TO>,
        input_metric: MI,
        output_measure: MO,
        privacy_map: PrivacyMap<MI, MO>,
    ) -> Self {
        Measurement {
            input_domain,
            function,
            input_metric,
            output_measure,
            privacy_map,
        }
    }

    /// Ghost: this measurement satisfies the generic validity predicate for
    /// the function and privacy map it actually holds.
    pub fn valid(&self) -> Prop {
        measurement_valid(
            &self.input_domain,
            &self.function,
            &self.input_metric,
            &self.output_measure,
            &self.privacy_map,
        )
    }

    /// Run the installed function on `arg` with random tape `tape`.
    pub fn invoke(&self, arg: &DI::Carrier, tape: Tape) -> TO {
        (self.function.function)(arg, tape)
    }

    /// Evaluate the installed privacy map.
    pub fn map(&self, d_in: &MI::Distance) -> MO::Distance {
        (self.privacy_map.map)(d_in)
    }
}

// ----- concrete domains, metrics, measures -----

/// OpenDP `AtomDomain<bool>` (no bounds, no NaN for bools).
pub struct AtomDomainBool {}
impl Domain for AtomDomainBool {
    type Carrier = bool;
    fn member(&self, _val: &bool) -> bool {
        true
    }
}

/// OpenDP `DiscreteDistance`: d(x, y) = 0 if x == y else 1.
pub struct DiscreteDistance {}
impl Metric for DiscreteDistance {
    type Distance = u32;
    fn close<T>(&self, _x: &T, _y: &T, _d: &u32) -> Prop {
        hax_lib::lean_prop_expr!("(${_x} = ${_y} ∨ 1 ≤ (${_d}).toNat)")
    }
}

/// OpenDP `MaxDivergence` (pure DP). Deviation: epsilon is a `u32`, not `f64`.
pub struct MaxDivergence {}
impl Measure for MaxDivergence {
    type Distance = u32;
    fn bounded<TI, TO>(&self, _f: fn(&TI, Tape) -> TO, _x: &TI, _y: &TI, _d: &u32) -> Prop {
        hax_lib::lean_prop_expr!("(OpenDPHax.MaxDivLe (${_f} ${_x}) (${_f} ${_y}) (${_d}).toNat)")
    }
}
