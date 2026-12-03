//! Three ways to store OpenDP's `Function`. Used to document what the Hax
//! Lean backend (and Aeneas) can extract. See `README.md` in the parent.
use std::sync::Arc;

/// What OpenDP does today: a type-erased closure.
pub mod dyn_closure {
    use super::*;
    pub struct Function<TI, TO> {
        pub function: Arc<dyn Fn(&TI) -> TO>,
    }
    pub fn make() -> Function<bool, bool> {
        Function {
            function: Arc::new(|x: &bool| !*x),
        }
    }
    pub fn eval(f: &Function<bool, bool>, x: &bool) -> bool {
        (f.function)(x)
    }
}

/// Static dispatch over a closure type parameter.
pub mod generic_closure {
    pub struct Function<F> {
        pub function: F,
    }
    pub fn make() -> Function<impl Fn(bool) -> bool> {
        Function {
            function: |x: bool| !x,
        }
    }
    pub fn eval<F: Fn(bool) -> bool>(f: &Function<F>, x: bool) -> bool {
        (f.function)(x)
    }
}

/// What the proof of concept uses: a function pointer.
pub mod fn_pointer {
    pub struct Function<TI, TO> {
        pub function: fn(&TI) -> TO,
    }
    fn not(x: &bool) -> bool {
        !*x
    }
    pub fn make() -> Function<bool, bool> {
        Function { function: not }
    }
    pub fn eval(f: &Function<bool, bool>, x: &bool) -> bool {
        (f.function)(x)
    }
}
