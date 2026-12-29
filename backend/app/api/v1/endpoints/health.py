from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health():
    """Health check endpoint."""
    return {
        "status": "ok",
        "message": "BuyBuddy API is running",
        "live_search": settings.live_search, "google_sign_in": settings.google_sign_in,
    }

