import tempfile
import unittest
from unittest.mock import patch

from app.core.config import settings

settings.database_dir = tempfile.mkdtemp()

from fastapi.testclient import TestClient

import main


def keys(serper, anthropic):
    return patch.multiple(
        settings, llm_provider="anthropic", serper_api_key=serper, anthropic_api_key=anthropic
    )


class LiveSearchStatusTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_health_says_whether_live_search_can_answer(self):
        for serper, anthropic, expected in [("s", "a", True), ("", "a", False), ("s", "", False)]:
            with keys(serper, anthropic):
                body = self.client.get("/api/v1/health").json()
            self.assertEqual(body["live_search"], expected, (serper, anthropic))

    def test_chat_says_search_is_paused_instead_of_blaming_the_visitor(self):
        with keys("", ""):
            body = self.client.post("/api/v1/chat", json={"message": "headphones"}).json()
        self.assertIn("paused", body["conversational_response"])
        self.assertIsNone(body["session_id"])
        self.assertIsNone(body["error"])


if __name__ == "__main__":
    unittest.main()
