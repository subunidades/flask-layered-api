import pytest

from app.models.user import User


@pytest.mark.parametrize("run", [1, 2])  # second run proves rollback isolation
def test_update_email(client, db_session, auth_headers, run):
    db_session.add(User(id=1, email="old@example.com", password_hash="x"))
    db_session.commit()
    res = client.patch("/api/v1/users/1/email", json={"email": "new@example.com"}, headers=auth_headers())
    assert res.status_code == 200
    assert res.get_json()["email"] == "new@example.com"


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer nonsense"}])
def test_requires_valid_token(client, headers):
    res = client.patch("/api/v1/users/1/email", json={}, headers=headers)
    assert res.status_code == 401
    assert res.mimetype == "application/problem+json"


def test_invalid_email(client, auth_headers):
    res = client.patch("/api/v1/users/1/email", json={"email": "bad"}, headers=auth_headers())
    assert res.status_code == 422
