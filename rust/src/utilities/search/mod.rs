use std::{
    iter::{once, successors},
    ops::{Add, Div},
};

use num::{CheckedAdd, CheckedSub, One, Zero};

use crate::{
    error::{Error, ErrorVariant, Fallible},
    traits::{ExactIntCast, FiniteBounds},
};

pub(crate) mod optimize;

#[cfg(test)]
mod test;

/// Types that support OpenDP's binary-search utilities.
pub trait BinarySearchable: Bands + FiniteBounds + Zero + Clone + PartialOrd {
    fn midpoint(lower: &Self, upper: &Self) -> Self;
}

macro_rules! impl_binary_searchable_float {
    ($($ty:ty),+ $(,)?) => {
        $(impl BinarySearchable for $ty {
            fn midpoint(lower: &Self, upper: &Self) -> Self {
                let sign = (-0.0 as $ty).to_bits();
                // Reverse negative magnitudes and offset positives so ranks follow
                // numerical order, with both signed zeros sharing the same rank.
                let rank = |value: &$ty| {
                    let bits = value.to_bits();
                    if bits & sign != 0 {
                        sign - (bits & !sign)
                    } else {
                        sign + bits
                    }
                };
                let lower = rank(lower);
                let upper = rank(upper);
                let mid = lower + (upper - lower) / 2;
                <$ty>::from_bits(if mid < sign {
                    sign | (sign - mid)
                } else {
                    mid - sign
                })
            }
        })+
    };
}
impl_binary_searchable_float!(f32, f64);

macro_rules! impl_binary_searchable_int {
    ($($ty:ty),+ $(,)?) => {
        $(impl BinarySearchable for $ty {
            fn midpoint(lower: &Self, upper: &Self) -> Self {
                // The midpoint calculation differs
                // depending on whether the int is signed, to avoid overflow
                if lower < &<$ty>::zero() && upper >= &<$ty>::zero() {
                    (lower + upper).halve()
                } else {
                    lower + (upper - lower).halve()
                }
            }
        })+
    };
}
impl_binary_searchable_int!(i8, i16, i32, i64, i128, u8, u16, u32, u64, u128);

pub trait Halve {
    fn halve(&self) -> Self;
}

impl<T> Halve for T
where
    T: One + Add<Output = T>,
    for<'a> &'a T: Div<T, Output = T>,
{
    fn halve(&self) -> Self {
        self / (T::one() + T::one())
    }
}

mod private {
    use super::{Above, Below};
    pub trait Sealed<T> {}

    impl<T> Sealed<T> for () {}
    impl<T> Sealed<T> for (T, T) {}
    impl<T> Sealed<T> for Above<T> {}
    impl<T> Sealed<T> for Below<T> {}
    impl<T> Sealed<T> for (Option<T>, Option<T>) {}
    impl<T> Sealed<T> for Option<(T, T)> {}
}

pub trait BoundSpec<T>: private::Sealed<T> {
    fn resolve(self) -> (Option<T>, Option<T>);
}

pub struct Above<T>(pub T);
pub struct Below<T>(pub T);

impl<T> BoundSpec<T> for () {
    fn resolve(self) -> (Option<T>, Option<T>) {
        (None, None)
    }
}

impl<T> BoundSpec<T> for (T, T) {
    fn resolve(self) -> (Option<T>, Option<T>) {
        (Some(self.0), Some(self.1))
    }
}

impl<T> BoundSpec<T> for Above<T> {
    fn resolve(self) -> (Option<T>, Option<T>) {
        (Some(self.0), None)
    }
}

impl<T> BoundSpec<T> for Below<T> {
    fn resolve(self) -> (Option<T>, Option<T>) {
        (None, Some(self.0))
    }
}
impl<T> BoundSpec<T> for (Option<T>, Option<T>) {
    fn resolve(self) -> (Option<T>, Option<T>) {
        self
    }
}

impl<T> BoundSpec<T> for Option<(T, T)> {
    fn resolve(self) -> (Option<T>, Option<T>) {
        match self {
            Some((lower, upper)) => (Some(lower), Some(upper)),
            None => (None, None),
        }
    }
}

/// Find the closest passing value to the decision boundary of `predicate`.
///
/// Missing bounds are inferred:
/// - if neither bound is passed, an exponential search infers both bounds
/// - if only `lower` is passed, a band search infers `upper`
/// - if only `upper` is passed, a band search infers `lower`
pub fn binary_search<T>(predicate: impl Fn(&T) -> bool, bounds: impl BoundSpec<T>) -> Fallible<T>
where
    T: BinarySearchable,
{
    signed_binary_search(predicate, bounds).map(|(value, _sign)| value)
}

/// Like [`binary_search`], but also returns the direction away from the decision boundary.
///
/// A returned sign of `1` means the passing side is above the boundary, and `-1` means it is below.
pub fn signed_binary_search<T>(
    predicate: impl Fn(&T) -> bool,
    bounds: impl BoundSpec<T>,
) -> Fallible<(T, i8)>
where
    T: BinarySearchable,
{
    let predicate = move |value: &T| Ok(predicate(value));
    signed_fallible_binary_search(predicate, bounds)
}

/// Fallible version of [`binary_search`]. The predicate must be deterministic
/// and monotone on a contiguous evaluable interval; errors are not Boolean values.
pub fn fallible_binary_search<T>(
    predicate: impl Fn(&T) -> Fallible<bool>,
    bounds: impl BoundSpec<T>,
) -> Fallible<T>
where
    T: BinarySearchable,
{
    signed_fallible_binary_search(predicate, bounds).map(|(value, _sign)| value)
}

/// Fallible version of [`signed_binary_search`].
pub fn signed_fallible_binary_search<T>(
    predicate: impl Fn(&T) -> Fallible<bool>,
    bounds: impl BoundSpec<T>,
) -> Fallible<(T, i8)>
where
    T: BinarySearchable,
{
    let bounds = resolve_bounds(&predicate, bounds)?;
    signed_fallible_binary_search_with_bounds(&predicate, bounds)
}

// Both endpoints have been evaluated successfully and have opposite results.
struct Bracket<T> {
    passing: T,
    failing: T,
}

impl<T> Bracket<T> {
    fn new(anchor: T, at_anchor: bool, opposite: T) -> Self {
        let (passing, failing) = if at_anchor {
            (anchor, opposite)
        } else {
            (opposite, anchor)
        };
        Self { passing, failing }
    }
}

fn ordered<T: PartialOrd>(a: T, b: T) -> (T, T) {
    if a > b { (b, a) } else { (a, b) }
}

fn midpoint<T: BinarySearchable>(a: &T, b: &T) -> T {
    let (lower, upper) = ordered(a, b);
    T::midpoint(lower, upper)
}

fn resolve_bounds<T>(
    predicate: &impl Fn(&T) -> Fallible<bool>,
    bounds: impl BoundSpec<T>,
) -> Fallible<Bracket<T>>
where
    T: BinarySearchable,
{
    let (lower, upper) = bounds.resolve();
    for value in lower.iter().chain(upper.iter()) {
        if !(value >= &T::MIN_FINITE && value <= &T::MAX_FINITE) {
            return fallible!(Search, "search bounds must be finite and not NaN");
        }
    }
    let (lower, upper) = match (lower, upper) {
        (Some(lower), Some(upper)) => (lower, upper),
        (Some(lower), None) => {
            return infer_bounds(predicate, lower, &[1])?.ok_or_else(|| {
                err!(
                    Search,
                    "the decision boundary is below the lower bound or the predicate does not change above it"
                )
            });
        }
        (None, Some(upper)) => {
            return infer_bounds(predicate, upper, &[-1])?.ok_or_else(|| {
                err!(
                    Search,
                    "the decision boundary is above the upper bound or the predicate does not change below it"
                )
            });
        }
        (None, None) => {
            return infer_bounds(predicate, T::zero(), &[1, -1])?
                .ok_or_else(|| err!(Search, "unable to infer bounds"));
        }
    };
    let (lower, upper) = ordered(lower, upper);
    // Evaluate sequentially: unexpected errors must escape before any further
    // callback. Pass the observations to bisection rather than evaluating twice.
    let at_lower = match predicate(&lower) {
        Ok(value) => value,
        Err(error) if is_range_error(&error) => {
            let at_upper = predicate(&upper)?;
            return recover_range_bracket(predicate, upper, at_upper, lower, error);
        }
        Err(error) => return Err(error),
    };
    let at_upper = match predicate(&upper) {
        Ok(value) => value,
        Err(error) if is_range_error(&error) => {
            return recover_range_bracket(predicate, lower, at_lower, upper, error);
        }
        Err(error) => return Err(error),
    };
    if at_lower == at_upper {
        return fallible!(
            Search,
            "the decision boundary of the predicate is outside the bounds"
        );
    }
    Ok(Bracket::new(lower, at_lower, upper))
}

fn signed_fallible_binary_search_with_bounds<T>(
    predicate: &dyn Fn(&T) -> Fallible<bool>,
    bounds: Bracket<T>,
) -> Fallible<(T, i8)>
where
    T: BinarySearchable,
{
    let Bracket {
        mut passing,
        mut failing,
    } = bounds;

    loop {
        let mid = midpoint(&passing, &failing);
        if mid == passing || mid == failing {
            break;
        }
        if predicate(&mid)? {
            passing = mid;
        } else {
            failing = mid;
        }
    }

    let sign = if passing > failing { 1 } else { -1 };
    Ok((passing, sign))
}

pub trait Bands: Sized {
    fn bands(center: Self, sign: i8) -> Vec<Self>;
}

macro_rules! impl_bands_float {
    ($($ty:ty),+ $(,)?) => {
        $(impl Bands for $ty {
            fn bands(center: Self, sign: i8) -> Vec<Self> {
                let sign: Self = if sign > 0 { 1.0 } else { -1.0 };
                let two: Self = 2.0;
                let mut bands = vec![center];
                let offsets = once(0.5).chain((0i32..)
                    .map(|k| k * k)
                    .take_while(|&exponent| exponent < Self::MAX_EXP)
                    .map(|exponent| two.powi(exponent)));
                for offset in offsets {
                    let candidate = center + sign * offset;
                    if candidate.is_finite() && sign * candidate > sign * *bands.last().unwrap() {
                        bands.push(candidate);
                    }
                }
                let extreme = sign * Self::MAX;
                if bands.last() != Some(&extreme) {
                    bands.push(extreme);
                }
                bands
            }
        })+
    };
}
impl_bands_float!(f32, f64);

fn band_offsets() -> impl Iterator<Item = u128> {
    once(1u128).chain(successors(Some(16u128), |x| x.checked_mul(16)))
}

fn bands_int<T>(center: T, sign: i8) -> Vec<T>
where
    T: Copy + PartialEq + FiniteBounds + CheckedAdd + CheckedSub + ExactIntCast<u128>,
{
    let upward = sign > 0;
    let mut bands = vec![center];

    for offset in band_offsets() {
        let Ok(offset) = T::exact_int_cast(offset) else {
            break;
        };

        let candidate = if upward {
            center.checked_add(&offset)
        } else {
            center.checked_sub(&offset)
        };

        let Some(candidate) = candidate else {
            break;
        };

        bands.push(candidate);
    }

    let extreme = if upward { T::MAX_FINITE } else { T::MIN_FINITE };
    if bands.last() != Some(&extreme) {
        bands.push(extreme);
    }

    bands
}

macro_rules! impl_bands_int {
    ($($ty:ty),+ $(,)?) => {
        $(impl Bands for $ty {
            fn bands(center: Self, sign: i8) -> Vec<Self> {
                bands_int(center, sign)
            }
        })+
    };
}

impl_bands_int!(i8, i16, i32, i64, i128, u8, u16, u32, u64, u128);

/// Determine bounds for a binary search via an exponential search.
pub fn exponential_bounds_search<T>(predicate: &impl Fn(&T) -> bool) -> Option<(T, T)>
where
    T: BinarySearchable,
{
    fallible_exponential_bounds_search(&|value| Ok(predicate(value)))
        .ok()
        .flatten()
}

/// Determine bounds for a binary search via an exponential search.
///
/// The predicate must be deterministic and monotone on a contiguous evaluable
/// interval. Initial errors other than interruption trigger best-effort anchor
/// discovery. After initial recovery, only overflow is recoverable during
/// bracketing; other errors propagate.
pub fn fallible_exponential_bounds_search<T>(
    predicate: &impl Fn(&T) -> Fallible<bool>,
) -> Fallible<Option<(T, T)>>
where
    T: BinarySearchable,
{
    let bounds = infer_bounds(predicate, T::zero(), &[1, -1])?;
    Ok(bounds.map(|bracket| ordered(bracket.passing, bracket.failing)))
}

fn infer_bounds<T: BinarySearchable>(
    predicate: &impl Fn(&T) -> Fallible<bool>,
    center: T,
    directions: &[i8],
) -> Fallible<Option<Bracket<T>>> {
    let initial_error = match predicate(&center) {
        Ok(value) => {
            let mut range_error = None;
            for &sign in directions {
                match fallible_band_search(predicate, &T::bands(center.clone(), sign), value) {
                    Ok(Some(bounds)) => return Ok(Some(bounds)),
                    Ok(None) => (),
                    Err(error) if is_range_error(&error) => range_error = Some(error),
                    Err(error) => return Err(error),
                }
            }
            return range_error.map_or(Ok(None), Err);
        }
        Err(error) if error.variant == ErrorVariant::Interrupted => return Err(error),
        Err(error) => error,
    };
    // Best effort only: these finite probes may miss a narrow evaluable interval.
    let bands: Vec<_> = directions
        .iter()
        .map(|&sign| T::bands(center.clone(), sign))
        .collect();
    for index in 1..bands.iter().map(Vec::len).max().unwrap_or(0) {
        for band in &bands {
            let Some(point) = band.get(index) else {
                continue;
            };
            let value = match predicate(point) {
                Ok(value) => value,
                Err(error) if error.variant == ErrorVariant::Interrupted => return Err(error),
                Err(_) => continue,
            };
            if let Some(bracket) = recover_segment(
                predicate,
                point.clone(),
                value,
                band[index - 1].clone(),
                |_| true,
            )? {
                return Ok(Some(bracket));
            }
            // The evaluable interval is contiguous, so only this direction
            // can contain a transition. Continue from the original anchor.
            return fallible_band_search(predicate, &band[index..], value);
        }
    }
    Err(initial_error)
}

// Search between a successful observation and an unavailable point until two
// opposing Boolean observations establish a bracket, or the segment is exhausted.
fn recover_segment<T: BinarySearchable>(
    predicate: &dyn Fn(&T) -> Fallible<bool>,
    mut anchor: T,
    at_anchor: bool,
    mut unavailable: T,
    is_unavailable: impl Fn(&Error) -> bool,
) -> Fallible<Option<Bracket<T>>> {
    loop {
        let mid = midpoint(&anchor, &unavailable);
        if mid == anchor || mid == unavailable {
            return Ok(None);
        }
        match predicate(&mid) {
            Ok(value) if value != at_anchor => {
                return Ok(Some(Bracket::new(anchor, at_anchor, mid)));
            }
            Ok(_) => anchor = mid,
            Err(error) if error.variant == ErrorVariant::Interrupted => return Err(error),
            Err(error) if is_unavailable(&error) => unavailable = mid,
            Err(error) => return Err(error),
        }
    }
}

fn fallible_band_search<T: BinarySearchable>(
    predicate: &dyn Fn(&T) -> Fallible<bool>,
    bands: &[T],
    at_center: bool,
) -> Fallible<Option<Bracket<T>>> {
    for window in bands.windows(2) {
        match predicate(&window[1]) {
            Ok(value) if value != at_center => {
                return Ok(Some(Bracket::new(
                    window[0].clone(),
                    at_center,
                    window[1].clone(),
                )));
            }
            Ok(_) => (),
            Err(error) if is_range_error(&error) => {
                return recover_range_bracket(
                    predicate,
                    window[0].clone(),
                    at_center,
                    window[1].clone(),
                    error,
                )
                .map(Some);
            }
            Err(error) => return Err(error),
        }
    }

    Ok(None)
}

fn is_range_error(error: &Error) -> bool {
    error.variant == ErrorVariant::Overflow
}

// Overflow is not comparison information. Preserve the original error if the
// unavailable region is reached before finding a Boolean bracket.
fn recover_range_bracket<T: BinarySearchable>(
    predicate: &dyn Fn(&T) -> Fallible<bool>,
    center: T,
    at_center: bool,
    unavailable: T,
    error: Error,
) -> Fallible<Bracket<T>> {
    recover_segment(predicate, center, at_center, unavailable, is_range_error)?.ok_or(error)
}

/// Search nonnegative finite f64 inputs for passing values at nondecreasing
/// targets. The callback returns one bound per sorted input. Every returned
/// finite value has passed a callback evaluation. Infinity denotes that no
/// finite passing value was found. If the callback evaluates a fixed
/// nonincreasing function, the search finds the least passing value; if bounds
/// depend on the batch, minimality is not guaranteed.
pub(crate) fn fallible_invert_decreasing_batch(
    callback: impl Fn(&[f64]) -> Fallible<Vec<f64>>,
    targets: &[f64],
) -> Fallible<Vec<f64>> {
    if targets.is_empty() {
        return Ok(Vec::new());
    }

    let mut brackets = vec![(0.0, f64::INFINITY); targets.len()];
    for point in f64::bands(0.0, 1) {
        let value = callback(&[point])?[0];
        for (&target, (lower, upper)) in targets.iter().zip(&mut brackets) {
            if upper.is_finite() {
                continue;
            }
            if value <= target {
                *upper = point;
            } else {
                *lower = point;
            }
        }
        // The first target is the hardest to satisfy.
        if brackets[0].1.is_finite() {
            break;
        }
    }

    let midpoint = |&(lower, upper): &(f64, f64)| {
        if !upper.is_finite() {
            return None;
        }
        let mid = <f64 as BinarySearchable>::midpoint(&lower, &upper);
        (lower < mid && mid < upper).then_some(mid)
    };
    loop {
        let mut points: Vec<_> = brackets.iter().filter_map(midpoint).collect();
        if points.is_empty() {
            break;
        }
        points.sort_by(f64::total_cmp);
        points.dedup();
        let values = callback(&points)?;
        for (&target, bracket) in targets.iter().zip(&mut brackets) {
            let Some(mid) = midpoint(bracket) else {
                continue;
            };
            let index = points
                .binary_search_by(|point| point.total_cmp(&mid))
                .unwrap();
            if values[index] <= target {
                bracket.1 = mid;
            } else {
                bracket.0 = mid;
            }
        }
    }
    Ok(brackets.into_iter().map(|(_, upper)| upper).collect())
}
