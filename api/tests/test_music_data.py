def test_fetch_artists(client, auth_headers):
    """Test fetching all artists."""
    response = client.get("/artists", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_fetch_albums(client, auth_headers):
    """Test fetching all albums."""
    response = client.get("/albums", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_search_endpoint(client, auth_headers):
    """Test the global search endpoint."""
    response = client.get("/search?q=test", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "tracks" in data
    assert "albums" in data
    assert "artists" in data


def test_track_details(client, auth_headers, test_repo):
    """Test getting a single track's details."""
    # Seed a track
    artist = test_repo.get_or_create_artist("Test Artist", 1)
    album = test_repo.get_or_create_album("Test Album", [artist["id"]], [], 1)
    track = test_repo.add_track(
        "Test Track",
        180,
        artist["id"],
        album["id"],
        1,
        "path",
        "bucket",
        1,
    )
    response = client.get(f"/tracks/{track['id']}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["title"] == "Test Track"


def test_non_existent_track(client, auth_headers):
    """Test 404 for missing track."""
    response = client.get("/tracks/99999", headers=auth_headers)
    assert response.status_code == 404
