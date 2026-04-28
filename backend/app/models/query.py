"""Pydantic models for query operations."""

from pydantic import BaseModel, Field
from typing import List


class Citation(BaseModel):
    """A single citation source."""

    source_type: str
    source_id: str
    source_url: str

    class Config:
        json_schema_extra = {
            "example": {
                "source_type": "github",
                "source_id": "abc123",
                "source_url": "https://github.com/org/repo/commit/abc123",
            }
        }


class QueryRequest(BaseModel):
    """Request for querying the agent."""

    question: str = Field(
        ..., min_length=3, max_length=1000, description="Question to ask the agent"
    )

    class Config:
        json_schema_extra = {
            "example": {"question": "Why did we migrate from REST to GraphQL?"}
        }


class QueryResponse(BaseModel):
    """Response from the agent."""

    answer: str
    citations: List[Citation]

    class Config:
        json_schema_extra = {
            "example": {
                "answer": "We migrated to GraphQL to reduce over-fetching...",
                "citations": [
                    {
                        "source_type": "github",
                        "source_id": "abc123",
                        "source_url": "https://github.com/org/repo/commit/abc123",
                    }
                ],
            }
        }
