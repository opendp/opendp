import pytest


def test_logistic_regression_lazy_export():
    pytest.importorskip("sklearn")
    from opendp.extras import sklearn
    from opendp.extras.sklearn.linear_model import LogisticRegression
    from opendp.extras.sklearn.linear_model._logistic_regression import (
        LogisticRegression as implementation,
    )

    assert sklearn.__getattr__("linear_model").LogisticRegression is implementation
    assert LogisticRegression is implementation
