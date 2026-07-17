from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=True)  # 'pdf', 'docx', 'txt', etc.
    file_path = Column(String(500), nullable=False)
    uploaded_at = Column(DateTime, server_default=func.now())
    processed = Column(Boolean, default=False)

    chunks = relationship("FileChunk", back_populates="file", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<UploadedFile {self.filename}>"


class FileChunk(Base):
    __tablename__ = "file_chunks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    file_id = Column(String(36), ForeignKey("uploaded_files.id", ondelete="CASCADE"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    chunk_index = Column(Integer, nullable=True)
    embedding_id = Column(String(500), nullable=True)  # Pinecone vector ID
    created_at = Column(DateTime, server_default=func.now())

    file = relationship("UploadedFile", back_populates="chunks")

    def __repr__(self):
        return f"<FileChunk {self.id}>"
