:orphan:

.. code:: pycon

    # unit-of-privacy
    >>> import opendp.prelude as dp
    >>> import polars as pl
    >>> dp.enable_features("contrib")

    >>> privacy_unit = dp.unit_of(contributions=1)
    >>> privacy_unit
    (SymmetricDistance(), 1)

    # /unit-of-privacy


    # privacy-loss
    >>> privacy_loss = dp.loss_of(epsilon=1.0)
    >>> privacy_loss
    (MaxDivergence, 1.0)

    # /privacy-loss


    # public-info
    >>> bounds = (0, 100)
    >>> max_students = 2000

    # /public-info


    # mediate
    >>> from random import Random
    >>> rng = Random(42)
    >>> data = pl.LazyFrame({"score": [rng.randint(0, 100) for _ in range(1000)]})

    >>> context = dp.Context.compositor(
    ...     data=data,
    ...     privacy_unit=privacy_unit,
    ...     privacy_loss=privacy_loss,
    ...     split_evenly_over=2,
    ...     margins=[dp.polars.Margin(max_length=max_students)],
    ... )
    >>> del data

    # /mediate


    # count
    >>> count_query = context.query().select(dp.len(signed=True))
    >>> summary = count_query.summarize(alpha=0.05)
    >>> summary.select("scale", "accuracy").row(0)  # doctest: +NUMBER
    (2.0, 6.43)
    >>> dp_count = count_query.release().collect().item()

    # /count


    # mean
    >>> sum_query = context.query().select(pl.col("score").dp.sum(bounds=bounds))
    >>> dp_sum = sum_query.release().collect().item()
    >>> dp_mean = dp_sum / max(1, dp_count)

    # /mean
