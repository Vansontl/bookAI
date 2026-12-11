"""Short-lived, file-scoped audio capabilities; not authentication JWTs."""
from __future__ import annotations
import base64
import hashlib
import hmac
import json
import re
import time

_FILENAME = re.compile(r"[a-f0-9]{24}(?:-edge)?\.(?:wav|mp3)\Z")
TTL_SECONDS = 3600

def valid_audio_filename(filename: str) -> bool:
    return bool(_FILENAME.fullmatch(filename))

def _encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")

def _decode(value: str) -> bytes:
    return base64.b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)

def issue_audio_ticket(secret: str, filename: str, user_id: str, book_id: str | None = None, *, now: int | None = None) -> str:
    if not valid_audio_filename(filename) or not user_id:
        raise ValueError("Invalid audio grant")
    issued = int(time.time()) if now is None else now
    body = _encode(json.dumps({"f": filename, "u": user_id, "b": book_id, "exp": issued + TTL_SECONDS}, separators=(",", ":")).encode())
    sig = hmac.new(secret.encode(), ("smartbook-audio-v1:" + body).encode(), hashlib.sha256).digest()
    return body + "." + _encode(sig)

def verify_audio_ticket(secret: str, filename: str, ticket: str, *, now: int | None = None) -> dict | None:
    if not valid_audio_filename(filename) or not ticket or len(ticket) > 4096:
        return None
    try:
        body, signature = ticket.split(".")
        expected = hmac.new(secret.encode(), ("smartbook-audio-v1:" + body).encode(), hashlib.sha256).digest()
        if not hmac.compare_digest(expected, _decode(signature)):
            return None
        data = json.loads(_decode(body))
        current = int(time.time()) if now is None else now
        if data["f"] != filename or not isinstance(data["u"], str) or not data["u"] or not isinstance(data["exp"], int) or not current < data["exp"] <= current + TTL_SECONDS:
            return None
        if data.get("b") is not None and not isinstance(data["b"], str):
            return None
        return data
    except (ValueError, TypeError, KeyError, UnicodeError, AttributeError):
        return None
