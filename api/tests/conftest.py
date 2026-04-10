import os
import sys
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

# Ensure the api directory is in the python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import repositories AFTER setting up path
from repositories.bucket_repo import S3ContactRepository
from repositories.sqlite_repo import SqliteRepository


@pytest.fixture(scope="session")
def test_db_url():
    import tempfile
    fd, path = tempfile.mkstemp()
    os.close(fd)
    url = f"sqlite:///{path}"
    yield url
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture(scope="session")
def test_repo(test_db_url):
    """Provides a clean in-memory repository for the session."""
    return SqliteRepository(test_db_url)


@pytest.fixture(scope="session")
def test_bucket(test_repo):
    """Provides a repository wrapper for S3 interaction."""
    return S3ContactRepository(repo=test_repo)


@pytest.fixture(scope="session")
def client(test_repo, test_bucket, monkeypatch_session):
    """Provides a TestClient with patched dependencies."""
    # Patch the repositories module before main imports it or uses it
    import repositories

    repositories.repo = test_repo
    repositories.bucketS3 = test_bucket

    # Set environment variables for auth
    os.environ["SECRET_KEY"] = "test_secret"
    os.environ["TOKEN_EXP_SECONDS"] = "3600"

    import main
    import auth

    main.repo = test_repo
    main.bucketS3 = test_bucket
    auth.repo = test_repo

    # Mock boto3 to avoid real S3 calls
    main.boto3 = MagicMock()

    # Disable the background job 'top_genres_job'
    # for tests to avoid infinite loops/async issues
    # unless specifically testing it.
    # For now, we let it run as it uses repo.update_user_top_genres()
    # which is safe in-memory.

    with TestClient(main.app) as c:
        yield c


@pytest.fixture(scope="session")
def monkeypatch_session():
    """Session-scoped monkeypatch fixture."""
    from _pytest.monkeypatch import MonkeyPatch

    m = MonkeyPatch()
    yield m
    m.undo()


@pytest.fixture
def auth_headers(client):
    """Helper to get auth headers for a test user."""
    # Use default admin created by repo initialization
    login_data = {"username": "admin", "password": "admin"}
    response = client.post("/login", json=login_data)
    token = response.json()["token"]
    return {"Authorization": f"Bearer {token}"}
