from typing import List, Dict, Any
from app.config import settings


class RerankerService:
    """Rerank retrieved documents for better relevance using cross-encoders."""

    def __init__(self):
        self.use_ml_reranking = False
        try:
            from sentence_transformers import CrossEncoder

            # Load a lightweight cross-encoder for reranking
            self.model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
            self.use_ml_reranking = True
        except ImportError:
            print(
                "Warning: sentence-transformers not installed. Using simple reranking only."
            )

    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Rerank documents for relevance to the query.

        Methods:
        1. ML-based: Cross-encoder (if available)
        2. Fallback: Simple relevance scoring
        """

        if not documents:
            return []

        if self.use_ml_reranking:
            return await self._rerank_ml(query, documents, top_k)
        else:
            return await self._rerank_simple(query, documents, top_k)

    async def _rerank_ml(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int,
    ) -> List[Dict[str, Any]]:
        """Rerank using cross-encoder ML model."""
        try:
            # Prepare document texts
            doc_texts = [doc.get("chunk_text", "") for doc in documents]

            # Score each document
            scores = self.model.predict(
                [[query, doc_text] for doc_text in doc_texts],
                show_progress_bar=False,
            )

            # Attach scores to documents
            for i, doc in enumerate(documents):
                doc["reranker_score"] = float(scores[i])

            # Sort by reranker score
            documents.sort(key=lambda x: x.get("reranker_score", 0), reverse=True)

            return documents[:top_k]

        except Exception as e:
            print(f"Error in ML reranking: {e}")
            return documents[:top_k]

    async def _rerank_simple(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_k: int,
    ) -> List[Dict[str, Any]]:
        """Simple reranking based on query term density and relevance."""

        query_words = set(query.lower().split())

        for doc in documents:
            chunk_text = doc.get("chunk_text", "").lower()
            chunk_words = chunk_text.split()

            # Count query term matches
            matches = sum(1 for word in chunk_words if word in query_words)

            # Calculate relevance score (0-1)
            relevance = matches / max(len(chunk_words), 1)

            # Combine with existing score
            existing_score = doc.get("combined_score", doc.get("score", 0))
            doc["reranker_score"] = (existing_score * 0.7) + (relevance * 0.3)

        # Sort by reranker score
        documents.sort(key=lambda x: x.get("reranker_score", 0), reverse=True)

        return documents[:top_k]


reranker_service = RerankerService()
