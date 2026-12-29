import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.core.config import settings
from app.infrastructure.llm.anthropic_provider import AnthropicProvider
from app.infrastructure.llm.factory import get_llm_provider


def reply(text, stop_reason="end_turn"):
    blocks = [SimpleNamespace(type="thinking", thinking=""), SimpleNamespace(type="text", text=text)]
    return SimpleNamespace(content=blocks, stop_reason=stop_reason)


class AnthropicProviderTest(unittest.TestCase):
    def setUp(self):
        patcher = patch("app.infrastructure.llm.anthropic_provider.anthropic.Anthropic")
        self.addCleanup(patcher.stop)
        self.create = patcher.start().return_value.beta.messages.create
        self.provider = AnthropicProvider(api_key="test-key")

    def test_returns_only_the_text_and_sends_the_system_prompt(self):
        self.create.return_value = reply("Hello")
        self.assertEqual(self.provider.generate("Hi", system_prompt="Be brief"), "Hello")
        sent = self.create.call_args.kwargs
        self.assertEqual(sent["system"], "Be brief")
        self.assertEqual(sent["messages"], [{"role": "user", "content": "Hi"}])
        self.assertEqual(sent["model"], settings.anthropic_model)

    def test_json_is_parsed_even_inside_a_code_fence(self):
        self.create.return_value = reply('```json\n{"budget": 100}\n```')
        self.assertEqual(self.provider.generate_json("phone under 100"), {"budget": 100})

    def test_a_refused_or_cut_off_reply_is_an_error(self):
        for stop_reason in ("refusal", "max_tokens"):
            self.create.return_value = reply("partial", stop_reason)
            with self.assertRaises(RuntimeError):
                self.provider.generate("Hi")

    def test_missing_key_fails_loudly(self):
        with patch.object(settings, "anthropic_api_key", ""), self.assertRaises(ValueError):
            AnthropicProvider()

    def test_factory_builds_it(self):
        with patch.object(settings, "llm_provider", "anthropic"), patch.object(settings, "anthropic_api_key", "test-key"):
            self.assertIsInstance(get_llm_provider(), AnthropicProvider)


if __name__ == "__main__":
    unittest.main()
