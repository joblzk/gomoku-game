from fastapi.testclient import TestClient


def test_register_success(client: TestClient):
    res = client.post("/api/auth/register", json={
        "email": "user@example.com",
        "username": "newuser",
        "password": "secret123",
    })
    assert res.status_code == 201
    data = res.json()
    assert data["email"] == "user@example.com"
    assert "hashed_password" not in data


def test_register_duplicate_email(client: TestClient):
    payload = {"email": "dup@example.com", "username": "user1", "password": "secret123"}
    client.post("/api/auth/register", json=payload)
    res = client.post("/api/auth/register", json={**payload, "username": "user2"})
    assert res.status_code == 400


def test_login_success(client: TestClient, registered_user):
    res = client.post("/api/auth/login", json=registered_user)
    assert res.status_code == 200
    assert "access_token" in res.json()


def test_login_wrong_password(client: TestClient, registered_user):
    res = client.post("/api/auth/login", json={**registered_user, "password": "wrong"})
    assert res.status_code == 401


def test_protected_route_without_token(client: TestClient):
    res = client.get("/api/cart")
    assert res.status_code == 401
