from fastapi import APIRouter, File, UploadFile, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import Optional
import os
from app.database import get_db
from app.models.file import UploadedFile
from app.models.schema import UploadedFileResponse
from app.services.file_service import file_ingestion_service
from app.utils.auth import decode_token

router = APIRouter()

# Create upload directory if it doesn't exist
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def get_current_user_id(authorization: Optional[str] = Header(None)) -> str:
    """Extract user ID from JWT token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authorization",
        )

    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )

    return payload.get("sub")


@router.post("/file")
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """Upload and process a file for RAG."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )

    # Validate file type
    allowed_types = {".txt", ".pdf", ".docx"}
    file_ext = os.path.splitext(file.filename)[1].lower()

    if file_ext not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type '{file_ext}' not supported. Allowed: {', '.join(allowed_types)}",
        )

    try:
        # Save file to disk
        file_path = os.path.join(UPLOAD_DIR, f"{user_id}_{file.filename}")
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)

        # Create database record
        new_file = UploadedFile(
            user_id=user_id,
            filename=file.filename,
            file_type=file_ext.strip("."),
            file_path=file_path,
            processed=False,
        )
        db.add(new_file)
        db.commit()
        db.refresh(new_file)

        # Process file asynchronously (in background)
        # For MVP, we'll do it synchronously
        result = await file_ingestion_service.process_file(
            file_path=file_path,
            file_id=new_file.id,
            user_id=user_id,
            db=db,
        )

        # Update processed status
        new_file.processed = result["status"] == "success"
        db.commit()

        return {
            "file_id": new_file.id,
            "filename": new_file.filename,
            "file_type": new_file.file_type,
            "status": result["status"],
            "message": result["message"],
            "chunks_count": result.get("chunks_count", 0),
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error uploading file: {str(e)}",
        )


@router.get("/files")
async def list_files(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """List all uploaded files for the user."""
    files = db.query(UploadedFile).filter(UploadedFile.user_id == user_id).all()
    return [
        {
            "id": f.id,
            "filename": f.filename,
            "file_type": f.file_type,
            "uploaded_at": f.uploaded_at,
            "processed": f.processed,
            "chunks_count": len(f.chunks),
        }
        for f in files
    ]


@router.get("/files/{file_id}", response_model=UploadedFileResponse)
async def get_file(
    file_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """Get file details with chunks."""
    file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id,
        UploadedFile.user_id == user_id,
    ).first()

    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    return file


@router.delete("/files/{file_id}")
async def delete_file(
    file_id: str,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """Delete a file and its chunks."""
    file = db.query(UploadedFile).filter(
        UploadedFile.id == file_id,
        UploadedFile.user_id == user_id,
    ).first()

    if not file:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")

    # Delete file from disk
    if os.path.exists(file.file_path):
        try:
            os.remove(file.file_path)
        except Exception as e:
            print(f"Warning: Could not delete file from disk: {e}")

    # Delete from database (cascades to chunks)
    db.delete(file)
    db.commit()

    return {"message": "File deleted successfully"}
