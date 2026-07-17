from typing import List, Dict, Any, Optional
import litellm
import os
from app.config import settings


class LLMRouter:
    """Route LLM requests to different providers using LiteLLM abstraction."""

    def __init__(self):
        self.litellm = litellm
        # Disable LiteLLM logging in production
        litellm.suppress_debug_info = not settings.debug

    def _set_provider_keys(self, provider: str, api_key: Optional[str] = None):
        """Set environment variables for the provider."""
        if api_key:
            if provider == "openai":
                os.environ["OPENAI_API_KEY"] = api_key
            elif provider == "anthropic":
                os.environ["ANTHROPIC_API_KEY"] = api_key
            elif provider == "openrouter":
                os.environ["OPENROUTER_API_KEY"] = api_key
            elif provider == "google":
                os.environ["GOOGLE_API_KEY"] = api_key
        else:
            # Use configured keys from settings
            if provider == "openai" and settings.openai_api_key:
                os.environ["OPENAI_API_KEY"] = settings.openai_api_key
            elif provider == "anthropic" and settings.anthropic_api_key:
                os.environ["ANTHROPIC_API_KEY"] = settings.anthropic_api_key
            elif provider == "openrouter" and settings.openrouter_api_key:
                os.environ["OPENROUTER_API_KEY"] = settings.openrouter_api_key
            elif provider == "google" and settings.google_api_key:
                os.environ["GOOGLE_API_KEY"] = settings.google_api_key

    def _format_model_id(
        self,
        provider: str,
        model: str,
    ) -> tuple[str, Optional[str]]:
        """Format model ID and API base for the provider."""
        model_id = model
        api_base = None

        if provider == "openai":
            # GPT models from OpenAI
            if not model.startswith("gpt-"):
                model_id = f"gpt-{model}"
            else:
                model_id = model

        elif provider == "anthropic":
            # Claude models from Anthropic
            if not model.startswith("claude-"):
                model_id = f"claude-{model}"
            else:
                model_id = model

        elif provider == "openrouter":
            # Any model via OpenRouter (model should be full name like "openai/gpt-4")
            model_id = model
            api_base = "https://openrouter.ai/api/v1"

        elif provider == "local":
            # Local models via Ollama
            model_id = f"ollama/{model}"
            api_base = "http://localhost:11434/v1"

        elif provider == "bedrock":
            # AWS Bedrock
            model_id = f"bedrock/{model}"

        elif provider == "google":
            # Google Gemini
            model_id = f"gemini-pro" if "gemini" not in model else model

        return model_id, api_base

    async def chat_completion(
        self,
        provider: str,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """
        Route chat completion request to the appropriate LLM provider.

        Supported providers:
        - openai: GPT-4, GPT-3.5-turbo, etc.
        - anthropic: Claude-3-opus, Claude-3-sonnet, etc.
        - openrouter: Any model via OpenRouter (e.g., "openai/gpt-4")
        - local: Local models via Ollama (e.g., "llama2", "mistral")
        - bedrock: AWS Bedrock (e.g., "claude-3-sonnet")
        - google: Google Gemini (e.g., "gemini-pro")
        """
        try:
            # Set provider API keys
            self._set_provider_keys(provider, api_key)

            # Format model ID and get API base if needed
            model_id, default_api_base = self._format_model_id(provider, model)
            if not api_base and default_api_base:
                api_base = default_api_base

            # Call LiteLLM
            response = await self.litellm.acompletion(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                api_base=api_base,
                tools=tools if tools else None,
            )

            # Extract message content
            if response.choices and len(response.choices) > 0:
                choice = response.choices[0]
                if hasattr(choice, "message") and choice.message:
                    return choice.message.content or ""
                return ""

            return ""

        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg or "Unauthorized" in error_msg:
                raise Exception(f"Authentication failed for {provider}. Check your API key.")
            elif "404" in error_msg:
                raise Exception(f"Model '{model}' not found on {provider}.")
            else:
                raise Exception(f"LLM Error ({provider}/{model}): {error_msg}")

    async def stream_chat_completion(
        self,
        provider: str,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        api_key: Optional[str] = None,
        api_base: Optional[str] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
    ):
        """Stream chat completion response token by token."""
        try:
            # Set provider API keys
            self._set_provider_keys(provider, api_key)

            # Format model ID and get API base if needed
            model_id, default_api_base = self._format_model_id(provider, model)
            if not api_base and default_api_base:
                api_base = default_api_base

            # Call LiteLLM with streaming
            response = await self.litellm.acompletion(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                api_base=api_base,
                stream=True,
                tools=tools if tools else None,
            )

            # Stream tokens
            async for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if hasattr(delta, "content") and delta.content:
                        yield delta.content

        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg:
                raise Exception(f"Authentication failed for {provider}. Check your API key.")
            else:
                raise Exception(f"LLM Streaming Error ({provider}/{model}): {error_msg}")


llm_router = LLMRouter()
