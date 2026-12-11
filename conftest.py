from decimal import Decimal

import pytest

from estimates.models import Estimate, User
from rooms.models import Room


@pytest.fixture
def password():
    return "Training-pass-76931"


@pytest.fixture
def owner(db, django_user_model, password):
    return django_user_model.objects.create_user(
        "owner", email="owner@example.org", password=password)


@pytest.fixture
def other(db, django_user_model):
    return django_user_model.objects.create_user("other")


@pytest.fixture
def signed_in(client, owner):
    client.force_login(owner)
    return client


@pytest.fixture
def room(db):
    return Room.objects.create(name="Кухня", length=4, width=3, height=2)


@pytest.fixture
def customer(db):
    return User.objects.create(name="Анна", email="customer@example.org", phone="123")


@pytest.fixture
def estimate_factory(room, customer, owner):
    def create(**overrides):
        fields = {"room": room, "user": customer, "owner": owner,
                  "materials_cost": Decimal("12.50"), "total": Decimal("12.50")}
        return Estimate.objects.create(**(fields | overrides))
    return create


@pytest.fixture
def estimate(estimate_factory):
    return estimate_factory()


@pytest.fixture
def other_estimate(estimate_factory, other):
    return estimate_factory(owner=other)


@pytest.fixture
def estimate_data(room, customer):
    return {"room": room.pk, "user": customer.pk, "status": "DRAFT",
            "materials_cost": "12.50", "works_cost": "3.50"}
