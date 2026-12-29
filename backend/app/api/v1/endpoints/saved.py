"""Offers kept in an account."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse

from app.api.v1.access import OpenSession, SignedIn, limit_visitor
from app.api.v1.endpoints.offers import find_offer, with_shop_page
from app.infrastructure import conversations, saved

router = APIRouter()


@router.get("/saved")
def list_saved(user: SignedIn):
    return [{**offer, "link": f"/api/v1/saved/{offer['id']}/go"} for offer in saved.offers(user)]


@router.post("/go/{session_id}/{turn_id}/{index}/save", status_code=204)
def save_offer(session_id: OpenSession, turn_id: int, index: int, user: SignedIn):
    turn, offer = find_offer(conversations.turns(session_id), turn_id, index)
    try:
        saved.add(user, offer, turn.query.country)
    except saved.Full as error:
        raise HTTPException(409, "saved_full") from error


@router.delete("/saved/{saved_id}", status_code=204)
def remove_saved(saved_id: int, user: SignedIn):
    saved.remove(user, saved_id)


@router.get("/saved/{saved_id}/go", dependencies=[Depends(limit_visitor)])
def go_to_saved_shop(saved_id: int, user: SignedIn):
    kept = saved.find(user, saved_id)
    if not kept:
        raise HTTPException(404, "not_found")
    offer, country = kept
    found = with_shop_page(offer, country)
    if found is not offer:
        saved.update(saved_id, found)
    return RedirectResponse(found.link, status_code=302)
