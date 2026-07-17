# Maya Setup Guide - Database, LLM Router & Login Integration

This guide covers setting up the database, LLM router, and user authentication for the first time.

## Prerequisites

- Python 3.11+ (recommend Python 3.12)
- Node.js 18+
- PostgreSQL 12+
- Docker & Docker Compose (optional, for database)

---

## Backend Setup

### 1. Create Virtual Environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

If you get Python version issues, you may need to use Python 3.12:
```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Set Up PostgreSQL Database

**Option A: Using Docker Compose (Recommended)**

```bash
# From the project root
docker-compose up -d
```

This starts PostgreSQL on `localhost:5432` with credentials:
- Username: `maya_user`
- Password: `maya_password`
- Database: `maya_db`

**Option B: Local PostgreSQL Installation**

```bash
# Create database
createdb maya_db -U postgres

# Create user
psql -U postgres -d maya_db -c "CREATE USER maya_user WITH PASSWORD 'maya_password';"
psql -U postgres -d maya_db -c "ALTER ROLE maya_user WITH CREATEDB;"
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your settings:

```env
# Database
DATABASE_URL=postgresql://maya_user:maya_password@localhost:5432/maya_db

# Pinecone (optional for MVP, add when implementing RAG)
PINECONE_API_KEY=your_key_here
PINECONE_INDEX_NAME=maya-rag

# LLM Provider Keys (add at least one)
OPENAI_API_KEY=sk-your-key-here
# ANTHROPIC_API_KEY=sk-ant-...
# OPENROUTER_API_KEY=sk-or-...

# Auth
SECRET_KEY=your-super-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Server
DEBUG=true
HOST=0.0.0.0
PORT=8000
```

### 5. Initialize Database Schema

**Option A: Using Alembic (Database Migrations)**

```bash
# Initialize Alembic (if not already done)
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "initial schema"

# Apply migrations
alembic upgrade head
```

**Option B: Let FastAPI Create Tables (Development Only)**

FastAPI will auto-create tables on startup. The database tables are created in `app/main.py` with:
```python
Base.metadata.create_all(bind=engine)
```

### 6. Start Backend Server

```bash
uvicorn app.main:app --reload
```

The API will be available at: **http://localhost:8000**

API Documentation: **http://localhost:8000/docs**

---

## Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start Development Server

```bash
npm run dev
```

Frontend will be available at: **http://localhost:3000**

---

## Testing the Full Flow

### 1. **Register New User**

Navigate to `http://localhost:3000`, you'll see the login page.

Click "Register" and create a new account:
- Username: `testuser`
- Email: `test@example.com`
- Password: `password123`

This will:
- Create a user in the database
- Generate a JWT token
- Automatically log you in
- Redirect to the chat page

### 2. **Configure LLM Provider**

On the chat page, click the **⚙️ Settings** button (or go to `/config`).

Select your LLM provider and model:

**For OpenAI:**
- Provider: `openai`
- Model: `gpt-4` or `gpt-3.5-turbo`
- API Key: `sk-...` (from https://platform.openai.com/api-keys)

**For Anthropic:**
- Provider: `anthropic`
- Model: `claude-3-opus` or `claude-3-sonnet`
- API Key: `sk-ant-...` (from https://console.anthropic.com)

**For Local (Ollama):**
- Provider: `local`
- Model: `llama2` or any Ollama model
- API Key: (leave empty)
- API Base: `http://localhost:11434/v1` (requires Ollama running)

**For OpenRouter:**
- Provider: `openrouter`
- Model: `openai/gpt-4` (or any OpenRouter model)
- API Key: `sk-or-...` (from https://openrouter.ai/keys)

Click **Save Configuration**.

### 3. **Send Your First Message**

In the chat window, type a message and click "Send". The message will be:

1. **Saved to PostgreSQL** (chat history)
2. **Sent to your configured LLM**
3. **Streamed back** as a response
4. **Saved again** in chat history

### 4. **Create Multiple Conversations**

Click "+ New Chat" to start additional conversations. Each has its own history.

### 5. **Login Again**

Log out using the "Logout" button. Log back in with your credentials. Your conversations and settings persist!

---

## API Endpoints (Quick Reference)

### Auth
- `POST /api/auth/register` - Create new account
- `POST /api/auth/login` - Login with username/password
- `GET /api/auth/me` - Get current user info

### Chat
- `POST /api/chat/conversations` - Create conversation
- `GET /api/chat/conversations` - List user's conversations
- `GET /api/chat/conversations/{id}` - Get conversation with messages
- `POST /api/chat/message` - Send message (triggers LLM)
- `DELETE /api/chat/conversations/{id}` - Delete conversation

### LLM Config
- `GET /api/config/llm` - Get active LLM config
- `POST /api/config/llm` - Set/update LLM config
- `GET /api/config/llm/all` - List all LLM configs

### Health
- `GET /api/health` - API status check

---

## Database Schema

### Users Table
```sql
CREATE TABLE users (
  id VARCHAR(36) PRIMARY KEY,
  username VARCHAR(100) UNIQUE NOT NULL,
  email VARCHAR(255) UNIQUE NOT NULL,
  hashed_password VARCHAR(255) NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Conversations Table
```sql
CREATE TABLE conversations (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id),
  title VARCHAR(255),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Chat Messages Table
```sql
CREATE TABLE chat_messages (
  id VARCHAR(36) PRIMARY KEY,
  conversation_id VARCHAR(36) REFERENCES conversations(id) ON DELETE CASCADE,
  role VARCHAR(20),  -- 'user', 'assistant'
  content TEXT NOT NULL,
  metadata JSONB,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### LLM Configs Table
```sql
CREATE TABLE llm_configs (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) REFERENCES users(id),
  provider VARCHAR(50),  -- 'openai', 'anthropic', 'openrouter', 'local', etc.
  model VARCHAR(100),
  api_key VARCHAR(500),  -- Encrypted in production
  api_base VARCHAR(255),  -- For custom endpoints
  temperature FLOAT DEFAULT 0.7,
  max_tokens INT DEFAULT 2000,
  active BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## LLM Router Implementation

The LLM router uses **LiteLLM** to provide a unified interface across multiple providers:

**File:** `backend/app/services/llm_router.py`

**Key Features:**
- ✅ Support for OpenAI, Anthropic, OpenRouter, Ollama, AWS Bedrock, Google Gemini
- ✅ Auto-formatting of model IDs (e.g., "gpt-4" → "gpt-4")
- ✅ Custom API endpoints support
- ✅ Environment variable fallback for API keys
- ✅ Streaming response support
- ✅ Error handling with helpful messages

**Usage in Chat:**
```python
response = await llm_router.chat_completion(
    provider="openai",
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello!"}],
    temperature=0.7,
    max_tokens=2000,
    api_key="sk-...",  # Optional, falls back to env vars
)
```

---

## Authentication Flow

1. **User registers** → Username/password hashed with bcrypt
2. **User logs in** → Valid credentials → JWT token generated
3. **Frontend stores** token in `localStorage`
4. **Each API call** includes token in `Authorization: Bearer <token>` header
5. **Backend validates** token and extracts user ID
6. **User scoped** - Can only access their own conversations/configs

**Key Files:**
- `backend/app/utils/auth.py` - Password hashing & JWT handling
- `backend/app/api/auth.py` - Auth endpoints
- `frontend/src/pages/Login.tsx` - Login/register UI
- `frontend/src/services/api.ts` - Axios interceptor for token

---

## Troubleshooting

### Backend Won't Start

**Error: `ModuleNotFoundError: No module named 'X'`**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**Error: `psycopg2` build failure**
- Ensure PostgreSQL dev libraries are installed
- On macOS: `brew install postgresql`
- On Ubuntu: `sudo apt-get install libpq-dev`

### Database Connection Error

**Error: `FATAL: role "maya_user" does not exist`**
```bash
# Create the user
psql -U postgres -c "CREATE USER maya_user WITH PASSWORD 'maya_password';"
```

**Error: `FATAL: database "maya_db" does not exist`**
```bash
# Create the database
createdb maya_db -U maya_user
```

### LLM API Key Error

**Error: `Authentication failed for openai`**
- Verify API key is correct
- Check the key hasn't expired
- Make sure it has appropriate permissions

**Error: `Model 'gpt-4' not found`**
- Your OpenAI account may not have GPT-4 access
- Use `gpt-3.5-turbo` instead (more widely available)

### Frontend Can't Connect to Backend

**Error: `CORS error` or `Failed to fetch`**
- Verify backend is running on port 8000
- Check browser console for exact error
- Verify `Authorization` header is being sent

### Login Token Invalid

**Error: `Invalid or expired token`**
- Clear browser localStorage: `localStorage.clear()`
- Log in again to get a fresh token

---

## Next Steps

✅ **Completed:**
- User authentication (register/login)
- Database schema for users, conversations, messages
- LLM router with multi-provider support
- Frontend integration with auth

📝 **To Implement Next:**
1. RAG pipeline (file upload → Pinecone)
2. Web scraping (URL → chunks)
3. MCP tool integration
4. WebSocket streaming for real-time responses
5. Analytics dashboard (DuckDB)
6. Visualizations

---

## Support

For detailed implementation info, see:
- `PLAN.md` - Full technical architecture
- `backend/README.md` - Backend-specific docs
- `frontend/` - Frontend component docs
