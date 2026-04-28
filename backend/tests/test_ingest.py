"""Tests for ingest endpoints."""

import pytest
from unittest.mock import patch, AsyncMock


def test_ingest_github_success(client):
    """Test successful GitHub ingest."""
    with patch("app.routers.ingest.GitHubIngestor") as mock_ingestor_class:
        mock_ingestor = AsyncMock()
        mock_ingestor.fetch.return_value = [
            {
                "source_id": "abc123",
                "text": "Sample commit",
                "source_type": "github",
                "metadata": {},
            }
        ]
        mock_ingestor.chunk.return_value = [
            {
                "id": "abc123-chunk-0",
                "text": "Sample commit",
                "metadata": {"source_type": "github"},
            }
        ]
        mock_ingestor_class.return_value = mock_ingestor

        with patch("app.routers.ingest.VectorStore") as mock_vs_class:
            mock_vs = AsyncMock()
            mock_vs.upsert.return_value = 1
            mock_vs_class.return_value = mock_vs

            response = client.post("/ingest/github")

            assert response.status_code == 200
            assert response.json()["source"] == "github"
            assert response.json()["chunks_indexed"] == 1


def test_ingest_invalid_source(client):
    """Test ingest with invalid source."""
    response = client.post("/ingest/invalid")
    assert response.status_code == 400
    assert "Source must be one of" in response.json()["detail"]
