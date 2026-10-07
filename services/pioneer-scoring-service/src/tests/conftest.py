import pytest
from fastapi.testclient import TestClient

from app.service import app


@pytest.fixture(scope="function")
def mock_pioneer_client_db():
    return []


@pytest.fixture
def test_client():
    return TestClient(app)
