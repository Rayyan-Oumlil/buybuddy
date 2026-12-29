from contextlib import contextmanager
from unittest.mock import Mock, patch

from app.models.schemas import Product, SearchQuery, Turn, amount


def item(title, price, shop="Amazon CA", **more):
    return {"title": title, "price": price, "source": shop, "link": f"https://www.google.com/search?q={title}", **more}


def offer(name, price, shop="Amazon CA"):
    return Product(name=name, price=price, amount=amount(price), platform=shop, link="https://www.google.com/x")


def searched(*offers, **query):
    return Turn(message="q", reply="r", query=SearchQuery(**{"text": "huawei band 11", **query}), products=list(offers))


@contextmanager
def fakes(model=(), shops=()):
    """The model's JSON replies and serper's replies, in order. Yields both mocks."""
    llm = Mock()
    llm.generate_json.side_effect = list(model)
    replies = [Mock(json=Mock(return_value=reply)) for reply in shops]
    with patch("app.agents.understand.get_llm_provider", return_value=llm), \
         patch("app.agents.choose.get_llm_provider", return_value=llm), \
         patch("requests.post", side_effect=replies) as post:
        yield llm.generate_json, post
