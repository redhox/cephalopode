def test_create_library(client, auth_headers):
    """Test adding a new bucket library."""
    lib_data = {
        "name": "Test Lib",
        "type": "bucket",
        "config": {
            "aws_endpoint_url": "http://localhost:9000",
            "bucket_name": "test-bucket",
            "aws_access_key_id": "test-key",
            "aws_secret_access_key": "test-secret"
        },
    }
    response = client.post("/admin/libraries", json=lib_data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Test Lib"


def test_list_libraries(client, auth_headers):
    """Test listing all libraries."""
    response = client.get("/admin/libraries", headers=auth_headers)
    assert response.status_code == 200
    assert "libraries" in response.json()
    assert len(response.json()["libraries"]) >= 1


def test_update_library(client, auth_headers, test_repo):
    """Test updating library details."""
    # Get first lib ID
    libs = test_repo.get_libraries()
    lib_id = libs[0]["id"]

    lib_data = {
        "name": "Updated Name",
        "type": "bucket",
        "config": {
            "aws_endpoint_url": "https://s3.amazonaws.com",
            "bucket_name": "test-bucket",
            "aws_access_key_id": "test-key",
            "aws_secret_access_key": "test-secret"
        },
    }

    response = client.put(
        f"/admin/libraries/{lib_id}",
        json=lib_data,
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"


def test_delete_library(client, auth_headers, test_repo):
    """Test removing a library."""
    # Create one to delete
    new_lib = test_repo.add_library({
        "name": "To be deleted",
        "url": "http://localhost:9000",
        "identifiers": {"bucket_name": "b", "aws_access_key_id": "key"}
    })
    lib_id = new_lib["id"]

    response = client.delete(f"/admin/libraries/{lib_id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify it's gone
    libs = test_repo.get_libraries()
    assert all(lib["id"] != lib_id for lib in libs)
