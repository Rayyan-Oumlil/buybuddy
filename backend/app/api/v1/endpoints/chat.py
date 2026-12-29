"""Chat endpoint, and the link that takes a shopper to the shop."""

import logging
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.core.quota import Quota
from app.infrastructure import conversations
from app.infrastructure.external_apis.serperdev_client import shop_page
from app.infrastructure.llm.base import AssistantLimit
from app.models.schemas import ChatRequest, ChatResponse, Turn
from app.workflows.shopping import answer

router = APIRouter()
log = logging.getLogger("buybuddy")

DAY = 86400
daily = Quota(settings.daily_request_limit, DAY)
per_minute = Quota(settings.visitor_minute_limit, 60)
GOOGLE = "https://www.google."


def limit_visitor(request: Request) -> None:
    # Vercel sets this header itself. Someone calling the server directly can fake it, and then meets the daily cap.
    visitor = request.headers.get("x-vercel-forwarded-for") or request.client.host
    if not per_minute.take(visitor):
        raise HTTPException(429, "slow_down")


def with_links(session_id: str, turn: Turn) -> Turn:
    links = [
        offer.model_copy(update={"link": f"/api/v1/go/{session_id}/{turn.id}/{index}"})
        for index, offer in enumerate(turn.products)
    ]
    return turn.model_copy(update={"products": links})


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(limit_visitor)])
def chat(request: ChatRequest):
    if not settings.live_search:
        raise HTTPException(503, "paused")
    session_id = str(request.session_id or uuid4())
    past = conversations.turns(session_id)
    turn = None if past else conversations.recent_answer(request.message)
    if not turn:
        if not daily.take():
            raise HTTPException(429, "daily_limit")
        try:
            turn = answer(request.message, past, request.action)
        except AssistantLimit as error:
            log.warning("The assistant has no usage left: %s", error)
            raise HTTPException(503, "assistant_limit") from error
        except Exception as error:
            log.exception("The search failed")
            raise HTTPException(502, "search_failed") from error
    turn = turn.model_copy(update={"message": request.message})
    turn = turn.model_copy(update={"id": conversations.save(session_id, turn)})
    return ChatResponse(session_id=session_id, reply=turn.reply, products=with_links(session_id, turn).products)


@router.get("/go/{session_id}/{turn_id}/{index}", dependencies=[Depends(limit_visitor)])
def go_to_shop(session_id: str, turn_id: int, index: int):
    """Google only links to its own page, so the shop's page is looked up when someone asks for it."""
    turn = next((t for t in conversations.turns(session_id) if t.id == turn_id), None)
    if not turn or not 0 <= index < len(turn.products):
        raise HTTPException(404, "This offer is no longer saved")
    offer = turn.products[index]
    if offer.link.startswith(GOOGLE):
        page = shop_page(offer, turn.query.country)
        if page:
            offer = offer.model_copy(update={"link": page})
            updated = [offer if i == index else p for i, p in enumerate(turn.products)]
            conversations.set_link(session_id, turn_id, updated)
    return RedirectResponse(offer.link, status_code=302)
