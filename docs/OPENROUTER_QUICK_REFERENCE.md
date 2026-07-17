# OpenRouter Quick Reference

## 🚀 In 30 Seconds

1. Get key: https://openrouter.ai → Copy API key
2. Go to Maya Config page
3. Set Provider: `OpenRouter`
4. Set Model: `openai/gpt-4` (or any from the list below)
5. Paste API key: `sk-or-...`
6. Click Save → Done! 💬

---

## Top Models by Use Case

### 💎 Best Overall (Most Capable)
```
openai/gpt-4
```
- Best reasoning
- Can handle complex tasks
- $0.03 input, $0.06 output per 1K tokens

### 🧠 Best Long Context (200k tokens)
```
anthropic/claude-3-opus
```
- Excellent reasoning
- Can read entire books
- $0.015 input, $0.075 output per 1K tokens

### 💬 Best Balanced
```
anthropic/claude-3-sonnet
```
- Fast + Smart
- Good for real-time chat

### 💰 Budget Pick (Super Cheap!)
```
meta-llama/llama-2-70b
```
- $0.0008 input, $0.0008 output per 1K tokens
- Still very capable
- Open source

### ⚡ Fastest
```
mistralai/mistral-large
```
- Quick responses
- Good quality
- Low cost

### 🎨 Multimodal (Images)
```
openai/gpt-4-vision
google/gemini-pro
```
- Can analyze images
- Vision + text

---

## Format Reference

All models use this format:
```
{provider}/{model-name}
```

| Provider | Models |
|----------|--------|
| **OpenAI** | `openai/gpt-4`, `openai/gpt-4-turbo`, `openai/gpt-3.5-turbo` |
| **Anthropic** | `anthropic/claude-3-opus`, `anthropic/claude-3-sonnet` |
| **Meta** | `meta-llama/llama-2-70b`, `meta-llama/llama-2-13b` |
| **Mistral** | `mistralai/mistral-large`, `mistralai/mistral-7b` |
| **Google** | `google/gemini-pro` |

---

## Environment

```bash
# In backend/.env
OPENROUTER_API_KEY=sk-or-YOUR_KEY_HERE
```

---

## Cost Comparison

| Model | Input (1K) | Output (1K) | Use Case |
|-------|-----------|-----------|----------|
| GPT-4 | $0.030 | $0.060 | Best quality |
| Claude 3 Opus | $0.015 | $0.075 | Long context |
| Llama 2 70B | $0.001 | $0.001 | Budget |
| Mistral Large | $0.002 | $0.006 | Balanced |

---

## Useful Links

- 🔑 Get API Key: https://openrouter.ai
- 📚 All Models: https://openrouter.ai/docs#models
- 💰 Pricing: https://openrouter.ai/docs#pricing
- 📖 Full Docs: https://openrouter.ai/docs
- 💬 Discord: https://discord.gg/openrouter

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| API key invalid | Regenerate at openrouter.ai |
| Model not found | Check spelling at openrouter.ai/docs#models |
| Rate limited | OpenRouter has no rate limits by default |
| No response | Check internet + API key + model name |

---

## FAQ

**Q: Can I use any model on OpenRouter?**
A: Yes! 100+ models from different providers.

**Q: Do I need separate keys?**
A: Nope! One key for all models.

**Q: Which model is cheapest?**
A: Llama 2 70B (~$0.001 per 1K tokens)

**Q: Which is most capable?**
A: GPT-4 (best for complex reasoning)

**Q: Can I switch models anytime?**
A: Yes! Change in Config page anytime.

**Q: Do you support vision/images?**
A: Yes! Use `openai/gpt-4-vision` or `google/gemini-pro`

---

**Done! Ready to use OpenRouter? Go to Config page now! 🚀**
