from fastapi import APIRouter

from .endpoints import account, chat, health, history, saved, shared

router = APIRouter()

router.include_router(health.router, tags=["health"])
router.include_router(chat.router, tags=["chat"])
router.include_router(history.router, tags=["history"])
router.include_router(shared.router, tags=["shared"])
router.include_router(saved.router, tags=["saved"])
router.include_router(account.router, tags=["account"])
