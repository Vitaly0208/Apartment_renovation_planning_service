from django.urls import reverse


def test_login_logout(client, owner, password):
    response = client.post(reverse("accounts:login"), {
        "username": owner.username, "password": password})
    assert response.url == reverse("estimates:estimates_list")
    assert client.session["_auth_user_id"] == str(owner.pk)
    assert client.post(reverse("accounts:logout")).status_code == 302
    assert "_auth_user_id" not in client.session


def test_profile_ignores_username_override(signed_in, owner):
    response = signed_in.post(reverse("accounts:profile"), {
        "username": "override", "first_name": "Виталий", "email": "new@example.org"})
    assert response.status_code == 302
    owner.refresh_from_db()
    assert (owner.username, owner.first_name, owner.email) == (
        "owner", "Виталий", "new@example.org")
