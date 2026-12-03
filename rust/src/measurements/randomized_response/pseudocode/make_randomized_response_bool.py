# type: ignore
def make_randomized_response_bool(prob: f64):
    # exactly the binary64 values in [0.5, 1], compared as bit patterns
    bits = prob.to_bits()
    if not (HALF_BITS <= bits <= ONE_BITS):  # |\label{line:range}|
        raise Exception("probability must be within [0.5, 1]")

    threshold = bernoulli_u64_threshold_from_bits(bits)  # |\label{line:threshold}|
    if prob == 1.0:
        c = float("inf")
    else:  # directed (interval) arithmetic, rounded up
        c = upper(ln(prob / (1 - prob)))  # |\label{line:epsilon}|

    def function(arg: bool, tape: u64) -> bool:  # |\label{line:fn}|
        return arg if tape < threshold else not arg

    def privacy_map(d_in: u32) -> f64:  # |\label{line:map}|
        return 0.0 if d_in == 0 else c

    return CertifiedMeasurement(
        AtomDomain(bool), DiscreteDistance(), MaxDivergence(), function, privacy_map
    ).into_measurement()  # |\label{line:erase}|
