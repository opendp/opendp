//! Binary64 (`f64`) values through their IEEE 754 bit patterns.
//!
//! Code verified with hax reads and writes `f64` only through `to_bits`, `from_bits`
//! and the items below. In Lean an `f64` *is* its bit pattern (see `proofs/README.md`),
//! so verified code performs no floating-point arithmetic, comparison or literal;
//! the numerical value of a pattern is defined once, in Lean (`OpenDP.f64Val`).

/// Bit pattern of `0.5_f64`.
pub(crate) const HALF_BITS: u64 = 0x3FE0_0000_0000_0000;
/// Bit pattern of `1.0_f64`.
pub(crate) const ONE_BITS: u64 = 0x3FF0_0000_0000_0000;
/// Bit pattern of `f64::INFINITY`.
pub(crate) const INFINITY_BITS: u64 = 0x7FF0_0000_0000_0000;

/// Whether the bit pattern of `x` lies in `[lo, hi]`.
///
/// Bit patterns of non-negative binary64 values (from `+0.0` to `+∞`) are ordered as the values;
/// NaNs and negatively-signed values (including `-0.0`) have larger patterns.
/// So for `lo <= hi <= INFINITY_BITS` this holds exactly when `x` is neither NaN nor negatively signed
/// and `from_bits(lo) <= x <= from_bits(hi)`.
pub(crate) fn bits_in_range(x: f64, lo: u64, hi: u64) -> bool {
    let bits = x.to_bits();
    lo <= bits && bits <= hi
}
