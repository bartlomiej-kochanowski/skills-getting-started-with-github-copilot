"""
Pytest configuration and shared fixtures for FastAPI backend tests.
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app


@pytest.fixture
def client():
    """
    Provides a TestClient instance for the FastAPI app.
    Uses the in-memory activities database.
    """
    return TestClient(app)
