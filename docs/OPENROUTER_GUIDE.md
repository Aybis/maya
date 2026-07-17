# 🚀 OpenRouter Configuration Guide

OpenRouter is a unified API for accessing **100+ language models** from different providers. Use one API key to access OpenAI, Anthropic, Meta, Mistral, and more.

## Quick Start

### 1. Get Your API Key

1. Go to **[openrouter.ai](https://openrouter.ai)**
2. Sign up (free, no credit card required)
3. Copy your API key from the dashboard

### 2. Configure in Maya

In the **Configuration** page:

```
Provider: OpenRouter
Model: openai/gpt-4              (or any model you prefer)
API Key: sk-or-YOUR_KEY_HERE
```

### 3. Start Chatting

Select your model and chat! 💬

---

## Popular Models on OpenRouter

### 🧠 Best for Advanced Reasoning

```
openai/gpt-4               - Most capable
openai/gpt-4-turbo         - Faster GPT-4
anthropic/claude-3-opus    - Best reasoning + 200k context
```

### 💬 Best for Conversations

```
anthropic/claude-3-sonnet  - Balanced speed/quality
meta-llama/llama-2-70b     - Open source, no rate limits
mistralai/mistral-large    - Cost efficient
```

### 🎨 Multimodal (Image Support)

```
google/gemini-pro          - Vision + text
openai/gpt-4-vision        - GPT-4 with vision
```

### 💰 Budget Friendly

```
meta-llama/llama-2-13b     - Very cheap
mistralai/mistral-7b       - Ultra fast
google/gemini-pro-lite     - Low cost
```

---

## Full Model List

Browse all **100+ models** at:
👉 **https://openrouter.ai/docs#models**

---

## Model Naming Format

OpenRouter uses this format:

```
{provider}/{model-name}
```

**Examples:**
- `openai/gpt-4` → OpenAI's GPT-4
- `anthropic/claude-3-opus` → Anthropic's Claude 3 Opus
- `meta-llama/llama-2-70b` → Meta's Llama 2 70B
- `google/gemini-pro` → Google's Gemini Pro

---

## Features

✅ **One API Key** - Access multiple providers  
✅ **No Rate Limits** - Use any model, any time  
✅ **Consistent Pricing** - See costs upfront  
✅ **Tool Use** - Function calling support  
✅ **Vision** - Image analysis on select models  
✅ **Long Context** - Up to 200k tokens on Claude  

---

## Environment Setup

In your `.env` file:

```bash
# Required
OPENROUTER_API_KEY=sk-or-YOUR_KEY_HERE

# Optional - if you use other providers
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=...
```

---

## Pricing

All models on OpenRouter are **pay-per-use**:

- **GPT-4**: ~$0.03 per 1K input, $0.06 per 1K output
- **Claude 3 Opus**: ~$0.015 per 1K input, $0.075 per 1K output
- **Llama 2 70B**: ~$0.0005 per 1K tokens (very cheap!)
- **Mistral**: ~$0.00015 per 1K tokens

👉 See current pricing at **https://openrouter.ai/docs#pricing**

---

## Tips & Tricks

### 1. Switch Models Easily
Go to Config page and change the model name. No app restart needed!

### 2. Try Different Models
Test which model works best for your use case:

```
# For coding
openai/gpt-4

# For creative writing
anthropic/claude-3-opus

# For budget
meta-llama/llama-2-70b
```

### 3. Use Model List Endpoint
Check available models:
```bash
curl https://openrouter.ai/api/v1/models \
  -H "Authorization: Bearer sk-or-YOUR_KEY"
```

### 4. Monitor Costs
Track your usage on the OpenRouter dashboard.

---

## Troubleshooting

### "API Key Invalid"
- Check your key starts with `sk-or-`
- Verify it's set in the Config page or `.env`
- Regenerate key on openrouter.ai if needed

### "Model Not Found"
- Use full format: `provider/model-name`
- Check https://openrouter.ai/docs#models for spelling
- Some models may be deprecated

### "Quota Exceeded"
- OpenRouter has no rate limits by default
- Check account for credits (free accounts get trial credit)
- Upgrade account for more credits

---

## Comparison with Other Providers

| Feature | OpenRouter | OpenAI | Anthropic |
|---------|-----------|--------|-----------|
| Models | 100+ | 5-10 | 3-4 |
| API Keys | 1 for all | Per provider | Per provider |
| Cost | Competitive | Higher | Higher |
| Vision | Yes | Yes | No |
| Context | Up to 200k | 8k-128k | 100k-200k |
| Tool Use | Yes | Yes | Yes |

---

## Next Steps

1. ✅ Create OpenRouter account
2. ✅ Copy API key
3. ✅ Set in Maya Configuration
4. ✅ Choose a model from the list above
5. ✅ Start chatting!

**Happy chatting with 100+ models! 🚀**
