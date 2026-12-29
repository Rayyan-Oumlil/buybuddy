import logging

from fastapi import FastAPI

from app.api.v1.router import router
from app.core.database import init_database

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)

init_database()

# The web app calls this through its own address, so no cross-origin access is allowed.
app = FastAPI(title="BuyBuddy API", description="Finds shop offers and puts the best price first", version="2.0.0")
app.include_router(router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "BuyBuddy API", "docs": "/docs"}
