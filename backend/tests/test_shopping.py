import unittest
from unittest.mock import patch
from uuid import uuid4

from app.core.database import get_db, init_database
from app.infrastructure import conversations
from app.infrastructure.external_apis.serperdev_client import shop_page
from app.models.schemas import amount
from app.workflows.shopping import answer
from tests.helpers import EMPTY, fakes, item, offer, searched

QUERY = {"text": "huawei band 11", "max_price": 100}
SEARCH = {"intent": "search", "query": QUERY}


class ShoppingTest(unittest.TestCase):
    def setUp(self):
        init_database()
        with get_db() as conn:  # each test starts without prices remembered from another one
            conn.execute("DELETE FROM conversations")

    def test_a_strap_is_never_the_best_price(self):
        shops = [{"shopping": [item("Huawei Band 11 strap", "$9.38"), item("Huawei Band 11", "$78.99"), item("Huawei Band 11", "$74.99", "Walmart.ca")]}]
        with fakes([SEARCH, {"keep": [1, 2], "reply": "Walmart is lowest."}], shops):
            turn = answer("huawei band 11 under 100", [])
        self.assertEqual([p.price for p in turn.products], ["$74.99", "$78.99"])
        self.assertEqual(turn.reply, "Walmart is lowest.")

    def test_a_search_takes_two_model_calls_and_three_shop_searches(self):
        with fakes([SEARCH, {"keep": [0], "reply": "ok"}], [{"shopping": [item("Band", "$50")]}]) as (model, post):
            answer("huawei band 11", [])
        self.assertEqual((model.call_count, post.call_count), (2, 3))

    def test_an_offer_that_only_one_of_the_searches_finds_can_win(self):
        shops = [({"shopping": [item("Band", "$74.99")]}, {"shopping": [item("Band", "$74.99"), item("Band", "$57.99", "Best Buy")]})]
        with fakes([SEARCH, {"keep": [0, 1], "reply": ""}], shops) as (_, post):
            turn = answer("huawei band 11", [])
        self.assertEqual([p.price for p in turn.products], ["$57.99", "$74.99"])
        self.assertEqual({c.kwargs["json"]["q"] for c in post.call_args_list}, {"huawei band 11", "buy huawei band 11", "huawei band 11 price"})

    def test_a_price_only_the_third_wording_finds_can_win(self):
        shops = [({"shopping": [item("Band", "$75")]}, EMPTY, {"shopping": [item("Band", "$59.99", "eBay")]})]
        with fakes([SEARCH, {"keep": [0, 1], "reply": ""}], shops):
            self.assertEqual(answer("huawei band 11", []).products[0].price, "$59.99")

    def test_the_follow_up_buttons_stay_at_two_shop_searches(self):
        past = [searched(offer("Band", "$74.99"))]
        for action in ("cheaper", "others"):
            with fakes([{"keep": [0], "reply": ""}], [{"shopping": [item("Band", "$60")]}]) as (_, post):
                answer("button", past, action)
            self.assertEqual(post.call_count, 2, action)

    def test_the_model_is_told_the_language_of_the_site(self):
        with fakes([{"intent": "reply", "reply": "Bonjour"}]) as (model, _):
            answer("salut", [], language="fr")
        self.assertIn("Site language: fr", model.call_args.args[0])

    def test_the_early_search_still_respects_the_budget_that_was_understood(self):
        shops = [{"shopping": [item("Band", "$120"), item("Band", "$90", "eBay")]}]
        with fakes([SEARCH, {"keep": [0], "reply": ""}], shops) as (_, post):
            turn = answer("huawei band 11 max 100", [])
        self.assertEqual(([p.price for p in turn.products], post.call_count), (["$90"], 3))

    def test_a_wrong_guess_is_searched_again_properly(self):
        for query in ({"text": "huawei band 11", "country": "fr"}, {"text": "huawei band 11", "language": "fr"},
                      {"text": "huawei band 11", "condition": "used"}, {"text": "xiaomi band 9"}):
            with fakes([{"intent": "search", "query": query}, {"keep": [0], "reply": ""}], [{"shopping": [item("Band", "$50")]}]) as (_, post):
                answer("huawei band 11", [])
            self.assertEqual(post.call_count, 6, query)

    def test_only_a_short_opening_message_is_searched_early(self):
        for message, past in (("hello", []), ("a " * 9, []), ("is it waterproof", [searched(offer("Band", "$74.99"))])):
            with fakes([{"intent": "reply", "reply": "Hi"}]) as (_, post):
                answer(message, past)
            self.assertEqual(post.call_count, 0, message)

    def test_a_low_price_found_earlier_is_not_lost(self):
        conversations.save(str(uuid4()), searched(offer("Band", "$57.99", "Best Buy"), text="Huawei Band 11"))
        shops = [{"shopping": [item("Band", "$74.99")]}]
        with fakes([SEARCH, {"keep": [0, 1], "reply": ""}], shops):
            self.assertEqual([p.price for p in answer("huawei band 11", []).products], ["$57.99", "$74.99"])
        with fakes([{"keep": [0], "reply": ""}], shops):
            cheaper = answer("cheaper", [searched(offer("Band", "$74.99"))], "cheaper")
        self.assertEqual([p.price for p in cheaper.products], ["$57.99"])

    def test_old_prices_and_other_products_are_not_reused(self):
        conversations.save(str(uuid4()), searched(offer("Pro", "$50"), text="huawei band 11 pro"))
        old = conversations.save(str(uuid4()), searched(offer("Band", "$57.99")))
        with get_db() as conn:
            conn.execute("UPDATE conversations SET timestamp = datetime('now', '-7 hours') WHERE id = ?", (old,))
        with fakes([SEARCH, {"keep": [0, 1, 2], "reply": ""}], [{"shopping": [item("Band", "$74.99")]}]):
            self.assertEqual([p.price for p in answer("huawei band 11", []).products], ["$74.99"])

    def test_the_offer_the_reply_recommends_is_marked(self):
        shops = [{"shopping": [item("Cheap", "$20"), item("Good", "$30")]}]
        with fakes([SEARCH, {"keep": [0, 1], "pick": 1, "reply": "Take Good."}], shops):
            turn = answer("huawei band 11", [])
        self.assertEqual([(p.name, p.pick) for p in turn.products], [("Cheap", False), ("Good", True)])

    def test_the_used_button_searches_used_and_later_buttons_keep_it(self):
        past = [searched(offer("Band", "$74.99"))]
        with fakes([{"keep": [0], "reply": ""}], [{"shopping": [item("Band used", "$40")]}]) as (model, post):
            turn = answer("Used only", past, "used")
        self.assertIn("huawei band 11 used", {c.kwargs["json"]["q"] for c in post.call_args_list})
        self.assertIn('"condition":"used"', model.call_args.args[0])
        self.assertEqual(turn.query.condition, "used")
        with fakes([{"keep": [0], "reply": ""}], [{"shopping": [item("Band used", "$30", "eBay")]}]) as (_, post):
            answer("cheaper", [*past, turn], "cheaper")
        self.assertIn("buy huawei band 11 used", {c.kwargs["json"]["q"] for c in post.call_args_list})

    def test_used_only_also_looks_at_what_was_just_shown(self):
        shown = searched(offer("Band", "$74.99"), offer("Band refurbished", "$45", "singclub"))
        conversations.save(str(uuid4()), shown)
        with fakes([{"keep": [0, 1], "reply": ""}], [{"shopping": []}]) as (model, _):
            answer("Used only", [shown], "used")
        self.assertIn("Band refurbished", model.call_args.args[0])

    def test_the_model_knows_that_the_offers_are_already_cheaper(self):
        with fakes([{"keep": [0], "reply": ""}], [{"shopping": [item("Band", "$60")]}]) as (model, _):
            answer("Something cheaper", [searched(offer("Band", "$74.99"))], "cheaper")
        self.assertIn("cheaper than the $74.99 shown before", model.call_args.args[0])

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

    def test_cheaper_means_cheaper_than_anything_shown_for_this_search(self):
        past = [searched(offer("Band", "$60.99")), searched(offer("Band", "$108.68", "Best Buy"))]
        with fakes(shops=[{"shopping": [item("Band", "$74"), item("Band", "$90", "Walmart")]}]):
            turn = answer("Something cheaper", past, "cheaper")
        self.assertEqual(turn.products, [])
        self.assertIn("$60.99 is the lowest", turn.reply)

    def test_the_list_says_from_the_lowest_price_of_the_current_search(self):
        session = str(uuid4())
        for turn in (searched(offer("Other", "$5"), text="strap"), searched(offer("Band", "$60")), searched(offer("Band", "$108"))):
            conversations.save(session, turn)
        self.assertEqual(conversations.summaries([session])[0]["offer"]["price"], "$60")

    def page_found(self, name, shop, *results):
        with fakes(), patch("app.infrastructure.external_apis.serperdev_client._post",
                            return_value={"organic": [{"link": link, "title": title} for link, title in results]}) as post:
            return shop_page(offer(name, "$10", shop), "ca"), post.call_count

    def test_a_video_article_or_list_of_a_big_shop_is_not_the_product(self):
        name = "Ninja Air Fryer Pro XL 6-in-1"
        for shop, link in (
            ("Amazon CA", "https://www.amazon.ca/vdp/018d2b367f2b"),
            ("Best Buy Canada", "https://www.bestbuy.ca/en-ca/shop/appliances/best-ninja-air-fryer"),
            ("Walmart.ca", "https://www.walmart.ca/fr/browse/friteuses/10018"),
            ("eBay", "https://www.ebay.ca/sch/i.html"),
        ):
            self.assertIsNone(self.page_found(name, shop, (link, name))[0], link)

    def test_the_product_page_of_a_big_shop_is_found(self):
        name = "Ninja Air Fryer Pro XL 6-in-1"
        for shop, link in (
            ("Amazon CA", "https://www.amazon.ca/Ninja/dp/B0F8RGZLQ3"),
            ("Best Buy Canada Marketplace", "https://www.bestbuy.ca/fr-ca/produit/ninja/19950436"),
            ("Walmart.ca", "https://www.walmart.ca/fr/ip/ninja/6000"),
            ("eBay - someone", "https://www.ebay.ca/itm/276997794466"),
        ):
            self.assertEqual(self.page_found(name, shop, (link, name))[0], link)

    def test_accents_and_addresses_in_french_do_not_hide_the_page(self):
        link = "https://boutique.ca/%C3%A9couteurs-st%C3%A9r%C3%A9o-r%C3%A9duction"
        self.assertEqual(self.page_found("Ecouteurs stereo reduction active", "Boutique", (link, "Page"))[0], link)

    def test_a_name_that_fits_many_products_is_not_guessed(self):
        found = self.page_found("Ninja Air Fryer", "Amazon CA", ("https://www.amazon.ca/x/dp/B0", "Ninja Air Fryer"))
        self.assertEqual(found, (None, 0))  # and no search credit is spent

    def test_prices_are_read_in_both_styles(self):
        for text, value in [("$1,299.99", 1299.99), ("1\u202f299,99 €", 1299.99), ("$1,299", 1299), ("$98.99", 98.99), ("1.299,00 €", 1299), ("", None), ("call us", None)]:
            self.assertEqual(amount(text), value, text)
