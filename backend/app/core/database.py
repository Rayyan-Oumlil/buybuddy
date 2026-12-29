"""SQLite connection and schema."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

from app.core.config import settings


@contextmanager
def get_db():
    folder = Path(settings.database_dir)
    folder.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(folder / "buybuddy.db")
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_database():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                assistant_response TEXT,
                structured_query TEXT,
                custom_title TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        columns = {row["name"] for row in conn.execute("PRAGMA table_info(conversations)")}
        if "products" not in columns:
            conn.execute("ALTER TABLE conversations ADD COLUMN products TEXT")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_conversations_session ON conversations(session_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_conversations_message ON conversations(user_message)")
