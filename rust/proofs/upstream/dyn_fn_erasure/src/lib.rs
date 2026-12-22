//! Reproducer: with cargo-hax 0.5.0 (Charon nightly-2026.10.31, Aeneas build-2b9e3ea), a struct
//! holding an `Arc<dyn Fn>` (as OpenDP's `Function` and `PrivacyMap` do) is rejected by Aeneas.
//! This is why OpenDP verifies a measurement's concrete closures before erasure
//! (`CertifiedMeasurement`), and why erasure (`into_measurement`) is trusted, not extracted.
use std::sync::Arc;

pub struct Erased {
    pub function: Arc<dyn Fn(&bool, u8) -> bool>,
}

pub fn erase<F: Fn(&bool, u8) -> bool + 'static>(f: F) -> Erased {
    Erased { function: Arc::new(f) }
}

pub fn invoke_erased(e: &Erased, x: &bool, t: u8) -> bool {
    (e.function)(x, t)
}
