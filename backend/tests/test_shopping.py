import unittest

from app.models.schemas import amount
from app.workflows.shopping import answer
from tests.helpers import EMPTY, fakes, item, offer, searched

QUERY = {"text": "huawei band 11", "max_price": 100}
SEARCH = {"intent": "search", "query": QUERY}


class ShoppingTest(unittest.TestCase):
    def test_a_strap_is_never_the_best_price(self):
        shops = [{"shopping": [item("Huawei Band 11 strap", "$9.38"), item("Huawei Band 11", "$78.99"), item("Huawei Band 11", "$74.99", "Walmart.ca")]}]
        with fakes([SEARCH, {"keep": [1, 2], "reply": "Walmart is lowest."}], shops):
            turn = answer("huawei band 11 under 100", [])
        self.assertEqual([p.price for p in turn.products], ["$74.99", "$78.99"])
        self.assertEqual(turn.reply, "Walmart is lowest.")

    def test_a_search_takes_two_model_calls_and_two_shop_searches(self):
        with fakes([SEARCH, {"keep": [0], "reply": "ok"}], [{"shopping": [item("Band", "$50")]}]) as (model, post):
            answer("huawei band 11", [])
        self.assertEqual((model.call_count, post.call_count), (2, 2))

    def test_an_offer_that_only_one_of_the_two_searches_finds_can_win(self):
        shops = [({"shopping": [item("Band", "$74.99")]}, {"shopping": [item("Band", "$74.99"), item("Band", "$57.99", "Best Buy")]})]
        with fakes([SEARCH, {"keep": [0, 1], "reply": ""}], shops) as (_, post):
            turn = answer("huawei band 11", [])
        self.assertEqual([p.price for p in turn.products], ["$57.99", "$74.99"])
        self.assertEqual({c.kwargs["json"]["q"] for c in post.call_args_list}, {"huawei band 11 under $100", "buy huawei band 11"})

    def test_the_same_shop_and_price_is_shown_once(self):
        band = {"price": "$74.99", "ratingCount": 17000}
        shops = [{"shopping": [
            item("Band black", **band), item("Band pink", **band), item("Band", shop="eBay", **band),
            item("Other", "$74.99", ratingCount=9), item("Unrated", "$74.99"), item("Unrated too", "$74.99"),
        ]}]
        with fakes([SEARCH, {"keep": [0, 1, 2, 3, 4, 5], "reply": ""}], shops):
            turn = answer("huawei band 11", [])
        self.assertEqual([p.name for p in turn.products], ["Band black", "Band", "Other", "Unrated", "Unrated too"])

    def test_others_does_not_repeat_an_offer_under_another_title(self):
        shown = offer("Band black", "$74.99").model_copy(update={"reviews": 17000})
        shops = [{"shopping": [item("Band pink", "$74.99", ratingCount=17000), item("Band", "$80")]}]
        with fakes([{"keep": [0], "reply": ""}], shops):
            turn = answer("Show me others", [searched(shown)], "others")
        self.assertEqual([p.price for p in turn.products], ["$80"])

    def test_a_vague_message_gets_a_question_and_no_search(self):
        with fakes([{"intent": "reply", "reply": "What kind of gift?"}]) as (_, post):
            turn = answer("gift", [])
        self.assertEqual((turn.reply, turn.products, post.call_count), ("What kind of gift?", [], 0))

    def test_the_cheaper_button_searches_strictly_below_the_cheapest_shown(self):
        past = [searched(offer("Band", "$74.99"))]
        shops = [{"shopping": [item("Band", "$74.99"), item("Band", "$60.00", "eBay")]}]
        with fakes([{"keep": [0], "reply": "eBay"}], shops) as (model, _):
            turn = answer("Something cheaper", past, "cheaper")
        self.assertEqual([p.price for p in turn.products], ["$60.00"])
        self.assertEqual(model.call_count, 1)

    def test_nothing_cheaper_says_so_in_the_shoppers_language(self):
        past = [searched(offer("Band", "$74.99"), language="fr")]
        with fakes([], [EMPTY]):
            turn = answer("moins cher", past, "cheaper")
        self.assertIn("$74.99", turn.reply)
        self.assertIn("Rien de moins cher", turn.reply)

    def test_others_after_cheaper_still_uses_the_original_budget(self):
        past = [searched(offer("A", "$74.99"), max_price=100), searched(offer("B", "$60.00"), max_price=100)]
        shops = [{"shopping": [item("A", "$74.99"), item("B", "$60.00"), item("C", "$90.00"), item("D", "$120")]}]
        with fakes([{"keep": [0], "reply": "C"}], shops):
            turn = answer("Show me others", past, "others")
        self.assertEqual([p.name for p in turn.products], ["C"])

    def test_others_looks_at_the_next_page_when_the_first_was_all_shown(self):
        shops = [{"shopping": [item("A", "$74.99")]}, {"shopping": [item("C", "$80")]}]
        with fakes([{"keep": [0], "reply": "C"}], shops) as (_, post):
            turn = answer("Show me others", [searched(offer("A", "$74.99"))], "others")
        self.assertEqual([p.name for p in turn.products], ["C"])
        self.assertEqual(post.call_args.kwargs["json"]["page"], 2)

    def test_a_button_without_a_past_search_is_read_as_a_message(self):
        with fakes([{"intent": "reply", "reply": "What are you looking for?"}]):
            self.assertEqual(answer("Something cheaper", [], "cheaper").reply, "What are you looking for?")

    def test_the_model_sees_the_current_search_and_the_offers_shown(self):
        with fakes([{"intent": "reply", "reply": "The first one."}]) as (model, _):
            answer("which is best rated?", [searched(offer("Band blue", "$74.99").model_copy(update={"rating": 4.9, "reviews": 1234}))])
        self.assertIn("1234 reviews", model.call_args.args[0])
        self.assertIn("Band blue", model.call_args.args[0])
        self.assertIn("huawei band 11", model.call_args.args[0])

    def test_the_model_sees_every_offer_still_on_the_page(self):
        past = [searched(offer("Band blue", "$74.99")), searched(offer("Band pink", "$64.99"))]
        with fakes([{"intent": "reply", "reply": "The blue one."}]) as (model, _):
            answer("which is best rated?", past)
        prompt = model.call_args.args[0]
        self.assertLess(prompt.index("Band blue"), prompt.index("Band pink"))

    def test_numbers_outside_the_list_are_ignored(self):
        with fakes([SEARCH, {"keep": [0, 7, -1], "reply": ""}], [{"shopping": [item("Band", "$50")]}]):
            self.assertEqual(len(answer("huawei band 11", []).products), 1)

    def test_a_failed_shop_search_is_not_hidden(self):
        with fakes([SEARCH]) as (_, post):
            post.side_effect = ConnectionError("no credits")
            with self.assertRaises(ConnectionError):
                answer("huawei band 11", [])

    def test_offers_without_a_price_are_left_out(self):
        shops = [{"shopping": [item("Band", ""), item("Band", "$50 now")]}]
        with fakes([SEARCH, {"keep": [0], "reply": ""}], shops):
            self.assertEqual([p.price for p in answer("huawei band 11", []).products], ["$50"])

    def test_a_listing_without_a_link_still_leads_somewhere(self):
        linkless = {**item("Huawei Band 11", "$74.99"), "link": None}
        with fakes([SEARCH, {"keep": [0], "reply": ""}], [{"shopping": [linkless]}]):
            products = answer("huawei band 11", []).products
        self.assertEqual(products[0].link, "https://www.google.com/search?udm=28&gl=ca&q=Huawei+Band+11+Amazon+CA")

    def test_prices_are_read_in_both_styles(self):
        for text, value in [("$1,299.99", 1299.99), ("1\u202f299,99 €", 1299.99), ("$1,299", 1299), ("$98.99", 98.99), ("1.299,00 €", 1299), ("", None), ("call us", None)]:
            self.assertEqual(amount(text), value, text)
