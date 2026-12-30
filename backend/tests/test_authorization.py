def login_as(client, email, password):
    response = client.post(
        "/api/auth/login",
        data={
            "username": email,
            "password": password
        }
    )
    assert response.status_code == 200
    return response


def test_unauthenticated_access(client):
    response = client.get("/api/users/me")

    assert response.status_code == 401


def test_agent_cannot_access_admin_endpoint(client, test_agent):
    login_as(client, "agent@test.com", "Agent@123")

    response = client.get("/api/users")

    assert response.status_code == 403


def test_admin_can_access_admin_endpoint(client, test_admin):
    login_as(client, "admin@test.com", "Admin@123")

    response = client.get("/api/users")

    assert response.status_code == 200


def test_agent_can_access_own_profile(client, test_agent):
    login_as(client, "agent@test.com", "Agent@123")

    response = client.get("/api/users/me")

    assert response.status_code == 200
    assert response.json()["email"] == "agent@test.com"


def test_admin_can_access_own_profile(client, test_admin):
    login_as(client, "admin@test.com", "Admin@123")

    response = client.get("/api/users/me")

    assert response.status_code == 200
    assert response.json()["email"] == "admin@test.com"