"""Streaming Manager — semantic 2-3s chunk splitting and instant session cancellation."""
from __future__ import annotations

import re
import threading
import time
import uuid
from dataclasses import dataclass, field


@dataclass
class StreamSession:
    session_id: str
    user_id: str
    created_at: float = field(default_factory=time.time)
    cancelled: bool = False
    reason: str | None = None

    def cancel(self, reason: str = "interrupted_by_user") -> None:
        self.cancelled = True
        self.reason = reason


_SESSIONS: dict[str, StreamSession] = {}
_LOCK = threading.Lock()


def create_stream_session(user_id: str) -> StreamSession:
    sid = str(uuid.uuid4())
    sess = StreamSession(session_id=sid, user_id=user_id)
    with _LOCK:
        # Cancel stale sessions older than 15 minutes
        cutoff = time.time() - 900
        for old_id in [k for k, v in _SESSIONS.items() if v.created_at < cutoff]:
            _SESSIONS.pop(old_id, None)
        _SESSIONS[sid] = sess
    return sess


def get_stream_session(session_id: str) -> StreamSession | None:
    with _LOCK:
        return _SESSIONS.get(session_id)


def cancel_stream_session(session_id: str, reason: str = "interrupted_by_user", *, owner_user_id: str | None = None) -> bool:
    with _LOCK:
        sess = _SESSIONS.get(session_id)
        if sess and (owner_user_id is None or sess.user_id == owner_user_id):
            sess.cancel(reason)
            return True
        return False


def split_semantic_chunks(text: str, *, max_chars: int = 105, min_chars: int = 35) -> list[str]:
    """Split Vietnamese text into ~2-3s semantic segments at sentence/clause boundaries."""
    raw = re.sub(r"\s+", " ", (text or "").strip())
    if not raw:
        return []
    sentences = [s.strip() for s in re.split(r"(?<=[\.\!\?\:\;…])\s+", raw) if s.strip()]
    chunks: list[str] = []
    for sent in sentences:
        if len(sent) <= max_chars:
            if chunks and len(chunks[-1]) < min_chars and len(chunks[-1]) + 1 + len(sent) <= max_chars:
                chunks[-1] = f"{chunks[-1]} {sent}"
            else:
                chunks.append(sent)
            continue
        clauses = [c.strip() for c in re.split(r"(?<=,)\s+", sent) if c.strip()]
        buf = ""
        for cl in clauses:
            if buf and len(buf) + 1 + len(cl) > max_chars:
                chunks.append(buf)
                buf = cl
            else:
                buf = f"{buf} {cl}".strip() if buf else cl
        if buf:
            if len(buf) > max_chars + 40:
                words = buf.split()
                wbuf = ""
                for w in words:
                    if wbuf and len(wbuf) + 1 + len(w) > max_chars:
                        chunks.append(wbuf)
                        wbuf = w
                    else:
                        wbuf = f"{wbuf} {w}".strip() if wbuf else w
                if wbuf:
                    chunks.append(wbuf)
            else:
                chunks.append(buf)
    return chunks
