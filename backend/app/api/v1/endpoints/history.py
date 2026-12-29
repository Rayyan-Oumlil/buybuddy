"""Past searches: those of the account, or without one, those whose ids the browser kept. Nothing else is listed."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from app.api.v1.access import MaybeUser, OpenSession
from app.api.v1.endpoints.offers import shown
from app.infrastructure import accounts, conversations

router = APIRouter(prefix="/history")


@router.get("")
def list_searches(
    user: MaybeUser,
    ids: Optional[str] = Query(None, max_length=1200, description="Comma-separated session ids, when signed out"),
):
    if user:
        return conversations.summaries(accounts.sessions(user))
    try:
        session_ids = [str(UUID(part)) for part in (ids or "").split(",")]
    except ValueError as error:
        raise HTTPException(422, "Not a session id") from error
    return conversations.summaries([s for s in session_ids if accounts.owner_of(s) is None])


@router.get("/{session_id}")
def read_search(session_id: OpenSession) -> List[dict]:
    return shown(conversations.turns(session_id), f"/api/v1/go/{session_id}")


@router.patch("/{session_id}")
def rename_search(session_id: OpenSession, title: str = Query(..., min_length=1, max_length=80)):
    if not conversations.rename(session_id, title):
        raise HTTPException(404, "not_found")
    return {"title": title}


@router.delete("/{session_id}", status_code=204)
def delete_search(session_id: OpenSession):
    conversations.delete(session_id)
