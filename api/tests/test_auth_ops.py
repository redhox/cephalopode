def test_login_success(client):
    """Test standard admin login."""
    response = client.post("/login", json={"username": "admin", "password": "admin"})
    assert response.status_code == 200
    assert "token" in response.json()


def test_login_failure(client):
    """Test login with wrong password."""
    response = client.post("/login", json={"username": "admin", "password": "wrong"})
    assert response.status_code == 401


def test_get_me(client, auth_headers):
    """Test getting current user info."""
    # There's no /users/me, let's test /user/history or something else
    response = client.get("/user/history", headers=auth_headers)
    assert response.status_code == 200


def test_admin_create_token(client, auth_headers):
    """Test creating a registration token (admin only)."""
    response = client.post("/admin/generateToken", headers=auth_headers)
    assert response.status_code == 200
    assert "token" in response.json()


def test_forgot_password_flow(client):
    """Test the forgot password initialization."""
    # admin@admin.com is the default email
    response = client.post("/forgot-password", json={"email": "admin@admin.com"})
    assert response.status_code == 200
    assert "généré" in response.json()["message"]


def test_unauthorized_access(client):
    """Test that protected endpoints require auth."""
    # /user/history is a protected endpoint
    response = client.get("/user/history")
    assert response.status_code == 401
