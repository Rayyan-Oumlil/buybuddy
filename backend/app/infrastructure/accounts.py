"""Accounts, sign-ins, and which searches belong to whom."""

import secrets
import sqlite3
from dataclasses import dataclass
from typing import List, Optional

from app.core.database import get_db
from app.core.secrets import NO_PASSWORD, hash_code, hash_password, new_recovery_code, password_matches

LOGIN_DAYS = 90


@dataclass(frozen=True)
class User:
    id: int
    email: str
    google: bool = False  # signs in with Google and has no password


class EmailTaken(Exception):
    """There already is an account with this email."""


def create(email: str, password: str) -> tuple[User, str]:
    """The new account and its recovery code, which is not readable again later."""
    code = new_recovery_code()
    hashed = hash_password(password)
    try:
        with get_db() as conn:
            user_id = conn.execute(
                "INSERT INTO users (email, password_hash, recovery_hash) VALUES (?, ?, ?)", (email, hashed, hash_code(code))
            ).lastrowid
    except sqlite3.IntegrityError as error:
        raise EmailTaken(email) from error
    return User(user_id, email), code


def google_user(google_id: str) -> Optional[User]:
    with get_db() as conn:
        row = conn.execute("SELECT id, email FROM users WHERE google_id = ?", (google_id,)).fetchone()
    return User(row["id"], row["email"], google=True) if row else None


def create_google_user(google_id: str, email: str) -> User:
    """Never joins an account that has a password: emails are not checked at sign-up, so someone else may
    have made that account and would then share this one."""
    nobody_knows = secrets.token_urlsafe(32)
    try:
        with get_db() as conn:
            user_id = conn.execute(
                "INSERT INTO users (email, password_hash, recovery_hash, google_id) VALUES (?, ?, ?, ?)",
                (email, hash_password(nobody_knows), hash_code(nobody_knows), google_id),
            ).lastrowid
    except sqlite3.IntegrityError as error:
        raise EmailTaken(email) from error
    return User(user_id, email, google=True)


def with_password(email: str, password: str) -> Optional[User]:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    matches = password_matches(password, row["password_hash"] if row else NO_PASSWORD)
    return User(row["id"], row["email"]) if row and matches else None


def recover(email: str, code: str, password: str) -> Optional[tuple[User, str]]:
    """Sets a new password with the recovery code. The code works once: a new one replaces it."""
    fresh, hashed = new_recovery_code(), hash_password(password)
    with get_db() as conn:
        row = conn.execute(
            "UPDATE users SET password_hash = ?, recovery_hash = ? WHERE email = ? AND recovery_hash = ? RETURNING id, email",
            (hashed, hash_code(fresh), email, hash_code(code.strip().lower())),
        ).fetchone()
        if not row:
            return None
        conn.execute("DELETE FROM logins WHERE user_id = ?", (row["id"],))
    return User(row["id"], row["email"]), fresh


def change_password(user: User, password: str) -> None:
    """Signs out every device: the caller signs this one in again."""
    hashed = hash_password(password)
    with get_db() as conn:
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hashed, user.id))
        conn.execute("DELETE FROM logins WHERE user_id = ?", (user.id,))


def delete(user: User) -> None:
    """The account and everything that belongs to it."""
    mine = "SELECT session_id FROM owners WHERE user_id = ?"
    with get_db() as conn:
        for table in ("conversations", "shares"):
            conn.execute(f"DELETE FROM {table} WHERE session_id IN ({mine})", (user.id,))
        for table in ("owners", "logins", "saved"):
            conn.execute(f"DELETE FROM {table} WHERE user_id = ?", (user.id,))
        conn.execute("DELETE FROM users WHERE id = ?", (user.id,))


def sign_in(user: User) -> str:
    token = secrets.token_urlsafe(32)
    with get_db() as conn:
        conn.execute("DELETE FROM logins WHERE expires_at < datetime('now')")
        conn.execute(
            "INSERT INTO logins (token_hash, user_id, expires_at) VALUES (?, ?, datetime('now', ?))",
            (hash_code(token), user.id, f"+{LOGIN_DAYS} days"),
        )
    return token


def sign_out(token: str) -> None:
    with get_db() as conn:
        conn.execute("DELETE FROM logins WHERE token_hash = ?", (hash_code(token),))


def signed_in(token: str) -> Optional[User]:
    with get_db() as conn:
        row = conn.execute(
            "SELECT users.id, email, google_id FROM logins JOIN users ON users.id = user_id"
            " WHERE token_hash = ? AND expires_at > datetime('now')",
            (hash_code(token),),
        ).fetchone()
    return User(row["id"], row["email"], google=bool(row["google_id"])) if row else None


def claim(user: User, session_ids: List[str]) -> None:
    """Searches made before signing in join the account. One that already belongs to someone stays theirs."""
    with get_db() as conn:
        conn.executemany(
            "INSERT OR IGNORE INTO owners (session_id, user_id) VALUES (?, ?)", [(s, user.id) for s in session_ids]
        )


def owner_of(session_id: str) -> Optional[int]:
    with get_db() as conn:
        row = conn.execute("SELECT user_id FROM owners WHERE session_id = ?", (session_id,)).fetchone()
    return row["user_id"] if row else None


def sessions(user: User) -> List[str]:
    """Newest first."""
    with get_db() as conn:
        rows = conn.execute(
            "SELECT c.session_id FROM conversations c JOIN owners o ON o.session_id = c.session_id"
            " WHERE o.user_id = ? GROUP BY c.session_id ORDER BY MAX(c.id) DESC LIMIT 200",
            (user.id,),
        ).fetchall()
    return [row["session_id"] for row in rows]
