Theil-Sen Regression
====================

This example demonstrates how transformation plugins and adaptive composition can be combined to build a differentially private Theil-Sen-style regression estimator.

.. note::

    To use Theil-Sen in Python, use :class:`~opendp.extras.sklearn.linear_model.TheilSenRegressor`.
    This example implements the underlying algorithm with plugins for illustration.

The estimator first privately estimates a slope from a random disjoint matching,
then privately estimates the intercept as the median residual at that slope.
The bounds specify public candidates for the two coefficients, not bounds on the data.

Enable plugin-related features and define the input and output spaces:

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. literalinclude:: code/theil-sen-regression.rst
            :language: python
            :dedent:
            :start-after: # enable-features
            :end-before: # /enable-features

    .. tab-item:: R
        :sync: r

        .. literalinclude:: code/theil-sen-regression.R
            :language: r
            :start-after: # enable-features
            :end-before: # /enable-features

1. Pairwise Slopes
------------------

Randomly pair records without replacement, omitting one uniformly random record if the size is odd.
Each pair contributes its slope; vertical pairs and non-finite slopes are discarded.
For add/remove adjacency, the two matchings can be coupled so that at most one slope is replaced
or added. The output symmetric distance is therefore at most twice the input distance.

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. literalinclude:: code/theil-sen-regression.rst
            :language: python
            :dedent:
            :start-after: # pairwise-slopes
            :end-before: # /pairwise-slopes

    .. tab-item:: R
        :sync: r

        .. literalinclude:: code/theil-sen-regression.R
            :language: r
            :start-after: # pairwise-slopes
            :end-before: # /pairwise-slopes

2. Residuals
------------

Given a fixed slope, compute the residual of each row.
Replace non-finite residuals by public endpoints of the intercept interval.
Each input row contributes exactly one residual, so the stability map is the identity.

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. literalinclude:: code/theil-sen-regression.rst
            :language: python
            :dedent:
            :start-after: # residuals
            :end-before: # /residuals

    .. tab-item:: R
        :sync: r

        .. literalinclude:: code/theil-sen-regression.R
            :language: r
            :start-after: # residuals
            :end-before: # /residuals

3. Adaptive Composition
-----------------------

Construct two private median measurements using public candidate grids.
The second measurement depends on the first private release, so use
:ref:`adaptive-composition` to enforce the privacy budget of each query.
For this example, choose the quantile noise scale directly and use the resulting
privacy maps to determine the two stage budgets. The residual privacy map is
independent of the slope, so its budget can be calculated directly from the residual median.

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. literalinclude:: code/theil-sen-regression.rst
            :language: python
            :dedent:
            :start-after: # mechanism
            :end-before: # /mechanism

    .. tab-item:: R
        :sync: r

        .. literalinclude:: code/theil-sen-regression.R
            :language: r
            :start-after: # mechanism
            :end-before: # /mechanism

4. Run a Private Release
------------------------

Apply the compositor to synthetic data, release the slope, then construct and submit
the residual measurement at that private slope. The result is a slope and intercept.

.. tab-set::

    .. tab-item:: Python
        :sync: python

        .. literalinclude:: code/theil-sen-regression.rst
            :language: python
            :dedent:
            :start-after: # release
            :end-before: # /release

    .. tab-item:: R
        :sync: r

        .. literalinclude:: code/theil-sen-regression.R
            :language: r
            :start-after: # release
            :end-before: # /release
