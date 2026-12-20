# gaussian threshold constructor

Make a Measurement that uses propose-test-release to release a hashmap
of counts.

## Usage

``` r
make_gaussian_threshold(
  input_domain,
  input_metric,
  scale,
  threshold,
  k = NULL,
  .MO = "Approximate<ZeroConcentratedDivergence>"
)
```

## Arguments

- input_domain:

  Domain of the input.

- input_metric:

  Metric for the input domain.

- scale:

  Noise scale parameter for the laplace distribution. `scale` ==
  standard_deviation / sqrt(2).

- threshold:

  Release noisy values strictly beyond this threshold in its signed
  direction.

- k:

  The noise granularity in terms of 2^k.

- .MO:

  Output Measure.

## Value

Measurement

## Details

This function takes a noise granularity in terms of 2^k. Larger
granularities are more computationally efficient, but have a looser
privacy map. If k is not set, k defaults to the smallest granularity.

Required features: `contrib`

[make_gaussian_threshold in Rust
documentation.](https://docs.rs/opendp/0.17.0/opendp/measurements/fn.make_gaussian_threshold.html)

**Citations:**

- [Rogers23 A Unifying Privacy Analysis Framework for Unknown Domain
  Algorithms in Differential Privacy](https://arxiv.org/abs/2309.09170)

- [CKS20 The Discrete Gaussian for Differential
  Privacy](https://arxiv.org/abs/2004.00010)

**Supporting Elements:**

- Input Domain: `DI`

- Output Type: `MI`

- Input Metric: `MO`

- Output Measure: `DI::Carrier`

**Proof Definition:**

[(Proof
Document)](https://docs.opendp.org/en/v0.17.0/proofs/rust/src/measurements/noise_threshold/distribution/gaussian/make_gaussian_threshold.pdf)
