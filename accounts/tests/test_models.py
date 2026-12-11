def test_password_is_hashed(owner, password):
    owner.refresh_from_db()
    assert owner.password != password
    assert owner.check_password(password)
    assert not owner.check_password("incorrect")
