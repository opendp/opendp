# type: ignore
def make_select_private_candidate(
    measurement: Measurement,
    stop_probability: float,
    threshold: float,
) -> Measurement:
    if not 0 < stop_probability < 1:
        raise "stop_probability must be in (0, 1)"
    return make_select_private_candidate_at_least(
        measurement, 1 / stop_probability, threshold, Repetitions.Geometric
    )
