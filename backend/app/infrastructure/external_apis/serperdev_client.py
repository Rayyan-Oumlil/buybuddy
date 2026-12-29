"""Google Shopping and web results through serper.dev."""

import re
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional
from urllib.parse import urlencode, urlsplit

import requests

from app.core.config import settings
from app.models.schemas import Product, SearchQuery, amount

BASE = "https://google.serper.dev"

# Pages that list many products instead of selling one.
LISTING = re.compile(r"/(s|b|c|search|browse|category|categorie|collections?|stores|shop/category|reviews)(/|$)")
# Words that make a different product when only one of the two names has them.
VARIANTS = {"pro", "plus", "max", "mini", "ultra", "lite", "air", "case", "strap", "refurbished", "wired"}


def _post(kind: str, payload: dict) -> dict:
    if not settings.serper_api_key:
        raise ValueError("SERPER_API_KEY is not set")
    response = requests.post(
        f"{BASE}/{kind}", json=payload, headers={"X-API-KEY": settings.serper_api_key}, timeout=10
    )
    response.raise_for_status()
    return response.json()


def shopping_offers(query: SearchQuery, below: Optional[float] = None, page: int = 1) -> List[Product]:
    """Priced offers inside the budget. `below` is an extra ceiling, for "something cheaper".

    One search shows only part of what Google knows, and the best price is often in the other part.
    So the product is searched in two wordings at the same time and the results are merged.
    """
    ceiling = below or query.max_price
    texts = [
        query.text + (f" under ${ceiling:.0f}" if ceiling else ""),
        f"{'acheter' if query.language == 'fr' else 'buy'} {query.text}",
    ]
    asked = {"num": 40, "page": page, "gl": query.country, "hl": query.language}
    with ThreadPoolExecutor(len(texts)) as pool:
        results = pool.map(lambda text: _post("shopping", {"q": text, **asked}).get("shopping", []), texts)
        items = [item for result in results for item in result]
    offers = {}
    for item in items:
        price = str(item.get("price") or "").removesuffix(" now")
        value = amount(price)
        if not value or not item.get("title"):
            continue
        if (below and value >= below) or (query.max_price and value > query.max_price):
            continue
        if query.min_price and value < query.min_price:
            continue
        shop = item.get("source") or ""
        # Google often lists an offer without any link: a search for that exact item stands in for it.
        search = {"udm": 28, "gl": query.country, "q": f"{item['title']} {shop}".strip()}
        offer = Product(
            name=item["title"],
            price=price,
            amount=value,
            link=item.get("link") or f"https://www.google.com/search?{urlencode(search)}",
            platform=shop,
            image=item.get("imageUrl"),
            rating=item.get("rating"),
            reviews=item.get("ratingCount"),
            delivery=item.get("delivery"),
        )
        known = offers.get(offer.listing)
        if not known or offer.amount < known.amount:
            offers[offer.listing] = offer
    return list(offers.values())


def _words(text: str) -> List[str]:
    return re.findall(r"[^\W_]+", text.lower())


def _same_product(name: str, title: str, path: str) -> bool:
    wanted = _words(name)[:8]
    page = set(_words(title)) | set(_words(path))
    if (set(_words(name)) ^ page) & VARIANTS:
        return False
    if any(word not in page for word in wanted if any(c.isdigit() for c in word)):
        return False
    return sum(word in page for word in wanted) >= 0.6 * len(wanted)


def shop_page(offer: Product, country: str) -> Optional[str]:
    """The offer's page on the shop's own site, or None when no result is clearly that product."""
    shop = re.sub(r"\b(canada|marketplace|ca|com)\b", " ", offer.platform.split(" - ")[0].lower())
    shop = "".join(_words(shop))
    if not shop:
        return None
    found = _post("search", {"q": f"{offer.name} {offer.platform}", "num": 10, "gl": country})
    for result in found.get("organic", []):
        url = urlsplit(result["link"])
        if url.scheme != "https" or shop not in re.sub(r"[^a-z0-9]", "", url.netloc):
            continue
        if not LISTING.search(url.path) and _same_product(offer.name, result.get("title", ""), url.path):
            return result["link"]
    return None
