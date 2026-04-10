from unittest.mock import patch


def test_admin_list_users(client, auth_headers):
    """Test listing all users (admin only)."""
    response = client.post("/admin/user/listUser", headers=auth_headers)
    assert response.status_code == 200
    assert any(u["username"] == "admin" for u in response.json()["users"])


def test_admin_active_resets(client, auth_headers):
    """Test listing active password resets."""
    response = client.get("/admin/active-resets", headers=auth_headers)
    assert response.status_code == 200
    assert "active_resets" in response.json()


@patch("main.scan_bucket_for_music_metadata")
def test_admin_scan_trigger(mock_scan, client, auth_headers, test_repo):
    """Test triggering a library scan."""
    lib = test_repo.add_library({
        "name": "Scan Test",
        "url": "http://localhost:9000",
        "identifiers": {
            "bucket_name": "b",
            "aws_access_key_id": "k",
            "aws_secret_access_key": "s"
        }
    })

    response = client.post("/admin/scan-bucket", json={"library_id": lib["id"], "mode": "incremental"}, headers=auth_headers)
    assert response.status_code == 200
    assert "Scan completed" in response.json()["message"]


def test_admin_delete_user(client, auth_headers, test_repo):
    """Test admin deleting another user."""
    user_id = test_repo.create_user("delete_me", "pass", "delete@test.com", "user")

    response = client.delete(f"/admin/user/{user_id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify deleted
    users = test_repo.get_user_all()
    assert all(str(u["id"]) != str(user_id) for u in users)


def test_admin_delete_forbidden(client, test_repo):
    """Test that a non-admin cannot access admin endpoints."""
    user_id = test_repo.create_user("regular_user", "pass", "regular@test.com", "user")
    
    # Login as regular user
    login_data = {"username": "regular_user", "password": "pass"}
    login_resp = client.post("/login", json=login_data)
    token = login_resp.json()["token"]
    user_headers = {"Authorization": f"Bearer {token}"}
    
    response = client.post("/admin/user/listUser", headers=user_headers)
    assert response.status_code == 403
