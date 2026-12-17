# fully adaptive composition constructor

Construct an odometer that can spawn a compositor queryable.

## Usage

``` r
make_fully_adaptive_composition(
  input_domain,
  input_metric,
  output_measure,
  d_in = NULL
)
```

## Arguments

- input_domain:

  indicates the space of valid input datasets

- input_metric:

  how distances are measured between members of the input domain

- output_measure:

  how privacy is measured

- d_in:

  optional maximum distance between adjacent input datasets

## Value

Odometer

## Details

Every invocation that passes supporting-element validation is accounted
for, including invocations whose postprocessing returns an error.

Required features: `contrib`

[make_fully_adaptive_composition in Rust
documentation.](https://docs.rs/opendp/0.17.0/opendp/combinators/fn.make_fully_adaptive_composition.html)

**Citations:**

- [WRRW23 Fully Adaptive Composition in Differential
  Privacy](https://arxiv.org/abs/2203.05481)

- [VZ23 Concurrent Composition Theorems for Differential
  Privacy](http://dx.doi.org/10.1145/3564246.3585241)

- [HSTVVXZ23 Concurrent Composition for Interactive Differential Privacy
  with Adaptive Privacy-Loss
  Parameters](https://arxiv.org/abs/2309.05901)

**Supporting Elements:**

- Input Domain `DI`

- Input Metric `MI`

- Output Measure `MO`

- Query `Measurement<DI, MI, MO, TO>`

- Answer `TO`

**Proof Definition:**

[(Proof
Document)](https://docs.opendp.org/en/v0.17.0/proofs/rust/src/combinators/sequential_composition/fully_adaptive/make_fully_adaptive_composition.pdf)
