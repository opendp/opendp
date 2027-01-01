use crate::{
    core::FfiResult,
    ffi::any::{AnyDomain, AnyMeasure, AnyMeasurement, AnyMetric, AnyObject, AnyOdometer},
};

#[unsafe(no_mangle)]
pub extern "C" fn opendp_combinators__make_privacy_filter(
    odometer: *const AnyOdometer,
    d_in: *const AnyObject,
    d_out: *const AnyObject,
) -> FfiResult<*mut AnyMeasurement> {
    let odometer = try_as_ref!(odometer).clone();
    let d_in = try_!(try_as_ref!(d_in).try_clone_as(&odometer.input_metric.distance_type));
    let d_out = try_!(try_as_ref!(d_out).try_clone_as(&odometer.output_measure.distance_type));
    super::make_privacy_filter::<AnyDomain, AnyMetric, AnyMeasure, AnyObject, AnyObject>(
        odometer, d_in, d_out,
    )
    .map(|m| m.into_any_out())
    .into()
}

#[cfg(test)]
mod tests {
    use crate::{
        combinators::make_fully_adaptive_composition,
        domains::AtomDomain,
        error::{ErrorVariant, Fallible},
        ffi::util::Type,
        measures::MaxDivergence,
        metrics::DiscreteDistance,
    };

    use super::*;

    #[test]
    fn test_make_privacy_filter_validates_distances_before_clone() -> Fallible<()> {
        let odometer: AnyOdometer = AnyOdometer::from(make_fully_adaptive_composition(
            AnyDomain::new(AtomDomain::<bool>::default()),
            AnyMetric::new(DiscreteDistance),
            AnyMeasure::new(MaxDivergence),
            None,
        )?);
        let valid_d_in = AnyObject::new(1_u32);
        let valid_d_out = AnyObject::new(1.0_f64);

        let invalid_d_ins = [
            AnyObject::new(()),
            AnyObject::new(1_i32),
            AnyObject::new_type((), Type::of::<u32>()),
        ];
        for d_in in &invalid_d_ins {
            let res: Fallible<AnyMeasurement> =
                opendp_combinators__make_privacy_filter(&odometer, d_in, &valid_d_out).into();
            assert_eq!(res.err().unwrap().variant, ErrorVariant::FailedCast);
        }

        let invalid_d_outs = [
            AnyObject::new(()),
            AnyObject::new(1_i32),
            AnyObject::new_type((), Type::of::<f64>()),
        ];
        for d_out in &invalid_d_outs {
            let res: Fallible<AnyMeasurement> =
                opendp_combinators__make_privacy_filter(&odometer, &valid_d_in, d_out).into();
            assert_eq!(res.err().unwrap().variant, ErrorVariant::FailedCast);
        }

        let res: Fallible<AnyMeasurement> =
            opendp_combinators__make_privacy_filter(&odometer, &valid_d_in, &valid_d_out).into();
        assert!(res.is_ok());
        Ok(())
    }
}
