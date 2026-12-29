"""Read-only links to a search."""

from fastapi import APIRouter, Depends, HTTPException

from app.api.v1.access import OpenSession, limit_visitor
from app.api.v1.endpoints.offers import redirect_to_shop, shown
from app.infrastructure import shares

router = APIRouter()


@router.post("/history/{session_id}/share", status_code=201, dependencies=[Depends(limit_visitor)])
def share_search(session_id: OpenSession):
    share_id = shares.create(session_id)
    if not share_id:
        raise HTTPException(404, "not_found")
    return {"id": share_id}


@router.get("/shared/{share_id}")
def read_shared(share_id: str):
    turns = shares.turns(share_id)
    if not turns:
        raise HTTPException(404, "not_found")
    return shown(turns, f"/api/v1/shared/{share_id}/go")


@router.get("/shared/{share_id}/go/{turn_id}/{index}", dependencies=[Depends(limit_visitor)])
def go_to_shared_shop(share_id: str, turn_id: int, index: int):
    return redirect_to_shop(shares.turns(share_id), turn_id, index)
