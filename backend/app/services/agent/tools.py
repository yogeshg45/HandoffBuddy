"""Agent tools for retrieval and live fetching."""

from langchain_core.tools import tool
from app.services.vector_store import VectorStore
from app.config import get_settings
from typing import Optional, List


@tool
def semantic_search(query: str, source_type: Optional[str] = None) -> List[dict]:
    """
    Search the vector store for relevant documents by semantic similarity.

    Use this as your primary retrieval mechanism. Always start by searching for documents
    that might contain the answer.

    Args:
        query: The search query (e.g., "GraphQL migration decision")
        source_type: Optional filter - 'github', 'jira', or 'confluence'

    Returns:
        List of dicts with keys: id, text, metadata, similarity_score
    """
    settings = get_settings()

    vector_store = VectorStore(collection_name=settings.chroma_collection)
    results = vector_store.search(query, source_type=source_type, top_k=5)

    return [
        {
            "id": r.id,
            "text": r.text,
            "metadata": r.metadata,
            "similarity_score": r.similarity_score,
        }
        for r in results
    ]


@tool
def fetch_jira_ticket(ticket_id: str) -> dict:
    """
    Live-fetch a Jira ticket by ID.

    Call this when a retrieved chunk references a specific ticket like "ENG-4821".
    Do not guess ticket content - always fetch it live. The agent should follow
    cross-references autonomously.

    Args:
        ticket_id: Ticket ID (e.g., "ENG-4821")

    Returns:
        Dict with keys: summary, description, status, comments, url
    """
    from jira import JIRA

    settings = get_settings()

    jira = JIRA(settings.jira_base_url, basic_auth=(settings.jira_email, settings.jira_api_token))
    issue = jira.issue(ticket_id)

    comments = []
    if hasattr(issue.fields, "comment") and issue.fields.comment:
        comments = [
            {
                "author": c.author.displayName,
                "body": c.body,
                "created": c.created,
            }
            for c in issue.fields.comment.comments
        ]

    return {
        "ticket_id": ticket_id,
        "summary": issue.fields.summary,
        "description": issue.fields.description or "",
        "status": issue.fields.status.name,
        "comments": comments,
        "url": f"{settings.jira_base_url}/browse/{ticket_id}",
    }


@tool
def fetch_github_commit(sha: str) -> dict:
    """
    Live-fetch a GitHub commit by SHA.

    Call this when a retrieved chunk references a specific commit SHA.
    Returns the full commit message and list of changed files.

    Args:
        sha: Commit SHA (full or abbreviated)

    Returns:
        Dict with keys: sha, message, author, date, files_changed, url
    """
    from github import Github

    settings = get_settings()

    gh = Github(settings.github_token)
    repo = gh.get_repo(f"{settings.github_repo_owner}/{settings.github_repo_name}")
    commit = repo.get_commit(sha)

    files_changed = []
    for file in commit.files:
        files_changed.append(
            {
                "filename": file.filename,
                "status": file.status,
                "additions": file.additions,
                "deletions": file.deletions,
            }
        )

    return {
        "sha": commit.sha[:12],
        "message": commit.commit.message,
        "author": commit.commit.author.name,
        "date": commit.commit.author.date.isoformat(),
        "files_changed": files_changed,
        "url": commit.html_url,
    }
