"""Confluence ingestor for wiki pages."""

from typing import List, Dict, Any
from atlassian import Confluence
from bs4 import BeautifulSoup
from app.services.ingestor.base import BaseIngestor


class ConfluenceIngestor(BaseIngestor):
    """Fetch and chunk Confluence wiki pages."""

    def __init__(self, base_url: str, email: str, api_token: str, space_key: str):
        """
        Initialize Confluence ingestor.

        Args:
            base_url: Confluence base URL
            email: Confluence account email
            api_token: Confluence API token
            space_key: Space key to ingest from
        """
        self.base_url = base_url
        self.space_key = space_key
        self.confluence = Confluence(
            url=base_url,
            username=email,
            password=api_token,
        )

    async def fetch(self) -> List[Dict[str, Any]]:
        """
        Fetch all pages from the configured space and convert HTML to plain text.

        Returns:
            List of documents from pages
        """
        documents = []

        # Get all pages in space
        pages = self.confluence.get_all_pages_from_space(
            self.space_key, expand="body.storage"
        )

        for page in pages:
            page_id = page["id"]
            title = page["title"]
            html_body = page["body"]["storage"]["value"]

            # Convert HTML to plain text
            soup = BeautifulSoup(html_body, "html.parser")
            plain_text = soup.get_text(separator="\n", strip=True)

            page_url = f"{self.base_url}/pages/viewpage.action?pageId={page_id}"

            doc = {
                "source_id": page_id,
                "text": f"{title}\n\n{plain_text}",
                "source_type": "confluence",
                "metadata": {
                    "page_url": page_url,
                    "page_title": title,
                    "space_key": self.space_key,
                },
            }
            documents.append(doc)

        return documents
