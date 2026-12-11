from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from estimates.forms import EstimateForm


@pytest.mark.parametrize(("field", "value"), [
    ("materials_cost", "-1"), ("status", "UNKNOWN"), ("room", "0"),
])
def test_invalid_estimate_fields(estimate_data, field, value):
    form = EstimateForm(estimate_data | {field: value})
    assert not form.is_valid()
    assert field in form.errors


def test_future_date_rejected(estimate_data):
    date = timezone.localdate() + timedelta(days=1)
    form = EstimateForm(estimate_data | {"estimate_date": date})
    assert not form.is_valid()
    assert "estimate_date" in form.errors


@pytest.mark.parametrize("existing_status", ["ACTIVE", "CANCELLED"])
def test_historical_date_and_same_room_allowed(
        estimate_factory, estimate_data, existing_status):
    date = timezone.localdate() - timedelta(days=1)
    existing = estimate_factory(status=existing_status, estimate_date=date)
    for instance in (None, existing):
        form = EstimateForm(estimate_data | {"estimate_date": date}, instance=instance)
        assert form.is_valid(), form.errors
        assert form.save(commit=False).total == Decimal("16.00")
