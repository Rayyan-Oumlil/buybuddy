"""Sign in with Google: the OpenID Connect code flow, done by the server, so no Google script runs in the page."""

import base64
import hashlib
import json
import time
from dataclasses import dataclass
from urllib.parse import urlencode

import requests

from app.core.config import settings
from app.core.secrets import hash_code

AUTHORIZE = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN = "https://oauth2.googleapis.com/token"
ISSUERS = ("https://accounts.google.com", "accounts.google.com")


class GoogleFailed(Exception):
    """Google's answer does not prove who this is."""


@dataclass(frozen=True)
class Identity:
    id: str
    email: str


def _redirect_uri() -> str:
    return f"{settings.public_url}/api/v1/account/google/callback"


def _nonce(secret: str) -> str:
    return hash_code(f"nonce:{secret}")


def state(secret: str) -> str:
    return hash_code(f"state:{secret}")


def sign_in_url(secret: str) -> str:
    """`secret` stays in this browser's cookie: only the browser that started can finish."""
    challenge = base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest()).rstrip(b"=").decode()
    return f"{AUTHORIZE}?" + urlencode({
        "client_id": settings.google_client_id,
        "redirect_uri": _redirect_uri(),
        "response_type": "code",
        "scope": "openid email",
        "state": state(secret),
        "nonce": _nonce(secret),
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "prompt": "select_account",
    })


def identity(code: str, secret: str) -> Identity:
    response = requests.post(TOKEN, timeout=10, data={
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "redirect_uri": _redirect_uri(),
        "grant_type": "authorization_code",
        "code": code,
        "code_verifier": secret,
    })
    if not response.ok:
        raise GoogleFailed(f"Google refused the code ({response.status_code})")
    # The token comes straight from Google over HTTPS, so its signature adds nothing. Its content is still checked.
    body = response.json()["id_token"].split(".")[1]
    claims = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
    checks = {
        "issuer": claims.get("iss") in ISSUERS,
        "audience": claims.get("aud") == settings.google_client_id,
        "nonce": claims.get("nonce") == _nonce(secret),
        "expiry": claims.get("exp", 0) > time.time(),
        "verified email": claims.get("email_verified") is True and bool(claims.get("email")),
        "id": bool(claims.get("sub")),
    }
    wrong = [name for name, right in checks.items() if not right]
    if wrong:
        raise GoogleFailed(f"Google's token has a wrong {', '.join(wrong)}")
    return Identity(claims["sub"], claims["email"].lower())
