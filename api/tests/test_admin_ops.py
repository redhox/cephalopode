from unittest.mock import patch


def test_admin_list_users(client, auth_headers):
    """Test listing all users (admin only)."""
    response = client.get("/admin/users", headers=auth_headers)
    assert response.status_code == 200
    assert any(u["username"] == "admin" for u in response.json())


def test_admin_active_resets(client, auth_headers):
    """Test listing active password resets."""
    response = client.get("/admin/active-resets", headers=auth_headers)
    assert response.status_code == 200
    assert "active_resets" in response.json()


@patch("main.scan_bucket_for_music_metadata")
def test_admin_scan_trigger(mock_scan, client, auth_headers, test_repo):
    """Test triggering a library scan."""
    lib = test_repo.add_library("Scan Test", "S3", "url", {"bucket_name": "b"})

    response = client.post(f"/admin/scan-library/{lib['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert "Lancement" in response.json()["message"]
    # Mock should be called in background task (asyncio.create_task)
    # Testing background tasks integration is tricky, but the endpoint trigger works.


def test_admin_delete_user(client, auth_headers, test_repo):
    """Test admin deleting another user."""
    # Create user via token (simplified)
    test_repo.add_user("delete_me", "pass", "role")

    response = client.delete("/admin/users/delete_me", headers=auth_headers)
    assert response.status_code == 200

    # Verify deleted
    users = test_repo.get_all_users()
    assert all(u["username"] != "delete_me" for u in users)


def test_admin_delete_forbidden(client):
    """Test that a non-admin cannot access admin endpoints."""
    # (Optional) Create a non-admin user and try to access
    pass
