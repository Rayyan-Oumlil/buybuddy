import unittest
from unittest.mock import patch

from claude_agent_sdk import ResultError

from app.core.config import settings
from app.infrastructure.llm import claude_provider
from app.infrastructure.llm.base import AssistantLimit
from app.infrastructure.llm.factory import get_llm_provider


def claude(token):
    return patch.multiple(
        settings, llm_provider="claude", claude_code_oauth_token=token, serper_api_key="s"
    )


class ClaudeProviderTest(unittest.TestCase):
    def test_parses_fenced_json(self):
        async def reply(prompt, system_prompt, model):
            return '```json\n{"ok": true}\n```'

        with claude("t"), patch.object(claude_provider, "_ask", reply):
            self.assertEqual(get_llm_provider().generate_json("hi"), {"ok": True})
            self.assertTrue(settings.live_search)

    def test_the_subscription_limit_has_its_own_error(self):
        async def limited(prompt, options):
            raise ResultError("You've hit your 5-hour limit")
            yield

        with claude("t"), patch.object(claude_provider, "query", limited):
            with self.assertRaises(AssistantLimit):
                get_llm_provider().generate("hi")

    def test_needs_a_token(self):
        with claude(""):
            self.assertFalse(settings.live_search)
            with self.assertRaises(ValueError):
                get_llm_provider()
