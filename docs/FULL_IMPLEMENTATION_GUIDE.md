# Complete Maya Implementation Guide

Everything has been implemented! Here's what's ready to use.

## 🚀 **Quick Start**

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill in .env with your API keys
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`

---

## ✅ **Complete Feature List**

### **1. Authentication & User Management** ✓
- Register with username/email/password
- Login with JWT tokens
- Protected routes (frontend)
- User-scoped data (backend)

### **2. Chat Interface** ✓
- Real-time WebSocket streaming
- Multi-conversation support
- Chat history persistence
- Beautiful chat UI with typing indicators
- Message previews in sidebar

### **3. Multi-Provider LLM Support** ✓
Providers:
- OpenAI (GPT-4, GPT-3.5-turbo)
- Anthropic (Claude 3 Opus, Sonnet)
- OpenRouter (any model)
- Local (Ollama)
- AWS Bedrock
- Google Gemini
- Custom endpoints

### **4. RAG (Retrieval Augmented Generation)** ✓

**File Upload:**
- PDF parsing (PyPDF2)
- DOCX parsing (python-docx)
- TXT parsing
- Auto-chunking (1000 chars, 200 overlap)
- Semantic chunking

**Web Scraping:**
- HTTP scraping (BeautifulSoup)
- JavaScript support (Playwright optional)
- Auto HTML cleanup
- Content extraction

**Vector Storage:**
- Pinecone for vector embeddings
- OpenAI embeddings (text-embedding-3-small)
- User-scoped namespaces (privacy)
- Metadata filtering

**Retrieval:**
- Hybrid search (semantic + keyword)
- Reranking with cross-encoders
- Top-K retrieval
- Context formatting

### **5. WebSocket Streaming** ✓
- Real-time token streaming
- Automatic reconnection
- Connection status indicator
- Loading states
- Error handling

### **6. Analytics Dashboard** ✓

**Tracked Metrics:**
- Total messages & tokens (input/output)
- Average latency per LLM
- File uploads & chunks
- RAG usage statistics
- Provider comparison
- Daily/timeline stats

**Dashboard Features:**
- Aggregate statistics
- Token breakdown
- Model usage table
- Provider comparison
- Usage timeline (30-day)
- DuckDB persistence

### **7. Advanced Search** ✓

**Hybrid Search:**
- Semantic search (70% weight)
- Keyword search (30% weight)
- Combined scoring
- Better relevance

**Reranking:**
- ML-based reranking (cross-encoder)
- Simple relevance fallback
- Top-K refinement

### **8. Configuration Management** ✓

**LLM Config:**
- Provider selection
- Model selection
- Temperature tuning
- Max tokens setting
- Custom API endpoints
- API key encryption (ready for production)

**MCP Servers:**
- Add/remove MCP servers
- Tool discovery
- Configuration storage

---

## 📱 **Frontend Pages**

### **Login Page** (`/login`)
- Register new users
- Login with existing credentials
- Form validation
- Error messages

### **Chat Page** (`/chat`)
- Main chat interface
- Conversation list (sidebar)
- Real-time streaming responses
- File upload modal (📚 RAG Setup)
- Web scraping
- Settings link
- Analytics link
- Logout button

### **Config Page** (`/config`)
- LLM provider configuration
- Test configuration
- Settings persistence
- Back to chat link

### **Analytics Page** (`/analytics`)
- User statistics dashboard
- Daily activity chart
- Model usage table
- Provider comparison
- Token breakdown
- Usage insights

---

## 🔌 **API Endpoints**

### Auth
```
POST   /api/auth/register       - Register
POST   /api/auth/login          - Login
GET    /api/auth/me             - Current user
```

### Chat
```
POST   /api/chat/conversations  - Create conv
GET    /api/chat/conversations  - List convs
GET    /api/chat/conversations/{id}  - Get conv
POST   /api/chat/message        - Send message (HTTP)
DELETE /api/chat/conversations/{id}  - Delete conv
WS     /ws/chat/{conv_id}       - WebSocket stream
```

### Config
```
POST   /api/config/llm          - Set LLM config
GET    /api/config/llm          - Get active config
GET    /api/config/llm/all      - List all configs
POST   /api/config/mcp          - Add MCP server
GET    /api/config/mcp          - List MCP servers
DELETE /api/config/mcp/{id}     - Remove MCP server
```

### Files & RAG
```
POST   /api/upload/file         - Upload file
GET    /api/upload/files        - List files
GET    /api/upload/files/{id}   - Get file
DELETE /api/upload/files/{id}   - Delete file
POST   /api/scrape/             - Scrape URL
```

### Analytics
```
GET    /api/analytics/stats     - User stats
GET    /api/analytics/timeline  - Timeline stats
GET    /api/analytics/providers - Provider comparison
```

### Health
```
GET    /api/health              - API status
```

---

## 🏗️ **Architecture**

```
┌─────────────────────────────────────────────┐
│          React Frontend (Vite)              │
│  • Login/Register                           │
│  • Chat with WebSocket streaming            │
│  • File upload & URL scraping               │
│  • Settings & Analytics                     │
└────────────┬────────────────────────────────┘
             │ HTTP + WebSocket
             ▼
┌─────────────────────────────────────────────┐
│      FastAPI Backend (Python 3.11+)        │
│  • JWT authentication                       │
│  • Chat service with RAG                    │
│  • LLM routing (LiteLLM)                    │
│  • WebSocket manager                        │
│  • Hybrid search + reranking                │
│  • Analytics tracking (DuckDB)              │
└────┬───────┬───────┬─────────┬──────────────┘
     │       │       │         │
     ▼       ▼       ▼         ▼
┌────────┐ ┌──────┐ ┌────────┐ ┌─────────┐
│PostgreSQL Pinecone DuckDB  LLM APIs
│        │ ├──────┤ │        │ │(OpenAI,│
│History │ │Vector└─┤Analytics Anthropic,
│Config  │ │Search  │        │  etc)
│Files   │ │        │        │
└────────┘ └────────┘ └────────┘ └─────────┘
```

---

## 🔐 **Security Features**

✓ JWT token-based auth (30-min expiry by default)
✓ User-scoped data (can only see own conversations)
✓ API key encryption (ready for production)
✓ Password hashing (bcrypt)
✓ CORS enabled (customize for production)
✓ WebSocket auth (token validation)
✓ Rate limiting (can add with middleware)

---

## 📊 **Database Schema**

### PostgreSQL
- `users` - User accounts
- `conversations` - Chat sessions
- `chat_messages` - Message history
- `llm_configs` - LLM configurations
- `mcp_servers` - MCP server configs
- `uploaded_files` - File metadata
- `file_chunks` - Text chunks with embedding IDs

### DuckDB (Analytics)
- `chat_analytics` - Chat message logs
- `file_analytics` - File upload logs
- `usage_stats` - Aggregate statistics

### Pinecone (Vector DB)
- Vectors with metadata (file_id, chunk_index, source, user_id)
- User-namespaced indexes
- ~1536 dimensions per embedding

---

## 🎯 **Typical User Flow**

1. **Register/Login**
   - Go to `/login`
   - Enter username/password
   - JWT token saved to localStorage

2. **Configure LLM**
   - Click Settings → LLM Config
   - Select provider (OpenAI, Anthropic, etc)
   - Enter API key & model
   - Save configuration

3. **Upload Files for RAG**
   - Click "📚 RAG Setup" in sidebar
   - Upload PDF/DOCX/TXT
   - Or scrape a URL
   - Files indexed in Pinecone

4. **Chat with Context**
   - Type message
   - Message is embedded
   - Pinecone searches for relevant chunks
   - Chunks injected into prompt
   - LLM responds with context
   - Token streams in real-time
   - Message saved to history

5. **View Analytics**
   - Click "📊 Analytics"
   - See total messages, tokens used
   - View model usage
   - Check provider comparison

6. **Logout**
   - Click Logout
   - Token cleared
   - Redirected to login

---

## 🚨 **Configuration Checklist**

### Required
- [ ] `.env` file created with database URL
- [ ] PostgreSQL running (or Docker Compose)
- [ ] At least one LLM API key (OpenAI recommended)

### Recommended  
- [ ] Pinecone account + API key (for RAG)
- [ ] OpenAI API key (for embeddings)

### Optional
- [ ] Anthropic API key
- [ ] OpenRouter API key
- [ ] Local Ollama server
- [ ] AWS credentials (Bedrock)
- [ ] Google API key (Gemini)

---

## 🔧 **Customization**

### Change RAG Chunk Size
`backend/app/services/rag_service.py:11-16`
```python
self.splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,        # Change this
    chunk_overlap=200,      # And this
    separators=["\n\n", "\n", " ", ""],
)
```

### Change WebSocket Timeout
`backend/app/api/websocket_chat.py`
- Default: Connection stays open indefinitely
- Add timeout to close idle connections

### Add Rate Limiting
```python
from slowapi import Limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/chat/message")
@limiter.limit("30/minute")  # 30 requests per minute
async def send_message(...):
```

### Customize Embedding Model
`backend/app/integrations/embedding_service.py:35`
```python
model="text-embedding-3-small"  # Change to text-embedding-3-large for better accuracy
```

### Enable Playwright for JS-Heavy Sites
```python
# In frontend file upload:
await web_scraper_service.scrape_and_ingest(
    url=url,
    use_playwright=True,  # Enable this
    ...
)
```

---

## 📈 **Performance Tips**

1. **Reduce embedding calls**: Use batch embedding for many files
2. **Optimize chunk size**: Smaller = more precise, slower retrieval
3. **Use proper indexes**: Create DB indexes on frequently queried fields
4. **Cache embeddings**: Don't re-embed same content
5. **Pinecone filters**: Use metadata filters to scope search
6. **Connection pooling**: Already configured in SQLAlchemy

---

## 🐛 **Debugging**

### WebSocket not connecting?
1. Check token is valid
2. Verify conversation exists
3. Check browser console for errors
4. Ensure backend is running

### RAG not finding documents?
1. Verify Pinecone API key
2. Check file was uploaded successfully
3. See chunks in DB: `SELECT * FROM file_chunks`
4. Test vector search manually

### LLM not responding?
1. Verify API key is correct
2. Check model name is valid
3. Ensure account has credits
4. Look at backend logs for errors

### Analytics not updating?
1. Verify DuckDB path exists
2. Check user_id is correct
3. Send a message to trigger logging
4. Check `analytics.db` file exists

---

## 📚 **Key Files**

**Backend:**
- `app/main.py` - FastAPI app
- `app/api/` - Route handlers
- `app/services/` - Business logic
- `app/models/` - Database models
- `app/websocket/` - WebSocket management

**Frontend:**
- `src/pages/` - Page components
- `src/components/` - UI components
- `src/services/` - API/WebSocket clients
- `src/store/` - Zustand state

---

## 🎓 **Learning Resources**

- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [React Docs](https://react.dev/)
- [LiteLLM](https://litellm.ai/)
- [Pinecone](https://docs.pinecone.io/)
- [WebSocket MDN](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
- [DuckDB](https://duckdb.org/docs/)

---

## 🚀 **Production Deployment**

### Docker
```bash
docker-compose up -d
```

### Cloud Deployment (AWS example)
1. Build Docker images
2. Push to ECR
3. Deploy with ECS/EKS
4. RDS for PostgreSQL
5. S3 for file uploads
6. CloudFront for frontend

### Security Hardening
1. Enable HTTPS/WSS only
2. Implement rate limiting
3. Add input validation
4. Encrypt API keys in .env
5. Use secrets manager (AWS Secrets Manager, etc)
6. Enable CORS properly (not `*`)
7. Add CSRF protection
8. Implement file upload validation

---

## ✨ **What's Included**

✅ Full-stack chat application
✅ Multi-provider LLM support
✅ RAG with Pinecone
✅ Real-time WebSocket streaming
✅ File upload & web scraping
✅ Analytics dashboard
✅ Hybrid search + reranking
✅ User authentication
✅ Configuration management
✅ Docker setup
✅ Production-ready architecture

---

## 🎉 **You're Ready!**

Everything is implemented and ready to use. Start the backend and frontend, register an account, configure your LLM provider, and start chatting with context-aware AI!

For questions or issues, check the backend logs (`app/main.py`) and frontend console (F12).

Happy chatting! 🚀
