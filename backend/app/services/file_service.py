from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.integrations.file_parsers import file_parser
from app.services.rag_service import rag_service
from app.models.file import FileChunk
import uuid


class FileIngestionService:
    """Handle file upload, parsing, chunking, and ingestion into RAG."""

    async def process_file(
        self,
        file_path: str,
        file_id: str,
        user_id: str,
        db: Session = None,
    ) -> Dict[str, Any]:
        """
        Process uploaded file:
        1. Parse file content
        2. Chunk text
        3. Generate embeddings & ingest into Pinecone
        4. Save chunk metadata to database
        Returns: processing result with statistics
        """
        try:
            # Parse file content
            text_content = await file_parser.parse_file(file_path)

            if not text_content or len(text_content.strip()) == 0:
                return {
                    "status": "error",
                    "message": "File appears to be empty",
                    "chunks_count": 0,
                }

            # Chunk text
            chunks = await rag_service.chunk_text(text_content)

            if not chunks:
                return {
                    "status": "error",
                    "message": "Could not chunk file content",
                    "chunks_count": 0,
                }

            # Ingest chunks into Pinecone
            chunk_info = await rag_service.ingest_chunks(
                chunks,
                file_id,
                namespace=user_id,  # Namespace by user for isolation
                metadata={"user_id": user_id},
            )

            # Save chunks to database
            if db:
                for chunk_meta in chunk_info:
                    db_chunk = FileChunk(
                        id=str(uuid.uuid4()),
                        file_id=file_id,
                        chunk_text=chunk_meta.get("chunk_text", ""),
                        chunk_index=chunk_meta.get("chunk_index", 0),
                        embedding_id=chunk_meta.get("embedding_id", ""),
                    )
                    db.add(db_chunk)

                db.commit()

            return {
                "status": "success",
                "message": f"Successfully processed file into {len(chunks)} chunks",
                "chunks_count": len(chunks),
                "chunk_info": chunk_info,
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Error processing file: {str(e)}",
                "chunks_count": 0,
            }


file_ingestion_service = FileIngestionService()
