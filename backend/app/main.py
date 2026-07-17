from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import settings
from app.database import engine, Base
from app.api import health, chat, config, auth, websocket_chat
# Disabled: upload, scrape, analytics - depend on RAG services
# from app.api import upload, scrape, analytics

# Create tables on startup (skip if DB not available)
try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    print(f"⚠️  Database not available: {e}")
    print("✅ Chat with OpenRouter works without a database!")


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 App startup")
    yield
    print("🛑 App shutdown")


app = FastAPI(
    title="Maya AI Chat",
    description="Multi-provider LLM chat with RAG & MCP support",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(websocket_chat.router, tags=["websocket"])
app.include_router(config.router, prefix="/api/config", tags=["config"])
# Disabled for minimal setup (depend on RAG):
# app.include_router(upload.router, prefix="/api/upload", tags=["upload"])
# app.include_router(scrape.router, prefix="/api/scrape", tags=["scrape"])
# app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])


@app.get("/")
async def root():
    return {"message": "Welcome to Maya AI Chat API", "version": "0.1.0"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=settings.host, port=settings.port)
