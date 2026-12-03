use std::{cell::RefCell, cmp::Ordering, fmt::Debug, rc::Rc};

use opendp_derive::{bootstrap, proven};

use crate::{
    combinators::{Adaptivity, Composability, CompositionMeasure, assert_elements_match},
    core::{
        Domain, Function, Measurement, Metric, MetricSpace, Odometer, OdometerAnswer,
        OdometerQuery, OdometerQueryable, PrivacyMap,
    },
    error::Fallible,
    interactive::{Answer, Query, Queryable, Wrapper},
    traits::ProductOrd,
};

#[cfg(test)]
mod test;

#[cfg(feature = "ffi")]
mod ffi;

#[bootstrap(
    features("contrib"),
    arguments(
        output_measure(c_type = "AnyMeasure *", rust_type = b"null"),
        d_in(rust_type = "Option<QI>", c_type = "AnyObject *", default = b"null")
    ),
    generics(DI(suppress), TO(suppress), MI(suppress), MO(suppress)),
    derived_types(QI = "$get_distance_type(input_metric)")
)]
/// Construct an odometer that can spawn a compositor queryable.
///
/// Every invocation that passes supporting-element validation is accounted for,
/// including invocations whose postprocessing returns an error.
///
/// # Citations
/// * [WRRW23 Fully Adaptive Composition in Differential Privacy](https://arxiv.org/abs/2203.05481)
/// * [VZ23 Concurrent Composition Theorems for Differential Privacy](http://dx.doi.org/10.1145/3564246.3585241)
/// * [HSTVVXZ23 Concurrent Composition for Interactive Differential Privacy with Adaptive Privacy-Loss Parameters](https://arxiv.org/abs/2309.05901)
///
/// # Runtime
/// Constructing the odometer is `O(1)`.
/// Without `d_in`, each invocation adds `O(1)` bookkeeping and a privacy-loss
/// query over `m` prior invocations evaluates `m` privacy maps.
/// With `d_in`, each invocation evaluates its privacy map once and accumulates
/// the result before invocation. Privacy-loss queries do not revisit prior maps.
/// Incremental RDP accounting evaluates a fixed set of orders and returns a
/// conservative curve independent of the number of invocations.
///
/// # Arguments
/// * `input_domain` - indicates the space of valid input datasets
/// * `input_metric` - how distances are measured between members of the input domain
/// * `output_measure` - how privacy is measured
/// * `d_in` - optional maximum distance between adjacent input datasets
pub fn make_fully_adaptive_composition<
    DI: 'static + Domain,
    MI: 'static + Metric,
    MO: 'static + CompositionMeasure,
    TO: 'static,
>(
    input_domain: DI,
    input_metric: MI,
    output_measure: MO,
    d_in: Option<MI::Distance>,
) -> Fallible<Odometer<DI, MI, MO, Measurement<DI, MI, MO, TO>, TO>>
where
    DI::Carrier: Clone,
    MI::Distance: Clone + ProductOrd + Debug,
    (DI, MI): MetricSpace,
{
    // check if fully adaptive composition is supported
    output_measure.composability(Adaptivity::FullyAdaptive)?;

    Odometer::new(
        input_domain.clone(),
        input_metric.clone(),
        output_measure.clone(),
        Function::new_fallible(move |arg: &DI::Carrier| {
            new_fully_adaptive_composition_queryable(
                input_domain.clone(),
                input_metric.clone(),
                output_measure.clone(),
                d_in.clone(),
                arg.clone(),
            )
        }),
    )
}

#[proven(
    proof_path = "combinators/sequential_composition/fully_adaptive/new_fully_adaptive_composition_queryable.tex"
)]
fn new_fully_adaptive_composition_queryable<
    DI: 'static + Domain,
    TO: 'static,
    MI: 'static + Metric,
    MO: 'static + CompositionMeasure,
>(
    input_domain: DI,
    input_metric: MI,
    output_measure: MO,
    d_in: Option<MI::Distance>,
    data: DI::Carrier,
) -> Fallible<OdometerQueryable<Measurement<DI, MI, MO, TO>, TO, MI::Distance, MO::Distance>>
where
    MI::Distance: ProductOrd + Debug,
    (DI, MI): MetricSpace,
{
    let require_sequentiality = matches!(
        output_measure.composability(Adaptivity::FullyAdaptive)?,
        Composability::Sequential
    );

    let mut privacy_maps: Vec<PrivacyMap<MI, MO>> = vec![];
    let mut accumulator = d_in
        .as_ref()
        .map(|_| output_measure.new_accumulator())
        .transpose()?;
    let mut query_count = 0;

    Queryable::new(
        move |self_: &OdometerQueryable<
            Measurement<DI, MI, MO, TO>,
            TO,
            MI::Distance,
            MO::Distance,
        >,
              query: Query<OdometerQuery<Measurement<DI, MI, MO, TO>, _>>| {
            // this queryable and wrapped children communicate via an AskPermission query
            // defined here, where no-one else can access the type
            struct AskPermission(usize);

            Ok(match query {
                // evaluate external invoke query
                Query::External(OdometerQuery::Invoke(meas)) => {
                    assert_elements_match!(DomainMismatch, &input_domain, &meas.input_domain);
                    assert_elements_match!(MetricMismatch, &input_metric, &meas.input_metric);
                    assert_elements_match!(MeasureMismatch, &output_measure, &meas.output_measure);

                    let enforce_sequentiality = Rc::new(RefCell::new(false));

                    let seq_wrapper = require_sequentiality.then(|| {
                        // Wrap any spawned queryables with a check that no new queries have been asked.
                        let child_id = query_count;
                        let mut self_ = self_.clone();

                        Wrapper::new_recursive_pre_hook(enclose!(
                            enforce_sequentiality,
                            move || {
                                if *enforce_sequentiality.borrow() {
                                    self_.eval_internal(&AskPermission(child_id))
                                } else {
                                    Ok(())
                                }
                            }
                        ))
                    });

                    // Account before accessing the data. A failed invocation may
                    // already have produced a private release during postprocessing.
                    if let Some(d_in) = &d_in {
                        let distance = meas.privacy_map.eval(d_in)?;
                        output_measure.accumulate(accumulator.as_mut().unwrap(), distance)?;
                    } else {
                        privacy_maps.push(meas.privacy_map.clone());
                    }
                    query_count += 1;

                    // Retain the result until sequentiality is enforced, even on error.
                    let answer = meas.invoke_wrap(&data, seq_wrapper);

                    // start enforcing sequentiality
                    *enforce_sequentiality.borrow_mut() = true;

                    // done!
                    Answer::External(OdometerAnswer::Invoke(answer?))
                }
                // evaluate external map query
                Query::External(OdometerQuery::PrivacyLoss(d_in_q)) => {
                    if let Some(d_in) = &d_in {
                        if d_in_q.total_cmp(d_in)? != Ordering::Equal {
                            return fallible!(
                                FailedFunction,
                                "d_in must match the d_in passed into the constructor"
                            );
                        }
                    }
                    let d_out = if let Some(accumulator) = &accumulator {
                        output_measure.accumulated(accumulator)?
                    } else {
                        let d_mids = privacy_maps
                            .iter()
                            .map(|m| m.eval(d_in_q))
                            .collect::<Fallible<_>>()?;
                        output_measure.compose(d_mids)?
                    };
                    Answer::External(OdometerAnswer::PrivacyLoss(d_out))
                }
                Query::Internal(query) => {
                    // check if the query is from a child queryable who is asking for permission to execute
                    if let Some(AskPermission(id)) = query.downcast_ref() {
                        // deny permission if the sequential odometer has moved on
                        if *id + 1 != query_count {
                            return fallible!(
                                FailedFunction,
                                "sequential odometer has received a new query"
                            );
                        }
                        // otherwise, return Ok to approve the change
                        return Ok(Answer::internal(()));
                    }

                    return fallible!(FailedFunction, "query not recognized");
                }
            })
        },
    )
}
