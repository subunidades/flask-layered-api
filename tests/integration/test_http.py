import uuid
from unittest.mock import patch

from sqlalchemy.exc import OperationalError

REGISTER = "/api/v1/auth/register"


def test_validation_error_does_not_echo_input(client):
    res = client.post(REGISTER, json={"email": "x@exa!mple$.com", "password": "correct-horse-battery"})
    assert res.status_code == 422
    assert set(res.get_json()["errors"][0]) == {"loc", "type"}


def test_body_over_1_mib_is_rejected(client):
    res = client.post(REGISTER, json={"email": "a" * 1_048_576})
    assert res.status_code == 413


def test_request_id(client):
    given = str(uuid.uuid4())
    assert client.get("/health/live", headers={"X-Request-ID": given}).headers["X-Request-ID"] == given
    replaced = client.get("/health/live", headers={"X-Request-ID": "junk"}).headers["X-Request-ID"]
    assert uuid.UUID(replaced)


def test_ready_returns_503_when_database_is_down(client):
    error = OperationalError("SELECT 1", {}, Exception())
    with patch("app.repositories.health_repository.HealthRepository.ping", side_effect=error):
        assert client.get("/health/ready").status_code == 503
