from typing import List, Dict, Any, Optional
from app.config import settings
import uuid


class PineconeClient:
    """Wrapper for Pinecone vector database operations."""

    def __init__(self):
        self.api_key = settings.pinecone_api_key
        self.index_name = settings.pinecone_index_name
        self.index = None

        if self.api_key:
            try:
                from pinecone import Pinecone

                # Initialize Pinecone
                pc = Pinecone(api_key=self.api_key)
                self.index = pc.Index(self.index_name)
            except Exception as e:
                print(f"Warning: Could not initialize Pinecone: {e}")
                print("RAG features will be limited. Set PINECONE_API_KEY to enable.")

    async def upsert_vectors(
        self,
        vectors: List[tuple],  # List of (id, embedding, metadata)
        namespace: str = "default",
    ) -> None:
        """
        Upsert vectors to Pinecone index.
        vectors format: [(id, embedding_list, metadata_dict), ...]
        """
        if not self.index:
            raise Exception(
                "Pinecone not initialized. Set PINECONE_API_KEY in .env"
            )

        try:
            # Prepare vectors for Pinecone
            vectors_to_upsert = [
                (vec_id, vec_embedding, vec_metadata)
                for vec_id, vec_embedding, vec_metadata in vectors
            ]

            # Upsert to Pinecone
            self.index.upsert(
                vectors=vectors_to_upsert,
                namespace=namespace,
            )
        except Exception as e:
            raise Exception(f"Failed to upsert vectors to Pinecone: {str(e)}")

    async def query(
        self,
        query_vector: List[float],
        top_k: int = 5,
        namespace: str = "default",
        filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Query Pinecone index for similar vectors.
        Returns list of matches with metadata.
        """
        if not self.index:
            # Fallback if Pinecone not initialized
            return []

        try:
            results = self.index.query(
                vector=query_vector,
                top_k=top_k,
                namespace=namespace,
                include_metadata=True,
                filter=filter,
            )

            # Format results
            matches = []
            for match in results.get("matches", []):
                matches.append(
                    {
                        "id": match["id"],
                        "score": match.get("score", 0),
                        "metadata": match.get("metadata", {}),
                    }
                )

            return matches

        except Exception as e:
            print(f"Error querying Pinecone: {str(e)}")
            return []

    async def delete_vectors(
        self,
        vector_ids: List[str],
        namespace: str = "default",
    ) -> None:
        """Delete vectors from Pinecone index."""
        if not self.index:
            return

        try:
            self.index.delete(ids=vector_ids, namespace=namespace)
        except Exception as e:
            print(f"Error deleting vectors from Pinecone: {str(e)}")

    async def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        if not self.index:
            return {}

        try:
            return self.index.describe_index_stats()
        except Exception as e:
            print(f"Error getting Pinecone stats: {str(e)}")
            return {}


pinecone_client = PineconeClient()
