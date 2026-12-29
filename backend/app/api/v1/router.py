from fastapi import APIRouter

from .endpoints import chat, health, history

router = APIRouter()

router.include_router(health.router, tags=["health"])
router.include_router(chat.router, tags=["chat"])
router.include_router(history.router, tags=["history"])
