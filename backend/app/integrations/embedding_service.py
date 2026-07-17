from typing import List
import os
from app.config import settings


class EmbeddingService:
    """Generate embeddings for text chunks using various providers."""

    def __init__(self):
        self.provider = "openai"  # Default provider
        self.api_key = settings.openai_api_key

    async def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        if self.provider == "openai":
            return await self._embed_with_openai(text)
        else:
            # Fallback to OpenAI if no provider specified
            return await self._embed_with_openai(text)

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        embeddings = []
        for text in texts:
            embedding = await self.embed_text(text)
            embeddings.append(embedding)
        return embeddings

    async def _embed_with_openai(self, text: str) -> List[float]:
        """Generate embedding using OpenAI API."""
        try:
            import openai

            # Configure OpenAI client
            client = openai.AsyncOpenAI(api_key=self.api_key)

            response = await client.embeddings.create(
                model="text-embedding-3-small",
                input=text,
            )

            return response.data[0].embedding

        except ImportError:
            raise Exception(
                "OpenAI library not installed. Install with: pip install openai"
            )
        except Exception as e:
            raise Exception(f"Failed to generate embedding: {str(e)}")

    async def embed_batch_openai(self, texts: List[str]) -> List[List[float]]:
        """Batch embed multiple texts at once (more efficient)."""
        try:
            import openai

            client = openai.AsyncOpenAI(api_key=self.api_key)

            response = await client.embeddings.create(
                model="text-embedding-3-small",
                input=texts,
            )

            # Sort by index to maintain order
            embeddings = [None] * len(texts)
            for data in response.data:
                embeddings[data.index] = data.embedding

            return embeddings

        except Exception as e:
            raise Exception(f"Failed to generate batch embeddings: {str(e)}")


embedding_service = EmbeddingService()
