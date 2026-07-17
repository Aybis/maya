# OpenRouter Integration in Maya

This guide shows how OpenRouter is integrated into Maya at the code level.

## Backend Integration

### 1. Configuration (app/config.py)

```python
class Settings(BaseSettings):
    # LLM Providers
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    openrouter_api_key: str = ""  # ← OpenRouter API key
    google_api_key: str = ""
    
    class Config:
        env_file = ".env"
```

The `openrouter_api_key` is loaded from your `.env` file automatically.

### 2. LLM Router (app/services/llm_router.py)

```python
def _set_provider_keys(self, provider: str, api_key: Optional[str] = None):
    """Set environment variables for the provider."""
    if provider == "openrouter":
        os.environ["OPENROUTER_API_KEY"] = api_key or settings.openrouter_api_key

def _format_model_id(self, provider: str, model: str) -> tuple[str, Optional[str]]:
    """Format model ID and API base for OpenRouter."""
    if provider == "openrouter":
        # OpenRouter models use format: provider/model-name
        # e.g., "openai/gpt-4", "anthropic/claude-3-opus"
        model_id = model
        api_base = "https://openrouter.ai/api/v1"  # ← OpenRouter API endpoint
        return model_id, api_base
```

### 3. Chat Processing

When you send a message with OpenRouter:

```python
# Backend processes:
# 1. Get user's active LLM config (stored in database)
# 2. Check if provider == "openrouter"
# 3. Use the model name from config (e.g., "openai/gpt-4")
# 4. Call LiteLLM with OpenRouter API key
# 5. Stream response back to frontend via WebSocket
```

**Example flow:**
```
User selects: provider="openrouter", model="anthropic/claude-3-opus"
     ↓
Backend loads: OPENROUTER_API_KEY from config
     ↓
LiteLLM sends to: https://openrouter.ai/api/v1/chat/completions
     ↓
Response streams back token by token ✨
```

---

## Frontend Integration

### 1. Configuration Panel (components/ConfigPanel.tsx)

```javascript
const PROVIDERS = ['openai', 'anthropic', 'openrouter', 'local', 'bedrock', 'google']

<select name="provider" value={formData.provider}>
  {PROVIDERS.map((p) => (
    <option key={p} value={p}>
      {p.charAt(0).toUpperCase() + p.slice(1)}
    </option>
  ))}
</select>
```

When user selects "openrouter":
- Input field accepts any OpenRouter model
- Shows helpful hints for model format

### 2. Saving Configuration

```javascript
await apiClient.setLLMConfig(userId, {
  provider: "openrouter",          // Provider type
  model: "openai/gpt-4",           // Full model name
  api_key: "sk-or-YOUR_KEY",       // OpenRouter API key
  temperature: 0.7,
  max_tokens: 2000,
  active: true,
})
```

### 3. Using in Chat

When chatting with OpenRouter:

```javascript
// Send message
const response = await websocket.send({
  message: "Hello!",
  config: {
    provider: "openrouter",
    model: "openai/gpt-4",
  }
})

// Receive streaming tokens
websocket.on('token', (token) => {
  displayMessage(token)
})
```

---

## Database Schema

### llm_configs Table

```sql
CREATE TABLE llm_configs (
  id              VARCHAR(36) PRIMARY KEY,
  user_id         VARCHAR(36) NOT NULL,
  provider        VARCHAR(50) NOT NULL,      -- "openrouter"
  model           VARCHAR(100) NOT NULL,     -- "openai/gpt-4"
  api_key         VARCHAR(500),              -- "sk-or-..."
  api_base        VARCHAR(255),              -- "https://openrouter.ai/api/v1"
  temperature     FLOAT DEFAULT 0.7,
  max_tokens      INTEGER DEFAULT 2000,
  active          BOOLEAN DEFAULT FALSE,
  created_at      DATETIME DEFAULT NOW()
);
```

When you save a config with `provider="openrouter"`, it stores:
- The OpenRouter API key (encrypted in production)
- The full model name (e.g., "openai/gpt-4")
- Optional API base (auto-set to OpenRouter endpoint)

---

## API Endpoints

### Save OpenRouter Configuration

```bash
POST /api/config/llm
Content-Type: application/json

{
  "user_id": "user-123",
  "provider": "openrouter",
  "model": "openai/gpt-4",
  "api_key": "sk-or-YOUR_KEY",
  "temperature": 0.7,
  "max_tokens": 2000,
  "active": true
}
```

### Get Active Configuration

```bash
GET /api/config/llm?user_id=user-123
```

Response:
```json
{
  "id": "config-123",
  "user_id": "user-123",
  "provider": "openrouter",
  "model": "openai/gpt-4",
  "temperature": 0.7,
  "max_tokens": 2000,
  "active": true
}
```

### Send Message with OpenRouter

```bash
WS ws://localhost:8000/ws/chat/conversation-123

Message:
{
  "type": "message",
  "content": "Hello!",
  "provider": "openrouter",
  "model": "openai/gpt-4"
}

Receive:
{
  "type": "token",
  "content": "Hello"
}
{
  "type": "token",
  "content": "! How"
}
{
  "type": "token",
  "content": " can I help?"
}
{
  "type": "complete",
  "content": "Full response..."
}
```

---

## How It Works: Step by Step

### 1. User Configures OpenRouter

```
User visits /config page
    ↓
Selects "OpenRouter" from dropdown
    ↓
Enters model: "openai/gpt-4"
    ↓
Pastes API key: "sk-or-abc123..."
    ↓
Clicks "Save Configuration"
    ↓
Frontend sends POST to /api/config/llm
    ↓
Backend stores in database + sets as active
    ↓
✅ Configuration saved!
```

### 2. User Sends a Message

```
User types: "What is OpenRouter?"
    ↓
Clicks Send
    ↓
Frontend opens WebSocket to /ws/chat/{conversation_id}
    ↓
Backend:
  - Gets user's active config (OpenRouter)
  - Loads OPENROUTER_API_KEY from settings
  - Formats model: "openai/gpt-4"
  - Calls LiteLLM.acompletion()
    ↓
LiteLLM:
  - Sets OPENROUTER_API_KEY in environment
  - Sends request to: https://openrouter.ai/api/v1/chat/completions
  - Receives streaming response
    ↓
Backend:
  - Receives each token from OpenRouter
  - Sends to frontend via WebSocket
    ↓
Frontend:
  - Displays each token as it arrives
  - Shows complete message when done
    ↓
✨ Real-time streaming complete!
```

### 3. Analytics Tracked

```python
# Backend logs each message
analytics_service.log_chat_message(
    user_id="user-123",
    provider="openrouter",
    model="openai/gpt-4",
    tokens_used=150,
    response_time=2.5
)

# User can view stats on /analytics page
# See which models they use most
# Track token usage and costs
```

---

## Supported OpenRouter Models

### By Provider

#### OpenAI Models
```
openai/gpt-4
openai/gpt-4-turbo
openai/gpt-3.5-turbo
```

#### Anthropic Models
```
anthropic/claude-3-opus
anthropic/claude-3-sonnet
anthropic/claude-3-haiku
```

#### Meta Models
```
meta-llama/llama-2-70b
meta-llama/llama-2-13b
meta-llama/llama-2-7b
```

#### Mistral Models
```
mistralai/mistral-large
mistralai/mistral-medium
mistralai/mistral-7b
```

#### Google Models
```
google/gemini-pro
google/palm-2
```

**Full list:** https://openrouter.ai/docs#models

---

## Environment Variables

```bash
# .env file
OPENROUTER_API_KEY=sk-or-YOUR_KEY_HERE

# Backend reads this automatically
# Also loads from Config page (stored in DB)
```

---

## Error Handling

If OpenRouter request fails:

```python
try:
    response = await llm_router.stream_chat_completion(
        provider="openrouter",
        model="openai/gpt-4",
        messages=[...],
        api_key="sk-or-...",
    )
except Exception as e:
    if "401" in str(e):
        # Invalid API key
        send_error("Authentication failed. Check your OpenRouter API key.")
    elif "404" in str(e):
        # Model not found
        send_error("Model 'openai/gpt-4' not found on OpenRouter.")
    else:
        # Other error
        send_error(f"OpenRouter error: {e}")
```

---

## Tips for Development

### Test OpenRouter Locally

```bash
# 1. Set API key
export OPENROUTER_API_KEY=sk-or-YOUR_KEY

# 2. Start backend
cd backend
uvicorn app.main:app --reload

# 3. Test with curl
curl -X POST http://localhost:8000/api/config/llm \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "test-user",
    "provider": "openrouter",
    "model": "openai/gpt-4",
    "api_key": "sk-or-YOUR_KEY",
    "active": true
  }'
```

### Monitor Requests

```python
# In config.py, enable debug logging
DEBUG=True

# In llm_router.py
litellm.suppress_debug_info = False

# Now you'll see all OpenRouter API calls in logs
```

### Test Different Models

```javascript
// Quick test in browser console
const models = [
  'openai/gpt-4',
  'anthropic/claude-3-opus',
  'meta-llama/llama-2-70b',
  'mistralai/mistral-large',
];

// Try each model by changing config
```

---

**OpenRouter is ready to use! 🚀**

For questions, see the [OpenRouter Docs](https://openrouter.ai/docs)
