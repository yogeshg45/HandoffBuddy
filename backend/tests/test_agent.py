"""Tests for query endpoints and agent."""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from langchain_core.messages import AIMessage


def test_query_success(client):
    """Test successful query."""
    with patch("app.routers.query.agent_graph") as mock_graph:
        mock_graph.invoke.return_value = {
            "messages": [AIMessage(content="The answer is X [github: abc123](url)")]
        }

        response = client.post("/query/", json={"question": "Why did we migrate?"})

        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "citations" in data
        assert len(data["citations"]) > 0


def test_query_too_short(client):
    """Test query validation - too short."""
    response = client.post("/query/", json={"question": "ab"})
    assert response.status_code == 422  # Validation error


def test_query_too_long(client):
    """Test query validation - too long."""
    response = client.post("/query/", json={"question": "a" * 1001})
    assert response.status_code == 422  # Validation error


def test_query_missing_field(client):
    """Test query validation - missing field."""
    response = client.post("/query/", json={})
    assert response.status_code == 422  # Validation error
