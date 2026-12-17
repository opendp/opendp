# partial b ary tree constructor

See documentation for
[`make_b_ary_tree()`](https://docs.opendp.org/reference/make_b_ary_tree.md)
for details.

## Usage

``` r
then_b_ary_tree(lhs, output_metric, leaf_count, branching_factor)
```

## Arguments

- lhs:

  The prior transformation or metric space.

- output_metric:

  L1 or L2 metric for the tree output.

- leaf_count:

  The number of leaf nodes in the b-ary tree.

- branching_factor:

  The number of children on each branch of the resulting tree. Larger
  branching factors result in shallower trees.

## Value

Transformation
