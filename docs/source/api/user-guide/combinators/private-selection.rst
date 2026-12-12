.. _private-selection:

Private Selection From Private Candidates
-----------------------------------------

:func:`~opendp.combinators.make_select_private_candidate_at_least` and
:func:`~opendp.combinators.make_select_private_candidate_best` select a candidate
from a measurement that releases pairs of ``(score, candidate)``.

The thresholded constructor returns the first candidate whose score meets a
public threshold. The best-candidate constructor selects the highest-scoring
candidate among a random number of repetitions. In both APIs ``mean_repetitions`` is
the second argument and bounds the expected number of repetitions.

The old ``make_select_private_candidate(measurement, stop_probability, threshold)``
remains available for compatibility, but is deprecated. It delegates to
``make_select_private_candidate_at_least`` with ``mean_repetitions = 1 / stop_probability``. The stopping
probability must be in ``(0, 1)`` and have a finite reciprocal.

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. code:: pycon

            >>> import opendp.prelude as dp
            >>> dp.enable_features("contrib")

    .. tab-item:: R
        :sync: r

        .. code:: r

            library(opendp)
            enable_features("contrib")

Thresholded Selection
~~~~~~~~~~~~~~~~~~~~~

In the thresholded setting, the constructor returns the first private candidate
whose score is at least the minimum score. This is useful when the score has a natural
accept/reject interpretation.

The following example constructs a private candidate mechanism whose score is a
private count and whose candidate is a private sum. The thresholded selector
returns the first candidate whose private count is at least ``23``.

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. code:: pycon

            >>> bounds = (0.0, 100.0)
            >>> range_ = max(abs(bounds[0]), bounds[1])
            >>> epsilon = 1.0
            >>> threshold = 23.0
            >>> input_space = (
            ...     dp.vector_domain(dp.atom_domain(T=float)),
            ...     dp.symmetric_distance(),
            ... )
            >>> meas_count = (
            ...     input_space
            ...     >> dp.t.then_count()
            ...     >> dp.m.then_laplace(scale=2.0 / epsilon)
            ... )
            >>> meas_sum = (
            ...     input_space
            ...     >> dp.t.then_impute_constant(0.0)
            ...     >> dp.t.then_clamp(bounds)
            ...     >> dp.t.then_sum()
            ...     >> dp.m.then_laplace(scale=2.0 * range_ / epsilon)
            ... )
            >>> meas_scored_candidate = dp.c.make_composition(
            ...     [meas_count, meas_sum]
            ... )
            >>> meas_threshold = dp.c.make_select_private_candidate_at_least(
            ...     meas_scored_candidate,
            ...     mean_repetitions=100.0,
            ...     min_score=threshold,
            ... )
            >>> meas_threshold.map(1) == 2 * meas_scored_candidate.map(1)
            True

    .. tab-item:: R
        :sync: r

        .. code:: r

            bounds <- c(0.0, 100.0)
            range_ <- max(abs(bounds[1]), bounds[2])
            epsilon <- 1.0
            threshold <- 23.0
            input_space <- c(
              vector_domain(atom_domain(.T = "f64")),
              symmetric_distance()
            )
            meas_count <- input_space |>
              then_count() |>
              then_laplace(scale = 2.0 / epsilon)
            meas_sum <- input_space |>
              then_impute_constant(0.0) |>
              then_clamp(bounds) |>
              then_sum() |>
              then_laplace(scale = 2.0 * range_ / epsilon)
            meas_scored_candidate <- make_composition(
              list(meas_count, meas_sum)
            )
            meas_threshold <- make_select_private_candidate_at_least(
              meas_scored_candidate,
              mean_repetitions = 100.0,
              min_score = threshold
            )
            meas_threshold(d_in = 1L)

For geometric repetitions and pure-DP measurements, thresholded private selection
has privacy loss at most ``2ε`` when the base mechanism has privacy loss ``ε``.
Other repetition laws are supported with the same accounting as best selection.
Both constructors use the same distribution and shape parameters.

Best-Of-K Selection
~~~~~~~~~~~~~~~~~~~

The best-candidate selector samples a repetition count and returns the
highest-scoring candidate among those repetitions.
The ``mean_repetitions`` parameter controls the expected number of repetitions,
and ``distribution`` determines the sampling distribution for the number of repetitions.

The default ``distribution="negative_binomial"`` supports ``-1 < eta <= 1``.
Omit ``eta`` for geometric repetitions (``eta=1``), or set ``eta=0`` for logarithmic
repetitions. Require finite ``mean_repetitions >= 1``.
The mean is an expectation bound, not a hard cap on invocations.
The negative-binomial rate parameter is rounded conservatively to floating-point
precision. In extreme cases, particularly when ``eta`` is very close to ``-1``,
the actual expected repetition count may be substantially smaller than requested.
Thresholded selection returns the first passing score or None; best selection
ignores NaN scores, favors the latest tied maximum, and returns None if no valid
score is drawn. Scores are converted to f64 in the bindings.
The privacy guarantee applies to the selected output only. Each invocation of the
base measurement must independently draw from the same distribution on the input.
Do not expose intermediate candidates, invocation counts, data-dependent timing,
or data-dependent failures separately. In particular, training callbacks should
not expose these through logging or other side effects.

For a pure-DP base measurement with privacy loss epsilon, best selection has
privacy loss at most (2 + eta) * epsilon. For example:

.. code:: pycon

    >>> meas_best = dp.c.make_select_private_candidate_best(
    ...     meas_scored_candidate, mean_repetitions=2.0, eta=0.5
    ... )
    >>> assert meas_best.map(1) >= meas_scored_candidate.map(1)

For negative-binomial repetitions, ``mean_repetitions=1`` invokes the base
measurement exactly once, with its privacy map unchanged.
