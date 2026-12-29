import unittest
from unittest.mock import patch

from app.infrastructure.external_apis.serperdev_client import SerperDevClient
from app.workflows.nodes import compare_prices_node, generate_product_message_node


class Response:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        pass

    def json(self):
        return self.data


class ShoppingOffersTest(unittest.TestCase):
    def search(self, data, **kwargs):
        with patch("requests.post", return_value=Response(data)) as post:
            return SerperDevClient(api_key="k").search_products("huawei band 11", **kwargs), post

    def test_default_market_is_canada(self):
        _, post = self.search({"shopping": []})
        self.assertEqual(post.call_args.kwargs["json"]["gl"], "ca")

    def test_never_adds_web_pages_as_offers(self):
        data = {"shopping": [], "organic": [{"title": "Review", "link": "https://blog.example"}]}
        products, post = self.search(data)
        self.assertEqual(products, [])
        self.assertEqual(post.call_count, 1)

    def test_offer_keeps_price_and_picture(self):
        item = {"title": "Band", "price": "$98.99", "imageUrl": "https://i/x.jpg", "source": "Amazon", "link": "https://l"}
        products, _ = self.search({"shopping": [item]})
        self.assertEqual((products[0].price, products[0].image), ("$98.99", "https://i/x.jpg"))

    def test_search_failure_is_not_hidden(self):
        with patch("requests.post", side_effect=RuntimeError("no credits")):
            with self.assertRaises(RuntimeError):
                SerperDevClient(api_key="k").search_products("x")

    def test_later_nodes_keep_the_search_error(self):
        state = {"products": [], "error": "Error researching products: boom"}
        for node in (compare_prices_node, generate_product_message_node):
            state.update(node(state))
        self.assertEqual(state["error"], "Error researching products: boom")

    def test_no_offers_says_so(self):
        state = {"products": [], "error": None}
        self.assertIn("no shop offers", generate_product_message_node(state)["product_message"].lower())


if __name__ == "__main__":
    unittest.main()
