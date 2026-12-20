# Compute the privacy map of a complete sample-level analysis after uniform sampling without replacement. This is an accounting utility, not a combinator.

Both the input (sample) metric and the population metric are
ChangeOneDistance. The returned function applies a conservative
group-privacy bound at all larger population distances.

## Usage

``` r
amplify_without_replacement(
  input_metric,
  output_measure,
  privacy_map,
  population_size,
  sample_size
)
```

## Arguments

- input_metric:

  ChangeOneDistance on the fixed-size sample.

- output_measure:

  MaxDivergence or Approximate.

- privacy_map:

  Privacy map for the complete analysis of the sample.

- population_size:

  Number of records in the fixed-size population.

- sample_size:

  Number of records sampled without replacement.

## Value

Function

## Details

Required features: `contrib`, `honest-but-curious`

[amplify_without_replacement in Rust
documentation.](https://docs.rs/opendp/0.17.0/opendp/combinators/fn.amplify_without_replacement.html)

**Why honest-but-curious?:**

The privacy guarantees are only valid if the input dataset is a simple
random sample without replacement from a population with
`population_size` records, drawn independently of the data. Sample
membership must not be disclosed, and the supplied privacy map must
account for all releases involving the sample.
