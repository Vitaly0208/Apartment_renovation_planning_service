import pytest
from django.urls import resolve, reverse


@pytest.mark.parametrize(("name", "kwargs", "url"), [
    ("estimates_list", {}, "/estimates/"),
    ("estimate_detail", {"estimate_id": 12}, "/estimates/12/"),
    ("estimate_edit", {"estimate_id": 12}, "/estimates/12/edit/"),
    ("estimate_cancel", {"estimate_id": 12}, "/estimates/12/cancel/"),
])
def test_named_routes(name, kwargs, url):
    qualified_name = f"estimates:{name}"
    assert reverse(qualified_name, kwargs=kwargs) == url
    assert resolve(url).view_name == qualified_name
