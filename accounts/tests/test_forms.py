from accounts.forms import SignupForm


def test_signup_and_duplicate_username(owner, password):
    data = {"username": "new-account", "email": "new@example.org",
            "password1": password, "password2": password}
    assert SignupForm(data).is_valid()
    duplicate = SignupForm(data | {"username": owner.username})
    assert not duplicate.is_valid()
    assert "username" in duplicate.errors
