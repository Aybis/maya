from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.integrations.pinecone_client import pinecone_client
from app.integrations.embedding_service import embedding_service
import uuid


class RAGService:
    """Handle RAG (Retrieval Augmented Generation) pipeline."""

    def __init__(self):
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""],
        )
        self.pinecone_client = pinecone_client
        self.embedding_service = embedding_service

    async def chunk_text(self, text: str) -> List[str]:
        """Split text into semantic chunks."""
        if not text or len(text.strip()) == 0:
            return []
        return self.splitter.split_text(text)

    async def ingest_chunks(
        self,
        chunks: List[str],
        file_id: str,
        namespace: str = "default",
        metadata: Dict[str, Any] = None,
    ) -> List[Dict[str, Any]]:
        """
        Ingest chunks into Pinecone:
        1. Generate embeddings for each chunk
        2. Upsert to Pinecone with metadata
        3. Return chunk info for database storage
        """
        if not chunks:
            return []

        try:
            # Generate embeddings for all chunks
            embeddings = await self.embedding_service.embed_batch_openai(chunks)

            # Prepare vectors for Pinecone
            vectors_to_upsert = []
            chunk_info = []

            for i, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
                chunk_id = str(uuid.uuid4())

                # Prepare metadata
                chunk_metadata = {
                    "file_id": file_id,
                    "chunk_index": i,
                    "chunk_text": chunk_text,
                    **(metadata or {}),
                }

                # Add to upsert list
                vectors_to_upsert.append((chunk_id, embedding, chunk_metadata))

                # Track chunk info
                chunk_info.append(
                    {
                        "chunk_index": i,
                        "embedding_id": chunk_id,
                        "chunk_text": chunk_text,
                    }
                )

            # Upsert to Pinecone
            await self.pinecone_client.upsert_vectors(vectors_to_upsert, namespace=namespace)

            return chunk_info

        except Exception as e:
            print(f"Error ingesting chunks: {str(e)}")
            # Return basic chunk info even if Pinecone fails
            return [
                {
                    "chunk_index": i,
                    "embedding_id": f"chunk_{file_id}_{i}",
                    "chunk_text": chunk_text,
                }
                for i, chunk_text in enumerate(chunks)
            ]

    async def retrieve(
        self,
        query: str,
        top_k: int = 5,
        namespace: str = "default",
        user_filter: Dict[str, Any] = None,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant chunks from Pinecone based on query:
        1. Embed the query
        2. Search Pinecone for similar vectors
        3. Return top-k results with metadata
        """
        if not query or len(query.strip()) == 0:
            return []

        try:
            # Embed the query
            query_embedding = await self.embedding_service.embed_text(query)

            # Search Pinecone
            matches = await self.pinecone_client.query(
                query_vector=query_embedding,
                top_k=top_k,
                namespace=namespace,
                filter=user_filter,
            )

            # Format results
            results = []
            for match in matches:
                metadata = match.get("metadata", {})
                results.append(
                    {
                        "chunk_id": match["id"],
                        "chunk_text": metadata.get("chunk_text", ""),
                        "score": match.get("score", 0),
                        "chunk_index": metadata.get("chunk_index", 0),
                        "file_id": metadata.get("file_id", ""),
                    }
                )

            return results

        except Exception as e:
            print(f"Error retrieving chunks: {str(e)}")
            return []

    async def format_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Format retrieved chunks into context string for LLM."""
        if not chunks:
            return ""

        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            chunk_text = chunk.get("chunk_text", "")
            score = chunk.get("score", 0)
            # Only include chunks with meaningful score
            if score > 0 or not score:  # Include if no score (fallback case)
                context_parts.append(f"[Source {i}]\n{chunk_text}")

        if not context_parts:
            return ""

        return "## Retrieved Context:\n\n" + "\n\n---\n\n".join(context_parts)


rag_service = RAGService()
