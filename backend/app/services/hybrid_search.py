from typing import List, Dict, Any
from app.services.rag_service import rag_service
from app.integrations.pinecone_client import pinecone_client


class HybridSearchService:
    """Combine semantic search (vectors) with keyword search for better retrieval."""

    def __init__(self):
        self.rag_service = rag_service
        self.pinecone = pinecone_client

    async def hybrid_search(
        self,
        query: str,
        user_id: str,
        top_k: int = 5,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3,
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining:
        1. Semantic search (vector similarity) - 70% weight
        2. Keyword search (BM25 style) - 30% weight

        Returns ranked results based on combined score.
        """

        # 1. Semantic search via vectors
        semantic_results = await self.rag_service.retrieve(
            query=query,
            top_k=top_k * 2,  # Get more to blend with keyword results
            namespace=user_id,
            user_filter={"user_id": user_id},
        )

        # 2. Keyword search (simple substring matching for MVP)
        keyword_results = await self._keyword_search(
            query=query,
            user_id=user_id,
            top_k=top_k * 2,
        )

        # 3. Combine and rank results
        combined = await self._combine_results(
            semantic_results=semantic_results,
            keyword_results=keyword_results,
            query=query,
            semantic_weight=semantic_weight,
            keyword_weight=keyword_weight,
            top_k=top_k,
        )

        return combined

    async def _keyword_search(
        self,
        query: str,
        user_id: str,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Simple keyword search using substring matching.
        In production, would use Elasticsearch or similar for BM25.
        """
        try:
            # For MVP, we'll retrieve all chunks and do client-side filtering
            # In production, use dedicated search engine

            # Query Pinecone for all chunks (no vector, just metadata)
            from app.models.file import FileChunk
            from sqlalchemy.orm import Session
            from app.database import SessionLocal

            db = SessionLocal()

            # Search in database chunks
            chunks = db.query(FileChunk).all()
            db.close()

            # Score by keyword match
            query_lower = query.lower()
            query_words = query_lower.split()

            scored_chunks = []
            for chunk in chunks:
                chunk_text = chunk.chunk_text.lower()
                score = 0

                # Exact phrase match
                if query_lower in chunk_text:
                    score += 10

                # Individual word matches
                for word in query_words:
                    if word in chunk_text:
                        score += 1

                if score > 0:
                    scored_chunks.append(
                        {
                            "chunk_id": chunk.id,
                            "chunk_text": chunk.chunk_text,
                            "score": score / len(query_words),  # Normalize
                            "keyword_score": score,
                        }
                    )

            # Sort by score and return top-k
            scored_chunks.sort(key=lambda x: x["keyword_score"], reverse=True)
            return scored_chunks[:top_k]

        except Exception as e:
            print(f"Error in keyword search: {e}")
            return []

    async def _combine_results(
        self,
        semantic_results: List[Dict[str, Any]],
        keyword_results: List[Dict[str, Any]],
        query: str,
        semantic_weight: float,
        keyword_weight: float,
        top_k: int,
    ) -> List[Dict[str, Any]]:
        """Combine semantic and keyword results with weighted scoring."""

        # Create index of results by ID
        result_map: Dict[str, Dict[str, Any]] = {}

        # Add semantic results
        for i, result in enumerate(semantic_results):
            chunk_id = result.get("chunk_id")
            semantic_score = result.get("score", 0)
            # Normalize to 0-1 based on position
            normalized_score = 1 - (i / max(len(semantic_results), 1))

            result_map[chunk_id] = {
                "chunk_id": chunk_id,
                "chunk_text": result.get("chunk_text", ""),
                "semantic_score": semantic_score * semantic_weight,
                "normalized_semantic": normalized_score * semantic_weight,
                "keyword_score": 0,
                "source": result.get("file_id", ""),
            }

        # Add keyword results
        for i, result in enumerate(keyword_results):
            chunk_id = result.get("chunk_id")
            keyword_score = result.get("keyword_score", 0)
            normalized_keyword = (1 - (i / max(len(keyword_results), 1))) * keyword_weight

            if chunk_id in result_map:
                result_map[chunk_id]["keyword_score"] = keyword_score * keyword_weight
                result_map[chunk_id]["normalized_keyword"] = normalized_keyword
            else:
                result_map[chunk_id] = {
                    "chunk_id": chunk_id,
                    "chunk_text": result.get("chunk_text", ""),
                    "semantic_score": 0,
                    "normalized_semantic": 0,
                    "keyword_score": keyword_score * keyword_weight,
                    "normalized_keyword": normalized_keyword,
                }

        # Calculate combined score and sort
        combined_results = []
        for chunk_id, result in result_map.items():
            combined_score = (
                result.get("normalized_semantic", 0) + result.get("normalized_keyword", 0)
            )
            result["combined_score"] = combined_score
            combined_results.append(result)

        combined_results.sort(key=lambda x: x["combined_score"], reverse=True)

        return combined_results[:top_k]


hybrid_search_service = HybridSearchService()
