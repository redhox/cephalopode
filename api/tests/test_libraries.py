def test_create_library(client, auth_headers):
    """Test adding a new S3 library."""
    lib_data = {
        "name": "Test Lib",
        "type": "S3",
        "url": "https://s3.amazonaws.com",
        "identifiers": {"bucket_name": "test-bucket", "region": "us-east-1"},
    }
    response = client.post("/admin/libraries", json=lib_data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Test Lib"


def test_list_libraries(client, auth_headers):
    """Test listing all libraries."""
    response = client.get("/admin/libraries", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_update_library(client, auth_headers, test_repo):
    """Test updating library details."""
    # Get first lib ID
    libs = test_repo.get_libraries()
    lib_id = libs[0]["id"]

    response = client.put(
        f"/admin/libraries/{lib_id}",
        json={"name": "Updated Name"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"


def test_delete_library(client, auth_headers, test_repo):
    """Test removing a library."""
    # Create one to delete
    new_lib = test_repo.add_library("To be deleted", "S3", "url", {})
    lib_id = new_lib["id"]

    response = client.delete(f"/admin/libraries/{lib_id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify it's gone
    libs = test_repo.get_libraries()
    assert all(lib["id"] != lib_id for lib in libs)
