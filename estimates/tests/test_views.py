import pytest
from django.urls import reverse

from estimates.models import Estimate


def test_list_excludes_other_owner(signed_in, estimate, estimate_factory, other_estimate):
    second = estimate_factory()
    response = signed_in.get(reverse("estimates:estimates_list"))
    assert response.status_code == 200
    assert [row["id"] for row in response.context["estimates"]] == [estimate.pk, second.pk]


def test_second_owner_list(client, other, other_estimate, estimate):
    client.force_login(other)
    response = client.get(reverse("estimates:estimates_list"))
    assert response.status_code == 200
    assert [row["id"] for row in response.context["estimates"]] == [other_estimate.pk]


def test_detail_context_and_missing(signed_in, estimate, room):
    response = signed_in.get(reverse("estimates:estimate_detail", args=[estimate.pk]))
    assert response.status_code == 200
    assert response.context["estimate"] == estimate
    assert room.name in response.content.decode()
    missing = reverse("estimates:estimate_detail", args=[estimate.pk + 100])
    assert signed_in.get(missing).status_code == 404


@pytest.mark.parametrize("name", ["estimates_list", "estimate_detail", "estimate_edit"])
def test_guest_redirect(client, name):
    args = [] if name == "estimates_list" else [1]
    url = reverse(f"estimates:{name}", args=args)
    response = client.get(url)
    assert response.status_code == 302
    assert response.url == f"{reverse('accounts:login')}?next={url}"


@pytest.mark.parametrize(("method", "name"), [
    ("get", "estimate_detail"), ("get", "estimate_edit"),
    ("post", "estimate_edit"), ("post", "estimate_cancel"),
])
def test_foreign_estimate_unchanged(signed_in, other_estimate, estimate_data, method, name):
    before = Estimate.objects.filter(pk=other_estimate.pk).values().get()
    url = reverse(f"estimates:{name}", args=[other_estimate.pk])
    response = getattr(signed_in, method)(url, estimate_data | {"status": "CANCELLED"})
    assert response.status_code == 404
    assert Estimate.objects.filter(pk=other_estimate.pk).values().get() == before


@pytest.mark.parametrize(("status", "expected"), [
    ("ACTIVE", "CANCELLED"), ("CANCELLED", "CANCELLED"), ("COMPLETED", "COMPLETED"),
])
def test_cancel_is_post_only_and_preserves_terminal_status(
        signed_in, estimate_factory, status, expected):
    estimate = estimate_factory(status=status)
    url = reverse("estimates:estimate_cancel", args=[estimate.pk])
    assert signed_in.get(url).status_code == 405
    estimate.refresh_from_db()
    assert estimate.status == status
    assert signed_in.post(url).status_code == 302
    estimate.refresh_from_db()
    assert estimate.status == expected


def test_edit_preserves_owner_and_record_count(
        signed_in, estimate, estimate_data, other, owner):
    url = reverse("estimates:estimate_edit", args=[estimate.pk])
    before = Estimate.objects.count()
    response = signed_in.post(url, estimate_data | {"note": "Смета уточнена",
                                                     "owner": other.pk})
    assert response.status_code == 302
    estimate.refresh_from_db()
    assert estimate.note == "Смета уточнена"
    assert estimate.owner == owner
    assert Estimate.objects.count() == before
