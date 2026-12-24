Typical Workflow
================

.. note::

    The rest of this tutorial will focus exclusively on the Context API in Python,
    but OpenDP also offers a lower-level Framework API for both Python and R.
    See :doc:`../api/user-guide/api-comparison/index` for more details.

A differentially private analysis in OpenDP typically has the following steps:

1. Identify the unit of privacy
2. Set privacy loss parameters
3. Collect public information
4. Mediate access to data
5. Submit DP queries

.. Diagram source: https://docs.google.com/drawings/d/1W4l9x3UM3hbVLWlC0nzijqgaQ31wY5ERebp8jkYy1yc/edit

.. image:: code/typical-workflow-diagram.svg
    :width: 60%
    :alt: Diagram representing typical data flow with OpenDP, from a raw CSV to a differentially private release.

We'll estimate the average score on a test worth 100 points.
Each student takes the test once, so each row represents one student.

OpenDP uses `Polars <https://pola.rs/>`_ to work with dataframes.
This functionality is not enabled by default.


.. tab-set::

    .. tab-item:: Python
        :sync: python

        Add ``[polars]`` to the package installation to enable Polars functionality.

        .. prompt:: bash

            pip install 'opendp[polars]'

        This installs the specific version of the Python Polars package that is compatible with the OpenDP Library.

    .. tab-item:: R
        :sync: r

        OpenDP does not currently support Polars in R.
        For the current status of this, see `issue #1872 <https://github.com/opendp/opendp/issues/1872>`_.

    .. tab-item:: Rust
        :sync: rust

        Add ``"polars"`` to the features of the ``opendp`` dependency in your ``Cargo.toml``.

1. Identify the Unit of Privacy
-------------------------------

The first step in a differentially private analysis is to determine what you are protecting: the unit of privacy.

Releases on the data should conceal the addition or removal of any one individual's data.
Assuming you know an individual may contribute at most one row to the data set,
then the unit of privacy corresponds to one row contribution.

.. tab-set::

    .. tab-item:: Python
        :sync: context

        .. literalinclude:: code/typical-workflow-context.rst
            :language: python
            :dedent:
            :start-after: unit-of-privacy
            :end-before: /unit-of-privacy

The privacy unit specifies how distances are computed between two data sets (``input_metric``), and how large the distance can be (``d_in``).

Broadly speaking, differential privacy can be applied to any medium of data for which you can define a unit of privacy. In other contexts, the unit of privacy may correspond to multiple rows, a user ID, or nodes or edges in a graph.

The unit of privacy may also be more general or more precise than a single individual.

* *more general*: unit of privacy is an entire household, or a company
* *more precise*: unit of privacy is a person-month, or device

It is highly recommended to choose a unit of privacy that is at least as general as an individual.

2. Set Privacy Loss Parameters
------------------------------

Next, you should determine what level of privacy protection to provide to your units of privacy. This choice may be governed by a variety of factors, such as the amount of harm that individuals could experience if their data were revealed, and your ethical and legal obligations as a data custodian.

The level of privacy afforded to units of privacy in a data set is quantified by *privacy loss parameters*. Under *pure* differential privacy, there is a single privacy-loss parameter, typically denoted epsilon (ε). Epsilon is a non-negative number, where larger values afford less privacy. Epsilon can be viewed as a proxy for the worst-case risk to a unit of privacy. It is customary to refer to a data release with such bounded risk as epsilon-differentially private (ε-DP).

A common rule-of-thumb is to limit ε to 1.0, but this limit will vary depending on the considerations mentioned above. See the `Deployments Registry <https://registry.opendp.org/deployments-registry/>`_ for examples of parameters used by real-world applications.

.. tab-set::

    .. tab-item:: Python
        :sync: context

        .. literalinclude:: code/typical-workflow-context.rst
            :language: python
            :dedent:
            :start-after: privacy-loss
            :end-before: /privacy-loss

The privacy loss specifies how distances are measured between distributions (``privacy_measure``), and how large the distance can be (``d_out``).

3. Collect Public Information
-----------------------------

The next step is to identify public information about the data set. This could include:

* Information that is invariant across all potential input data sets
* Information that is publicly available from other sources
* Information from other DP releases

The grading scale tells us that scores range from 0 to 100.
Suppose the school also has a public enrollment cap of 2,000 students.
This gives us an upper bound on the number of rows without revealing how many students took the test.

.. tab-set::

    .. tab-item:: Python
        :sync: context

        .. literalinclude:: code/typical-workflow-context.rst
            :language: python
            :dedent:
            :start-after: public-info
            :end-before: /public-info

A data invariant is information about your data set that you are explicitly choosing not to protect, typically because it is already public or non-sensitive. Be careful, if an invariant does contain sensitive information, then you risk violating the privacy of individuals in your data set.

On the other hand, using public information significantly improves the utility of your results.

4. Mediate Access to Data
-------------------------

For this example, we generate synthetic scores in a Polars ``LazyFrame``.
The ``Margin`` gives OpenDP the row bound it needs to check for overflow when summing scores.
With real data, a trusted curator should load the data and give analysts
access through the OpenDP ``Context``. See :doc:`tabular-data/index` for
guidance on loading data from a file.

.. tab-set::

    .. tab-item:: Python
        :sync: context

        .. literalinclude:: code/typical-workflow-context.rst
            :language: python
            :dedent:
            :start-after: mediate
            :end-before: /mediate

        ``dp.Context.compositor`` creates an adaptive composition measurement.
        You can now submit up to two queries to ``context``, in the form of measurements.

Splitting the total budget of ε = 1 evenly gives each query ε = 0.5.


5. Submit DP Queries
--------------------

You can now create differentially private releases.
First, estimate the number of students. The query summary shows the noise
scale and accuracy without spending privacy budget. With ``alpha=0.05``,
the noisy count is within about 6.43 of the true count with at least
95% probability. Calling ``release()``
spends the first half of the budget. Use ``collect().item()`` to get the
single value from the result.

.. tab-set::

    .. tab-item:: Python
        :sync: context

        .. literalinclude:: code/typical-workflow-context.rst
            :language: python
            :dedent:
            :start-after: count
            :end-before: /count

Next, release a noisy sum of the scores using the public bounds.
Divide by the noisy count to estimate the mean. The noisy count can be
zero or negative, so we use a denominator of at least one.
This calculation uses only the two releases and spends no additional privacy budget.

.. tab-set::

    .. tab-item:: Python
        :sync: context

        .. literalinclude:: code/typical-workflow-context.rst
            :language: python
            :dedent:
            :start-after: mean
            :end-before: /mean

Other features
--------------

The OpenDP Library supports more statistics, like the variance, various ways to compute histograms and quantiles, and PCA. The library also supports other mechanisms like the Gaussian Mechanism, which provides tighter privacy accounting when releasing a large number of queries, the Thresholded Laplace Mechanism, for releasing counts on data sets with unknown key sets, and variations of randomized response.
