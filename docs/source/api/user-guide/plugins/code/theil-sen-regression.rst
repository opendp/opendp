:orphan:

.. code:: pycon

    # enable-features
    >>> import opendp.prelude as dp
    >>> import numpy as np
    >>> from random import SystemRandom
    >>> dp.enable_features("contrib", "honest-but-curious")
    >>> input_domain = dp.numpy.array2_domain(num_columns=2, T=float)
    >>> metric = dp.symmetric_distance()
    >>> residual_domain = dp.vector_domain(dp.atom_domain(T=float, nan=False))
    >>> measure = dp.max_divergence()

    # /enable-features

    # pairwise-slopes
    >>> def pairwise_slopes(data):
    ...     indices = list(range(len(data)))
    ...     SystemRandom().shuffle(indices)
    ...     paired = data[indices[: len(indices) // 2 * 2]]
    ...     first, second = np.array_split(paired, 2)
    ...     with np.errstate(all="ignore"):
    ...         dx, dy = (second - first).T
    ...         valid = dx != 0
    ...         slopes = dy[valid] / dx[valid]
    ...     return slopes[np.isfinite(slopes)]
    ...
    >>> slopes = dp.t.make_user_transformation(
    ...     input_domain=input_domain,
    ...     input_metric=metric,
    ...     output_domain=residual_domain,
    ...     output_metric=metric,
    ...     function=pairwise_slopes,
    ...     stability_map=lambda d: 2 * d,
    ... )

    # /pairwise-slopes

    # residuals
    >>> def make_residuals(slope, bounds):
    ...     lower, upper = bounds
    ...     def residuals(data):
    ...         with np.errstate(all="ignore"):
    ...             values = data[:, 1] - slope * data[:, 0]
    ...         return np.nan_to_num(
    ...             values, nan=lower, posinf=upper, neginf=lower
    ...         )
    ...     return dp.t.make_user_transformation(
    ...         input_domain=input_domain,
    ...         input_metric=metric,
    ...         output_domain=residual_domain,
    ...         output_metric=metric,
    ...         function=residuals,
    ...         stability_map=lambda d: d,
    ...     )
    ...

    # /residuals

    # mechanism
    >>> slope_bounds = (-5.0, 5.0)
    >>> intercept_bounds = (-10.0, 10.0)
    >>> slope_measurement = slopes >> dp.m.then_private_quantile(
    ...     measure, np.linspace(*slope_bounds, 100), alpha=0.5, scale=1.0
    ... )
    >>> residual_median = (
    ...     (residual_domain, metric)
    ...     >> dp.m.then_private_quantile(
    ...         measure, np.linspace(*intercept_bounds, 100), alpha=0.5, scale=1.0
    ...     )
    ... )
    >>> compositor = dp.c.make_adaptive_composition(
    ...     input_domain,
    ...     metric,
    ...     measure,
    ...     d_in=1,
    ...     d_mids=[slope_measurement.map(1), residual_median.map(1)],
    ... )
    >>> compositor.map(1) > 0
    True

    # /mechanism

    # release
    >>> rng = np.random.default_rng(1)
    >>> x = rng.normal(size=100)
    >>> y = 2 * x + 1 + rng.normal(size=100, scale=0.5)
    >>> queryable = compositor(np.column_stack([x, y]))
    >>> slope = queryable(slope_measurement)
    >>> intercept = queryable(
    ...     make_residuals(slope, intercept_bounds) >> residual_median
    ... )
    >>> slope_bounds[0] <= slope <= slope_bounds[1]
    True
    >>> intercept_bounds[0] <= intercept <= intercept_bounds[1]
    True

    # /release
