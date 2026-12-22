Welcome
=======

What is differential privacy?
-----------------------------

Differential privacy is a rigorous mathematical definition of privacy.
Consider an algorithm that analyzes a dataset and releases statistics:
The algorithm is differentially private if by looking at the output,
you cannot tell whether any individual's data was included in the original dataset or not.
Differential privacy achieves this by carefully injecting random noise into the released statistics to hide the effects of each individual.

For more background on differential privacy and its applications
see the OpenDP Project's `Educational Resources <https://learning.opendp.org/>`_,
and `Hands-On Differential Privacy <https://www.oreilly.com/library/view/hands-on-differential-privacy/9781492097730/>`_,
which is co-authored by the OpenDP Library architect

Why OpenDP?
-----------

* OpenDP is based on a `solid conceptual framework <https://opendp.org/files/2025/11/opendp_programming_framework_11may2020_1_01.pdf>`_ for expressing privacy-aware computations.
* OpenDP is built on a Rust core for memory and thread safety and performance.
* OpenDP has a process for `independent review <https://opendp.org/proof-review-board/>`_ of algorithms and implementations.
* OpenDP has performed well in independent security audits. (`2023 audit <https://www.sri.inf.ethz.ch/publications/lokna2023groupandattack>`_, `2026 audit <https://arxiv.org/pdf/2602.17454>`_)
* OpenDP supports a range of differential privacy algorithms.
* OpenDP has bindings for Python and R, both built on the same Rust core for consistency and security.
* OpenDP is a `community effort <https://opendp.org/what-we-do/>`_ and is not owned or directed by a single corporation.

That said, OpenDP is not the best tool for every job.
In particular, it is a fairly low-level interface:
There are other projects which try to make it easy to add
differential privacy to existing SQL interfaces or ML frameworks.
Two other libraries hosted by the OpenDP Project are
`Tumult Analytics and SmartNoise SDK <https://opendp.org/tools/>`_.

Who is using OpenDP?
--------------------

Some of the applications of OpenDP in healthcare, government, and tech include:

..
  These are also interesting, but aren't mature enough to advertise.

  dpmm: Differentially Private Marginal Models, a Library for Synthetic Tabular Data Generation
  "dpmm is a Python library that implements state-of-the-art Differentially Private Marginal Models for generating synthetic tabular data."
  https://arxiv.org/abs/2506.00322
  https://github.com/sassoftware/dpmm

  Munzir (مُنذِر) — Sovereign Heat Early Warning & Occupational Resilience Platform
  "A calibrated, explainable, privacy-preserving multi-hazard early warning system designed for UAE public health, municipal authorities, and occupational safety directors to detect microclimate heat stress, sub-clinical organ damage, and compound environmental hazards days before peak hospital impact."
  https://github.com/FANGxPC/munzir-early-warning-system

  DPSQL+
  The authors are happy to have their work publicized but want to emphasize that it is a prototype.
  "DPSQL+ is a prototype library that provides a SQL-like interface for querying sensitive data, along with privacy budget management based on differential privacy."
  https://github.com/lycorp-jp/DPSQL_Plus
  https://arxiv.org/abs/2602.22699
  https://www.lycorp.co.jp/en/

  Veil Analytics
  "Useful answers. Protected people. A differentially private analytics platform. Run aggregate queries over sensitive data without releasing raw records — and without pretending the answers are exact."
  https://github.com/JawadGigyani/Veil-Analytics

  Bússola
  "Benchmarking for companies that can't share their data with each other."
  https://github.com/jorgel-mendes/bussola

  Privacy-First Media Mix Modeling Toolkit
  "This repository provides a privacy-first toolkit for media mix modeling (MMM) that demonstrates how to build effective marketing analytics while respecting individual privacy through formal privacy-preserving mechanisms."
  https://github.com/Dennis-J-Carroll/privacy-first-media-mix-modeling-toolkit

  Omniscope from Visokio
  "the block adds Laplace noise to individual numeric and date values rather than doing DP aggregate queries"
  https://visokio.com/
  https://github.com/visokio/omniscope-custom-blocks

* The `Complex Analytics and Scalable Processing (CASP) Research Lab <https://sites.bu.edu/casp/>`_ at Boston University developed a `pipeline with OpenDP <https://github.com/CASP-Systems-BU/eeo-toolkit>`_ to generate the Massachusetts Workforce Data Reports in `2025 <https://www.mass.gov/info-details/2025-massachusetts-workforce-data-report-dashboard>`_ and `2026 <https://www.mass.gov/info-details/2026-massachusetts-workforce-data-report-dashboard>`_.
* `FLAME (Federated Learning and Analysis in Medicine) <https://privateaim.de/flame>`_ from `PrivateAIM (Privacy-Preserving Analytics in Medicine) <https://privateaim.de/>`_ in Germany used OpenDP in their `node-storage-service <https://github.com/PrivateAIM/node-storage-service>`_.
* `P2PFL <https://github.com/p2pfl/p2pfl>`_ used OpenDP for federated learning over P2P networks.
* `Philterd <https://philterd.ai/>`_ used OpenDP to `release PII count aggregations with DP <https://github.com/philterd/philter-diffuse>`_.
* Researchers at Hebrew University and the University of Waterloo used OpenDP for `Repairing Privately Generated Synthetic Data with Integrity and Statistical Constraints <https://github.com/ItayChairmanHuji/PrivateSyntheticDataRepair/blob/main/full_version.pdf>`_.
* The `UN High Commissioner for Refugees (UNHCR) <https://www.unhcr.org>`_ used OpenDP to explore the creation of `synthetic microdata for refugee populations <https://microdata.unhcr.org/index.php/synthetic-data>`_.
* The `Swiss Federal Statistical Office <https://www.bfs.admin.ch/bfs/en/home.html>`_ used OpenDP to prototype tools to `release income statistics <https://www.bfs.admin.ch/bfs/en/home/dscc/blog/2024-02-opendp.html>`_ and has built `Lomas <https://github.com/dscc-admin-ch/lomas>`_, a platform for remote data science that integrates with OpenDP.
* `OpenMined <https://openmined.org>`_ used OpenDP as part of PySyft deployments with Microsoft and DailyMotion, with pilots at multiple national statistical organizations.
* Researchers at `Microsoft <https://microsoft.com>`_ used OpenDP to construct a `United States Broadband Percentages Database <https://github.com/microsoft/USBroadbandUsagePercentages>`_.
* Researchers at `Harvard Business School <https://www.hbs.edu/>`_ and `Microsoft <https://microsoft.com>`_ used OpenDP to create `a detailed atlas of internet usage in the US <https://www.nber.org/papers/w32932>`_ and found substantial disparities between urban and rural areas, and even within cities.
* `LiveRamp <https://liveramp.com>`_ used OpenDP to `support COVID research <https://www.linkedin.com/posts/keng-he_activity-6789741749498605568-Y3hW/>`_.
* Researchers with the `Christchurch Call Initiative on Algorithmic Outcomes <https://www.christchurchcall.org/cciao/>`_ used OpenDP to `audit recommender algorithms <https://www.christchurchcall.org/api/media/file/Christchurch-Call-AI-Transparency-in-Practice-Report-October-2024-1.pdf>`_.

Let us know if you have an example to add!

What next?
----------

There are multiple tracks through the documentation:

* New users of the library should begin with :doc:`getting-started/index`.
* If you want to understand how the pieces provided by OpenDP work together, see :doc:`api/user-guide/index`
* For Python, R, and Rust API references, see the :doc:`api/index`.
* If you learn better from examples, check out the `OpenDP Cookbook <https://cookbook.opendp.org/>`_.
* Finally, if you're joining the project, see :doc:`contributing/index`.

.. toctree::
  :hidden:

  getting-started/index
  api/user-guide/index
  api/index
  contributing/index
