def test_playlists_crud(client, auth_headers):
    """Test creating and listing playlists."""
    # Create
    response = client.post(
        "/playlists", json={"name": "My Party Mix"}, headers=auth_headers
    )
    assert response.status_code == 200
    playlist_id = response.json()["id"]

    # List
    response = client.get("/playlists", headers=auth_headers)
    assert response.status_code == 200
    assert any(p["id"] == playlist_id for p in response.json())


def test_like_feature(client, auth_headers, test_repo):
    """Test liking and unliking tracks."""
    # Seed a track
    artist = test_repo.get_or_create_artist("Liker", 1)
    album = test_repo.get_or_create_album("Like Album", [artist["id"]], [], 1)
    track = test_repo.add_track(
        "Like Track", 180, artist["id"], album["id"], 1, "path", "bucket", 1
    )
    track_id = track["id"]

    # Like
    response = client.post(f"/like/track/{track_id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify liked
    response = client.get("/like/tracks", headers=auth_headers)
    assert any(t["id"] == track_id for t in response.json())

    # Unlike
    response = client.post(f"/like/track/{track_id}", headers=auth_headers)
    assert response.status_code == 200

    # Verify unliked
    response = client.get("/like/tracks", headers=auth_headers)
    assert all(t["id"] != track_id for t in response.json())


def test_history_logging(client, auth_headers, test_repo):
    """Test that playing a track logs and fetches history."""
    artist = test_repo.get_or_create_artist("History Maker", 1)
    album = test_repo.get_or_create_album("History Album", [artist["id"]], [], 1)
    track = test_repo.add_track(
        "History Track", 180, artist["id"], album["id"], 1, "h-path", "h-bucket", 1
    )

    # Log play
    response = client.post(f"/history/{track['id']}", headers=auth_headers)
    assert response.status_code == 200

    # Fetch history
    response = client.get("/history", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1
    assert response.json()[0]["track_id"] == track["id"]
