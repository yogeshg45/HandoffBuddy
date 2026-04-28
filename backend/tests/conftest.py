"""Pytest fixtures and configuration."""

import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from app.main import create_app


@pytest.fixture
def client():
    """Create a test client with mocked dependencies."""
    with patch("app.dependencies.init_clients", new_callable=AsyncMock):
        with patch("app.dependencies.get_chroma") as mock_chroma, \
             patch("app.dependencies.get_groq") as mock_groq:
            # Mock the clients
            mock_chroma.return_value = None
            mock_groq.return_value = None

            app = create_app()
            return TestClient(app)
