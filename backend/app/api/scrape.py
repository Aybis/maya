from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.services.scraper_service import web_scraper_service
from app.utils.auth import decode_token

router = APIRouter()


class ScrapeRequest(BaseModel):
    url: str = Field(..., description="URL to scrape")
    use_playwright: bool = Field(default=False, description="Use Playwright for JS-heavy sites")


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


@router.post("/")
async def scrape_url(
    req: ScrapeRequest,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_current_user_id),
):
    """Scrape a URL and add its content to RAG index."""
    if not req.url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL is required",
        )

    try:
        result = await web_scraper_service.scrape_and_ingest(
            url=req.url,
            user_id=user_id,
            use_playwright=req.use_playwright,
            db=db,
        )

        if result["status"] == "error":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["message"],
            )

        return {
            "status": "success",
            "message": result["message"],
            "url": req.url,
            "chunks_count": result.get("chunks_count", 0),
            "scrape_id": result.get("scrape_id"),
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error scraping URL: {str(e)}",
        )
