from typing import List, Dict, Any
from bs4 import BeautifulSoup
import httpx
from sqlalchemy.orm import Session
from app.services.rag_service import rag_service
from app.models.file import UploadedFile, FileChunk
import uuid
import hashlib


class WebScraperService:
    """Scrape web content and ingest into RAG."""

    async def scrape_and_ingest(
        self,
        url: str,
        user_id: str,
        use_playwright: bool = False,
        db: Session = None,
    ) -> Dict[str, Any]:
        """
        Scrape URL, chunk content, and ingest into RAG.
        """
        try:
            # Validate URL
            if not url.startswith(("http://", "https://")):
                return {
                    "status": "error",
                    "message": "Invalid URL. Must start with http:// or https://",
                    "chunks_count": 0,
                }

            # Fetch content
            text_content = await self._fetch_content(url, use_playwright)

            if not text_content or len(text_content.strip()) < 50:
                return {
                    "status": "error",
                    "message": "Could not extract meaningful content from URL",
                    "chunks_count": 0,
                }

            # Chunk text
            chunks = await rag_service.chunk_text(text_content)

            if not chunks:
                return {
                    "status": "error",
                    "message": "Could not chunk scraped content",
                    "chunks_count": 0,
                }

            # Create a unique ID for this scrape
            url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
            scrape_id = f"scrape_{url_hash}_{uuid.uuid4().hex[:8]}"

            # Ingest into Pinecone
            chunk_info = await rag_service.ingest_chunks(
                chunks,
                scrape_id,
                namespace=user_id,
                metadata={"source": "web_scrape", "url": url, "user_id": user_id},
            )

            # Save to database as a special "scraped" file
            if db:
                # Create a virtual file record
                scraped_file = UploadedFile(
                    id=scrape_id,
                    user_id=user_id,
                    filename=f"Scraped: {url[:50]}...",
                    file_type="url",
                    file_path=url,
                    processed=True,
                )
                db.add(scraped_file)

                # Save chunks
                for chunk_meta in chunk_info:
                    db_chunk = FileChunk(
                        id=str(uuid.uuid4()),
                        file_id=scrape_id,
                        chunk_text=chunk_meta.get("chunk_text", ""),
                        chunk_index=chunk_meta.get("chunk_index", 0),
                        embedding_id=chunk_meta.get("embedding_id", ""),
                    )
                    db.add(db_chunk)

                db.commit()

            return {
                "status": "success",
                "message": f"Successfully scraped URL into {len(chunks)} chunks",
                "chunks_count": len(chunks),
                "url": url,
                "scrape_id": scrape_id,
            }

        except Exception as e:
            return {
                "status": "error",
                "message": f"Error scraping URL: {str(e)}",
                "chunks_count": 0,
            }

    async def _fetch_content(self, url: str, use_playwright: bool = False) -> str:
        """Fetch and parse web page content."""
        if use_playwright:
            return await self._fetch_with_playwright(url)
        else:
            return await self._fetch_with_requests(url)

    async def _fetch_with_requests(self, url: str) -> str:
        """Fetch page using httpx (for static content)."""
        try:
            async with httpx.AsyncClient(
                timeout=15,
                follow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
            ) as client:
                response = await client.get(url)
                response.raise_for_status()

                # Parse HTML
                soup = BeautifulSoup(response.text, "html.parser")

                # Remove script and style tags
                for tag in soup(["script", "style", "meta", "link"]):
                    tag.decompose()

                # Get main content (remove nav, footer if possible)
                main = soup.find("main") or soup.find("article") or soup.body or soup
                text = main.get_text(separator=" ", strip=True) if main else ""

                # Clean up whitespace
                text = " ".join(text.split())

                return text

        except Exception as e:
            raise Exception(f"Failed to fetch {url}: {str(e)}")

    async def _fetch_with_playwright(self, url: str) -> str:
        """Fetch page using Playwright (for JS-heavy content)."""
        try:
            from playwright.async_api import async_playwright

            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                await page.goto(url, wait_until="networkidle")
                content = await page.content()
                await browser.close()

                # Parse and extract text
                soup = BeautifulSoup(content, "html.parser")
                for tag in soup(["script", "style"]):
                    tag.decompose()

                return soup.get_text(separator=" ", strip=True)

        except ImportError:
            raise Exception(
                "Playwright not installed. Install with: pip install playwright"
            )
        except Exception as e:
            raise Exception(f"Failed to fetch {url} with Playwright: {str(e)}")


web_scraper_service = WebScraperService()
