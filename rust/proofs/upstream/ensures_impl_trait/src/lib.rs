//! Reproducer: with cargo-hax 0.5.0 (Aeneas build-2b9e3ea, and also Aeneas
//! nightly-2026.12.03-124ee2f), any `ensures` on a function whose return type
//! contains `impl Trait` crashes Aeneas in `ExtractTypes.extract_generic_args`
//! (called from `ExtractHaxSpecs.emit_holds`). A `requires` alone is fine.
#[hax_lib::ensures(|_r| true)]
pub fn make(n: u8) -> impl Fn(u8) -> u8 {
    move |x: u8| x.wrapping_add(n)
}
