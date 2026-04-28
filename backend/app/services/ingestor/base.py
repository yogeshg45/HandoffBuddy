"""Base ingestor class with shared chunking logic."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime


class BaseIngestor(ABC):
    """Abstract base class for all ingestors with shared chunking logic."""

    CHUNK_SIZE = 400  # words
    CHUNK_OVERLAP = 50  # words

    @abstractmethod
    async def fetch(self) -> List[Dict[str, Any]]:
        """
        Fetch raw documents from the source.

        Returns:
            List of document dicts with keys: source_id, text, source_type, metadata
        """
        pass

    def chunk(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Chunk documents using sliding window strategy.

        Args:
            documents: List of raw documents from fetch()

        Returns:
            List of chunks, each with id, text, metadata
        """
        chunks = []

        for doc in documents:
            text = doc["text"]
            source_id = doc["source_id"]
            source_type = doc["source_type"]
            metadata = doc.get("metadata", {})

            # Split text into words for chunking
            words = text.split()
            if len(words) < self.CHUNK_SIZE:
                # Single chunk if smaller than chunk size
                chunk_id = f"{source_id}-chunk-0"
                chunks.append(
                    {
                        "id": chunk_id,
                        "text": text,
                        "metadata": {
                            "source_type": source_type,
                            "source_id": source_id,
                            "chunk_index": 0,
                            **metadata,
                        },
                    }
                )
            else:
                # Sliding window chunking
                chunk_index = 0
                for i in range(0, len(words), self.CHUNK_SIZE - self.CHUNK_OVERLAP):
                    chunk_words = words[i : i + self.CHUNK_SIZE]
                    if chunk_words:  # Skip empty chunks
                        chunk_text = " ".join(chunk_words)
                        chunk_id = f"{source_id}-chunk-{chunk_index}"
                        chunks.append(
                            {
                                "id": chunk_id,
                                "text": chunk_text,
                                "metadata": {
                                    "source_type": source_type,
                                    "source_id": source_id,
                                    "chunk_index": chunk_index,
                                    **metadata,
                                },
                            }
                        )
                        chunk_index += 1

        return chunks

    async def ingest(self) -> int:
        """
        Complete ingestion pipeline: fetch, chunk, and store.

        Returns:
            Total number of chunks indexed
        """
        documents = await self.fetch()
        chunks = self.chunk(documents)
        return len(chunks)
