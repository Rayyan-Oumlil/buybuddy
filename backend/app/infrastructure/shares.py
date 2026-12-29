"""Links that show a search to someone else, as it was when it was shared."""

import secrets
from typing import List, Optional

from app.core.database import get_db
from app.infrastructure import conversations
from app.models.schemas import Turn


def create(session_id: str) -> Optional[str]:
    """The link's own id: the search's id would let its reader change or delete the search."""
    with get_db() as conn:
        last = conn.execute("SELECT MAX(id) FROM conversations WHERE session_id = ?", (session_id,)).fetchone()[0]
        if last is None:
            return None
        conn.execute(
            "INSERT OR IGNORE INTO shares (id, session_id, last_turn) VALUES (?, ?, ?)",
            (secrets.token_urlsafe(12), session_id, last),
        )
        return conn.execute(
            "SELECT id FROM shares WHERE session_id = ? AND last_turn = ?", (session_id, last)
        ).fetchone()["id"]


def turns(share_id: str) -> List[Turn]:
    with get_db() as conn:
        share = conn.execute("SELECT session_id, last_turn FROM shares WHERE id = ?", (share_id,)).fetchone()
    return [turn for turn in conversations.turns(share["session_id"]) if turn.id <= share["last_turn"]] if share else []
