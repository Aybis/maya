# 🐳 Docker Quick Start Guide

Get **Maya** running in minutes using Docker Compose.

## Prerequisites

- Docker installed ([download](https://www.docker.com/products/docker-desktop))
- Docker Compose (included with Docker Desktop)
- ~5GB disk space

## Quick Start (3 Steps)

### 1. Clone/Setup
```bash
# You should already have the project
cd maya
```

### 2. Create .env File
```bash
cp backend/.env.example backend/.env
```

**Edit `backend/.env`** and add at least:
```env
OPENAI_API_KEY=sk-your-actual-key-here
```

### 3. Start Everything
```bash
docker-compose up -d
```

**Wait 30 seconds for services to start**, then open:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000/docs
- **Database**: localhost:5432 (postgres/postgres)

---

## 🎯 First Steps

1. **Register Account**
   - Go to http://localhost:3000
   - Create username/email/password

2. **Configure LLM** (⚙️ Settings)
   - Provider: `openai`
   - Model: `gpt-4` or `gpt-3.5-turbo`
   - API Key: Your OpenAI key

3. **Upload File** (📚 RAG Setup)
   - Upload a PDF/DOCX
   - Or scrape a URL

4. **Chat!** 💬
   - Type a question
   - Watch real-time streaming
   - See context from your files

5. **View Analytics** (📊 Analytics)
   - See usage stats
   - Track tokens used
   - Compare providers

---

## 📊 What's Running

```
Service             Port     Status
──────────────────────────────────────
PostgreSQL          5432     ✓ Chat history
Redis               6379     ✓ Caching
Backend (FastAPI)   8000     ✓ API + WebSocket
Frontend (React)    3000     ✓ Web UI
```

---

## 🛠️ Common Commands

### View Logs
```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Frontend only
docker-compose logs -f backend  # Note: frontend runs in npm, not docker by default
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Remove Everything (reset)
```bash
docker-compose down -v  # -v removes volumes (database data)
docker-compose up -d    # Start fresh
```

### Access Database
```bash
# Connect to PostgreSQL
docker exec -it maya_postgres psql -U maya_user -d maya_db

# List tables
\dt

# Exit
\q
```

### Check Service Health
```bash
docker-compose ps
```

---

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in docker-compose.yml
# Then restart:
docker-compose down
docker-compose up -d
```

### Database Connection Error
```bash
# Wait for PostgreSQL to be ready
docker-compose logs postgres

# It may take 10-15 seconds to initialize
```

### Frontend won't connect to backend
```bash
# Check backend is running
docker-compose logs backend

# Verify it's listening on port 8000
```

### Out of Disk Space
```bash
# Remove old Docker images
docker system prune -a

# Remove unused volumes
docker volume prune
```

---

## 📝 Environment Variables

See `backend/.env.example` for all options.

**Minimum Required:**
```env
DATABASE_URL=postgresql://maya_user:maya_password@localhost:5432/maya_db
OPENAI_API_KEY=sk-...  # At least one LLM provider key
SECRET_KEY=any-random-string
```

**Optional (for RAG):**
```env
PINECONE_API_KEY=pc-...
PINECONE_INDEX_NAME=maya-rag
```

---

## 🚀 Production Deployment

For cloud deployment (AWS, GCP, etc.):

1. Push Docker images to container registry
2. Set up managed PostgreSQL (RDS, Cloud SQL, etc.)
3. Use environment variables from secrets manager
4. Deploy with Kubernetes or similar orchestration

See `FULL_IMPLEMENTATION_GUIDE.md` for detailed instructions.

---

## 📚 Additional Documentation

- **SETUP.md** - Detailed local development setup
- **FULL_IMPLEMENTATION_GUIDE.md** - Complete API reference
- **PLAN.md** - Architecture and design
- **README_MAIN.md** - Feature overview

---

## 💡 Tips

- **First time?** Docker takes a few seconds to download images. Be patient.
- **Restarting?** Stop with `docker-compose down`, start fresh with `up -d`
- **Using WSL on Windows?** Make sure Docker is running in WSL2 mode
- **Need help?** Check logs: `docker-compose logs backend`

---

## ✅ You're Ready!

Everything is configured and running. Start chatting with your AI assistant! 🎉

```bash
# Monitor services
docker-compose logs -f

# When done
docker-compose down
```

**Happy Chatting!** 🚀
