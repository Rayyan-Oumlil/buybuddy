"""Saved answers as the web app shows them, and the link that takes a shopper to the shop."""

from typing import List

from fastapi import HTTPException
from fastapi.responses import RedirectResponse

from app.infrastructure import conversations
from app.infrastructure.external_apis.serperdev_client import shop_page
from app.models.schemas import Turn

GOOGLE = "https://www.google."


def shown(turns: List[Turn], go: str) -> List[dict]:
    """The turns for the page. Every offer links to `go`/turn/index on this server."""
    return [
        {
            **turn.model_dump(include={"id", "message", "reply"}),
            "products": [{**offer.model_dump(), "link": f"{go}/{turn.id}/{index}"} for index, offer in enumerate(turn.products)],
        }
        for turn in turns
    ]


def redirect_to_shop(turns: List[Turn], turn_id: int, index: int) -> RedirectResponse:
    """Google only links to its own page, so the shop's page is looked up when someone asks for it."""
    turn = next((t for t in turns if t.id == turn_id), None)
    if not turn or not 0 <= index < len(turn.products):
        raise HTTPException(404, "This offer is no longer saved")
    offer = turn.products[index]
    if offer.link.startswith(GOOGLE):
        page = shop_page(offer, turn.query.country)
        if page:
            offer = offer.model_copy(update={"link": page})
            conversations.set_link(turn_id, [offer if i == index else p for i, p in enumerate(turn.products)])
    return RedirectResponse(offer.link, status_code=302)
