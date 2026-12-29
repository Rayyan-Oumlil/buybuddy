"""Passwords and random codes. Only their hashes are ever stored."""

import hashlib
import hmac
import secrets
from threading import Lock

_COST = {"n": 2**14, "r": 8, "p": 5}
_one_at_a_time = Lock()  # each hash needs 16 MB, so a flood of sign-ins must not run them all together


def _scrypt(password: str, salt: bytes) -> bytes:
    with _one_at_a_time:
        return hashlib.scrypt(password.encode(), salt=salt, **_COST)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    return f"{salt.hex()}${_scrypt(password, salt).hex()}"


def password_matches(password: str, stored: str) -> bool:
    salt, expected = stored.split("$")
    return hmac.compare_digest(_scrypt(password, bytes.fromhex(salt)).hex(), expected)


# Checked when the email is unknown, so the answer takes as long as for a known one.
NO_PASSWORD = hash_password(secrets.token_hex(16))


def hash_code(code: str) -> str:
    """For long random codes, which cannot be guessed, so a fast hash is enough."""
    return hashlib.sha256(code.encode()).hexdigest()


def new_recovery_code() -> str:
    code = secrets.token_hex(10)
    return "-".join(code[i : i + 5] for i in range(0, 20, 5))
