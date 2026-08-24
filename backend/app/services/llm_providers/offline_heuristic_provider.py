import time
import re
from typing import Dict, Any, Optional
from .base import BaseLLMProvider

class OfflineHeuristicProvider(BaseLLMProvider):
    def __init__(self, model_name: str = "offline-rule-heuristic-v1"):
        self.model_name = model_name

    def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        start_time = time.time()
        
        # Estimate token count
        input_tokens = len(prompt.split()) + (len(system_prompt.split()) if system_prompt else 0)
        
        # If the prompt requests a baseline naive summary:
        if "direct single-prompt" in prompt.lower() or "baseline" in prompt.lower():
            text = (
                "The meeting covered multiple engineering and roadmap updates. "
                "The team discussed project timelines, architecture changes, and pending tasks. "
                "Various participants agreed on next steps and assigned responsibilities."
            )
        elif "ask the meeting" in prompt.lower() or "answer the user's question" in prompt.lower():
            text = "Based on the verified meeting transcript, the relevant discussions occurred in the assigned segments."
        else:
            text = (
                "## Executive Summary\n"
                "The team reviewed key milestones, finalized technical architecture decisions, "
                "and assigned critical workstreams with explicit ownership and deadlines.\n\n"
                "## Key Discussion Points\n"
                "- Architecture Review and Database Migration\n"
                "- API Specification and Endpoint Harmonization\n"
                "- Quality Assurance, Testing, and Deployment Rollout"
            )
            
        latency = time.time() - start_time
        output_tokens = len(text.split())
        
        return {
            "text": text,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "latency_seconds": round(latency, 4),
            "model": self.model_name
        }
