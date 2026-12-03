# type: ignore
def new_fully_adaptive_composition_queryable(
    input_domain: DI,
    input_metric: MI,
    output_measure: MO,
    d_in: Option[MI_Distance],
    data: DI_Carrier,
) -> OdometerQueryable[Measurement[DI, MI, MO, TO], TO, MO_Distance]:

    require_sequentiality = matches(
        output_measure.composability(Adaptivity.FullyAdaptive), Composability.Sequential
    )

    privacy_maps = []  # `\label{mutable-state}`
    accumulator = output_measure.new_accumulator() if d_in is not None else None
    query_count = 0

    def transition(  # `\label{transition}`
        self_: OdometerQueryable[Measurement[DI, MI, MO, TO], TO, MO_Distance],
        query: Query[OdometerQuery[Measurement[DI, MI, MO, TO]]],
    ):
        nonlocal query_count
        # this queryable and wrapped children communicate via an AskPermission query
        # defined here, where no-one else can access the type
        @dataclass
        class AskPermission:
            id: usize

        match query:
            # evaluate external invoke query
            case Query.External(
                OdometerQuery.Invoke(meas)
            ):  # `\label{query-wrapper-def}`
                assert_elements_match(  # `\label{domain-check}`
                    DomainMismatch, input_domain, meas.input_domain
                )

                assert_elements_match(  # `\label{metric-check}`
                    MetricMismatch, input_metric, meas.input_metric
                )

                assert_elements_match(  # `\label{measure-check}`
                    MeasureMismatch, output_measure, meas.output_measure
                )

                enforce_sequentiality = False

                if require_sequentiality:
                    # when the output measure doesn't allow concurrent composition,
                    # wrap any interactive queryables spawned.
                    # This way, when the child gets a query it sends an AskPermission query
                    # to this parent queryable, giving this sequential odometer queryable
                    # a chance to deny the child permission to execute
                    child_id = query_count

                    def callback():
                        if enforce_sequentiality:
                            return self_.eval_internal(AskPermission(child_id))
                        else:
                            return ()

                    seq_wrapper = Wrapper.new_recursive_pre_hook(  # `\label{pre-hook}`
                        callback
                    )
                else:
                    seq_wrapper = None

                # Reserve the privacy loss before invoking the measurement.
                # A fallible postprocessor cannot refund an internal release.
                if d_in is not None:  # `\label{child-privacy-map}`
                    output_measure.accumulate(accumulator, meas.privacy_map.eval(d_in))
                else:
                    privacy_maps.push(meas.privacy_map)
                query_count += 1

                try:
                    answer = meas.invoke_wrap(data, seq_wrapper)  # `\label{invoke}`
                finally:
                    enforce_sequentiality = True

                return Answer.External(OdometerAnswer.Invoke(answer))

            # evaluate external privacy loss query
            case Query.External(OdometerQuery.PrivacyLoss(d_in_q)):
                if d_in is not None and d_in_q.total_cmp(d_in) != Ordering.Equal:
                    raise ValueError("d_in must match")  # `\label{d-in-check}`
                if accumulator is not None:
                    d_out = output_measure.accumulated(accumulator)
                else:
                    d_mids = [m.eval(d_in_q) for m in privacy_maps]
                    d_out = output_measure.compose(d_mids)
                return Answer.External(OdometerAnswer.Map(d_out))

            case Query.Internal(query):
                # Check if the query is from a child queryable
                #     who is asking for permission to execute
                if isinstance(query, AskPermission):  # `\label{ask-permission-handler}`
                    # deny permission if the sequential odometer has moved on
                    if query.id + 1 != query_count:
                        raise ValueError("sequential odometer has received a new query")

                    # otherwise, return Ok to approve the change
                    return Answer.internal(())

                raise ValueError("query not recognized")

    return Queryable.new(transition)  # `\label{queryable}`
