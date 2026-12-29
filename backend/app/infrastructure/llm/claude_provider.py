"""
Claude through the Claude Agent SDK, signed in with CLAUDE_CODE_OAUTH_TOKEN.
For personal testing on a Claude subscription; public use needs the anthropic provider.
"""

import asyncio
import tempfile
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional

from claude_agent_sdk import ClaudeAgentOptions, ResultError, ResultMessage, query

from app.core.config import settings
from app.infrastructure.llm.anthropic_provider import AnthropicProvider
from app.infrastructure.llm.base import AssistantLimit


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
        effort="low",  # same picks as the default in tests, about a third faster
        cwd=tempfile.gettempdir(),
    )
    result = None
    async for event in query(prompt=prompt, options=options):  # read to the end, so the process closes cleanly
        if isinstance(event, ResultMessage):
            result = event
    if result is None or result.is_error or not result.result:
        raise RuntimeError(f"Claude request failed: {result and (result.subtype, result.result)}")
    return result.result


class ClaudeProvider(AnthropicProvider):
    """Same JSON handling as the API provider; only the transport differs."""

    def __init__(self):
        if not settings.claude_code_oauth_token:
            raise ValueError("Set CLAUDE_CODE_OAUTH_TOKEN to use the claude provider")

    def generate(self, prompt: str, system_prompt: Optional[str] = None, **kwargs) -> str:
        model = kwargs.get("model", settings.claude_model)
        # A thread, because callers may already be inside an event loop
        with ThreadPoolExecutor(max_workers=1) as pool:
            try:
                return pool.submit(asyncio.run, _ask(prompt, system_prompt, model)).result(timeout=60)
            except ResultError as error:
                if "limit" in str(error).lower():
                    raise AssistantLimit(str(error)) from error
                raise
