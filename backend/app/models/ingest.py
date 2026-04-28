"""Pydantic models for ingest operations."""

from pydantic import BaseModel


class IngestResponse(BaseModel):
    """Response from an ingest operation."""

    source: str
    chunks_indexed: int
    message: str = "Ingestion complete"

    class Config:
        json_schema_extra = {
            "example": {
                "source": "github",
                "chunks_indexed": 42,
                "message": "Ingestion complete",
            }
        }
