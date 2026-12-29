import unittest
from unittest.mock import patch

from app.agents.product_researcher import ProductResearcherAgent
from app.agents.query_understanding import QueryUnderstandingAgent
from app.models.schemas import Product, StructuredQuery
from app.workflows.nodes import check_feedback_node, research_products_node

PREVIOUS = StructuredQuery(product_type="headphones", query_text="wireless headphones", max_price=50)


class FakeLLM:
    def generate_json(self, prompt, system_prompt=None):
        self.prompt = prompt
        return {"product_type": None, "query_text": None, "features": None}


class FakeSearch:
    def search_products(self, query, num_results=10, location=None):
        self.asked = num_results
        return [Product(name=str(i), price=f"${i}.00", link=f"https://s/{i}") for i in range(1, 41)]


class FollowUpTest(unittest.TestCase):
    def test_previous_search_and_lowest_price_reach_the_model(self):
        llm = FakeLLM()
        result = QueryUnderstandingAgent(llm).understand("something cheaper", PREVIOUS, 14.0)
        self.assertIn("wireless headphones", llm.prompt)
        self.assertIn("14.0", llm.prompt)
        self.assertEqual((result["product_type"], result["query_text"], result["features"]), ("", "", []))

    def test_show_me_others_chip_is_feedback(self):
        self.assertTrue(check_feedback_node({"user_message": "I don't like it"})["is_negative_feedback"])

    def research(self, query, negative):
        with patch("app.agents.product_researcher.SerperDevClient", FakeSearch):
            return research_products_node({
                "structured_query": query,
                "is_negative_feedback": negative,
                "excluded_product_links": ["1|none"],
            })["products"]

    def test_budget_is_in_the_listing_currency_and_filters_before_cutting(self):
        query = StructuredQuery(product_type="x", query_text="xxxxxxxxxxxx", min_price=30, max_price=35)
        self.assertEqual([p.price for p in self.research(query, False)], [f"${i}.00" for i in range(30, 36)])

    def test_shown_offers_are_only_left_out_when_asking_for_others(self):
        self.assertEqual(self.research(PREVIOUS, False)[0].link, "https://s/1")
        self.assertEqual(self.research(PREVIOUS, True)[0].link, "https://s/2")


if __name__ == "__main__":
    unittest.main()
