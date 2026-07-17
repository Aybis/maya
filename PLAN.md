# AI Chat App with RAG & Multi-Provider LLM Support - Implementation Plan

## Project Overview

A full-stack web application for intelligent chatting with:
- Multi-provider LLM support (OpenAI, Anthropic, OpenRouter, local Ollama, Bedrock, Gemini, etc.)
- RAG (Retrieval Augmented Generation) via file uploads & web scraping
- MCP (Model Context Protocol) server integration for tool calling
- Chat history & analytics (DuckDB)
- Config management for LLM providers, MCP servers, model preferences

**MVP Scope:** Chat + RAG + Multi-provider routing + MCP integration
**Later:** Visualizations, advanced analytics, insights dashboard

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     React Frontend                          │
│  (Chat UI, File Upload, Config Dashboard, MCP Settings)    │
└───────────────────┬─────────────────────────────────────────┘
                    │ HTTP + WebSocket
                    ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  API Layer (Routes)                                  │  │
│  │  • /chat, /upload, /scrape, /config, /history       │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Service Layer                                       │  │
│  │  • ChatService (message handling)                    │  │
│  │  • RAGService (embedding, retrieval)                 │  │
│  │  • FileIngestionService (parsing, chunking)         │  │
│  │  • WebScraperService (fetch & chunk content)        │  │
│  │  • ConfigService (store/retrieve settings)          │  │
│  │  • MCPService (call MCP tools)                       │  │
│  │  • LLMRouter (route to providers via LiteLLM)       │  │
│  └──────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Data Layer (ORM, DB Access)                        │  │
│  │  • SQLAlchemy (PostgreSQL ORM)                       │  │
│  │  • Pinecone client (vector operations)               │  │
│  │  • DuckDB client (analytics)                         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┬──────────────┬────────────┐
        ▼           ▼           ▼              ▼            ▼
    ┌────────┐ ┌─────────┐ ┌────────┐ ┌──────────┐ ┌─────────┐
    │PostgreSQL Pinecone  DuckDB  LLM Providers MCP Servers
    │(History)  (Vectors) (Logs)  (OpenAI,      (External
    │           (RAG)     (Metrics Anthropic,   tools)
    │                            OpenRouter, etc)
    └────────┘ └─────────┘ └────────┘ └──────────┘ └─────────┘
```

---

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | React + TypeScript | Chat UI, file upload, config |
| **Backend** | FastAPI + Uvicorn | Async web server, WebSocket |
| **Database** | PostgreSQL | Chat history, users, configs |
| **Vector DB** | Pinecone | RAG embeddings & retrieval |
| **Analytics DB** | DuckDB | Structured queries, metrics |
| **LLM Routing** | LiteLLM | Multi-provider abstraction |
| **RAG Pipeline** | Langchain/LlamaIndex | Chunking, embedding, retrieval |
| **MCP Integration** | mcp-python SDK | Tool calling |
| **Web Scraping** | BeautifulSoup + Playwright | Website content extraction |
| **ORM** | SQLAlchemy | PostgreSQL queries |
| **Validation** | Pydantic | Config & request validation |
| **Async Tasks** | Celery + Redis | Background jobs (optional, MVP can skip) |
| **Styling** | TailwindCSS | Frontend UI |
| **Deployment** | Docker + docker-compose | Local & cloud-ready |

---

## Project File Structure

```
maya/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                          # FastAPI app entry point
│   │   ├── config.py                        # Settings (env vars, secrets)
│   │   ├── database.py                      # PostgreSQL connection & session
│   │   │
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py                      # POST /chat/message, GET /chat/history
│   │   │   ├── upload.py                    # POST /upload (file ingestion)
│   │   │   ├── scrape.py                    # POST /scrape (web scraping)
│   │   │   ├── config.py                    # GET/POST /config (LLM, MCP settings)
│   │   │   ├── rag.py                       # POST /rag/query (RAG retrieval)
│   │   │   └── health.py                    # GET /health
│   │   │
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py                      # ChatMessage, Conversation ORM models
│   │   │   ├── config.py                    # LLMConfig, MCPServer, UserSettings ORM
│   │   │   ├── file.py                      # UploadedFile, Chunk ORM models
│   │   │   └── schema.py                    # Pydantic schemas for API validation
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── chat_service.py              # ChatService class
│   │   │   ├── rag_service.py               # RAGService: chunking, embedding, retrieval
│   │   │   ├── file_service.py              # FileIngestionService: parse files
│   │   │   ├── scraper_service.py           # WebScraperService: fetch & chunk URLs
│   │   │   ├── config_service.py            # ConfigService: manage settings
│   │   │   ├── llm_router.py                # LLMRouter: route to LiteLLM providers
│   │   │   ├── mcp_service.py               # MCPService: call MCP servers
│   │   │   └── embedding_service.py         # EmbeddingService: generate embeddings
│   │   │
│   │   ├── integrations/
│   │   │   ├── __init__.py
│   │   │   ├── litellm_client.py            # LiteLLM provider abstraction
│   │   │   ├── pinecone_client.py           # Pinecone vector DB client
│   │   │   ├── mcp_client.py                # MCP SDK wrapper
│   │   │   ├── duckdb_client.py             # DuckDB analytics client
│   │   │   └── file_parsers.py              # PDF, DOCX, TXT parsers
│   │   │
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   ├── logger.py                    # Logging setup
│   │   │   ├── exceptions.py                # Custom exceptions
│   │   │   └── validators.py                # Input validators
│   │   │
│   │   └── websocket/
│   │       ├── __init__.py
│   │       └── manager.py                   # WebSocket connection manager
│   │
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py                      # Pytest fixtures
│   │   ├── test_chat_service.py
│   │   ├── test_rag_service.py
│   │   ├── test_file_service.py
│   │   └── test_api_endpoints.py
│   │
│   ├── migrations/                          # Alembic DB migrations
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │
│   ├── requirements.txt                     # Python dependencies
│   ├── Dockerfile
│   ├── docker-compose.yml
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatWindow.tsx               # Main chat UI
│   │   │   ├── FileUpload.tsx               # File upload widget
│   │   │   ├── ConfigPanel.tsx              # LLM & MCP settings
│   │   │   ├── ChatHistory.tsx              # Message history sidebar
│   │   │   └── MessageBubble.tsx            # Single message display
│   │   │
│   │   ├── pages/
│   │   │   ├── Chat.tsx                     # Chat page
│   │   │   ├── Config.tsx                   # Config settings page
│   │   │   └── History.tsx                  # Chat history page
│   │   │
│   │   ├── services/
│   │   │   ├── api.ts                       # API client (fetch/axios)
│   │   │   ├── websocket.ts                 # WebSocket client
│   │   │   └── storage.ts                   # LocalStorage utils
│   │   │
│   │   ├── store/
│   │   │   └── chatStore.ts                 # Zustand store (messages, config)
│   │   │
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   │
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── tailwind.config.ts
│
├── docker-compose.yml                       # Services: PostgreSQL, Pinecone, etc.
├── PLAN.md                                  # This file
└── README.md
```

---

## Database Schema (PostgreSQL)

### Core Tables

```sql
-- Users
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email VARCHAR UNIQUE NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Conversations
CREATE TABLE conversations (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  title VARCHAR,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Chat Messages
CREATE TABLE chat_messages (
  id UUID PRIMARY KEY,
  conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
  role VARCHAR(10),  -- 'user', 'assistant', 'system'
  content TEXT NOT NULL,
  metadata JSONB,    -- Model used, provider, tokens, etc.
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Uploaded Files
CREATE TABLE uploaded_files (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  filename VARCHAR NOT NULL,
  file_type VARCHAR,
  file_path VARCHAR,
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  processed BOOLEAN DEFAULT FALSE
);

-- File Chunks (for RAG)
CREATE TABLE file_chunks (
  id UUID PRIMARY KEY,
  file_id UUID REFERENCES uploaded_files(id) ON DELETE CASCADE,
  chunk_text TEXT NOT NULL,
  chunk_index INT,
  embedding_id VARCHAR,  -- Pinecone vector ID
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Scraped Content
CREATE TABLE scraped_content (
  id UUID PRIMARY KEY,
  url VARCHAR NOT NULL,
  title VARCHAR,
  content TEXT,
  chunk_text TEXT,
  embedding_id VARCHAR,  -- Pinecone vector ID
  scraped_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- LLM Configurations
CREATE TABLE llm_configs (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  provider VARCHAR NOT NULL,  -- 'openai', 'anthropic', 'openrouter', 'local', etc.
  model VARCHAR NOT NULL,
  api_key VARCHAR ENCRYPTED,
  api_base VARCHAR,  -- For custom endpoints
  temperature FLOAT DEFAULT 0.7,
  max_tokens INT DEFAULT 2000,
  active BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- MCP Server Configurations
CREATE TABLE mcp_servers (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  name VARCHAR NOT NULL,
  url VARCHAR NOT NULL,
  api_key VARCHAR ENCRYPTED,
  enabled BOOLEAN DEFAULT TRUE,
  tools JSONB,  -- List of available tools from MCP server
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Analytics/Logs (DuckDB)
CREATE TABLE chat_analytics (
  id UUID PRIMARY KEY,
  conversation_id UUID,
  user_id UUID,
  provider VARCHAR,
  model VARCHAR,
  tokens_input INT,
  tokens_output INT,
  latency_ms INT,
  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## API Endpoints (MVP)

### Chat
- `POST /api/chat/message` - Send message, get response (with RAG + MCP)
- `GET /api/chat/conversations` - List user conversations
- `GET /api/chat/conversations/{id}` - Get conversation with messages
- `DELETE /api/chat/conversations/{id}` - Delete conversation

### File Upload & RAG
- `POST /api/upload` - Upload file, auto-chunk & embed
- `GET /api/files` - List uploaded files
- `DELETE /api/files/{id}` - Delete file & chunks
- `POST /api/rag/query` - Query against RAG index

### Web Scraping
- `POST /api/scrape` - Scrape URL, chunk & embed content
- `GET /api/scraped-content` - List scraped URLs

### LLM Config
- `GET /api/config/llm` - Get active LLM config
- `POST /api/config/llm` - Set/update LLM config (provider, model, API key)
- `GET /api/config/llm/providers` - List available providers

### MCP Integration
- `GET /api/config/mcp` - List configured MCP servers
- `POST /api/config/mcp` - Add MCP server
- `DELETE /api/config/mcp/{id}` - Remove MCP server
- `GET /api/config/mcp/{id}/tools` - Get available tools from MCP server

### Health
- `GET /api/health` - API status

### WebSocket
- `WS /ws/chat/{conversation_id}` - Real-time chat stream

---

## Core Components Breakdown

### 1. LLM Router (LiteLLM Integration)
**File:** `backend/app/integrations/litellm_client.py`

```python
class LLMRouter:
    async def chat_completion(
        provider: str,
        model: str,
        messages: List[Message],
        tools: Optional[List[Tool]] = None,
        **kwargs
    ) -> str:
        # Route to LiteLLM based on provider
        # Handle tool calling for MCP
        # Return streaming or non-streaming response
```

**Supported Providers:**
- OpenAI (gpt-4, gpt-3.5-turbo, etc.)
- Anthropic (claude-3, claude-opus, etc.)
- OpenRouter (any model via OpenRouter)
- Local (via Ollama - requires local Ollama server)
- Amazon Bedrock
- Google Gemini
- Custom endpoints (any OpenAI-compatible API)

### 2. RAG Pipeline (Langchain/LlamaIndex)
**File:** `backend/app/services/rag_service.py`

```python
class RAGService:
    async def ingest_file(file: File) -> List[Chunk]:
        # Parse file (PDF, DOCX, TXT)
        # Split into chunks
        # Generate embeddings (via OpenAI, Cohere, local, etc.)
        # Store in Pinecone

    async def ingest_url(url: str) -> List[Chunk]:
        # Scrape content
        # Chunk content
        # Embed & store in Pinecone

    async def retrieve(query: str, top_k: int = 5) -> List[Chunk]:
        # Embed query
        # Search Pinecone
        # Return relevant chunks
```

### 3. MCP Service (Tool Calling)
**File:** `backend/app/services/mcp_service.py`

```python
class MCPService:
    async def call_tool(server_id: str, tool_name: str, args: Dict) -> Any:
        # Connect to MCP server
        # Call tool with args
        # Return result

    async def get_tools(server_id: str) -> List[Tool]:
        # Fetch available tools from MCP server
```

### 4. Chat Service (Message Handling)
**File:** `backend/app/services/chat_service.py`

```python
class ChatService:
    async def process_message(
        user_id: str,
        conversation_id: str,
        message: str,
        use_rag: bool = True,
        mcp_tools: Optional[List[str]] = None
    ) -> str:
        # Retrieve RAG context if enabled
        # Prepare system prompt with RAG + MCP tools
        # Call LLMRouter
        # Handle tool calling (MCP)
        # Stream response via WebSocket
        # Save to PostgreSQL
```

### 5. File Ingestion Service
**File:** `backend/app/services/file_service.py`

```python
class FileIngestionService:
    async def process_file(file: File) -> List[Chunk]:
        # Detect file type
        # Parse (PDF, DOCX, TXT, etc.)
        # Split into semantic chunks (via Langchain)
        # Call RAGService.ingest()
        # Save metadata to PostgreSQL
```

### 6. Web Scraper Service
**File:** `backend/app/services/scraper_service.py`

```python
class WebScraperService:
    async def scrape_and_ingest(url: str, use_playwright: bool = False) -> List[Chunk]:
        # Fetch URL (BeautifulSoup or Playwright for JS-heavy sites)
        # Extract main content
        # Chunk & embed
        # Save to PostgreSQL + Pinecone
```

### 7. Config Service
**File:** `backend/app/services/config_service.py`

```python
class ConfigService:
    async def save_llm_config(user_id: str, config: LLMConfig) -> None:
        # Validate config
        # Test API key (optional)
        # Encrypt API key
        # Save to PostgreSQL

    async def get_active_llm_config(user_id: str) -> LLMConfig:
        # Fetch active config
        # Decrypt API key

    async def save_mcp_server(user_id: str, server: MCPServer) -> None:
        # Validate MCP server endpoint
        # Fetch & cache tools list
        # Save to PostgreSQL
```

---

## Implementation Phases

### Phase 1: Core Infrastructure (Week 1)
- [x] Project setup (FastAPI scaffold, PostgreSQL, env config)
- [x] Database schema & migrations (Alembic)
- [x] Basic API structure (routes, models, schemas)
- [x] Authentication (optional for MVP, can use session tokens)
- [x] WebSocket setup for real-time chat

### Phase 2: LLM Integration (Week 1-2)
- [ ] LiteLLM integration (LLMRouter)
- [ ] Config API (save/retrieve LLM settings)
- [ ] Basic chat endpoint (POST /api/chat/message)
- [ ] Stream chat response via WebSocket

### Phase 3: RAG Pipeline (Week 2-3)
- [ ] File upload API
- [ ] File parsing (PDF, DOCX, TXT)
- [ ] Chunking strategy (via Langchain)
- [ ] Embedding generation (OpenAI embeddings or local)
- [ ] Pinecone integration (store & retrieve)
- [ ] RAG context injection into chat

### Phase 4: MCP Integration (Week 3)
- [ ] MCP service (tool listing, calling)
- [ ] Config API for MCP servers
- [ ] Tool calling in chat (LLM → MCP tool → response)
- [ ] Tool result injection into chat context

### Phase 5: Web Scraping (Week 3-4)
- [ ] BeautifulSoup scraper
- [ ] Playwright for JS-heavy sites (optional)
- [ ] Scrape endpoint
- [ ] Auto-chunk & embed scraped content

### Phase 6: Frontend (Week 4-5)
- [ ] React + TypeScript setup (Vite)
- [ ] Chat UI (messages, input, file upload)
- [ ] Config panel (LLM provider, MCP servers, model selection)
- [ ] WebSocket client integration
- [ ] Chat history sidebar
- [ ] File upload widget

### Phase 7: Deployment (Week 5)
- [ ] Docker setup (backend, frontend, PostgreSQL, Pinecone)
- [ ] docker-compose for local development
- [ ] Cloud deployment docs (AWS/GCP/DigitalOcean)
- [ ] Environment variable management

### Phase 8+: Enhancements (Later)
- [ ] Visualizations (Recharts for analytics)
- [ ] DuckDB analytics dashboard
- [ ] Conversation insights (summary, key points)
- [ ] Celery for background jobs
- [ ] User authentication & multi-user support
- [ ] Rate limiting & billing

---

## Key Integration Points

### 1. LiteLLM Provider Routing
**Pseudo-code:**
```python
async def route_to_llm(provider, model, messages, tools=None):
    if provider == "openai":
        return await litellm.acompletion(model="gpt-4", messages=messages, tools=tools)
    elif provider == "anthropic":
        return await litellm.acompletion(model="claude-3-opus", messages=messages, tools=tools)
    elif provider == "openrouter":
        return await litellm.acompletion(model=model, api_base="https://openrouter.ai/api/v1", messages=messages, tools=tools)
    elif provider == "local":
        return await litellm.acompletion(model=model, api_base="http://localhost:11434/v1", messages=messages, tools=tools)
    # ... other providers
```

### 2. RAG Context Injection
**Flow:**
```
User message → Embed query → Search Pinecone → Get top-K chunks → 
Build system prompt: "Use this context: {chunks}" → 
Send to LLM with message
```

### 3. MCP Tool Calling
**Flow:**
```
LLM returns: {"type": "tool_use", "name": "web_search", "input": {...}} →
MCPService.call_tool(tool_name, input) →
Get result → Inject back to LLM → LLM generates final response
```

### 4. WebSocket Real-time Chat
**Flow:**
```
Frontend sends message via WebSocket →
Backend receives → Processes (RAG, LLM, MCP) →
Streams response tokens → Frontend receives & renders in real-time
```

---

## Deployment Checklist

- [ ] Docker images built (backend, frontend)
- [ ] PostgreSQL containerized
- [ ] Pinecone API key configured
- [ ] Environment variables set (.env.prod)
- [ ] Reverse proxy setup (nginx)
- [ ] SSL certificates (Let's Encrypt)
- [ ] Database backups automated
- [ ] Logging & monitoring (CloudWatch, DataDog, etc.)
- [ ] CI/CD pipeline (GitHub Actions, GitLab CI, etc.)

---

## Next Steps

1. **Initialize project structure** - Create directories, install dependencies
2. **Set up database** - PostgreSQL + Alembic migrations
3. **Build LLM router** - LiteLLM integration & config API
4. **Implement chat endpoint** - Basic message → LLM → response
5. **Add RAG pipeline** - File upload, chunking, Pinecone
6. **Integrate MCP** - Tool listing & calling
7. **Build React frontend** - Chat UI, config panel
8. **Deploy** - Docker, cloud setup

---

## Useful Libraries & Resources

**Python Backend:**
- FastAPI: https://fastapi.tiangolo.com/
- LiteLLM: https://litellm.ai/
- Langchain: https://python.langchain.com/
- SQLAlchemy: https://www.sqlalchemy.org/
- Pinecone SDK: https://docs.pinecone.io/
- MCP Python SDK: https://github.com/anthropics/python-sdk

**Frontend:**
- React: https://react.dev/
- TailwindCSS: https://tailwindcss.com/
- Zustand: https://github.com/pmndrs/zustand
- Vite: https://vitejs.dev/

**Database:**
- PostgreSQL: https://www.postgresql.org/
- DuckDB: https://duckdb.org/
- Alembic: https://alembic.sqlalchemy.org/

**Deployment:**
- Docker: https://www.docker.com/
- Docker Compose: https://docs.docker.com/compose/

---

## Questions & Decisions

**Open questions to resolve:**
1. **Authentication:** Use session tokens, JWT, or OAuth? (MVP: session tokens)
2. **Embedding model:** OpenAI embeddings (paid) or open-source (Sentence Transformers)?
3. **Async tasks:** Use Celery + Redis for background jobs, or keep everything synchronous?
4. **Rate limiting:** Implement per-user rate limits from day 1?
5. **Database backup:** Strategy for PostgreSQL backups?

---

**Version:** 1.0
**Last Updated:** 2026-07-17
**Status:** Ready for implementation
