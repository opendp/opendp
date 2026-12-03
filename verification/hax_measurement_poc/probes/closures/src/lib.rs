//! Smallest higher-order extraction examples for cargo-hax 0.5 (Lean via Charon/Aeneas).
//! Run ../../scripts/probe.sh. With `RUSTFLAGS="--cfg dyn_probe"` the `Arc<dyn Fn>` items are
//! extracted too, and Aeneas rejects them.
use std::sync::Arc;

pub type Tape = u8;

/// A. Generic `Fn` bound with a capturing closure.
pub struct Generic<F: Fn(&bool, Tape) -> bool> {
    pub function: F,
}

pub fn make_generic(threshold: u8) -> Generic<impl Fn(&bool, Tape) -> bool> {
    Generic { function: move |x: &bool, t: Tape| if t < threshold { !*x } else { *x } }
}

pub fn invoke_generic<F: Fn(&bool, Tape) -> bool>(g: &Generic<F>, x: &bool, t: Tape) -> bool {
    (g.function)(x, t)
}

/// B. Custom trait with explicit type parameters, a named struct, and a closure adapter.
pub trait Callable<I, O> {
    fn call(&self, input: &I, tape: Tape) -> O;
}

pub struct Flip {
    pub threshold: u8,
}

impl Callable<bool, bool> for Flip {
    fn call(&self, x: &bool, t: Tape) -> bool {
        if t < self.threshold { !*x } else { *x }
    }
}

pub struct FromFn<F>(pub F);

impl<I, O, F: Fn(&I, Tape) -> O> Callable<I, O> for FromFn<F> {
    fn call(&self, x: &I, t: Tape) -> O {
        (self.0)(x, t)
    }
}

pub fn use_callable<C: Callable<bool, bool>>(c: &C, x: &bool, t: Tape) -> bool {
    c.call(x, t)
}

/// C. Type erasure to Arc<dyn Fn>, as OpenDP's Function does.
#[cfg_attr(not(dyn_probe), hax_lib::exclude)]
pub struct Erased {
    pub function: Arc<dyn Fn(&bool, Tape) -> bool>,
}

#[cfg_attr(not(dyn_probe), hax_lib::exclude)]
pub fn erase<F: Fn(&bool, Tape) -> bool + 'static>(f: F) -> Erased {
    Erased { function: Arc::new(f) }
}

#[cfg_attr(not(dyn_probe), hax_lib::exclude)]
pub fn invoke_erased(e: &Erased, x: &bool, t: Tape) -> bool {
    (e.function)(x, t)
}

/// D. Contract on a generic constructor that quantifies over the closure.
#[hax_lib::requires(hax_lib::forall(|x: bool| hax_lib::forall(|t: u8| f(&x, t) == (if t < 64 { !x } else { x }))))]
pub fn certified<F: Fn(&bool, Tape) -> bool>(f: F) -> Generic<F> {
    Generic { function: f }
}

pub fn use_certified(threshold: u8) -> bool {
    let g = certified(move |x: &bool, t: Tape| if t < threshold { !*x } else { *x });
    invoke_generic(&g, &true, 0)
}

/// E. Opaque ghost predicate whose meaning is supplied in Lean.
#[hax_lib::opaque]
pub fn good<F: Fn(&bool, Tape) -> bool>(_f: &F) -> hax_lib::Prop {
    hax_lib::Prop::from_bool(true)
}

#[hax_lib::requires(good(&f))]
#[hax_lib::ensures(|r| good(&r.function))]
pub fn certified_opaque<F: Fn(&bool, Tape) -> bool>(f: F) -> Generic<F> {
    Generic { function: f }
}
