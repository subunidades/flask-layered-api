CREDS = {"email": "Ada@Example.com", "password": "correct-horse-battery"}


def test_register_login_and_update(client):
    assert client.post("/api/v1/auth/register", json=CREDS).status_code == 201
    assert client.post("/api/v1/auth/register", json=CREDS).status_code == 409
    res = client.post("/api/v1/auth/login", json=CREDS)
    assert res.status_code == 200
    headers = {"Authorization": f"Bearer {res.get_json()['access_token']}"}
    body = {"email": "new@example.com", "current_password": CREDS["password"]}
    res = client.patch("/api/v1/users/1/email", json=body, headers=headers)
    assert res.status_code == 200


def test_wrong_password(client):
    client.post("/api/v1/auth/register", json=CREDS)
    res = client.post("/api/v1/auth/login", json={**CREDS, "password": "wrong"})
    assert res.status_code == 401


def test_health(client):
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200


def test_login_is_rate_limited(client):
    codes = [client.post("/api/v1/auth/login", json=CREDS).status_code for _ in range(6)]
    assert codes == [401] * 5 + [429]
