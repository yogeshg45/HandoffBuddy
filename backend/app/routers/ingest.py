"""Ingest router for loading documents from external sources."""

from fastapi import APIRouter, Depends, HTTPException
from app.config import get_settings, Settings
from app.models.ingest import IngestResponse
from app.services.vector_store import VectorStore
from app.services.ingestor.github import GitHubIngestor
from app.services.ingestor.jira import JiraIngestor
from app.services.ingestor.confluence import ConfluenceIngestor

router = APIRouter()


@router.post("/{source}")
async def ingest(
    source: str, settings: Settings = Depends(get_settings)
) -> IngestResponse:
    """
    Ingest documents from a source and store in vector database.

    Args:
        source: One of 'github', 'jira', 'confluence'

    Returns:
        IngestResponse with chunks indexed count
    """
    if source not in ["github", "jira", "confluence"]:
        raise HTTPException(
            status_code=400,
            detail="Source must be one of: github, jira, confluence",
        )

    # Initialize appropriate ingestor
    if source == "github":
        ingestor = GitHubIngestor(
            token=settings.github_token,
            owner=settings.github_repo_owner,
            repo_name=settings.github_repo_name,
        )
    elif source == "jira":
        ingestor = JiraIngestor(
            base_url=settings.jira_base_url,
            email=settings.jira_email,
            api_token=settings.jira_api_token,
        )
    else:  # confluence
        ingestor = ConfluenceIngestor(
            base_url=settings.confluence_base_url,
            email=settings.jira_email,
            api_token=settings.jira_api_token,
            space_key=settings.confluence_space_key,
        )

    try:
        # Fetch and chunk documents
        documents = await ingestor.fetch()
        chunks = ingestor.chunk(documents)

        # Upsert to vector store (idempotent)
        vector_store = VectorStore(collection_name=settings.chroma_collection)
        chunks_indexed = vector_store.upsert(chunks)

        return IngestResponse(
            source=source,
            chunks_indexed=chunks_indexed,
            message=f"Successfully ingested {chunks_indexed} chunks from {source}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed for {source}: {str(e)}",
        )
