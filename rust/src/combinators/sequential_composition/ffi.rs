use crate::{
    combinators::Composability,
    error::Fallible,
    ffi::any::{AnyMeasure, AnyObject, Downcast},
    measures::{Approximate, MaxDivergence, RenyiDivergence, ZeroConcentratedDivergence},
};

use super::{Adaptivity, CompositionMeasure};

impl CompositionMeasure for AnyMeasure {
    type Accumulator = Box<dyn std::any::Any>;

    fn new_accumulator(&self) -> Fallible<Self::Accumulator> {
        fn monomorphize<M: 'static + CompositionMeasure>(
            self_: &AnyMeasure,
        ) -> Fallible<Box<dyn std::any::Any>> {
            Ok(Box::new(self_.downcast_ref::<M>()?.new_accumulator()?))
        }
        dispatch!(monomorphize, [
            (self.type_, [MaxDivergence, Approximate<MaxDivergence>, ZeroConcentratedDivergence, Approximate<ZeroConcentratedDivergence>, RenyiDivergence])
        ], (self))
    }

    fn accumulate(
        &self,
        accumulator: &mut Self::Accumulator,
        distance: Self::Distance,
    ) -> Fallible<()> {
        fn monomorphize<M: 'static + CompositionMeasure>(
            self_: &AnyMeasure,
            accumulator: &mut dyn std::any::Any,
            distance: AnyObject,
        ) -> Fallible<()>
        where
            M::Distance: 'static,
        {
            let accumulator = accumulator
                .downcast_mut::<M::Accumulator>()
                .ok_or_else(|| err!(FailedCast, "invalid composition accumulator"))?;
            self_
                .downcast_ref::<M>()?
                .accumulate(accumulator, distance.downcast::<M::Distance>()?)
        }
        dispatch!(monomorphize, [
            (self.type_, [MaxDivergence, Approximate<MaxDivergence>, ZeroConcentratedDivergence, Approximate<ZeroConcentratedDivergence>, RenyiDivergence])
        ], (self, accumulator.as_mut(), distance))
    }

    fn accumulated(&self, accumulator: &Self::Accumulator) -> Fallible<Self::Distance> {
        fn monomorphize<M: 'static + CompositionMeasure>(
            self_: &AnyMeasure,
            accumulator: &dyn std::any::Any,
        ) -> Fallible<AnyObject>
        where
            M::Distance: 'static,
        {
            let accumulator = accumulator
                .downcast_ref::<M::Accumulator>()
                .ok_or_else(|| err!(FailedCast, "invalid composition accumulator"))?;
            self_
                .downcast_ref::<M>()?
                .accumulated(accumulator)
                .map(AnyObject::new)
        }
        dispatch!(monomorphize, [
            (self.type_, [MaxDivergence, Approximate<MaxDivergence>, ZeroConcentratedDivergence, Approximate<ZeroConcentratedDivergence>, RenyiDivergence])
        ], (self, accumulator.as_ref()))
    }

    fn composability(&self, adaptivity: Adaptivity) -> Fallible<Composability> {
        fn monomorphize<M: 'static + CompositionMeasure>(
            self_: &AnyMeasure,
            adaptivity: Adaptivity,
        ) -> Fallible<Composability>
        where
            M::Distance: Clone,
        {
            self_.downcast_ref::<M>()?.composability(adaptivity)
        }
        dispatch!(monomorphize, [
            (self.type_, [MaxDivergence, Approximate<MaxDivergence>, ZeroConcentratedDivergence, Approximate<ZeroConcentratedDivergence>, RenyiDivergence])
        ], (self, adaptivity))
    }
    fn compose(&self, d_i: Vec<Self::Distance>) -> Fallible<Self::Distance> {
        fn monomorphize<M: 'static + CompositionMeasure>(
            self_: &AnyMeasure,
            d_i: Vec<AnyObject>,
        ) -> Fallible<AnyObject>
        where
            M::Distance: Clone,
        {
            self_
                .downcast_ref::<M>()?
                .compose(
                    d_i.iter()
                        .map(|d_i| d_i.downcast_ref::<M::Distance>().map(Clone::clone))
                        .collect::<Fallible<Vec<M::Distance>>>()?,
                )
                .map(AnyObject::new)
        }
        dispatch!(monomorphize, [
            (self.type_, [MaxDivergence, Approximate<MaxDivergence>, ZeroConcentratedDivergence, Approximate<ZeroConcentratedDivergence>, RenyiDivergence])
        ], (self, d_i))
    }
}
