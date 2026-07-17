# Maya - AI Chat with Multi-Provider LLM, RAG & MCP

A full-stack web application for intelligent chatting with support for:
- **Multi-Provider LLM Routing** (OpenAI, Anthropic, OpenRouter, local Ollama, AWS Bedrock, Google Gemini, custom endpoints)
- **RAG (Retrieval Augmented Generation)** - File upload, web scraping, semantic search via Pinecone
- **MCP (Model Context Protocol)** - Tool calling for external integrations
- **Chat History & Analytics** - Persistent conversations, analytics via DuckDB
- **Config Management** - Easy setup for LLM providers and MCP servers

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 12+
- Docker & Docker Compose (optional)

### Local Development Setup

#### 1. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Edit .env with your PostgreSQL and API credentials

# Run migrations (TODO - set up Alembic)
# alembic upgrade head

# Start development server
uvicorn app.main:app --reload
```

Backend runs on `http://localhost:8000`
OpenAPI docs: `http://localhost:8000/docs`

#### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend runs on `http://localhost:3000`

### Docker Compose Setup

Start all services with one command:

```bash
docker-compose up --build
```

This starts:
- PostgreSQL on port 5432
- Redis on port 6379
- FastAPI backend on port 8000

Then run:

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```
maya/
├── backend/                      # FastAPI backend
│   ├── app/
│   │   ├── api/                  # Route handlers
│   │   ├── models/               # Database models & schemas
│   │   ├── services/             # Business logic
│   │   ├── integrations/         # External service clients
│   │   ├── utils/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   ├── Dockerfile
│   └── README.md
│
├── frontend/                     # React + TypeScript frontend
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── pages/                # Page components
│   │   ├── services/             # API client
│   │   ├── store/                # Zustand store
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── index.html
│
├── PLAN.md                       # Detailed implementation plan
├── docker-compose.yml
└── README.md                     # This file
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
- `GET /api/config/llm/all` - List all LLM configs
- `GET /api/config/mcp` - List MCP servers
- `POST /api/config/mcp` - Add MCP server
- `DELETE /api/config/mcp/{id}` - Delete MCP server

### File Upload
- `POST /api/upload/file` - Upload file
- `GET /api/upload/files` - List files
- `GET /api/upload/files/{id}` - Get file details
- `DELETE /api/upload/files/{id}` - Delete file

### Web Scraping
- `POST /api/scrape` - Scrape URL and ingest to RAG

## Features

### ✅ MVP (Phase 1-5)
- [x] Project structure & scaffolding
- [ ] Database setup (PostgreSQL + Alembic migrations)
- [ ] LiteLLM multi-provider routing
- [ ] Basic chat endpoints
- [ ] RAG pipeline (file upload, chunking, Pinecone)
- [ ] MCP tool calling
- [ ] Web scraping
- [ ] React frontend UI
- [ ] Config panel for LLM & MCP

### 📋 Phase 2+ (Later)
- [ ] WebSocket streaming for real-time chat
- [ ] Analytics dashboard (DuckDB)
- [ ] Visualizations (Recharts)
- [ ] User authentication & multi-user support
- [ ] Rate limiting & billing
- [ ] Celery for background jobs
- [ ] Advanced RAG features (hybrid search, reranking)
- [ ] Custom tool integration

## Configuration

### Environment Variables

Key variables (see `.env.example` for full list):

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/maya_db

# Pinecone (for RAG)
PINECONE_API_KEY=your_key
PINECONE_INDEX_NAME=maya-rag

# LLM Provider API Keys (add as needed)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OPENROUTER_API_KEY=sk-or-...
```

### Supported LLM Providers

| Provider | Models | Notes |
|----------|--------|-------|
| OpenAI | gpt-4, gpt-3.5-turbo | Requires OPENAI_API_KEY |
| Anthropic | claude-3-opus, claude-3-sonnet | Requires ANTHROPIC_API_KEY |
| OpenRouter | Any model via OpenRouter | Unified API for multiple providers |
| Local (Ollama) | Any Ollama model | Requires local Ollama server on localhost:11434 |
| AWS Bedrock | Claude, Llama, etc. | Requires AWS credentials |
| Google | Gemini models | Requires GOOGLE_API_KEY |
| Custom | Any OpenAI-compatible API | Set custom `api_base` |

## Development

### Run Tests

```bash
cd backend
pytest tests/
```

### Database Migrations (TODO)

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

### Code Style

```bash
# Backend
cd backend
pip install black flake8
black app/
flake8 app/

# Frontend
cd frontend
npm run lint
```

## Deployment

See `backend/README.md` for deployment instructions (Docker, AWS, GCP, etc.).

## Implementation Status

**Current:** Project scaffolding complete, basic API structure in place

**Next priorities:**
1. Database setup + Alembic migrations
2. Complete LiteLLM router implementation
3. Pinecone RAG integration
4. File parsing & chunking
5. Frontend UI components
6. Full integration testing

## Troubleshooting

### Backend won't start
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Run migrations if not done

### Frontend connection errors
- Ensure backend is running on port 8000
- Check CORS settings in `app/main.py`
- Clear browser cache

### Pinecone errors
- Verify PINECONE_API_KEY is correct
- Check index name matches PINECONE_INDEX_NAME
- Ensure Pinecone index exists

## Contributing

This is an MVP project. Areas for contribution:
- Complete service implementations
- Database migrations
- Integration with more LLM providers
- Advanced RAG features
- Testing & error handling
- Documentation

## License

MIT

---

**Built with:** FastAPI, React, PostgreSQL, Pinecone, LiteLLM
