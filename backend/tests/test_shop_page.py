import unittest

from app.infrastructure.external_apis.serperdev_client import shop_page
from tests.helpers import fakes, offer

BEST_BUY = "https://www.bestbuy.ca/en-ca/product/jbl-tune-520bt-on-ear-bluetooth-headphones-black/17857921"


class ShopPageTest(unittest.TestCase):
    def find(self, product, *results):
        with fakes([], [{"organic": [{"link": link, "title": title} for link, title in results]}]):
            return shop_page(product, "ca")

    def test_finds_the_product_on_the_shops_own_site(self):
        jbl = offer("JBL Tune 520BT Wireless On-Ear Headphones", "$39.99", "Best Buy Canada")
        page = self.find(
            jbl,
            ("https://www.staples.ca/products/jbl-tune-520bt", "JBL Tune 520BT Wireless On-Ear Headphones"),
            ("https://www.bestbuy.ca/en-ca/collection/jbl-headphones/387424", "JBL Tune 520BT Wireless On-Ear Headphones"),
            (BEST_BUY, "JBL Tune 520BT On-Ear Sound Isolating Bluetooth ..."),
        )
        self.assertEqual(page, BEST_BUY)

    def test_another_model_or_a_search_page_is_not_the_product(self):
        band = offer("HUAWEI Band 11", "$74.99", "Amazon CA")
        self.assertIsNone(self.find(
            band,
            ("https://www.amazon.ca/huawei-band-11/s?k=huawei+band+11", "Huawei Band 11"),
            ("https://www.amazon.ca/HUAWEI-Band-11-Pro/dp/B0GV63HHQ5", "HUAWEI Band 11 Pro"),
            ("https://www.amazon.ca/HUAWEI-Band-10/dp/B0GV63HHQ1", "HUAWEI Band 10"),
        ))
