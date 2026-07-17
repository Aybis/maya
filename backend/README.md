# Maya AI Chat - Backend

FastAPI backend for multi-provider LLM chat with RAG & MCP support.

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL 12+
- Pinecone account (for RAG)

### Local Development (without Docker)

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

4. **Run database migrations:**
   ```bash
   # TODO: Set up Alembic migrations
   ```

5. **Start the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

The API will be available at `http://localhost:8000`
OpenAPI docs: `http://localhost:8000/docs`

### Docker Compose Setup

```bash
docker-compose up --build
```

This starts:
- PostgreSQL on port 5432
- Redis on port 6379
- FastAPI backend on port 8000

## Project Structure

```
backend/
├── app/
│   ├── api/              # API routes
│   ├── models/           # SQLAlchemy ORM & Pydantic schemas
│   ├── services/         # Business logic services
│   ├── integrations/     # External service clients
│   ├── utils/            # Utility functions
│   ├── websocket/        # WebSocket handlers
│   ├── config.py         # Settings
│   ├── database.py       # Database setup
│   └── main.py           # FastAPI app
├── tests/                # Unit tests
├── requirements.txt      # Python dependencies
├── Dockerfile
└── README.md
```

## API Endpoints

### Health
- `GET /api/health` - Health check

### Chat
- `POST /api/chat/conversations` - Create conversation
- `GET /api/chat/conversations` - List conversations
- `GET /api/chat/conversations/{id}` - Get conversation
- `POST /api/chat/message` - Send message
- `DELETE /api/chat/conversations/{id}` - Delete conversation

### Configuration
- `GET /api/config/llm` - Get active LLM config
- `POST /api/config/llm` - Set LLM config
- `GET /api/config/mcp` - List MCP servers
- `POST /api/config/mcp` - Add MCP server

### File Upload
- `POST /api/upload/file` - Upload file
- `GET /api/upload/files` - List files
- `DELETE /api/upload/files/{id}` - Delete file

### Web Scraping
- `POST /api/scrape` - Scrape URL

## Environment Variables

See `.env.example` for all available options. Key ones:

- `DATABASE_URL` - PostgreSQL connection string
- `PINECONE_API_KEY` - Pinecone API key
- `OPENAI_API_KEY` - OpenAI API key (if using OpenAI)
- `ANTHROPIC_API_KEY` - Anthropic API key (if using Anthropic)

## Development Notes

### TODO: Implementation Priorities

**Phase 1 - Core:**
- [ ] Database schema & migrations (Alembic)
- [ ] Basic CRUD endpoints
- [ ] Authentication/authorization

**Phase 2 - LLM Integration:**
- [ ] Complete LiteLLM router implementation
- [ ] Support all providers (OpenAI, Anthropic, OpenRouter, local, etc.)
- [ ] Test with each provider

**Phase 3 - RAG:**
- [ ] Pinecone integration
- [ ] Embedding generation (OpenAI embeddings or local)
- [ ] File parsing (PDF, DOCX, TXT)
- [ ] RAG retrieval in chat

**Phase 4 - MCP:**
- [ ] MCP tool discovery
- [ ] Tool calling in chat flow
- [ ] Result injection

**Phase 5 - Advanced:**
- [ ] WebSocket streaming
- [ ] Analytics (DuckDB)
- [ ] File preprocessing (Playwright for JS sites)

## Testing

```bash
pytest tests/
```

## Deployment

See main project README for deployment instructions.
