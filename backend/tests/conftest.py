"""Shared pytest fixtures for AnnSetu backend tests."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """Return a FastAPI TestClient instance."""
    return TestClient(app)
