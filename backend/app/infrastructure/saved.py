"""Offers an account keeps. Each is a copy, so it stays when its search is deleted."""

from typing import Any, Dict, List, Optional, Tuple

from app.core.database import get_db
from app.infrastructure.accounts import User
from app.models.schemas import Product

MOST = 200


class Full(Exception):
    """The account keeps as many offers as it can."""


def add(user: User, offer: Product, country: str) -> int:
    key = (user.id, offer.platform, offer.name, offer.amount)
    with get_db() as conn:
        known = conn.execute("SELECT id FROM saved WHERE (user_id, platform, name, amount) = (?, ?, ?, ?)", key).fetchone()
        if known:
            return known["id"]
        if conn.execute("SELECT COUNT(*) FROM saved WHERE user_id = ?", (user.id,)).fetchone()[0] >= MOST:
            raise Full
        return conn.execute(
            "INSERT INTO saved (user_id, platform, name, amount, country, offer) VALUES (?, ?, ?, ?, ?, ?)",
            (*key, country, offer.model_copy(update={"pick": False}).model_dump_json()),
        ).lastrowid


def offers(user: User) -> List[Dict[str, Any]]:
    """Newest first."""
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM saved WHERE user_id = ? ORDER BY id DESC", (user.id,)).fetchall()
    return [
        {
            **Product.model_validate_json(row["offer"]).model_dump(),
            "id": row["id"],
            "country": row["country"],
            "at": f"{row['saved_at'].replace(' ', 'T')}Z",
        }
        for row in rows
    ]


def find(user: User, saved_id: int) -> Optional[Tuple[Product, str]]:
    """The offer and the country it was found in."""
    with get_db() as conn:
        row = conn.execute("SELECT * FROM saved WHERE id = ? AND user_id = ?", (saved_id, user.id)).fetchone()
    return (Product.model_validate_json(row["offer"]), row["country"]) if row else None


def update(saved_id: int, offer: Product) -> None:
    with get_db() as conn:
        conn.execute("UPDATE saved SET offer = ? WHERE id = ?", (offer.model_dump_json(), saved_id))


def remove(user: User, saved_id: int) -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM saved WHERE id = ? AND user_id = ?", (saved_id, user.id))
