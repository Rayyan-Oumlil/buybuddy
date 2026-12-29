"""Saved answers as the web app shows them, and the link that takes a shopper to the shop."""

from typing import List, Tuple

from fastapi import HTTPException
from fastapi.responses import RedirectResponse

from app.infrastructure import conversations
from app.infrastructure.external_apis.serperdev_client import shop_page
from app.models.schemas import Product, Turn

GOOGLE = "https://www.google."


def shown(turns: List[Turn], go: str) -> List[dict]:
    """The turns for the page. Every offer links to `go`/turn/index on this server."""
    return [
        {
            **turn.model_dump(include={"id", "message", "reply", "usual"}),
            "country": turn.query and turn.query.country,
            "products": [{**offer.model_dump(), "link": f"{go}/{turn.id}/{index}"} for index, offer in enumerate(turn.products)],
        }
        for turn in turns
    ]


def find_offer(turns: List[Turn], turn_id: int, index: int) -> Tuple[Turn, Product]:
    turn = next((t for t in turns if t.id == turn_id), None)
    if not turn or not 0 <= index < len(turn.products):
        raise HTTPException(404, "not_found")
    return turn, turn.products[index]


def with_shop_page(offer: Product, country: str) -> Product:
    """Google only links to its own page, so the shop's page is looked up when someone asks for it."""
    page = shop_page(offer, country) if offer.link.startswith(GOOGLE) else None
    return offer.model_copy(update={"link": page}) if page else offer


def redirect_to_shop(turns: List[Turn], turn_id: int, index: int) -> RedirectResponse:
    turn, offer = find_offer(turns, turn_id, index)
    found = with_shop_page(offer, turn.query.country)
    if found is not offer:
        conversations.set_link(turn_id, [found if i == index else p for i, p in enumerate(turn.products)])
    return RedirectResponse(found.link, status_code=302)
