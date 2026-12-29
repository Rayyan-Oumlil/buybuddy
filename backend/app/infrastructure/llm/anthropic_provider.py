"""
Anthropic (Claude) LLM Provider
"""

import json
from typing import Any, Dict, Optional

import anthropic

from app.core.config import settings
from app.infrastructure.llm.base import LLMProvider


class AnthropicProvider(LLMProvider):
    """Claude provider."""

    def __init__(self, api_key: Optional[str] = None):
        api_key = api_key or settings.anthropic_api_key
        if not api_key:
            raise ValueError("Anthropic API key is required. Set ANTHROPIC_API_KEY in .env")
        self.client = anthropic.Anthropic(api_key=api_key, timeout=60)

    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        """Generate text using Claude."""
        request = {
            "model": kwargs.get("model", settings.anthropic_model),
            "max_tokens": kwargs.get("max_tokens", 16000),
            "messages": [{"role": "user", "content": prompt}],
            "output_config": {"effort": "low"},
            "betas": ["server-side-fallback-2026-07-01"],
            "fallbacks": "default",
        }
        if system_prompt:
            request["system"] = system_prompt

        try:
            response = self.client.beta.messages.create(**request)
        except anthropic.APIError as e:
            raise RuntimeError(f"Anthropic API error: {e}") from e

        if response.stop_reason != "end_turn":
            raise RuntimeError(f"Claude did not finish its reply: {response.stop_reason}")
        return "".join(block.text for block in response.content if block.type == "text")

    def generate_json(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> Dict[str, Any]:
        """Generate a JSON response using Claude."""
        json_system_prompt = (system_prompt or "") + "\n\nRespond ONLY with valid JSON, no other text."
        text = self.generate(prompt, json_system_prompt, **kwargs).strip()
        text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()

        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise RuntimeError(f"Failed to parse JSON response: {e}\nResponse: {text}") from e
