"""Past searches. There is no sign-in: whoever has a session id can read that one session, and nothing is listed."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query

from app.api.v1.endpoints.chat import with_links
from app.infrastructure import conversations

router = APIRouter(prefix="/history")


@router.get("")
def list_searches(ids: str = Query(..., max_length=1200, description="Comma-separated session ids")):
    try:
        session_ids = [str(UUID(part)) for part in ids.split(",")]
    except ValueError as error:
        raise HTTPException(422, "Not a session id") from error
    return conversations.summaries(session_ids)


@router.get("/{session_id}")
def read_search(session_id: UUID) -> List[dict]:
    turns = [with_links(str(session_id), turn) for turn in conversations.turns(str(session_id))]
    return [turn.model_dump(include={"id", "message", "reply", "products"}) for turn in turns]


@router.patch("/{session_id}")
def rename_search(session_id: UUID, title: str = Query(..., min_length=1, max_length=80)):
    if not conversations.rename(str(session_id), title):
        raise HTTPException(404, "Search not found")
    return {"title": title}


@router.delete("/{session_id}", status_code=204)
def delete_search(session_id: UUID):
    conversations.delete(str(session_id))
