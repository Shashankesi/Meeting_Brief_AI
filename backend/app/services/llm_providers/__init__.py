from typing import Optional
from .base import BaseLLMProvider
from .offline_heuristic_provider import OfflineHeuristicProvider
from .api_providers import GeminiProvider, OpenAIProvider, AnthropicProvider, OllamaProvider
from ...config import settings

def get_llm_provider(
    provider_name: str = "offline_heuristic",
    model_name: Optional[str] = None,
    api_key: Optional[str] = None
) -> BaseLLMProvider:
    provider = provider_name.lower().strip()
    
    if provider == "gemini":
        return GeminiProvider(api_key=api_key, model_name=model_name or "gemini-1.5-flash")
    elif provider == "openai":
        return OpenAIProvider(api_key=api_key, model_name=model_name or "gpt-4o-mini")
    elif provider == "anthropic":
        return AnthropicProvider(api_key=api_key, model_name=model_name or "claude-3-5-sonnet-20240620")
    elif provider == "ollama":
        return OllamaProvider(model_name=model_name or "llama3")
    else:
        return OfflineHeuristicProvider(model_name=model_name or "offline-rule-heuristic-v1")
