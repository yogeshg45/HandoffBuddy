"""GitHub ingestor for commits and PR review comments."""

from typing import List, Dict, Any
from datetime import datetime
from github import Github
from app.services.ingestor.base import BaseIngestor


class GitHubIngestor(BaseIngestor):
    """Fetch and chunk commits and PR review comments from GitHub."""

    def __init__(self, token: str, owner: str, repo_name: str):
        """
        Initialize GitHub ingestor.

        Args:
            token: GitHub personal access token
            owner: Repository owner
            repo_name: Repository name
        """
        self.token = token
        self.owner = owner
        self.repo_name = repo_name
        self.gh = Github(token)

    async def fetch(self) -> List[Dict[str, Any]]:
        """
        Fetch last 200 commits and last 100 closed PRs with reviews.

        Returns:
            List of documents from commits and PR reviews
        """
        documents = []
        repo = self.gh.get_repo(f"{self.owner}/{self.repo_name}")

        # Fetch last 200 commits
        commits = list(repo.get_commits().get_page(0))[:200]
        for commit in commits:
            doc = {
                "source_id": commit.sha[:12],  # First 12 chars of SHA
                "text": f"Commit {commit.sha[:12]}: {commit.commit.message}",
                "source_type": "github",
                "metadata": {
                    "commit_url": commit.html_url,
                    "author": commit.commit.author.name,
                    "date": commit.commit.author.date.isoformat(),
                },
            }
            documents.append(doc)

        # Fetch last 100 closed PRs with review comments
        prs = list(repo.get_pulls(state="closed").get_page(0))[:100]
        for pr in prs:
            # Add PR description
            doc = {
                "source_id": f"pr-{pr.number}",
                "text": f"PR #{pr.number}: {pr.title}\n\n{pr.body or ''}",
                "source_type": "github",
                "metadata": {
                    "pr_url": pr.html_url,
                    "pr_number": pr.number,
                    "author": pr.user.login,
                    "date": pr.created_at.isoformat(),
                },
            }
            documents.append(doc)

            # Add review comments
            reviews = pr.get_reviews()
            for review in reviews:
                if review.body:
                    doc = {
                        "source_id": f"pr-{pr.number}-review-{review.id}",
                        "text": f"Review on PR #{pr.number}: {review.body}",
                        "source_type": "github",
                        "metadata": {
                            "pr_url": pr.html_url,
                            "pr_number": pr.number,
                            "reviewer": review.user.login,
                            "date": review.submitted_at.isoformat() if review.submitted_at else "",
                        },
                    }
                    documents.append(doc)

        return documents
