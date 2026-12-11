"""Stage 3 V3 TLU AI Tutor, Pronunciation Dictionary, Viseme Bank & Cache RBAC Tests."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.main import app  # noqa: E402
from services.avatar_runtime.pronunciation import normalize_for_speech  # noqa: E402
from services.avatar_runtime.streaming_manager import split_semantic_chunks  # noqa: E402
from services.avatar_runtime.tts_adapter import _gate_timeline_with_rms  # noqa: E402

client = TestClient(app)


def _load_pw(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    pytest.skip(f"Set {key} in .env or environment")
    return ""


def _tok(email: str, pw_key: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": _load_pw(pw_key)})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_pronunciation_preserves_original_and_expands_terms():
    orig = "Mục 4.2: Thi công cọc khoan nhồi BTCT D1000 dùng dung dịch Bentonite và ống Tremie; độ lún ≤ 25 mm, cường độ ≥ 25 MPa."
    raw_out, spoken = normalize_for_speech(orig)
    assert raw_out == orig
    assert "bê tông cốt thép" in spoken
    assert "ben tô nai" in spoken
    assert "tờ rê mi" in spoken
    assert "mê ga pát can" in spoken
    assert "nhỏ hơn hoặc bằng" in spoken


def test_semantic_chunk_splitter():
    txt = (
        "Cọc khoan nhồi có khả năng chịu tải lớn. "
        "Khi thi công trong nền đất yếu, dung dịch Bentonite giữ ổn định thành hố khoan và tránh sập vách, "
        "đồng thời ống Tremie đảm bảo bê tông không bị phân tầng dưới mực nước ngầm."
    )
    chunks = split_semantic_chunks(txt, max_chars=95)
    assert len(chunks) >= 2
    assert all(len(c) <= 135 for c in chunks)


def test_avatar_list_and_dictionary_endpoints():
    r_list = client.get("/api/v1/avatar/list")
    assert r_list.status_code == 200
    items = r_list.json()["items"]
    assert any(a["id"] == "tlu_nu_sinh_v1" and a["is_ready"] for a in items)

    r_dict = client.get("/api/v1/avatar/pronunciation-dictionary")
    assert r_dict.status_code == 200
    assert "BTCT" in r_dict.json()["acronyms"]


def test_avatar_viseme_speak_stream_cancel_and_rbac():
    # Unauthenticated calls must fail cleanly with 401
    assert client.post("/api/v1/avatar/speak", json={"text": "Xin chào"}).status_code == 401
    assert client.get("/api/v1/avatar/cache/summary").status_code == 401

    st_hdr = _tok("student@tlu.edu.vn", "TEST_STUDENT_PASSWORD")
    # Student cannot inspect internal cache summary or preparation endpoint
    assert client.get("/api/v1/avatar/cache/summary", headers=st_hdr).status_code == 403
    assert client.get("/api/v1/avatar/preparation", headers=st_hdr).status_code == 403

    # Student CAN speak via Viseme Bank offline mode and retrieve synthesized WAV
    r_speak = client.post(
        "/api/v1/avatar/speak",
        headers=st_hdr,
        json={"text": "Mục 4.2 sử dụng cọc BTCT và dung dịch Bentonite.", "mode": "viseme"},
    )
    assert r_speak.status_code == 200, r_speak.text
    payload = r_speak.json()
    assert payload["mode"] == "viseme_bank"
    assert payload["duration_sec"] > 0.5
    assert len(payload["viseme_timeline"]) > 5
    assert payload["audio_url"].startswith("/api/v1/avatar/tts/")

    assert "ticket=" in payload["audio_url"]
    assert client.get(payload["audio_url"].split("?")[0]).status_code == 401
    r_wav = client.get(payload["audio_url"])
    assert r_wav.status_code == 200
    assert r_wav.headers["content-type"].startswith("audio/wav")

    # Path traversal blocked on tts route
    assert client.get("/api/v1/avatar/tts/..%2Fsecret.wav").status_code in (400, 404)

    # Stream session & cancel
    r_stream = client.post(
        "/api/v1/avatar/stream",
        headers=st_hdr,
        json={"text": "Đầu tiên cần định vị tim cọc. Tiếp theo hạ ống vách dẫn hướng.", "use_musetalk_chunks": False},
    )
    assert r_stream.status_code == 200
    sid = r_stream.json()["session_id"]
    assert len(r_stream.json()["segments"]) >= 1
    r_cancel = client.post(f"/api/v1/avatar/stream/{sid}/cancel", headers=st_hdr)
    assert r_cancel.status_code == 200 and r_cancel.json()["cancelled"] is True


def test_viseme_rms_silence_gate_closes_mouth_on_pause_and_tail():
    tl = [
        {"t": 0.0, "d": 0.24, "v": 5, "p": "a"},
        {"t": 0.24, "d": 0.20, "v": 4, "p": "k"},
        {"t": 0.44, "d": 0.32, "v": 6, "p": "o"},
    ]
    # Speech present at 0.0..0.24s, silence during middle gap (0.24..0.44s), sound till 0.56s then trailing silence
    rms = [
        0.35, 0.30, 0.28, 0.25, 0.22, 0.20,  # 0.00-0.24
        0.005, 0.004, 0.003, 0.002, 0.002,    # 0.24-0.44 (pause -> must force v=0)
        0.30, 0.28, 0.24, 0.004, 0.003, 0.002, 0.001, 0.001,  # 0.44-0.76 (tail -> must force v=0)
    ]
    gated = _gate_timeline_with_rms(tl, rms, duration_s=0.76)
    assert gated[-1]["v"] == 0
    assert any(seg["v"] == 0 and seg["t"] >= 0.20 and seg["t"] < 0.45 for seg in gated)
