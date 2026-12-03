//! OpenDP's runtime representation and the single type-erasure boundary.
//!
//! Not extracted (`hax_lib::exclude`): Aeneas rejects `dyn Fn` ("Dynamic trait
//! types are not supported yet"). This module is the trusted boundary of the
//! PoC. Its correspondence contract is generic and mechanism-independent:
//!
//! For `m = erase(c)`, where `c: CertifiedMeasurement<DI, MI, MO, F, P>`:
//! 1. `m.map(d)` returns what `c.map(d)` returns, for every `d`.
//! 2. For each `x`, `m.invoke(x)` returns `c.invoke_with_tape(x, t)` for a
//!    single fresh tape `t` drawn uniformly by `sample_tape`. A call to
//!    `invoke` is independent of all other calls. If the OS randomness source
//!    fails, `invoke` returns `Err` without calling `c`; that `Err` does not
//!    depend on `x`.
//! 3. The domain, metric and measure are moved unchanged.
//!
//! It assumes `F` and `P` are immutable (`Fn`, no interior mutability) and that
//! each invocation is a single call. It says nothing about privacy.
use std::sync::Arc;

use crate::core::{CertifiedMeasurement, Domain, Error, Fallible, Measure, Metric, Tape};

/// OpenDP's `Function`: a type-erased fallible function.
#[hax_lib::exclude]
pub struct Function<TI, TO> {
    pub function: Arc<dyn Fn(&TI) -> Fallible<TO>>,
}

#[hax_lib::exclude]
impl<TI, TO> Function<TI, TO> {
    pub fn new_fallible(function: impl Fn(&TI) -> Fallible<TO> + 'static) -> Self {
        Function {
            function: Arc::new(function),
        }
    }
    pub fn eval(&self, arg: &TI) -> Fallible<TO> {
        (self.function)(arg)
    }
}

/// OpenDP's `PrivacyMap`: a type-erased fallible distance map.
#[hax_lib::exclude]
pub struct PrivacyMap<MI: Metric, MO: Measure>(
    pub Arc<dyn Fn(&MI::Distance) -> Fallible<MO::Distance>>,
);

#[hax_lib::exclude]
impl<MI: Metric, MO: Measure> PrivacyMap<MI, MO> {
    pub fn new_fallible(map: impl Fn(&MI::Distance) -> Fallible<MO::Distance> + 'static) -> Self {
        PrivacyMap(Arc::new(map))
    }
    pub fn eval(&self, d_in: &MI::Distance) -> Fallible<MO::Distance> {
        (self.0)(d_in)
    }
}

/// OpenDP's `Measurement`, with its public `invoke` / `map` API.
#[hax_lib::exclude]
pub struct Measurement<DI: Domain, MI: Metric, MO: Measure, TO> {
    pub input_domain: DI,
    pub function: Function<DI::Carrier, TO>,
    pub input_metric: MI,
    pub output_measure: MO,
    pub privacy_map: PrivacyMap<MI, MO>,
}

#[hax_lib::exclude]
impl<DI: Domain, MI: Metric, MO: Measure, TO> Measurement<DI, MI, MO, TO> {
    pub fn invoke(&self, arg: &DI::Carrier) -> Fallible<TO> {
        self.function.eval(arg)
    }
    pub fn map(&self, d_in: &MI::Distance) -> Fallible<MO::Distance> {
        self.privacy_map.eval(d_in)
    }
}

#[hax_lib::exclude]
impl std::fmt::Debug for Error {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("Error")
    }
}

/// The randomness source: one uniformly random byte from the OS (OpenDP uses
/// `fill_bytes` for the same purpose).
#[hax_lib::exclude]
pub fn sample_tape() -> Fallible<Tape> {
    let mut buf = [0u8; 1];
    getrandom::getrandom(&mut buf).map_err(|_| Error)?;
    Ok(buf[0])
}

/// The single, generic erasure operation (see the module documentation).
#[hax_lib::exclude]
pub fn erase<DI, MI, MO, TO, F, P>(
    certified: CertifiedMeasurement<DI, MI, MO, F, P>,
) -> Measurement<DI, MI, MO, TO>
where
    DI: Domain,
    DI::Carrier: 'static,
    MI: Metric,
    MI::Distance: 'static,
    MO: Measure,
    MO::Distance: 'static,
    TO: 'static,
    F: Fn(&DI::Carrier, Tape) -> Fallible<TO> + 'static,
    P: Fn(&MI::Distance) -> Fallible<MO::Distance> + 'static,
{
    let (input_domain, input_metric, output_measure, function, privacy_map) =
        certified.into_parts();
    Measurement {
        input_domain,
        function: Function::new_fallible(move |arg: &DI::Carrier| function(arg, sample_tape()?)),
        input_metric,
        output_measure,
        privacy_map: PrivacyMap::new_fallible(privacy_map),
    }
}
