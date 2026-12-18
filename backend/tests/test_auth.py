from app.core.security import create_access_token

BASE = "/api/v1"


def test_register_success(client):
    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": "New@Example.com",
            "password": "password123",
            "full_name": "New User",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new@example.com"  # stored lowercase
    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_email_returns_409(client, user):
    response = client.post(
        f"{BASE}/auth/register",
        json={
            "email": user.email.upper(),
            "password": "password123",
            "full_name": "Copycat",
        },
    )
    assert response.status_code == 409


def test_register_weak_password_returns_422(client):
    response = client.post(
        f"{BASE}/auth/register",
        json={"email": "weak@example.com", "password": "short", "full_name": "Weak"},
    )
    assert response.status_code == 422


def test_register_invalid_email_returns_422(client):
    response = client.post(
        f"{BASE}/auth/register",
        json={"email": "not-an-email", "password": "password123", "full_name": "X"},
    )
    assert response.status_code == 422


def test_login_success(client, user, password):
    response = client.post(
        f"{BASE}/auth/login", data={"username": user.email, "password": password}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_wrong_password_returns_401(client, user):
    response = client.post(
        f"{BASE}/auth/login", data={"username": user.email, "password": "wrong-pass"}
    )
    assert response.status_code == 401


def test_login_unknown_email_returns_401(client):
    response = client.post(
        f"{BASE}/auth/login",
        data={"username": "nobody@example.com", "password": "password123"},
    )
    assert response.status_code == 401


def test_me_without_token_returns_401(client):
    assert client.get(f"{BASE}/users/me").status_code == 401


def test_me_with_invalid_token_returns_401(client):
    response = client.get(
        f"{BASE}/users/me", headers={"Authorization": "Bearer not.a.token"}
    )
    assert response.status_code == 401


def test_me_returns_current_user(client, user, auth_headers):
    response = client.get(f"{BASE}/users/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == user.email


def test_me_with_token_for_deleted_user_returns_401(client):
    token = create_access_token(999999)  # no such user
    response = client.get(
        f"{BASE}/users/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 401


def test_me_with_non_numeric_subject_returns_401(client):
    token = create_access_token("abc")
    response = client.get(
        f"{BASE}/users/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 401
