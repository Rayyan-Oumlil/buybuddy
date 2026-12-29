import tempfile
import unittest
from unittest.mock import patch

from app.core.config import settings

settings.database_dir = tempfile.mkdtemp()

from fastapi.testclient import TestClient

import main
from app.core.daily_limit import DailyLimit
from app.infrastructure.repositories.sqlite_repository import SQLiteRepository


class HistoryIsPrivateTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app)

    def test_nothing_is_listed_without_a_session_id(self):
        SQLiteRepository().save_conversation("abc-123", "secret question", "answer")
        self.assertEqual(self.client.get("/api/v1/history/conversations").json(), [])
        self.assertEqual(self.client.get("/api/v1/history/searches").json(), [])
        owned = self.client.get("/api/v1/history/conversations?session_id=abc-123").json()
        self.assertEqual(len(owned), 1)


class DailyLimitTest(unittest.TestCase):
    def test_refuses_after_the_limit_and_resets_the_next_day(self):
        days = iter(["mon", "mon", "mon", "tue"])
        limit = DailyLimit(2, today=lambda: next(days))
        self.assertEqual([limit.take() for _ in range(4)], [True, True, False, True])

    def test_chat_answers_429_once_used_up(self):
        with patch.object(main.daily_limit, "limit", 0):
            response = TestClient(main.app).post("/api/v1/chat", json={"message": "hi"})
        self.assertEqual(response.status_code, 429)


if __name__ == "__main__":
    unittest.main()
