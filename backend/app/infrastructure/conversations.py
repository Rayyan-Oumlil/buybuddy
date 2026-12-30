"""Saved conversations. The offers are stored with the answer, so a reload shows exactly what was shown."""

import json
from sqlite3 import Row
from typing import Any, Dict, List, Optional

from app.core.database import get_db
from app.models.schemas import Product, SearchQuery, Turn, best_shown


def _turn(row: Row) -> Turn:
    # Rows from before offers were stored hold an older query format: their text is still shown.
    current = row["products"] is not None
    return Turn(
        id=row["id"],
        message=row["user_message"],
        reply=row["assistant_response"] or "",
        query=SearchQuery.model_validate_json(row["structured_query"]) if current and row["structured_query"] else None,
        products=json.loads(row["products"]) if current else [],
        usual=row["usual"],
    )


def _dump(products: List[Product]) -> str:
    return json.dumps([product.model_dump() for product in products])


def turns(session_id: str) -> List[Turn]:
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM conversations WHERE session_id = ? ORDER BY id", (session_id,)).fetchall()
    return [_turn(row) for row in rows]


def save(session_id: str, turn: Turn) -> int:
    with get_db() as conn:
        return conn.execute(
            "INSERT INTO conversations (session_id, user_message, assistant_response, structured_query, products, usual)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (session_id, turn.message, turn.reply, turn.query and turn.query.model_dump_json(), _dump(turn.products), turn.usual),
        ).lastrowid


def recent_answer(message: str) -> Optional[Turn]:
    """The same opening question answered in the last hours, so popular examples are instant."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM conversations c WHERE user_message = ? COLLATE NOCASE AND products NOT IN ('', '[]')"
            " AND timestamp > datetime('now', '-6 hours')"
            " AND NOT EXISTS (SELECT 1 FROM conversations e WHERE e.session_id = c.session_id AND e.id < c.id)"
            " ORDER BY id DESC LIMIT 1",
            (message,),
        ).fetchone()
    return _turn(row) if row else None


def recent_offers(query: SearchQuery) -> List[Product]:
    """Offers already checked for the same product in the last hours. Google shows different ones each time,
    so a low price found earlier would otherwise be lost. A search for any condition may hold new and used ones."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT products FROM conversations WHERE products NOT IN ('', '[]') AND timestamp > datetime('now', '-6 hours')"
            " AND json_extract(structured_query, '$.text') = ? COLLATE NOCASE"
            " AND json_extract(structured_query, '$.country') = ? AND json_extract(structured_query, '$.language') = ?"
            " AND COALESCE(json_extract(structured_query, '$.condition'), ?) IS ? ORDER BY id DESC LIMIT 10",
            (query.text, query.country, query.language, query.condition, query.condition),
        ).fetchall()
    return [Product(**{**offer, "pick": False}) for row in rows for offer in json.loads(row["products"])]


def set_link(turn_id: int, products: List[Product]) -> None:
    with get_db() as conn:
        conn.execute("UPDATE conversations SET products = ? WHERE id = ?", (_dump(products), turn_id))


def summaries(session_ids: List[str]) -> List[Dict[str, Any]]:
    """Title, date and cheapest offer of each search, in the order asked."""
    if not session_ids:
        return []
    marks = ",".join("?" * len(session_ids))
    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM conversations WHERE session_id IN ({marks}) ORDER BY id", session_ids
        ).fetchall()
    searches: Dict[str, List[Row]] = {}
    for row in rows:
        searches.setdefault(row["session_id"], []).append(row)
    found = []
    for session_id in (s for s in session_ids if s in searches):
        first, last = searches[session_id][0], searches[session_id][-1]
        best = best_shown([_turn(row) for row in searches[session_id]])
        found.append({
            "id": session_id,
            "title": first["custom_title"] or first["user_message"],
            "at": f"{last['timestamp'].replace(' ', 'T')}Z",
            "offer": {"price": best.price, "image": best.image} if best else None,
        })
    return found


def rename(session_id: str, title: str) -> bool:
    with get_db() as conn:
        done = conn.execute("UPDATE conversations SET custom_title = ? WHERE session_id = ?", (title, session_id))
        return done.rowcount > 0


def delete(session_id: str) -> None:
    with get_db() as conn:
        for table in ("conversations", "searches", "shares", "owners"):
            if conn.execute("SELECT 1 FROM sqlite_master WHERE name = ?", (table,)).fetchone():
                conn.execute(f"DELETE FROM {table} WHERE session_id = ?", (session_id,))
