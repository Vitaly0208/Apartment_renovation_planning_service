from datetime import date

import pytest

from estimates.models import Estimate


@pytest.mark.parametrize(("method", "status"), [
    ("active", "ACTIVE"), ("cancelled", "CANCELLED"), ("completed", "COMPLETED"),
])
def test_queryset_by_status(estimate_factory, method, status):
    records = {value: estimate_factory(status=value)
               for value in ("ACTIVE", "CANCELLED", "COMPLETED")}
    assert list(getattr(Estimate.objects, method)()) == [records[status]]


def test_queryset_by_date(estimate_factory):
    target = date(2025, 1, 2)
    expected = estimate_factory(estimate_date=target)
    estimate_factory(estimate_date=date(2025, 1, 3))
    estimate_factory()
    assert list(Estimate.objects.for_date(target)) == [expected]
