from django.contrib.auth.models import Permission
from django.urls import reverse


def test_statistics_counts_statuses(signed_in, owner, estimate_factory):
    url = reverse("estimates:statistics")
    assert signed_in.get(url).status_code == 403
    owner.user_permissions.add(Permission.objects.get(
        content_type__app_label="estimates", codename="view_statistics"))
    for status in ("ACTIVE", "CANCELLED", "COMPLETED"):
        estimate_factory(status=status)
    response = signed_in.get(url)
    assert response.status_code == 200
    summary = response.context["summary"]
    assert [summary[key] for key in ("count", "active", "cancelled", "completed")] == [
        3, 1, 1, 1]
