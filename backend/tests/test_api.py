import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

import main
from app.api.v1 import access
from app.api.v1.endpoints import chat
from app.core.config import settings
from app.core.database import get_db
from app.core.quota import Quota
from app.infrastructure import conversations
from app.infrastructure.llm.base import AssistantLimit
from tests.helpers import fakes, item, offer, searched


def live(on=True):
    return patch.multiple(settings, llm_provider="claude", claude_code_oauth_token="t" if on else "")


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(main.app, follow_redirects=False, raise_server_exceptions=False)
        patcher = live()
        patcher.start()
        self.addCleanup(patcher.stop)

    def search(self, message):
        model = [{"intent": "search", "query": {"text": message}}, {"keep": [0, 1], "reply": "Pick A."}]
        with fakes(model, [{"shopping": [item("B", "$20"), item("A", "$10")]}]) as (calls, _):
            body = self.client.post("/api/v1/chat", json={"message": message}).json()
        return body, calls.call_count

    def test_a_search_is_saved_and_comes_back_the_same_after_a_reload(self):
        body, _ = self.search("first question")
        saved = self.client.get(f"/api/v1/history/{body['session_id']}").json()
        self.assertEqual(saved[0]["products"], body["products"])
        self.assertEqual((saved[0]["message"], saved[0]["reply"]), ("first question", "Pick A."))
        listed = self.client.get("/api/v1/history", params={"ids": body["session_id"]}).json()
        self.assertEqual((listed[0]["title"], listed[0]["offer"]["price"]), ("first question", "$10"))

    def test_the_same_opening_question_is_answered_from_a_recent_one(self):
        first, calls = self.search("popular question")
        again, more_calls = self.search("Popular question")
        self.assertEqual((calls, more_calls), (2, 0))
        self.assertEqual([p["name"] for p in again["products"]], [p["name"] for p in first["products"]])
        self.assertNotEqual(again["session_id"], first["session_id"])

    def test_rename_and_delete(self):
        session = self.search("to delete")[0]["session_id"]
        self.assertEqual(self.client.patch(f"/api/v1/history/{session}", params={"title": "Mine"}).status_code, 200)
        self.assertEqual(self.client.get("/api/v1/history", params={"ids": session}).json()[0]["title"], "Mine")
        self.assertEqual(self.client.delete(f"/api/v1/history/{session}").status_code, 204)
        self.assertEqual(self.client.get(f"/api/v1/history/{session}").json(), [])

    def test_history_is_never_listed_without_ids(self):
        self.assertEqual(self.client.get("/api/v1/history").status_code, 422)
        self.assertEqual(self.client.get("/api/v1/history", params={"ids": "%"}).status_code, 422)

    def test_rows_from_before_offers_were_saved_still_show_their_text(self):
        session = str(uuid4())
        with get_db() as conn:
            conn.execute(
                "INSERT INTO conversations (session_id, user_message, assistant_response, structured_query) VALUES (?, 'old', 'answer', '{\"query_text\": \"x\"}')",
                (session,),
            )
        self.assertEqual(self.client.get(f"/api/v1/history/{session}").json()[0]["reply"], "answer")
        self.assertEqual(self.client.get("/api/v1/history", params={"ids": session}).json()[0]["title"], "old")

    def test_go_opens_the_shop_and_remembers_the_page(self):
        session = str(uuid4())
        turn = conversations.save(session, searched(offer("JBL Tune 520BT", "$39.99", "Best Buy Canada")))
        page = "https://www.bestbuy.ca/en-ca/product/jbl-tune-520bt/1"
        with fakes([], [{"organic": [{"link": page, "title": "JBL Tune 520BT"}]}]) as (_, post):
            for _ in range(2):
                self.assertEqual(self.client.get(f"/api/v1/go/{session}/{turn}/0").headers["location"], page)
            self.assertEqual(post.call_count, 1)
        self.assertEqual(self.client.get(f"/api/v1/go/{session}/{turn}/5").status_code, 404)

    def test_go_opens_the_google_offer_when_the_shop_page_is_not_found(self):
        session = str(uuid4())
        turn = conversations.save(session, searched(offer("JBL Tune 520BT", "$39.99", "Best Buy Canada")))
        with fakes([], [{"organic": []}]):
            self.assertEqual(self.client.get(f"/api/v1/go/{session}/{turn}/0").headers["location"], "https://www.google.com/x")

    def test_bad_input_is_refused_before_any_paid_call(self):
        for body in ({"message": "  "}, {"message": "x" * 501}, {"message": "x", "session_id": "nope"}, {}):
            self.assertEqual(self.client.post("/api/v1/chat", json=body).status_code, 422, body)

    def test_failures_do_not_leak_details(self):
        with fakes([RuntimeError("secret detail")]), self.assertLogs("buybuddy", "ERROR"):
            response = self.client.post("/api/v1/chat", json={"message": "breaks"})
        self.assertEqual((response.status_code, response.json()["detail"]), (502, "search_failed"))

    def test_a_used_up_assistant_says_so(self):
        with fakes([AssistantLimit("resets 5:40pm")]), self.assertLogs("buybuddy", "WARNING"):
            response = self.client.post("/api/v1/chat", json={"message": "limit"})
        self.assertEqual((response.status_code, response.json()["detail"]), (503, "assistant_limit"))

    def test_paused_and_limits(self):
        def ask():
            response = self.client.post("/api/v1/chat", json={"message": str(uuid4())})
            return response.status_code, response.json()["detail"]

        with live(False):
            self.assertEqual(ask(), (503, "paused"))
            self.assertFalse(self.client.get("/api/v1/health").json()["live_search"])
        with patch.object(chat.daily, "limit", 0):
            self.assertEqual(ask(), (429, "daily_limit"))
        with patch.object(access.per_minute, "limit", 0):
            self.assertEqual(ask(), (429, "slow_down"))


class QuotaTest(unittest.TestCase):
    def test_counts_per_key_and_starts_again_in_the_next_window(self):
        now = [0]
        quota = Quota(2, 60, clock=lambda: now[0])
        self.assertEqual([quota.take("a"), quota.take("a"), quota.take("a"), quota.take("b")], [True, True, False, True])
        now[0] = 61
        self.assertTrue(quota.take("a"))
