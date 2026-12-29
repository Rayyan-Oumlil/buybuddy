import re
from typing import List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

Action = Literal["cheaper", "others"]


def amount(price: Optional[str]) -> Optional[float]:
    """The number in a shop price, in either style: "$1,299.99" or "1 299,99 €"."""
    match = re.search(r"\d[\d.,\s]*", price or "")
    if not match:
        return None
    digits = re.sub(r"\s", "", match[0]).rstrip(".,")
    if re.search(r",\d{1,2}$", digits):
        digits = digits.replace(".", "").replace(",", ".")
    return float(digits.replace(",", ""))


class Product(BaseModel):
    """One shop offer."""
    name: str
    price: str
    amount: float
    link: str
    platform: str = ""
    image: Optional[str] = None
    rating: Optional[float] = None
    reviews: Optional[int] = None
    delivery: Optional[str] = None

    @property
    def listing(self) -> tuple:
        """What makes two results the same offer. Links change on every search, and one item is listed
        once per colour under different titles, but those share their shop, price and reviews."""
        return self.platform.lower(), self.amount, self.reviews or self.name.lower()


class SearchQuery(BaseModel):
    """What the shopper wants, as understood from the conversation."""
    text: str = Field(..., min_length=1)
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    country: str = Field("ca", pattern="^[a-z]{2}$")
    language: str = Field("en", pattern="^[a-z]{2}$")


class Turn(BaseModel):
    """One question and its answer."""
    id: Optional[int] = None
    message: str
    reply: str
    query: Optional[SearchQuery] = None
    products: List[Product] = []


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    session_id: Optional[UUID] = None
    action: Optional[Action] = Field(None, description="Set by the follow-up buttons, so nothing has to be guessed")

    @field_validator("message")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("The message is empty")
        return value.strip()


class ChatResponse(BaseModel):
    session_id: Optional[str] = None
    reply: str
    products: List[Product] = []
