from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.file import FileChunk
import uuid

# RAG services disabled - use OpenRouter for now
# from app.integrations.file_parsers import file_parser
# from app.services.rag_service import rag_service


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
        Process uploaded file - RAG disabled, use OpenRouter for now
        Returns: stub response
        """
        return {
            "status": "disabled",
            "message": "RAG file processing disabled - use OpenRouter chat directly",
            "chunks_count": 0,
        }


file_ingestion_service = FileIngestionService()
