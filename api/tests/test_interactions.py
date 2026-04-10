def test_playlists_crud(client, auth_headers):
    """Test creating and listing playlists."""
    # Create
    response = client.post(
        "/playlist/create", json={"name": "My Party Mix"}, headers=auth_headers
    )
    assert response.status_code == 200
    playlist_id = response.json()["playlist_id"]

    # Like it so it shows up in listplaylists
    like_resp = client.post(
        "/updateLike",
        json={"id": playlist_id, "like": True, "type": "playlist"},
        headers=auth_headers
    )
    assert like_resp.status_code == 200

    # List
    response = client.get("/listplaylists", headers=auth_headers)
    assert response.status_code == 200
    print(f"Playlist ID created: {playlist_id}")
    print(f"List response: {response.json()}")
    assert any(p["id"] == playlist_id for p in response.json())


def test_like_feature(client, auth_headers, test_repo):
    """Test liking and unliking tracks."""
    # Seed a track
    artist_id = test_repo.ensure_artist("Liker")
    album_id = test_repo.ensure_album("Like Album", artist_id)
    track_id = test_repo.add_track(
        "Like Track", 180, artist_id, album_id, 1, "path", "bucket", 1
    )

    # Like
    response = client.post(
        "/updateLike",
        json={"id": track_id, "like": True, "type": "track"},
        headers=auth_headers
    )
    assert response.status_code == 200

    # Verify liked
    response = client.get("/trackLike", headers=auth_headers)
    assert response.status_code == 200
    assert any(t["id"] == track_id for t in response.json()["listMusique"])

    # Unlike
    response = client.post(
        "/updateLike",
        json={"id": track_id, "like": False, "type": "track"},
        headers=auth_headers
    )
    assert response.status_code == 200

    # Verify unliked
    response = client.get("/trackLike", headers=auth_headers)
    assert all(t["id"] != track_id for t in response.json()["listMusique"])


def test_history_logging(client, auth_headers, test_repo):
    """Test that playing a track logs and fetches history."""
    artist_id = test_repo.ensure_artist("History Maker")
    album_id = test_repo.ensure_album("History Album", artist_id)
    track_id = test_repo.add_track(
        "History Track", 180, artist_id, album_id, 1, "h-path", "h-bucket", 1
    )

    # Log play (fetching URL adds to history)
    response = client.get(f"/track/{track_id}/url", headers=auth_headers)
    assert response.status_code == 200

    # Fetch history
    response = client.get("/user/history", headers=auth_headers)
    assert response.status_code == 200
    assert len(response.json()) >= 1
    assert any(t["id"] == track_id for t in response.json())
