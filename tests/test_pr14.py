import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import django
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "apartment_renovation.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase
from django.test.utils import (
    setup_databases, setup_test_environment, teardown_databases, teardown_test_environment,
)

from estimates.models import Estimate, User
from rooms.models import Room


@pytest.fixture(scope="module", autouse=True)
def database():
    setup_test_environment()
    config = setup_databases(verbosity=0, interactive=False)
    yield
    teardown_databases(config, verbosity=0)
    teardown_test_environment()


class AccountsTests(TestCase):
    def test_account_lifecycle(self):
        password = "Starting-pass-7631"
        signup = "/accounts/signup/"
        self.assertContains(self.client.get("/"), signup)
        self.assertRedirects(self.client.get("/accounts/profile/"),
                             "/accounts/login/?next=/accounts/profile/")
        self.assertRedirects(self.client.post(signup, {
            "username": "student", "email": "Student@example.org",
            "password1": password, "password2": password,
        }), "/accounts/signup/done/")
        self.assertContains(self.client.post(signup, {
            "username": "duplicate", "email": "STUDENT@example.org",
            "password1": password, "password2": password,
        }), "Этот адрес уже используется")
        self.assertRedirects(self.client.post("/accounts/login/", {
            "username": "student", "password": password,
        }), "/estimates/")
        self.assertContains(self.client.get("/"), "Мои сметы")
        self.assertRedirects(self.client.post("/accounts/profile/", {
            "first_name": "Виталий", "email": "new@example.org",
        }), "/accounts/profile/")
        account = get_user_model().objects.get(username="student")
        self.assertEqual((account.first_name, account.email), ("Виталий", "new@example.org"))
        changed = "Changed-pass-8321"
        self.assertRedirects(self.client.post("/accounts/password/change/", {
            "old_password": password, "new_password1": changed, "new_password2": changed,
        }), "/accounts/password/change/done/")
        self.assertEqual(self.client.get("/accounts/logout/").status_code, 405)
        self.assertRedirects(self.client.post("/accounts/logout/"), "/")
        with TemporaryDirectory() as directory, self.settings(
            EMAIL_FILE_PATH=directory,
            EMAIL_BACKEND="django.core.mail.backends.filebased.EmailBackend",
        ):
            self.assertRedirects(self.client.post("/accounts/password/reset/", {
                "email": account.email,
            }), "/accounts/password/reset/done/")
            message = next(Path(directory).iterdir()).read_text(encoding="utf-8")
            link = re.search(r"/accounts/password/reset/[^/]+/[^/]+/", message).group()
        response = self.client.get(link)
        reset_password = "Recovered-pass-8432"
        self.assertRedirects(self.client.post(response.url, {
            "new_password1": reset_password, "new_password2": reset_password,
        }), "/accounts/password/reset/complete/")
        account.refresh_from_db()
        self.assertTrue(account.check_password(reset_password))
        self.assertFalse(self.client.get(link).context["validlink"])


class EstimateOwnershipTests(TestCase):
    def test_two_accounts_and_permissions(self):
        accounts = get_user_model().objects
        owner = accounts.create_user("owner")
        other = accounts.create_user("other")
        room = Room.objects.create(name="Кухня", length=2, width=2, height=2)
        customer = User.objects.create(name="Анна", email="a@example.org", phone="123")
        foreign = Estimate.objects.create(room=room, user=customer, owner=other)
        orphan = Estimate.objects.create(room=room, user=customer)
        self.assertRedirects(self.client.get("/estimates/"),
                             "/accounts/login/?next=/estimates/")
        self.client.force_login(owner)
        self.assertEqual(self.client.get("/estimates/statistics/").status_code, 403)
        for obj in (foreign.pk, orphan.pk, 99999):
            self.assertEqual(self.client.get(f"/estimates/{obj}/").status_code, 404)
            self.assertEqual(self.client.get(f"/estimates/{obj}/edit/").status_code, 404)
            self.assertEqual(self.client.post(f"/estimates/{obj}/edit/").status_code, 404)
            self.assertEqual(self.client.post(f"/estimates/{obj}/cancel/").status_code, 404)
        foreign.refresh_from_db()
        self.assertEqual(foreign.status, Estimate.Status.DRAFT)
        data = {"room": room.pk, "user": customer.pk, "owner": other.pk,
                "status": "DRAFT", "materials_cost": "2", "works_cost": "3"}
        self.assertEqual(self.client.post("/estimates/create/", data).status_code, 302)
        own = Estimate.objects.get(owner=owner)
        self.assertContains(self.client.get(f"/estimates/{own.pk}/"), "Кухня")
        self.assertEqual(self.client.post(f"/estimates/{own.pk}/edit/", data).status_code, 302)
        self.assertEqual(self.client.post(f"/estimates/{own.pk}/cancel/").status_code, 302)
        result = self.client.get("/estimates/", {"room": room.pk, "sort": "-total"})
        self.assertEqual([row["id"] for row in result.context["estimates"]], [own.pk])
        self.assertNotContains(self.client.get(f"/rooms/{room.pk}/"), f"/estimates/{foreign.pk}/")
        permission = Permission.objects.get(content_type__app_label="estimates",
                                            codename="view_statistics")
        owner.user_permissions.add(permission)
        self.assertEqual(self.client.get("/estimates/statistics/").status_code, 200)
        owner.user_permissions.remove(permission)
        self.assertEqual(self.client.get("/estimates/statistics/").status_code, 403)
        owner.groups.add(Group.objects.get(name="Менеджеры смет"))
        self.assertContains(self.client.get("/estimates/statistics/"), "Статистика")
