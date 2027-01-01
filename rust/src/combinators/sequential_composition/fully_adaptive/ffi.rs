use crate::{
    core::FfiResult,
    ffi::{
        any::{AnyDomain, AnyMeasure, AnyMetric, AnyObject, AnyOdometer},
        util::as_ref,
    },
};

#[unsafe(no_mangle)]
pub extern "C" fn opendp_combinators__make_fully_adaptive_composition(
    input_domain: *const AnyDomain,
    input_metric: *const AnyMetric,
    output_measure: *const AnyMeasure,
    d_in: *const AnyObject,
) -> FfiResult<*mut AnyOdometer> {
    let input_domain = try_as_ref!(input_domain).clone();
    let input_metric = try_as_ref!(input_metric).clone();
    let output_measure = try_as_ref!(output_measure).clone();
    let d_in = try_!(
        as_ref(d_in)
            .map(|d_in| d_in.try_clone_as(&input_metric.distance_type))
            .transpose()
    );
    super::make_fully_adaptive_composition(input_domain, input_metric, output_measure, d_in).into()
}

#[cfg(test)]
mod tests {
    use crate::{
        domains::AtomDomain,
        error::{ErrorVariant, Fallible},
        ffi::util::Type,
        measures::MaxDivergence,
        metrics::DiscreteDistance,
    };

    use super::*;

    #[test]
    fn test_make_fully_adaptive_composition_validates_d_in_before_clone() -> Fallible<()> {
        let domain = AnyDomain::new(AtomDomain::<bool>::default());
        let metric = AnyMetric::new(DiscreteDistance);
        let measure = AnyMeasure::new(MaxDivergence);

        let invalid_d_ins = [
            AnyObject::new(()),
            AnyObject::new(1_i32),
            AnyObject::new_type((), Type::of::<u32>()),
        ];
        for d_in in &invalid_d_ins {
            let res: Fallible<AnyOdometer> = opendp_combinators__make_fully_adaptive_composition(
                &domain, &metric, &measure, d_in,
            )
            .into();
            assert_eq!(res.err().unwrap().variant, ErrorVariant::FailedCast);
        }

        let res_none: Fallible<AnyOdometer> = opendp_combinators__make_fully_adaptive_composition(
            &domain,
            &metric,
            &measure,
            std::ptr::null(),
        )
        .into();
        assert!(res_none.is_ok());

        let valid_d_in = AnyObject::new(1_u32);
        let res_some: Fallible<AnyOdometer> = opendp_combinators__make_fully_adaptive_composition(
            &domain,
            &metric,
            &measure,
            &valid_d_in,
        )
        .into();
        assert!(res_some.is_ok());
        Ok(())
    }
}
