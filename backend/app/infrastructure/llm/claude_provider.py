"""
Claude through the Claude Agent SDK, signed in with CLAUDE_CODE_OAUTH_TOKEN.
For personal testing on a Claude subscription; public use needs the anthropic provider.
"""

import asyncio
import tempfile
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, query

from app.core.config import settings
from app.infrastructure.llm.anthropic_provider import AnthropicProvider


async def _ask(prompt: str, system_prompt: Optional[str], model: str) -> str:
    # Visitor text reaches this call: no tools, and no settings or MCP servers from the machine
    options = ClaudeAgentOptions(
        model=model,
        system_prompt=system_prompt,
        tools=[],
        strict_mcp_config=True,
        setting_sources=[],
        permission_mode="dontAsk",
        max_turns=1,
        cwd=tempfile.gettempdir(),
    )
    async for event in query(prompt=prompt, options=options):
        if isinstance(event, ResultMessage):
            if event.is_error or not event.result:
                raise RuntimeError(f"Claude request failed ({event.subtype}): {event.result}")
            return event.result
    raise RuntimeError("Claude returned no reply")


class ClaudeProvider(AnthropicProvider):
    """Same JSON handling as the API provider; only the transport differs."""

    def __init__(self):
        if not settings.claude_code_oauth_token:
            raise ValueError("Set CLAUDE_CODE_OAUTH_TOKEN to use the claude provider")

    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        model = kwargs.get("model", settings.claude_model)
        # A thread, because callers may already be inside an event loop
        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(asyncio.run, _ask(prompt, system_prompt, model)).result(timeout=90)
