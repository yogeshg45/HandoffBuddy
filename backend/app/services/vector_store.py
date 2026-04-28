"""Vector store wrapper using in-memory storage with local embeddings."""

from dataclasses import dataclass
from typing import List, Optional
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np


@dataclass
class SearchResult:
    """Structured search result from the vector store."""

    id: str
    text: str
    metadata: dict
    similarity_score: float


class VectorStore:
    """In-memory vector store with local embeddings."""

    def __init__(self, client=None, collection_name: str = "project_handoff"):
        """Initialize with in-memory storage."""
        self.collection_name = collection_name
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
        self.documents = {}  # id -> {text, metadata, embedding}
        self.persist_path = Path(f"./chroma_store/{collection_name}.json")
        self.persist_path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        """Load documents from disk if they exist."""
        if self.persist_path.exists():
            with open(self.persist_path, 'r') as f:
                data = json.load(f)
                for doc_id, doc_data in data.items():
                    self.documents[doc_id] = {
                        "text": doc_data["text"],
                        "metadata": doc_data["metadata"],
                        "embedding": np.array(doc_data["embedding"]),
                    }

    def _save(self):
        """Save documents to disk."""
        data = {}
        for doc_id, doc_data in self.documents.items():
            data[doc_id] = {
                "text": doc_data["text"],
                "metadata": doc_data["metadata"],
                "embedding": doc_data["embedding"].tolist(),
            }
        with open(self.persist_path, 'w') as f:
            json.dump(data, f)

    def upsert(self, chunks: List[dict]) -> int:
        """
        Upsert chunks into the vector store.

        Args:
            chunks: List of dicts with keys: id, text, metadata

        Returns:
            Number of chunks upserted
        """
        if not chunks:
            return 0

        for chunk in chunks:
            chunk_id = chunk["id"]
            text = chunk["text"]
            metadata = chunk["metadata"]

            # Encode locally using SentenceTransformer
            embedding = self.embedding_model.encode(text, convert_to_list=False)

            self.documents[chunk_id] = {
                "text": text,
                "metadata": metadata,
                "embedding": embedding,
            }

        self._save()
        return len(chunks)

    def search(
        self, query: str, source_type: Optional[str] = None, top_k: int = 5
    ) -> List[SearchResult]:
        """
        Search for documents by semantic similarity.

        Args:
            query: Search query string
            source_type: Optional filter by source type (github, jira, confluence)
            top_k: Number of results to return

        Returns:
            List of SearchResult objects sorted by relevance
        """
        if not self.documents:
            return []

        # Encode query locally
        query_embedding = self.embedding_model.encode(query, convert_to_list=False)

        # Calculate similarity scores
        scores = []
        for doc_id, doc_data in self.documents.items():
            metadata = doc_data["metadata"]

            # Filter by source_type if provided
            if source_type and metadata.get("source_type") != source_type:
                continue

            # Cosine similarity
            embedding = doc_data["embedding"]
            similarity = (
                np.dot(query_embedding, embedding)
                / (np.linalg.norm(query_embedding) * np.linalg.norm(embedding) + 1e-10)
            )
            scores.append((doc_id, similarity))

        # Sort by similarity and return top_k
        scores.sort(key=lambda x: x[1], reverse=True)
        search_results = []
        for doc_id, similarity in scores[:top_k]:
            doc_data = self.documents[doc_id]
            search_results.append(
                SearchResult(
                    id=doc_id,
                    text=doc_data["text"],
                    metadata=doc_data["metadata"],
                    similarity_score=float(similarity),
                )
            )

        return search_results

