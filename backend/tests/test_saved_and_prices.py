import unittest
from unittest.mock import patch

from app.core.database import get_db, init_database
from app.infrastructure import prices, saved
from app.models.schemas import SearchQuery
from app.workflows.shopping import answer
from tests.helpers import fakes, item, offer, searched
from tests.test_accounts import API, Browsers


class SavedTest(Browsers):
    def keep(self, browser, session, turn, index=0):
        return browser.post(f"{API}/go/{session}/{turn}/{index}/save")

    def test_a_saved_offer_stays_when_its_search_is_deleted(self):
        session, turn = self.saved(offer("Band", "$74.99"), offer("Band 2", "$80"))
        self.sign_up(self.phone, [session])
        self.assertEqual([self.keep(self.phone, session, turn, i).status_code for i in (1, 1, 0)], [204] * 3)
        self.phone.delete(f"{API}/history/{session}")
        kept = self.phone.get(f"{API}/saved").json()
        self.assertEqual([(k["name"], k["price"], k["country"]) for k in kept], [("Band", "$74.99", "ca"), ("Band 2", "$80", "ca")])
        with patch("app.api.v1.endpoints.offers.shop_page", return_value="https://shop.example/band") as lookup:
            for _ in range(2):
                self.assertEqual(self.phone.get(kept[0]["link"]).headers["location"], "https://shop.example/band")
            self.assertEqual(lookup.call_count, 1)
        self.assertEqual(self.phone.delete(f"{API}/saved/{kept[0]['id']}").status_code, 204)
        self.assertEqual(len(self.phone.get(f"{API}/saved").json()), 1)

    def test_saved_offers_are_private(self):
        session, turn = self.saved()
        self.assertEqual(self.keep(self.phone, session, turn).status_code, 401)
        self.sign_up(self.phone, [session])
        self.keep(self.phone, session, turn)
        kept = self.phone.get(f"{API}/saved").json()[0]
        self.assertEqual(self.browser().get(f"{API}/saved").status_code, 401)
        self.email = f"other-{self.email}"
        self.sign_up(self.laptop)
        self.assertEqual(self.laptop.get(f"{API}/saved").json(), [])
        self.assertEqual(self.laptop.get(kept["link"]).status_code, 404)
        self.assertEqual(self.keep(self.laptop, session, turn).status_code, 404)
        self.laptop.delete(f"{API}/saved/{kept['id']}")
        self.assertEqual(len(self.phone.get(f"{API}/saved").json()), 1)

    def test_only_offers_that_were_found_can_be_saved_and_not_without_end(self):
        session, turn = self.saved()
        self.sign_up(self.phone, [session])
        self.assertEqual(self.keep(self.phone, session, turn, 5).status_code, 404)
        with patch.object(saved, "MOST", 0):
            full = self.keep(self.phone, session, turn)
        self.assertEqual((full.status_code, full.json()["detail"]), (409, "saved_full"))

    def test_deleting_the_account_removes_its_saved_offers(self):
        session, turn = self.saved()
        self.sign_up(self.phone, [session])
        self.keep(self.phone, session, turn)
        self.post(self.phone, "/delete", password="correct horse")
        with get_db() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM saved s WHERE NOT EXISTS (SELECT 1 FROM users WHERE id = s.user_id)").fetchone()[0], 0)


class PricesTest(unittest.TestCase):
    def setUp(self):
        init_database()
        with get_db() as conn:
            conn.execute("DELETE FROM prices")
            conn.execute("DELETE FROM conversations")

    def past(self, query, *lowest):
        for days, price in enumerate(lowest, 1):
            prices.record(query, price)
            with get_db() as conn:
                conn.execute("UPDATE prices SET day = date('now', ?) WHERE day = date('now')", (f"-{days} days",))

    def ask(self, **query):
        wanted = {"intent": "search", "query": {"text": "Huawei Band 11", **query}}
        with fakes([wanted, {"keep": [0], "reply": ""}], [{"shopping": [item("Band", "$60")]}]):
            return answer("huawei band 11", [])

    def test_the_usual_price_is_the_middle_of_the_earlier_days(self):
        self.past(SearchQuery(text="huawei band 11"), 70, 20, 75)
        self.assertEqual(self.ask().usual, 70)

    def test_too_few_days_say_nothing(self):
        self.past(SearchQuery(text="huawei band 11"), 70, 75)
        self.assertIsNone(self.ask().usual)
        self.assertIsNone(self.ask().usual)  # the searches of today are one day

    def test_other_conditions_countries_and_products_do_not_count(self):
        for other in ({"condition": "used"}, {"country": "us"}, {"text": "huawei band 10"}):
            self.past(SearchQuery(**{"text": "huawei band 11", **other}), 1, 2, 3)
        self.assertIsNone(self.ask().usual)

    def test_a_search_that_skips_the_cheapest_is_not_recorded(self):
        self.ask(min_price=50)
        with fakes([{"keep": [0], "reply": ""}], [{"shopping": [item("Band", "$60")]}]):
            answer("Show me others", [searched(offer("Band", "$50"))], "others")
        with get_db() as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM prices").fetchone()[0], 0)

    def test_what_was_searched_cannot_be_read(self):
        self.ask()
        with get_db() as conn:
            self.assertNotIn("uawei", str([tuple(row) for row in conn.execute("SELECT * FROM prices")]))
