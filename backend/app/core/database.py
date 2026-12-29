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
        if "usual" not in columns:
            conn.execute("ALTER TABLE conversations ADD COLUMN usual REAL")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                recovery_hash TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        if "google_id" not in {row["name"] for row in conn.execute("PRAGMA table_info(users)")}:
            conn.execute("ALTER TABLE users ADD COLUMN google_id TEXT")
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_google ON users(google_id)")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS saved (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                platform TEXT NOT NULL,
                name TEXT NOT NULL,
                amount REAL NOT NULL,
                country TEXT NOT NULL,
                offer TEXT NOT NULL,
                saved_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (user_id, platform, name, amount)
            )
        """)
        conn.execute("CREATE TABLE IF NOT EXISTS prices (product TEXT, day TEXT, lowest REAL NOT NULL, PRIMARY KEY (product, day))")
        conn.execute("CREATE TABLE IF NOT EXISTS logins (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires_at DATETIME NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS owners (session_id TEXT PRIMARY KEY, user_id INTEGER NOT NULL)")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS shares (
                id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                last_turn INTEGER NOT NULL,
                UNIQUE (session_id, last_turn)
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_owners_user ON owners(user_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_conversations_session ON conversations(session_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_conversations_message ON conversations(user_message)")
