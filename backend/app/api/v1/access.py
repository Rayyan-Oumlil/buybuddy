"""Who is asking, what they may open, and how often they may ask."""

from typing import Annotated, Optional
from uuid import UUID

from fastapi import Cookie, Depends, HTTPException, Request

from app.core.config import settings
from app.core.quota import Quota
from app.infrastructure import accounts
from app.infrastructure.accounts import User

# "__Host-" makes the browser refuse this cookie from any other site, including our own subdomains.
COOKIE = "__Host-buybuddy"

per_minute = Quota(settings.visitor_minute_limit, 60)


def visitor(request: Request) -> str:
    # Vercel sets this header itself. Someone calling the server directly can fake it, and then meets the global caps.
    return request.headers.get("x-vercel-forwarded-for") or request.client.host


def limit_visitor(request: Request) -> None:
    if not per_minute.take(visitor(request)):
        raise HTTPException(429, "slow_down")


def current_user(token: Annotated[Optional[str], Cookie(alias=COOKIE)] = None) -> Optional[User]:
    return accounts.signed_in(token) if token else None


def required_user(user: Annotated[Optional[User], Depends(current_user)]) -> User:
    if not user:
        raise HTTPException(401, "signed_out")
    return user


MaybeUser = Annotated[Optional[User], Depends(current_user)]
SignedIn = Annotated[User, Depends(required_user)]


def check_access(session_id: str, user: Optional[User]) -> None:
    """A search made without an account opens for whoever has its id. One in an account opens for its owner only."""
    owner = accounts.owner_of(session_id)
    if owner is not None and (not user or user.id != owner):
        raise HTTPException(404, "not_found")


def open_session(session_id: UUID, user: MaybeUser) -> str:
    check_access(str(session_id), user)
    return str(session_id)


OpenSession = Annotated[str, Depends(open_session)]
