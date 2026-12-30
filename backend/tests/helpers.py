from contextlib import contextmanager
from unittest.mock import Mock, patch

from app.models.schemas import Product, SearchQuery, Turn, amount


EMPTY = {"shopping": []}


def item(title, price, shop="Amazon CA", **more):
    return {"title": title, "price": price, "source": shop, "link": f"https://www.google.com/search?q={title}", **more}


def offer(name, price, shop="Amazon CA"):
    return Product(name=name, price=price, amount=amount(price), platform=shop, link="https://www.google.com/x")


def searched(*offers, **query):
    return Turn(message="q", reply="r", query=SearchQuery(**{"text": "huawei band 11", **query}), products=list(offers))


@contextmanager
def fakes(model=(), shops=()):
    """The model's JSON replies in order, and what serper finds: one result for each search text and page.

    `shops` lists, page by page, the reply to the plain search, to the "buy ..." one and to the "... price" one.
    """
    llm = Mock()
    llm.generate_json.side_effect = list(model)

    def serper(url, json, **_):
        page = shops[json.get("page", 1) - 1] if shops else EMPTY
        plain, buy, priced = (*page, EMPTY, EMPTY)[:3] if isinstance(page, tuple) else (page, EMPTY, EMPTY)
        found = buy if json["q"].startswith(("buy ", "acheter ")) else priced if json["q"].endswith((" price", " prix")) else plain
        return Mock(json=Mock(return_value=found))

    with patch("app.agents.understand.get_llm_provider", return_value=llm), \
         patch("app.agents.choose.get_llm_provider", return_value=llm), \
         patch("requests.post", side_effect=serper) as post:
        yield llm.generate_json, post
