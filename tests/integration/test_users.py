import pytest
from werkzeug.security import generate_password_hash

from app.models.user import User

PASSWORD = "correct-horse-battery"
URL = "/api/v1/users/1/email"
BODY = {"email": "new@example.com", "current_password": PASSWORD}


def add_user(session, user_id=1, email="old@example.com", **fields):
    session.add(User(id=user_id, email=email, password_hash=generate_password_hash(PASSWORD), **fields))
    session.commit()


@pytest.mark.parametrize("run", [1, 2])  # second run proves rollback isolation
def test_update_email(client, db_session, auth_headers, run):
    add_user(db_session)
    res = client.patch(URL, json=BODY, headers=auth_headers())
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


def test_wrong_current_password(client, db_session, auth_headers):
    add_user(db_session)
    res = client.patch(URL, json={**BODY, "current_password": "wrong"}, headers=auth_headers())
    assert res.status_code == 403
    assert db_session.get(User, 1).email == "old@example.com"


def test_password_guessing_is_rate_limited(client, db_session, auth_headers):
    add_user(db_session)
    body = {**BODY, "current_password": "wrong"}
    codes = [client.patch(URL, json=body, headers=auth_headers()).status_code for _ in range(6)]
    assert codes == [403] * 5 + [429]


def test_email_already_in_use(client, db_session, auth_headers):
    add_user(db_session)
    add_user(db_session, 2, "new@example.com")
    assert client.patch(URL, json=BODY, headers=auth_headers()).status_code == 409


def test_cannot_change_another_users_email(client, auth_headers):
    assert client.patch(URL, json=BODY, headers=auth_headers(user_id=2)).status_code == 403


def test_inactive_user(client, db_session, auth_headers):
    add_user(db_session, is_active=False)
    assert client.patch(URL, json=BODY, headers=auth_headers()).status_code == 404
