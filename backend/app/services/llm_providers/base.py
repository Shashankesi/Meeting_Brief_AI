from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseLLMProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        """
        Execute completion/generation.
        Returns dict with:
        - text: str
        - input_tokens: int
        - output_tokens: int
        - latency_seconds: float
        - model: str
        """
        pass
