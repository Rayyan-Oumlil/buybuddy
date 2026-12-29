"""Chat endpoint, and the link that takes a shopper to the shop."""

import logging
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from app.api.v1.access import MaybeUser, OpenSession, check_access, limit_visitor
from app.api.v1.endpoints.offers import redirect_to_shop, shown
from app.core.config import settings
from app.core.quota import Quota
from app.infrastructure import accounts, conversations
from app.infrastructure.llm.base import AssistantLimit
from app.models.schemas import ChatRequest, ChatResponse
from app.workflows.shopping import answer

router = APIRouter()
log = logging.getLogger("buybuddy")

daily = Quota(settings.daily_request_limit, 86400)


@router.post("/chat", response_model=ChatResponse, dependencies=[Depends(limit_visitor)])
def chat(request: ChatRequest, user: MaybeUser):
    if not settings.live_search:
        raise HTTPException(503, "paused")
    session_id = str(request.session_id or uuid4())
    check_access(session_id, user)
    past = conversations.turns(session_id)
    turn = None if past else conversations.recent_answer(request.message)
    if not turn:
        if not daily.take():
            raise HTTPException(429, "daily_limit")
        try:
            turn = answer(request.message, past, request.action, request.language)
        except AssistantLimit as error:
            log.warning("The assistant has no usage left: %s", error)
            raise HTTPException(503, "assistant_limit") from error
        except Exception as error:
            log.exception("The search failed")
            raise HTTPException(502, "search_failed") from error
    turn = turn.model_copy(update={"message": request.message})
    turn = turn.model_copy(update={"id": conversations.save(session_id, turn)})
    if user:
        accounts.claim(user, [session_id])
    return ChatResponse(session_id=session_id, reply=turn.reply, products=shown([turn], f"/api/v1/go/{session_id}")[0]["products"])


@router.get("/go/{session_id}/{turn_id}/{index}", dependencies=[Depends(limit_visitor)])
def go_to_shop(session_id: OpenSession, turn_id: int, index: int):
    return redirect_to_shop(conversations.turns(session_id), turn_id, index)
