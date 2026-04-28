"""Jira ingestor for issues and comments."""

from typing import List, Dict, Any
from jira import JIRA
from app.services.ingestor.base import BaseIngestor


class JiraIngestor(BaseIngestor):
    """Fetch and chunk Jira issues and comments."""

    def __init__(self, base_url: str, email: str, api_token: str):
        """
        Initialize Jira ingestor.

        Args:
            base_url: Jira base URL (e.g., https://yourorg.atlassian.net)
            email: Jira account email
            api_token: Jira API token
        """
        self.base_url = base_url
        self.email = email
        self.api_token = api_token
        self.jira = JIRA(base_url, basic_auth=(email, api_token))

    async def fetch(self) -> List[Dict[str, Any]]:
        """
        Fetch up to 500 issues with all comments.

        Returns:
            List of documents from issues and comments
        """
        documents = []

        # JQL to fetch closed issues
        jql = "status = Done OR status = Closed"
        issues = self.jira.search_issues(jql, maxResults=500)

        for issue in issues:
            # Create document from issue summary + description
            issue_text = f"{issue.key}: {issue.fields.summary}"
            if issue.fields.description:
                issue_text += f"\n\n{issue.fields.description}"

            doc = {
                "source_id": issue.key,
                "text": issue_text,
                "source_type": "jira",
                "metadata": {
                    "issue_url": f"{self.base_url}/browse/{issue.key}",
                    "issue_key": issue.key,
                    "status": issue.fields.status.name,
                    "created": issue.fields.created,
                },
            }
            documents.append(doc)

            # Add comments as separate documents
            if hasattr(issue.fields, "comment") and issue.fields.comment:
                for comment in issue.fields.comment.comments:
                    doc = {
                        "source_id": f"{issue.key}-comment-{comment.id}",
                        "text": f"Comment on {issue.key}: {comment.body}",
                        "source_type": "jira",
                        "metadata": {
                            "issue_url": f"{self.base_url}/browse/{issue.key}",
                            "issue_key": issue.key,
                            "author": comment.author.displayName,
                            "created": comment.created,
                        },
                    }
                    documents.append(doc)

        return documents
