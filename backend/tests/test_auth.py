from http.cookies import SimpleCookie

from app.database.models import User
from app.services.auth_service import hash_password
from app.config import COOKIE_SECURE


def test_login_success(client, test_admin):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "admin@test.com",
            "password": "Admin@123"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == "admin@test.com"
    assert data["role"] == "admin"

    # Both authentication cookies should be created.
    cookies = response.headers.get_list("set-cookie")

    assert len(cookies) == 2

    parsed_cookies = {}

    for cookie_header in cookies:
        cookie = SimpleCookie()
        cookie.load(cookie_header)

        for name, morsel in cookie.items():
            parsed_cookies[name] = morsel

    assert "access_token" in parsed_cookies
    assert "refresh_token" in parsed_cookies

    for morsel in parsed_cookies.values():
        assert morsel["httponly"]
        assert morsel["samesite"] == "lax"

        if COOKIE_SECURE:
            assert morsel["secure"]


def test_login_wrong_password(client, test_admin):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "admin@test.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_unknown_email(client):
    response = client.post(
        "/api/auth/login",
        data={
            "username": "unknown@test.com",
            "password": "Password@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"


def test_login_inactive_user(client, db_session):
    inactive_user = User(
        name="Inactive User",
        email="inactive@test.com",
        password_hash=hash_password("Password@123"),
        role="agent",
        is_active=False
    )

    db_session.add(inactive_user)
    db_session.flush()

    response = client.post(
        "/api/auth/login",
        data={
            "username": "inactive@test.com",
            "password": "Password@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect email or password"