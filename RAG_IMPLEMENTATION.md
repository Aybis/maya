# RAG (Retrieval Augmented Generation) Implementation Guide

Complete implementation of file upload, web scraping, and vector search with Pinecone.

## Overview

The RAG pipeline allows users to:
1. **Upload files** (PDF, DOCX, TXT) → Auto-chunk & embed → Store in Pinecone
2. **Scrape URLs** → Extract text → Auto-chunk & embed → Store in Pinecone
3. **Chat with context** → User message → Retrieve relevant chunks → Augment prompt → LLM response

## Architecture

```
User Upload/Scrape
       ↓
  File Parser (PDF, DOCX, TXT)
       ↓
  Text Chunker (Langchain - semantic chunks)
       ↓
  Embedding Service (OpenAI embeddings)
       ↓
  Pinecone (vector DB - user-scoped namespace)
       ↓
  Chat Retrieval → LLM with RAG context
```

## Components

### 1. Embedding Service
**File:** `backend/app/integrations/embedding_service.py`

Generates embeddings for text using OpenAI's `text-embedding-3-small` model.

```python
# Single embedding
embedding = await embedding_service.embed_text("Some text")

# Batch embeddings (more efficient)
embeddings = await embedding_service.embed_batch_openai([
    "Text 1",
    "Text 2",
    "Text 3"
])
```

**Models:**
- `text-embedding-3-small` (default) - Fast & cheap
- `text-embedding-3-large` - More accurate (use for important queries)

### 2. Pinecone Client
**File:** `backend/app/integrations/pinecone_client.py`

Vector database operations: upsert, query, delete vectors.

```python
# Upsert vectors
await pinecone_client.upsert_vectors([
    (vector_id, embedding_list, metadata_dict),
    ...
], namespace=user_id)

# Query (search)
matches = await pinecone_client.query(
    query_vector=query_embedding,
    top_k=5,
    namespace=user_id,
    filter={"user_id": user_id}  # Optional metadata filter
)
```

**Namespacing:** Each user has their own namespace for privacy.

### 3. RAG Service
**File:** `backend/app/services/rag_service.py`

Orchestrates the RAG pipeline.

```python
# Chunk text
chunks = await rag_service.chunk_text(text)

# Ingest chunks (embed + store)
chunk_info = await rag_service.ingest_chunks(
    chunks,
    file_id,
    namespace=user_id,
    metadata={"source": "file_upload"}
)

# Retrieve relevant chunks for a query
results = await rag_service.retrieve(
    query="What is machine learning?",
    top_k=5,
    namespace=user_id
)

# Format for LLM
context = await rag_service.format_context(results)
```

### 4. File Ingestion Service
**File:** `backend/app/services/file_service.py`

Handles file upload → parse → chunk → embed → store.

```python
result = await file_ingestion_service.process_file(
    file_path="/path/to/file.pdf",
    file_id="file_123",
    user_id="user_456",
    db=session
)
# Returns: {"status": "success", "chunks_count": 42, ...}
```

### 5. Web Scraper Service
**File:** `backend/app/services/scraper_service.py`

Scrapes URLs and ingests into RAG.

```python
result = await web_scraper_service.scrape_and_ingest(
    url="https://example.com",
    user_id="user_456",
    use_playwright=False,  # Set True for JS-heavy sites
    db=session
)
```

**Scraping Methods:**
- `httpx` (default) - Fast, for static HTML
- `Playwright` - Slower, for JavaScript-heavy sites

### 6. File Parsers
**File:** `backend/app/integrations/file_parsers.py`

Extracts text from different file types.

```python
text = await file_parser.parse_file("/path/to/file.pdf")
# Supports: .pdf, .docx, .txt
```

## API Endpoints

### File Upload
```
POST /api/upload/file
Headers: Authorization: Bearer <token>
Body: file (multipart form-data)

Response:
{
  "file_id": "abc123",
  "filename": "document.pdf",
  "status": "success",
  "message": "Successfully processed file into 42 chunks",
  "chunks_count": 42
}
```

### List Files
```
GET /api/upload/files
Headers: Authorization: Bearer <token>

Response:
[
  {
    "id": "file_123",
    "filename": "document.pdf",
    "file_type": "pdf",
    "uploaded_at": "2024-01-15T10:30:00",
    "processed": true,
    "chunks_count": 42
  }
]
```

### Delete File
```
DELETE /api/upload/files/{file_id}
Headers: Authorization: Bearer <token>
```

### Web Scraping
```
POST /api/scrape/
Headers: Authorization: Bearer <token>
Body: {
  "url": "https://example.com",
  "use_playwright": false
}

Response:
{
  "status": "success",
  "message": "Successfully scraped URL into 15 chunks",
  "url": "https://example.com",
  "chunks_count": 15,
  "scrape_id": "scrape_abc123"
}
```

## Data Flow: Chat with RAG

1. **User sends message:** "What is about in the document?"

2. **Chat endpoint retrieves RAG context:**
   ```python
   retrieved_chunks = await rag_service.retrieve(
       query="What is about in the document?",
       top_k=5,
       namespace=user_id
   )
   ```

3. **Format context:**
   ```
   ## Retrieved Context:
   
   [Source 1]
   Chapter 1: Introduction to Machine Learning...
   
   [Source 2]
   Machine learning is a subset of artificial intelligence...
   ```

4. **Augment prompt:**
   ```
   [Retrieved Context]
   
   **Your Question:**
   What is about in the document?
   ```

5. **Send to LLM:**
   ```python
   response = await llm_router.chat_completion(
       provider="openai",
       model="gpt-4",
       messages=[
           {
               "role": "user",
               "content": "[context] + [question]"
           }
       ]
   )
   ```

6. **LLM responds** with context-aware answer

7. **Save to database:**
   - User message + metadata (RAG used, chunks retrieved)
   - Assistant response + metadata (provider, model, RAG context used)

## Configuration

### Environment Variables

```env
# Pinecone
PINECONE_API_KEY=pc-...
PINECONE_INDEX_NAME=maya-rag

# Embeddings (OpenAI)
OPENAI_API_KEY=sk-...

# Database (for storing chunk metadata)
DATABASE_URL=postgresql://...
```

### Pinecone Setup

1. **Create Pinecone account** at https://www.pinecone.io/

2. **Create index:**
   - Name: `maya-rag`
   - Dimension: `1536` (for text-embedding-3-small)
   - Metric: `cosine`
   - Pods: `starter` (free tier)

3. **Get API key** from Pinecone console

4. **Set in .env:**
   ```env
   PINECONE_API_KEY=pc-...
   PINECONE_INDEX_NAME=maya-rag
   ```

### OpenAI Setup (for embeddings)

1. **Get API key** from https://platform.openai.com/api-keys

2. **Set in .env:**
   ```env
   OPENAI_API_KEY=sk-...
   ```

**Cost:** text-embedding-3-small is very cheap (~$0.02 per 1M tokens)

## Usage Example

### Frontend: Upload File for RAG

```typescript
// User clicks "📚 RAG Setup" button in sidebar
// Modal opens with file upload

// Upload a PDF
const file = new File(['content'], 'document.pdf', { type: 'application/pdf' })
const result = await apiClient.uploadFile(file, userId)
// Returns: { file_id, status: "success", chunks_count: 42 }

// Now chat uses this document as context
// Type: "What's in the document?"
// Behind the scenes:
// 1. Query embedded
// 2. Pinecone searched for relevant chunks from this file
// 3. Context injected into prompt
// 4. LLM responds with document context
```

### Backend: Process File

```python
# File received at POST /api/upload/file

# 1. Save to disk
file_path = f"uploads/user_123_document.pdf"
with open(file_path, "wb") as f:
    f.write(file_content)

# 2. Create database record
uploaded_file = UploadedFile(
    user_id="user_123",
    filename="document.pdf",
    file_type="pdf",
    file_path=file_path
)
db.add(uploaded_file)
db.commit()

# 3. Process file
result = await file_ingestion_service.process_file(
    file_path=file_path,
    file_id=uploaded_file.id,
    user_id="user_123",
    db=db
)
# Process: PDF → parse → 42 chunks → embeddings → Pinecone

# 4. Update status
uploaded_file.processed = True
db.commit()
```

## Database Schema

### uploaded_files table
```sql
CREATE TABLE uploaded_files (
  id VARCHAR(36) PRIMARY KEY,
  user_id VARCHAR(36) NOT NULL,
  filename VARCHAR(255),
  file_type VARCHAR(50),  -- 'pdf', 'docx', 'txt', 'url'
  file_path VARCHAR(500),
  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  processed BOOLEAN DEFAULT FALSE
);
```

### file_chunks table
```sql
CREATE TABLE file_chunks (
  id VARCHAR(36) PRIMARY KEY,
  file_id VARCHAR(36) REFERENCES uploaded_files(id) ON DELETE CASCADE,
  chunk_text TEXT,
  chunk_index INT,
  embedding_id VARCHAR(500),  -- Pinecone vector ID
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Troubleshooting

### Pinecone Connection Error
**Error:** `Could not initialize Pinecone`

**Solution:**
1. Verify `PINECONE_API_KEY` is set in `.env`
2. Check API key is correct in Pinecone console
3. Verify index name matches `PINECONE_INDEX_NAME`

### File Upload Error
**Error:** `File type 'xlsx' not supported`

**Solution:** Only PDF, DOCX, TXT are supported. Convert file first.

### Embedding Generation Failed
**Error:** `Authentication failed for openai`

**Solution:**
1. Verify `OPENAI_API_KEY` is set
2. Check key is not expired
3. Ensure account has credits

### No RAG Context Retrieved
**Symptom:** Chat works but doesn't use uploaded files

**Check:**
1. File upload returned `status: "success"`
2. File shows in "📚 RAG Setup" modal with chunk count
3. Check database: `SELECT * FROM file_chunks WHERE file_id = '...'`
4. Check Pinecone console: Vector count should increase

### Slow RAG Retrieval
**Optimize:**
1. Reduce `top_k` in retrieve (default 5, try 3)
2. Use `text-embedding-3-small` (default, faster than large)
3. Add metadata filters to narrow search
4. Batch embed if processing many files

## Performance Notes

**Chunking:**
- Default: 1000 chars per chunk, 200 char overlap
- Adjust in `RAGService.__init__` if needed
- Smaller chunks = more granular retrieval, more API calls
- Larger chunks = faster processing, less precise

**Embedding:**
- OpenAI embeddings: ~100-200 chunks/second
- Cost: $0.02 per 1M tokens (very cheap)

**Retrieval:**
- Pinecone query: ~50ms typically
- Network roundtrip varies by region

**Storage:**
- Text chunks: ~100 bytes per chunk on average
- Pinecone: ~5GB per 1M vectors (sparse indexes are smaller)
- PostgreSQL: ~1KB per chunk record

## Next Steps

- [ ] Implement hybrid search (semantic + keyword)
- [ ] Add reranking for better relevance
- [ ] Implement automatic summary generation
- [ ] Add citation/source tracking
- [ ] Implement vector DB caching
- [ ] Add batch file processing (import multiple files)

## Resources

- [Pinecone Docs](https://docs.pinecone.io/)
- [OpenAI Embeddings](https://platform.openai.com/docs/guides/embeddings)
- [Langchain Text Splitter](https://python.langchain.com/docs/modules/data_connection/document_loaders/character_text_splitter)
- [RAG Best Practices](https://www.pinecone.io/learn/rag/)
