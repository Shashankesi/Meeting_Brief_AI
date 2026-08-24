import time
import httpx
import json
from typing import Dict, Any, Optional
from .base import BaseLLMProvider
from ...config import settings

class GeminiProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-1.5-flash"):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model_name

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        
        start_time = time.time()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
        
        contents = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": f"System Context: {system_prompt}"}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})
        
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature
            }
        }
        
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            
        latency = time.time() - start_time
        candidate = data.get("candidates", [{}])[0]
        text = candidate.get("content", {}).get("parts", [{}])[0].get("text", "")
        usage = data.get("usageMetadata", {})
        
        return {
            "text": text,
            "input_tokens": usage.get("promptTokenCount", len(prompt.split())),
            "output_tokens": usage.get("candidatesTokenCount", len(text.split())),
            "latency_seconds": round(latency, 3),
            "model": self.model_name
        }

class OpenAIProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gpt-4o-mini"):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model_name = model_name

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is not set.")
            
        start_time = time.time()
        url = "https://api.openai.com/v1/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": temperature
        }
        
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            
        latency = time.time() - start_time
        text = data["choices"][0]["message"]["content"]
        usage = data.get("usage", {})
        
        return {
            "text": text,
            "input_tokens": usage.get("prompt_tokens", len(prompt.split())),
            "output_tokens": usage.get("completion_tokens", len(text.split())),
            "latency_seconds": round(latency, 3),
            "model": self.model_name
        }

class AnthropicProvider(BaseLLMProvider):
    def __init__(self, api_key: Optional[str] = None, model_name: str = "claude-3-5-sonnet-20240620"):
        self.api_key = api_key or settings.ANTHROPIC_API_KEY
        self.model_name = model_name

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set.")
            
        start_time = time.time()
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model_name,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }
        if system_prompt:
            payload["system"] = system_prompt
            
        with httpx.Client(timeout=60.0) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            
        latency = time.time() - start_time
        text = data["content"][0]["text"]
        usage = data.get("usage", {})
        
        return {
            "text": text,
            "input_tokens": usage.get("input_tokens", len(prompt.split())),
            "output_tokens": usage.get("output_tokens", len(text.split())),
            "latency_seconds": round(latency, 3),
            "model": self.model_name
        }

class OllamaProvider(BaseLLMProvider):
    def __init__(self, base_url: Optional[str] = None, model_name: str = "llama3"):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model_name = model_name

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        start_time = time.time()
        url = f"{self.base_url.rstrip('/')}/api/generate"
        
        full_prompt = f"System: {system_prompt}\n\nUser: {prompt}" if system_prompt else prompt
        payload = {
            "model": self.model_name,
            "prompt": full_prompt,
            "stream": False,
            "options": {"temperature": temperature}
        }
        
        with httpx.Client(timeout=90.0) as client:
            resp = client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            
        latency = time.time() - start_time
        text = data.get("response", "")
        
        return {
            "text": text,
            "input_tokens": data.get("prompt_eval_count", len(prompt.split())),
            "output_tokens": data.get("eval_count", len(text.split())),
            "latency_seconds": round(latency, 3),
            "model": self.model_name
        }
