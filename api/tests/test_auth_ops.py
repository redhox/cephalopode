def test_login_success(client):
    """Test standard admin login."""
    response = client.post("/login", json={"username": "admin", "password": "admin"})
    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_failure(client):
    """Test login with wrong password."""
    response = client.post("/login", json={"username": "admin", "password": "wrong"})
    assert response.status_code == 401


def test_get_me(client, auth_headers):
    """Test getting current user info."""
    response = client.get("/users/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["username"] == "admin"


def test_admin_create_token(client, auth_headers):
    """Test creating a registration token (admin only)."""
    response = client.post("/admin/generate-token", headers=auth_headers)
    assert response.status_code == 200
    assert "token" in response.json()


def test_forgot_password_flow(client, test_repo):
    """Test the forgot password initialization."""
    # Ensure user has email
    test_repo.update_user("admin", email="admin@test.com")

    response = client.post("/forgot-password", json={"email": "admin@test.com"})
    assert response.status_code == 200
    assert "lien" in response.json()["message"]


def test_unauthorized_access(client):
    """Test that protected endpoints require auth."""
    response = client.get("/users/me")
    assert response.status_code == 401
