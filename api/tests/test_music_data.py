def test_fetch_artists(client, auth_headers):
    """Test fetching all artists."""
    response = client.post("/allArtist", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_fetch_albums(client, auth_headers):
    """Test fetching all albums."""
    response = client.get("/allAlbum", headers=auth_headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_search_endpoint(client, auth_headers):
    """Test the global search endpoint."""
    response = client.post("/search", json={"q": "test"}, headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "tracks" in data
    assert "albums" in data
    assert "artists" in data


def test_track_details(client, auth_headers, test_repo):
    """Test getting a single track's details."""
    # Seed a track
    artist_id = test_repo.ensure_artist("Test Artist")
    album_id = test_repo.ensure_album("Test Album", artist_id)
    track_id = test_repo.add_track(
        "Test Track",
        180,
        artist_id,
        album_id,
        1,
        "path",
        "bucket",
        1,
    )
    response = client.get(f"/track/{track_id}/url", headers=auth_headers)
    assert response.status_code == 200
    # The endpoint returns a dict with "url"
    assert "url" in response.json()


def test_non_existent_track(client, auth_headers):
    """Test 404 for missing track."""
    response = client.get("/track/99999/url", headers=auth_headers)
    assert response.status_code == 404
